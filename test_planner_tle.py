import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import meteor_pipeline as m
import satellite_planner as s
import satellite_schedule as schedule

TLE = dict(name='METEOR-M2 3',
           line1='1 57166U 23091A   26360.96758707 -.00000029  00000+0  59023-5 0  9991',
           line2='2 57166  98.5836  51.7344 0003452 345.6407  14.4674 14.24059046181958')
OLD = dict(name='METEOR-M2 4',
           line1='1 59051U 24039A   26357.19117347 -.00000032  00000+0  53053-5 0  9990',
           line2='2 59051  98.7301 314.3654 0006936 352.2989   7.8081 14.22446726146135')
NOW = datetime(2026, 12, 27, 15, tzinfo=timezone.utc)
CFG = dict(latitude=60, longitude=10, observer_elevation_m=10, hours=36, max_tle_age_days=3,
           horizon_deg=10, min_peak_deg=25, post_margin=90, pre_margin=90, preflight_seconds=120,
           dispatch_lead_seconds=12, frequency=137900000, sample_rate=256000, gain=49.6,
           device='V4MAIN01', south_azimuth_min=120, south_azimuth_max=240)


class Elements(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for mock in (patch.object(m,'now',return_value=NOW),patch.object(m,'STATE',self.root),
                     patch.object(s,'CACHE_FILE',self.root/'cache.json'),patch.object(s,'datetime')):
            mock.start()
            self.addCleanup(mock.stop)
        s.datetime.now.return_value = NOW
        http = patch.object(s.requests, 'get', side_effect=TimeoutError)
        self.http = http.start()
        self.addCleanup(http.stop)

    def test_satnogs_newer(self):
        self.http.side_effect = None
        self.http.return_value.json.return_value = [dict(norad_cat_id=57166,
            tle1=TLE['line1'], tle2=TLE['line2'], tle_source='Space-Track.org')]
        with patch.object(s, 'fetch_tle', side_effect=TimeoutError):
            rows = s.load_satellites([])
        self.assertEqual([(k, source) for k, _, source in rows], [('M2-3', 'SatNOGS')])
        self.assertEqual(json.loads(s.CACHE_FILE.read_text())['M2-3']['upstream'], 'Space-Track.org')

    def test_successful_stale_http_and_cache_order(self):
        old = OLD['line1'].replace('26357.', '26356.')
        older = dict(OLD, line1=old[:-1] + '9')
        with patch.object(s, 'fetch_tle', side_effect=[TLE, older]), \
                patch.object(s, 'fetch_satnogs', return_value=OLD) as fallback:
            rows = s.load_satellites([])
            fallback.assert_called_once_with(s.SATELLITES['M2-4']['name'], 59051)
            self.assertEqual(rows[-1], ('M2-4', OLD, 'SatNOGS'))
        with patch.object(s, 'fetch_tle', side_effect=[TLE, older]), \
                patch.object(s, 'fetch_satnogs', return_value=dict(OLD, line2=OLD['line2'][:-1]+'0')):
            self.assertEqual(s.load_satellites([])[-1], ('M2-4', OLD, 'CACHE'))

    def test_review_is_specific_and_bounded(self):
        digest = hashlib.sha256((OLD['line1']+'\n'+OLD['line2']).encode()).hexdigest()
        cfg = dict(CFG, reviewed_m24_sha256=digest, hours=48)
        self.assertFalse(m.reviewed_tle('M2-3', OLD, cfg))
        self.assertFalse(m.reviewed_tle('M2-4', TLE, cfg))
        self.assertFalse(m.reviewed_tle('M2-4', OLD, dict(cfg, post_margin=89)))
        with patch.object(s, 'fetch_tle', side_effect=[TLE, OLD]*2):
            warnings = []
            rows = [p for p in m.predict(cfg, warnings) if p['satellite']=='M2-4']
            self.assertTrue(rows)
            self.assertTrue(any('degraded' in w for w in warnings))
            expiry = s.validated_epoch(OLD,59051,s.load.timescale(builtin=True))+timedelta(days=6)
            self.assertTrue(all(p['tle_degraded'] and m.dt(p['record_stop']) <= expiry for p in rows))
            invalid = [dict(rows[0], tle_degraded=False),
                       dict(rows[0], record_stop=(expiry+timedelta(seconds=1)).isoformat())]
            errors = []
            schedule.geometry(rows+invalid, cfg, errors, {'M2-4': OLD})
            self.assertTrue(all('start_azimuth' in p for p in rows))
            self.assertEqual(len(errors), 2)
            self.assertFalse(any('start_azimuth' in p for p in invalid))
            m.now.return_value = expiry
            self.assertFalse(any(p['satellite']=='M2-4' for p in m.predict(cfg)))

    def test_shared_receiver(self):
        def candidate(key, minute, score):
            start = NOW + timedelta(minutes=minute)
            return dict(id=key, start=start.isoformat(), trigger=start.isoformat(),
                        record_stop=(start+timedelta(minutes=10)).isoformat(),
                        south_seconds=score, peak_deg=50)
        a = candidate('m23', 10, 100)
        cfg = dict(min_south_seconds=60, max_passes_per_day=4)
        for minute, score in [(15, 110), (20.5, 90), (20.5, 110), (21, 110)]:
            b = candidate('m24', minute, score)
            chosen, rejected = m.select([a,b], cfg, [], [])
            if minute == 21:
                self.assertEqual(len(chosen), 2)
            else:
                self.assertEqual([p['id'] for p in chosen], ['m24' if score>100 else 'm23'])
                self.assertEqual(rejected[0]['reason'], 'existing reservation overlaps')
        self.assertFalse(m.select([a], cfg, [], [dict(candidate('busy', 9, 60), status='claimed',
                                                        record_start=a['trigger'])])[0])

    def test_partial(self):
        with patch.object(s,'fetch_tle',side_effect=[TLE,OLD]):
            warnings = []
            rows = m.predict(CFG, warnings)
            self.assertEqual({p['satellite'] for p in rows}, {'M2-3'})
            self.assertIn('M2-4: stale',warnings[0])

    def test_invalid_fallback(self):
        for bad in [OLD,dict(TLE,line2=TLE['line2'][:-1]+'1'),TimeoutError()]:
            s.CACHE_FILE.write_text(json.dumps({'M2-3':TLE}))
            with patch.object(s,'fetch_tle',side_effect=[bad,TimeoutError()]):
                self.assertEqual(s.load_satellites([]),[('M2-3',TLE,'CACHE')])

    def test_all_stale_preserves_plan(self):
        old = dict(generated_at=NOW.isoformat(),passes=[])
        m.save(self.root/'plan.json', old)
        with patch.object(m,'reservations',return_value=[]), patch.object(s,'fetch_tle',side_effect=[TimeoutError(),OLD]):
            with self.assertRaisesRegex(RuntimeError,'No usable TLE'):
                m.plan(CFG,False)
        self.assertEqual(m.plans(),old)

    def test_truncate(self):
        epoch=s.validated_epoch(TLE,57166,s.load.timescale(builtin=True))
        with patch.object(s,'fetch_tle',side_effect=[TLE,TimeoutError()]):
            warnings=[]
            rows=m.predict(dict(CFG,max_tle_age_days=1.5),warnings)
            self.assertTrue(rows)
            self.assertTrue(any('coverage ends' in msg for msg in warnings))
            self.assertTrue(all(m.dt(p['record_stop'])<=epoch+timedelta(days=1.5) for p in rows))
