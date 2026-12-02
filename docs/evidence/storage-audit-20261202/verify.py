import os,json,hashlib,collections,zipfile
from pathlib import Path
R=Path('/root/rf-watchkeeper')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
out={'imports':[],'duplicates':[],'zip_validation':[],'dependencies':{}}
for p in (R/'data/satellite-imports').glob('*/pass.json'):
 m=json.loads(p.read_text());iq=Path(m['iq']); images=[i for a in m.get('decode_attempts',[]) for i in a.get('metrics',{}).get('images',[])]
 out['imports'].append(dict(id=m['pass']['id'],iq=str(iq.relative_to(R)),sha256=sha(iq),expected=m['capture'].get('original_sha256'),state=m.get('state'),attempts=[dict(returncode=a.get('returncode'),classification=a.get('metrics',{}).get('classification'),channel_lines=a.get('metrics',{}).get('channel_lines')) for a in m.get('decode_attempts',[])],images=images))
groups=collections.defaultdict(list)
for base in ['recordings/satellite','imports/satellite','evaluation/atis-model-bakeoff-20261007','model-trials','asr-reference-corpus']:
 for p in (R/base).rglob('*'):
  if p.is_file() and not p.is_symlink() and p.stat().st_size>1000000:groups[p.stat().st_size].append(p)
for size,paths in groups.items():
 if len(paths)<2:continue
 samples=collections.defaultdict(list)
 for p in paths:
  with p.open('rb') as f:
   b=f.read(65536);f.seek(max(0,size-65536));b+=f.read(65536)
  samples[hashlib.sha256(b).hexdigest()].append(p)
 for ps in samples.values():
  if len(ps)<2:continue
  full=collections.defaultdict(list)
  for p in ps:full[sha(p)].append(str(p.relative_to(R)))
  for h,pp in full.items():
   if len(pp)>1:out['duplicates'].append(dict(size=size,sha256=h,paths=pp))
for p in (R/'evaluation/atis-model-bakeoff-20261007').glob('*qnn-v0.50.2.zip'):
 with zipfile.ZipFile(p) as z:
  out['zip_validation'].append(dict(path=str(p.relative_to(R)),bad_member=z.testzip(),members=len(z.infolist())))
for name in ['atis_runtime_device1.py','evaluation/atis-prompt-small-20261007/prompt_small.py']:
 out['dependencies'][name]=[line for line in (R/name).read_text().splitlines() if 'OLD/' in line or 'OLD /' in line]
print(json.dumps(out))
