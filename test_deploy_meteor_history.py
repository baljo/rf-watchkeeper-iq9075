# Thomas Vikström | 2026-12-13 15:41 EET | Test guarded deployment against a simulated EVK with local edits.
import base64
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import deploy_meteor_history as deploy


class DeploymentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.program = deploy.build().decode()
        scope = {}
        exec(cls.program.splitlines()[0], scope)
        cls.files = {name: tuple(map(base64.b64decode, values))
                     for name, values in scope['payload'].items()}

    def simulate(self, case):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            originals, expected = {}, {}
            for name, (old, new) in self.files.items():
                def customize(data):
                    if name != 'dashboard.html':
                        return data
                    return b'<!-- local settings -->\r\n' + data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
                originals[name] = customize(old)
                expected[name] = customize(new)
                if name == 'dashboard.html' and case == 'conflict':
                    originals[name] = originals[name].replace(b'async function loadMeteor(){', b'async function localLoader(){')
                if name == 'dashboard.html' and case == 'duplicate':
                    originals[name] += b'loadMeteor();setInterval(loadMeteor,60000);\n'
                (root / name).write_bytes(originals[name])
            program = self.program.replace("Path('/root/rf-watchkeeper')", 'Path(%r)' % tmp)
            body = b'{}' if case == 'rollback' else b'{"passes":[],"total":0}'
            with patch('subprocess.run') as run, patch('urllib.request.urlopen', return_value=io.BytesIO(body)):
                if case in ('conflict', 'duplicate'):
                    with self.assertRaisesRegex(SystemExit, 'Conflict'):
                        exec(program, {})
                    self.assertEqual(run.call_count, 1)
                elif case == 'rollback':
                    with self.assertRaises(KeyError):
                        exec(program, {})
                else:
                    exec(program, {})
                for name in originals:
                    self.assertEqual((root / name).read_bytes(),
                                     (expected if case == 'success' else originals)[name])

    def test_local_changes(self):
        self.simulate('success')

    def test_conflict(self):
        self.simulate('conflict')

    def test_ambiguous(self):
        self.simulate('duplicate')

    def test_rollback(self):
        self.simulate('rollback')
