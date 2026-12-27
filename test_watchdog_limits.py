"""Run with temporary health records and simulated RF, systemd and ownership."""
from contextlib import ExitStack, nullcontext
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, call
import rf_health as h
import rf_health_monitor as m


class WatchdogLimits(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        def mock(obj, name, *args, **kw):
            return stack.enter_context(patch.object(obj, name, *args, **kw))
        mock(h, 'DB', self.root / 'test.db')
        mock(h, 'ROOT', self.root)
        mock(m, 'PAUSE', self.root / 'pause')
        mock(h, 'control_lock', side_effect=nullcontext)
        mock(m.watchkeeper, 'device_lock', side_effect=lambda serial: nullcontext())
        self.guard = mock(h, 'satellite_guard', return_value=None)
        self.approach = mock(m, 'approaching', return_value=(float('inf'), None))
        self.owners = mock(m.meteor_recovery, 'v4_owners', return_value=[])
        mock(m, 'clean_stale')
        self.system = mock(m, 'systemctl')
        mock(m.subprocess, 'run').return_value.returncode = 0
        mock(m.os, 'sync')
        self.probe = mock(h, 'probe', side_effect=self.good)
        self.boot = mock(h, 'boot_id', return_value='current')
        self.good()

    def good(self, *args):
        h.finish(h.begin('ais', 60), True, 512000)
        return True

    def fail(self, count):
        for i in range(count):
            h.finish(h.begin('vaasa-tower' if i % 2 else 'ais', 60), False)

    def set_age(self, seconds):
        stamp = (datetime.now(timezone.utc) - timedelta(seconds=seconds)).isoformat()
        with h.connect() as db:
            db.execute("UPDATE rf_health_jobs SET completion_time=? WHERE capture_ok=1", (stamp,))

    def alerts(self):
        return [v['result'] for v in h.snapshot()[0]['watchdog_alerts']]

    def test_live_job_cannot_hide_recent_failures(self):
        self.fail(3)
        h.begin('ais', 90)
        h.set_state('BUSY', 'Ordinary RF job within dwell')
        self.assertEqual(h.snapshot()[0]['status'], 'RED')
        with self.assertLogs('rf_health', level='WARNING') as logs:
            m.run()
        self.assertIn('watchdog_alert: detected', str(logs.output))
        self.probe.assert_called_once()
        self.assertEqual(self.system.call_args_list, [call('stop',m.SCHEDULER),call('start',m.SCHEDULER)])
        self.assertEqual(self.alerts(), ['recovered', 'detected'])
        self.assertEqual(h.snapshot()[0]['status'], 'GREEN')
        m.run()
        self.assertEqual(self.alerts(), ['recovered', 'detected'])

    def test_elapsed_limit(self):
        h.begin('vaasa-atis', 100)
        self.set_age(895)
        m.run()
        self.probe.assert_not_called()
        self.set_age(900)
        m.run()
        self.probe.assert_called_once()

    def test_new_boot_no_previous_streak_or_heartbeat(self):
        self.fail(4)
        self.boot.return_value = 'next'
        h.begin('ais', 60)
        with patch.object(Path, 'read_text', autospec=True, side_effect=self.read_with_uptime(901)):
            row = h.snapshot()[0]
            self.assertIsNone(row['last_capture'])
            self.assertEqual(row['consecutive_failures'], 0)
            m.run()
        self.probe.assert_called_once()

    @staticmethod
    def read_with_uptime(seconds):
        original = Path.read_text
        return lambda p,*args,**kw: str(seconds) if str(p)=='/proc/uptime' else original(p,*args,**kw)

    def test_cancellation_and_success(self):
        self.fail(2)
        h.cancel(h.begin('ais', 60))
        m.run()
        self.assertEqual(h.snapshot()[0]['consecutive_failures'], 2)
        self.probe.assert_not_called()
        self.good()
        self.assertEqual(h.snapshot()[0]['consecutive_failures'], 0)

    def test_simulation_and_satellite(self):
        self.fail(4)
        m.run(simulate=True)
        self.guard.return_value = 'meteor-auto-capture.service'
        m.run()
        self.system.assert_not_called()
        self.probe.assert_not_called()
        self.assertEqual(h.snapshot()[0]['status'], 'BUSY')
        self.assertEqual(self.alerts(), [])

    def test_protected_owner_dedup_and_recovery(self):
        self.fail(3)
        self.owners.return_value = [(123, ['custom'])]
        m.run()
        m.run()
        self.probe.assert_not_called()
        self.assertEqual(self.alerts(), ['detected'])
        self.assertEqual(h.snapshot()[0]['status'], 'RED')
        self.good()
        m.run()
        self.assertEqual(self.alerts(), ['recovered','detected'])

    def test_suspension(self):
        self.fail(3)
        (self.root/'data').mkdir(exist_ok=True)
        (self.root/'data/acquisition-suspended.json').touch()
        m.run()
        self.system.assert_not_called()
        self.probe.assert_not_called()

    def test_bounded_reboot_and_postboot_recovery(self):
        self.fail(3)
        self.probe.side_effect = None
        self.probe.return_value = False
        m.run()
        self.assertEqual(self.alerts(), ['reboot','failed','detected'])
        self.assertEqual(self.probe.call_count, 4)
        m.run()
        self.assertEqual(self.system.call_args_list.count(call('reboot')), 1)
        self.boot.return_value = 'next'
        self.good()
        m.run()
        self.assertEqual(self.alerts()[0], 'recovered')

    def test_reboot_suppressed_near_pass(self):
        self.fail(3)
        self.approach.return_value = (300, 'pass')
        self.probe.side_effect = None
        self.probe.return_value = False
        m.run()
        self.assertNotIn(call('reboot'), self.system.call_args_list)
        self.assertEqual(self.alerts()[0], 'failed')
