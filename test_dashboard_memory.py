import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import atis_validation as v
import dashboard
from audio_workflow import AudioWorkflow


class DashboardMemoryTests(unittest.TestCase):
    def test_index_preserves_counts_and_details_without_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with v.db(root) as c:
                for i, state in enumerate(('needs_review', 'candidate', 'candidate')):
                    data = dict(processing_status='completed', eligible=i != 2,
                                production_raw_transcript='test', capture_timestamp='stamp')
                    c.execute('INSERT INTO captures(id,state,rank,data,updated) VALUES(?,?,?,?,?)',
                              (str(i), state, 1, json.dumps(data), 0))
            with patch.object(v, 'sync', side_effect=AssertionError):
                report = v.dashboard_index(root)
                self.assertEqual(report['summary']['completed_real'], 3)
                self.assertEqual(report['summary']['awaiting_review'], 1)
                other, short, active = report['captures']
                self.assertFalse(other['data']['eligible'])
                self.assertTrue(short['summary_only'])
                self.assertNotIn('production_raw_transcript', short['data'])
                self.assertEqual(active, v.dashboard_capture(root, '0'))
                self.assertEqual(v.dashboard_capture(root, '1')['data']['production_raw_transcript'], 'test')
                self.assertIsNone(v.dashboard_capture(root, 'invalid'))

    def test_catalog_order_and_early_stop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / 'recordings'
            for sub in ('atis', 'atis-old', 'tower'):
                (base / sub).mkdir(parents=True)
                (base / sub / 'raw.wav').touch()
            self.assertEqual(list(AudioWorkflow._ordered_wavs(base)), sorted(base.glob('**/*.wav')))
            for i in range(300):
                (base / 'atis' / ('%03d.wav' % i)).touch()
            real = Path.iterdir
            def scan(folder):
                self.assertNotEqual(folder, base / 'tower')
                return real(folder)
            with patch.object(Path, 'iterdir', scan):
                self.assertEqual(AudioWorkflow(root, root/'log', root/'cfg').catalog(), {})

    def test_busy_polls_do_not_queue_and_exceptions_release(self):
        h = Mock(path='/api/atis', poll_slots=dashboard.Handler.poll_slots)
        slot = h.poll_slots[h.path]
        with slot, slot:
            dashboard.Handler.do_GET(h)
            h.get_route.assert_not_called()
            self.assertEqual(h.respond.call_args.kwargs['status'], 503)
        h.get_route.side_effect = ValueError
        for _ in range(4):
            with self.assertRaises(ValueError):
                dashboard.Handler.do_GET(h)

    def test_server_rejects_excess_before_thread_start(self):
        with dashboard.DashboardServer(('127.0.0.1', 0), Mock()) as server:
            with patch.object(server, 'shutdown_request') as close:
                for _ in range(24):
                    self.assertTrue(server.slots.acquire(False))
                server.process_request(None, None)
                close.assert_called_once_with(None)
