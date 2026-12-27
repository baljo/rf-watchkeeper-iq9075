import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
import meteor_pipeline as m
import planner_watchdog as w

NOW = datetime(2026, 12, 27, 15, tzinfo=timezone.utc)


class Watchdog(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / 'data/meteor-auto'
        self.state.mkdir(parents=True)
        self.cfg = self.root / 'meteor-config.json'
        self.cfg.write_text('{"enabled":true}')
        self.calls = []
        self.active = {w.PREFIX + k + '.timer' for k in ('plan', 'dispatch')}
        self.stamp = NOW
        def command(args):
            if 'show' in args:
                return 'enabled'
            self.calls.append(args)
        mock = patch.multiple(m, ROOT=self.root, STATE=self.state, synchronized=lambda: None,
                              now=lambda: self.stamp, active=self.active.__contains__, command=command)
        mock.start()
        self.addCleanup(mock.stop)

    def test_age(self):
        for hours, state in [(-1,'stale'), (0,'current'), (2,'overdue'), (8,'overdue'), (9,'stale')]:
            plan = dict(passes=[], generated_at=(NOW-timedelta(hours=hours)).isoformat())
            self.assertEqual(w.planner_state(plan, NOW), state)
        for plan in [None, {}, dict(passes=[], generated_at='bad')]:
            self.assertEqual(w.planner_state(plan, NOW), 'missing')

    def test_empty_fresh(self):
        m.save(self.state/'plan.json', dict(passes=[], generated_at=NOW.isoformat()))
        w.check()
        self.assertFalse(self.calls)

    def test_persistent_limit(self):
        for minute in (0,10,20,50,59):
            self.stamp = NOW + timedelta(minutes=minute)
            w.check()
        self.assertEqual(self.calls, [['systemctl','start','--no-block',w.PLAN]]*2)
        self.stamp = NOW + timedelta(hours=1)
        w.check()
        self.assertEqual(len(self.calls), 3)

    def test_guards(self):
        for unit in (w.PLAN, m.CAPTURE_SERVICE):
            self.active.add(unit)
            w.check()
            self.active.remove(unit)
        with m.lock('schedule'), self.assertRaises(BlockingIOError):
            w.check()
        (self.root/'data/acquisition-suspended.json').touch()
        w.check()
        (self.root/'data/acquisition-suspended.json').unlink()
        self.cfg.write_text('{"enabled":false}')
        w.check()
        self.assertFalse(self.calls)

    def test_timer(self):
        timer = w.PREFIX+'dispatch.timer'
        self.active.remove(timer)
        w.check()
        self.assertIn(timer, self.calls[0])

    def test_disabled_timer(self):
        self.active.clear()
        with patch.object(m,'command', return_value='disabled') as cmd:
            w.check()
            self.assertTrue(all('show' in call.args[0] for call in cmd.call_args_list))

    def test_stale_dispatch(self):
        for hours in (-1, 9):
            m.save(self.state/'plan.json', dict(passes=[], generated_at=(NOW-timedelta(hours=hours)).isoformat()))
            with self.assertRaises(RuntimeError):
                m.dispatch({'enabled': True})
        self.assertFalse(self.calls)

    def test_due_pass(self):
        row = dict(id='test', status='planned', trigger=NOW.isoformat(),
                   record_start=(NOW+timedelta(seconds=132)).isoformat(),
                   record_stop=(NOW+timedelta(minutes=12)).isoformat())
        m.save(self.state/'plan.json', dict(passes=[row], generated_at=NOW.isoformat()))
        with patch.object(m,'reservations',return_value=[]), patch.object(m,'satellite_busy',return_value=None):
            m.dispatch({'enabled':True, 'max_lateness_seconds':30})
        self.assertEqual(self.calls,[['systemctl','start',m.CAPTURE_SERVICE]])
        self.assertEqual(m.plans()['passes'][0]['status'],'claimed')
