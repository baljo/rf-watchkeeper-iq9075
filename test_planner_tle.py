import meteor_evidence as ev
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

    def report(self, station):
        return dict(id=station+100, ground_station=station, norad_cat_id=59051, status='good',
                    observation_frequency=137900000, start=(NOW-timedelta(hours=2)).isoformat(),
                    end=(NOW-timedelta(hours=1)).isoformat(), tle1=OLD['line1'], tle2=OLD['line2'])

    def test_two_recent_independent_stations(self):
        ts = s.load.timescale(builtin=True)
        a, b = self.report(1), self.report(2)
        b['tle1'] = b['tle1'].replace('00000+0','00000-0')[:-1]+'1'
        self.http.side_effect = None
        for bad in [dict(b, ground_station=1), dict(b, id=a['id']), dict(b, norad_cat_id=57166),
                    dict(b, observation_frequency=137100000), dict(b, status='bad'),
                    dict(b, end=(NOW+timedelta(seconds=1)).isoformat()),
                    dict(b, start=(NOW-timedelta(hours=13)).isoformat()), dict(b, tle2=TLE['line2'])]:
            self.http.return_value.json.return_value = [a,bad]
            with self.assertRaises(ValueError):
                ev.observations(s, OLD, ts, NOW, CFG['frequency'])
        self.http.return_value.json.return_value = [a,b]
        self.assertEqual(len(ev.observations(s, OLD, ts, NOW, CFG['frequency'])), 2)

    def test_evidence_and_dispatch(self):
        cfg = dict(CFG, m24_evidence_enabled=True, hours=48)
        prior = dict(name='M2-4',
                     line1='1 59051U 24039A   26355.85469352 -.00000022  00000+0  99694-5 0  9997',
                     line2='2 59051  98.7299 313.0417 0007012 356.1591   3.9532 14.22446723145945')
        (self.root/'passes/m24-test').mkdir(parents=True)
        (self.root/'data').mkdir()
        m.save(self.root/'passes/m24-test/pass.json', dict(capture=dict(pass_conditions=dict(tle=prior))))
        self.http.side_effect = None
        self.http.return_value.json.return_value = [self.report(1), self.report(2)]
        with patch.object(s,'fetch_tle',side_effect=[TLE,OLD]), patch.object(s,'fetch_satnogs',return_value=OLD):
            warnings = []
            rows = [p for p in m.predict(cfg,warnings) if p['satellite']=='M2-4']
        self.assertTrue(rows, warnings)
        self.assertTrue(any('degraded' in w for w in warnings))
        expiry = NOW+timedelta(hours=35)
        self.assertTrue(all(p['tle_degraded'] and m.dt(p['record_stop']) <= expiry for p in rows))
        invalid = [dict(rows[0], tle_degraded=False), dict(rows[0], tle_evidence={}),
                   dict(rows[0], record_stop=(expiry+timedelta(seconds=1)).isoformat())]
        errors = []
        schedule.geometry(rows+invalid, cfg, errors, {'M2-4': OLD})
        self.assertTrue(all('start_azimuth' in p for p in rows))
        self.assertEqual(len(errors), len(invalid))
        with patch.object(m,'ROOT',self.root):
            m.save(self.root/'data/meteor_tles.json', {'M2-4': OLD})
            self.assertTrue(m.valid_degraded_claim(rows[0],cfg))
            for bad in invalid:
                self.assertFalse(m.valid_degraded_claim(bad,cfg))
            for changes in [dict(post_margin=89),dict(m24_evidence_enabled=False)]:
                self.assertFalse(m.valid_degraded_claim(rows[0],dict(cfg,**changes)))
            m.save(self.root/'data/meteor_tles.json', {'M2-4': prior})
            self.assertFalse(m.valid_degraded_claim(rows[0],cfg))

    def test_drift_limits(self):
        row = dict(aos=NOW, tca=NOW, los=NOW, max_elevation=55)
        self.assertIsNone(ev.agreement(row, []))
        self.assertIsNone(ev.agreement(row, [dict(row, max_elevation=53)]))
        for k in ('aos','tca','los'):
            self.assertIsNone(ev.agreement(row, [dict(row, **{k:NOW+timedelta(seconds=16)})]))

    def test_no_evidence_or_too_old(self):
        cfg = dict(CFG, m24_evidence_enabled=True)
        with patch.object(s,'fetch_tle',side_effect=[TLE,OLD]*2):
            warnings = []
            self.assertEqual({p['satellite'] for p in m.predict(cfg,warnings)}, {'M2-3'})
            self.assertTrue(any('unavailable' in w for w in warnings))
            m.now.return_value = s.validated_epoch(OLD,59051,s.load.timescale(builtin=True))+ev.MAX_AGE
            with patch.object(ev,'evidence') as fetch, self.assertRaises(RuntimeError):
                m.predict(cfg)
            fetch.assert_not_called()

    def test_shared_receiver(self):
        def candidate(key, minute, score):
            start = NOW + timedelta(minutes=minute)
            return dict(id=key, start=start.isoformat(), trigger=start.isoformat(),
                        record_stop=(start+timedelta(minutes=10)).isoformat(),
                        south_seconds=score, peak_deg=50)
        a = candidate('m23', 10, 100)
        cfg = dict(min_south_seconds=60)
        many = [candidate(str(i), 10+20*i, 100) for i in range(10)]
        self.assertEqual(len(m.select(many, cfg, [], [])[0]), 10)
        self.assertFalse(m.select([a], cfg, [dict(start=a['trigger'],stop=a['record_stop'])], [])[0])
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
