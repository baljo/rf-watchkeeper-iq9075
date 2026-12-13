# Thomas Vikström | 2026-12-13 15:40 EET | Apply verified history edits while preserving unrelated EVK changes.
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys

FILES = {
    'dashboard.py': ('7bac81698ad5ce3184068a7b522d92949b848b00', '2b6e5663ab99c781dd2f0520fe66a512f1959a70'),
    'dashboard.html': ('be45d26fb7fef39e439cc2537840e1d19988e255', '6f40037766f577d4220bdd31571ec7fca2bc73f2'),
    'meteor_store.py': ('dd13050f3869dd40dda5319e31bbd1fb0009a796', 'c18a225c3b170e363abf5253bc1dba089523d942'),
    'meteor_retention.py': ('a7a8316174fc2fe39f9899547c195ccf86042169', '765ae17ee384342fa8ae2844ff49e12ca867ea78'),
}

REMOTE = r"""# Thomas Vikström | 2026-12-13 15:37 EET | Check and install only four dashboard sources.
import base64, difflib, json, shutil, subprocess, tempfile, time, urllib.request
from pathlib import Path
root = Path('/root/rf-watchkeeper')
unit = 'rf-watchkeeper-dashboard.service'
def service(action):
    subprocess.run(['systemctl', action, unit], check=True, timeout=45)
def install(src, dst):
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as f:
        temp = Path(f.name)
    shutil.copy2(src, temp)
    temp.replace(dst)
def merge(name, live, before, after):
    # Compare complete lines as bytes so unrelated local text and line endings survive.
    def lines(data):
        return [s.rstrip(b'\r\n') for s in data.splitlines(keepends=True)]
    old, new, current = map(lines, (before, after, live))
    if current == new:
        return live
    if current != old:
        if name == 'dashboard.py':
            raise SystemExit('Server source differs. No deployment.')
        if name == 'dashboard.html':
            for marker in (b'id="panel-satellites"', b'id="meteor-pass"', b'let meteorPasses='):
                if live.count(marker) != 1:
                    raise SystemExit('Unexpected satellite controls. No deployment.')
            if b'id="meteor-more"' in live or b'let meteorLimit=' in live:
                raise SystemExit('History changes already present. No deployment.')
        else:
            start, end = {
                'meteor_store.py': (b'def history(', b'def image_file('),
                'meteor_retention.py': (b'def inventory_records(', b'def sync_db(')
            }[name]
            def section(rows):
                starts = [i for i, row in enumerate(rows) if row.startswith(start)]
                ends = [i for i, row in enumerate(rows) if row.startswith(end)]
                if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
                    raise SystemExit('Unexpected function boundaries in ' + name)
                return rows[starts[0]:ends[0]]
            if section(old) != section(current):
                raise SystemExit('History function differs in ' + name + '. No deployment.')
    result = live.splitlines(keepends=True)
    edits = []
    for tag, a, b, x, y in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        # Insertions must have a unique following anchor. Never guess based on line numbers.
        stop = b if b > a else a + 1
        while stop < len(old) and (not old[stop-1].strip() or
                sum(row == old[a] for row in old) > 1 and stop < a+3):
            stop += 1
        needle = old[a:stop]
        hits = [i for i, line in enumerate(current)
                if line == needle[0] and current[i:i+len(needle)] == needle]
        if len(hits) != 1 or (edits and hits[0] < edits[-1][1]):
            raise SystemExit('Conflict in %s near baseline line %d. No deployment.' % (name, a+1))
        i = hits[0]
        eol = b'\r\n' if result[i].endswith(b'\r\n') else b'\n'
        edits.append((i, i+b-a, [line+eol for line in new[x:y]]))
    for i, j, replacement in reversed(edits):
        result[i:j] = replacement
    merged = b''.join(result)
    if current == old and lines(merged) != new:
        raise SystemExit('Patch verification failed for ' + name)
    print(name, 'verified edits:', len(edits), flush=True)
    return merged

service('is-active')
originals = {}
with tempfile.TemporaryDirectory(dir=root) as work:
    for name, pair in payload.items():
        path = root / name
        before, after = map(base64.b64decode, pair)
        if path.is_symlink() or not path.is_file():
            raise SystemExit('Expected regular file: ' + name)
        originals[name] = path.read_bytes()
        after = merge(name, originals[name], before, after)
        if name.endswith('.py'):
            compile(after, name, 'exec')
        staged = Path(work) / name
        staged.write_bytes(after)
        shutil.copymode(path, staged)
    backup = Path(tempfile.mkdtemp(prefix='history-backup-', dir=root))
    print('Backup', backup, flush=True)
    for name in payload:
        shutil.copy2(root / name, backup / name)
        if (backup / name).read_bytes() != originals[name]:
            raise SystemExit('Source changed during staging. No deployment.')
    try:
        for name in payload:
            install(Path(work) / name, root / name)
        service('restart')
        for attempt in range(10):
            try:
                start = time.monotonic()
                with urllib.request.urlopen('http://127.0.0.1:8080/api/meteor?limit=30', timeout=30) as reply:
                    data = json.load(reply)
                if len(data['passes']) != min(data['total'], 30):
                    raise ValueError('Unexpected page length')
                print('Loaded', len(data['passes']), 'of', data['total'], 'in', round(time.monotonic()-start, 3), 'seconds')
                break
            except urllib.error.HTTPError:
                raise
            except urllib.error.URLError as exc:
                if not isinstance(exc.reason, ConnectionRefusedError) or attempt == 9:
                    raise
                time.sleep(1)
        service('is-active')
    except BaseException:
        for name in payload:
            install(backup / name, root / name)
        service('restart')
        print('Previous files restored')
        raise
"""


def build():
    root = Path(__file__).resolve().parent
    payload = {}
    for name, hashes in FILES.items():
        payload[name] = []
        for sha in hashes:
            data = subprocess.check_output(['git', 'cat-file', 'blob', sha], cwd=root)
            if hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() != sha:
                raise ValueError(name)
            payload[name].append(base64.b64encode(data).decode())
    program = 'payload = ' + json.dumps(payload) + '\n' + REMOTE
    compile(program, '<deploy>', 'exec')
    return program.encode()


if __name__ == '__main__':
    program = build()
    if sys.argv[1:] == ['--check']:
        print('Local Git blobs and deployment syntax verified')
    elif len(sys.argv) == 2 and sys.argv[1].startswith('root@'):
        sys.exit(subprocess.run(['ssh', '-o', 'ConnectTimeout=8', sys.argv[1], 'python3 -'], input=program).returncode)
    else:
        sys.exit('Specify --check or root@EVK_HOST')
