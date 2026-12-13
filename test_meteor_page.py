# Thomas Vikström | 2026-12-13 15:36 EET | Check METEOR paging, retention provenance and cache sharing.
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import dashboard
import meteor_retention as retention
import meteor_store as store


class HistoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / 'data/watchkeeper-meteor.db'
        (self.root / 'meteor-config.json').write_text('{}')

    def test_inventory(self):
        with store.connect(self.db) as db:
            for i in range(100):
                pid = str(i)
                path = self.root / 'data/meteor-auto/passes' / pid / 'pass.json'
                path.parent.mkdir(parents=True)
                iq = '/sample/' + pid + '.cu8'
                path.write_text(json.dumps({'iq': iq, 'state': 'done', 'pass': {'id': pid}}))
                meta = dict(pass_id=pid, nested={'source_path': iq}, reference=i == 1)
                db.execute("INSERT INTO meteor_passes VALUES (?, 'M', ?, 'done', '', ?)",
                           (pid, pid.zfill(3), json.dumps(meta)))
            for key, rank in [('A', 1), ('B', 0), ('A', 2)]:
                db.execute("INSERT INTO meteor_images VALUES (NULL,'1',?,?,512,512,?,'')",
                           (key, key+str(rank), rank))
        with patch.object(json, 'dumps', wraps=json.dumps) as dumps:
            records = {r['pass']['id']: r for _, r in retention.inventory_records(self.root, {})}
            self.assertEqual(dumps.call_count, 100)
        self.assertIn('explicit_protection', records['1'])
        self.assertNotIn('explicit_protection', records['11'])
        rows = store.history(self.db)
        self.assertEqual([x['id'] for x in rows[-2]['images']], [2, 3])
        self.assertEqual(rows[0]['images'], [])

    def test_cache(self):
        def build(*args):
            time.sleep(.02)
            return dict(passes=list(range(76)))
        with patch.object(dashboard, 'ROOT', self.root), patch.object(dashboard, '_history_cache', None), \
                patch.object(dashboard, '_history_expires', 0), patch.object(store, 'history', return_value=[]), \
                patch.object(retention, 'dashboard', side_effect=build) as compute:
            with ThreadPoolExecutor(4) as pool:
                results = list(pool.map(dashboard.meteor_page, [30, 60, 90, None]))
            self.assertEqual([len(x['passes']) for x in results], [30, 60, 76, 76])
            self.assertEqual(compute.call_count, 1)
            results[0]['control_token'] = 'test'
            self.assertNotIn('control_token', dashboard.meteor_page())
            dashboard._history_expires = 0
            self.assertEqual(dashboard.meteor_page(30)['total'], 76)
            self.assertEqual(compute.call_count, 2)
