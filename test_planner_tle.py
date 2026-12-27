import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import meteor_pipeline as m
import satellite_planner as s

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
