import os,sys,json,hashlib,stat,time
from pathlib import Path
R=Path('/root/rf-watchkeeper');request=json.loads(sys.stdin.read())
targets={row['path']:row for row in request['targets']}; old=request['original']
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def snap(p):
 s=p.lstat();return dict(size=s.st_size,allocated=s.st_blocks*512,inode=s.st_ino,device=s.st_dev,mtime_ns=s.st_mtime_ns,nlink=s.st_nlink)
for path,row in targets.items():
 p=R/path;s=p.lstat();assert p.is_file() and not p.is_symlink() and s.st_nlink==1,path
 assert str(p.resolve()).startswith(str(R)+'/')
 f=old[path];assert s.st_size==f['size']==int(row['logical_bytes']) and s.st_ino==f['inode'] and s.st_mtime==f['mtime'],path+' changed since audit'
files=set(targets);links={}
def add(p):
 if p.is_symlink():links[str(p.relative_to(R))]=os.readlink(p);return
 if p.is_dir():
  for x in p.iterdir():add(x)
 elif p.is_file():files.add(str(p.relative_to(R)))
bakeoff=R/'evaluation/atis-model-bakeoff-20261007'
# Only specifically identified provenance files, never the entire experiment tree.
for name in ['report.md','results.json','inputs.json','field-annotations.json','verification.json','runtime-audit.json','medium-qnn-download.log','turbo-qnn-download.log','models/medium-download.log','models/turbo-download.log']:
 p=bakeoff/name
 if p.is_file():add(p)
for name in ['medium-voiceai-model','turbo-voiceai-model']:
 for p in (bakeoff/name).iterdir():
  if p.is_symlink():links[str(p.relative_to(R))]=os.readlink(p)
iqs={str(R/p) for p,r in targets.items() if r['set']=='A'}
for iq in iqs:
 side=Path(iq).with_suffix('.json')
 if side.exists():add(side)
for area in ['passes','retention-review']:
 for p in (R/'data/meteor-auto'/area).glob('*/pass.json'):
  m=json.loads(p.read_text())
  if m.get('iq') not in iqs:continue
  assert m.get('state') not in ['capturing','decoding','external_decoding','frequency_searching','reboot_recovery_pending'],str(p)
  add(p.parent)
  for a in m.get('decode_attempts',[]):
   out=Path(a.get('output','/nonexistent'))
   if out.exists() and out.is_dir():
    assert str(out.resolve()).startswith(str(R)+'/')
    add(out)
for name in ['retention-protected.json','retention-events.jsonl']:
 p=R/'data/meteor-auto'/name
 if p.is_file():add(p)
baseline={}
keep=[R/'meteor-config.json',R/'data/meteor-auto/retention-protected.json',R/'evaluation/atis-model-bakeoff-20261007/inputs.json',R/'evaluation/tower-anomaly/model.json']
keep+=list((R/'imports/satellite').glob('*.wav'))
protected=json.loads((R/'data/meteor-auto/retention-protected.json').read_text())
keep+=[R/'recordings/satellite'/name for name in protected]
keep+=list((R/'model-trials/whisper-small-v0.50.2/model').glob('*'))
keep+=list((R/'evaluation/tower-anomaly/human-review').glob('*.json'))
keep+=list(R.glob('*.py'))
for p in keep:
 if p.is_file():baseline[str(p.relative_to(R))]=dict(**snap(p),sha256=digest(p))
print(json.dumps(dict(prepared_at=time.time(),targets={p:dict(set=targets[p]['set'],**snap(R/p)) for p in targets},files={p:snap(R/p) for p in sorted(files)},symlinks=links,baseline=baseline,db='data/watchkeeper-meteor.db')))
