import os,sys,json,time,hashlib,sqlite3,collections
from pathlib import Path
root=Path('/root/rf-watchkeeper');sys.path.insert(0,str(root))
import meteor_retention as mr
real_connect=sqlite3.connect
sqlite3.connect=lambda path,*a,**kw: real_connect('file:'+str(path)+'?mode=ro',uri=True)
out={'timestamp':time.time(),'files':[],'satellite':[],'audio':[],'open_files':[],'source_hashes':{}}
for name in ['meteor_retention.py','meteor_frequency.py','meteor_pipeline.py','tower_retention.py']:
 out['source_hashes'][name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
for base in ['recordings','imports','evaluation','model-trials','airband-text-stage-20261005','asr-reference-corpus']:
 for folder,dirs,files in os.walk(root/base,followlinks=False):
  for name in files:
   p=Path(folder)/name
   try:
    s=p.lstat();out['files'].append(dict(path=str(p.relative_to(root)),size=s.st_size,allocated=s.st_blocks*512,mtime=s.st_mtime,inode=s.st_ino,nlink=s.st_nlink,symlink=p.is_symlink()))
   except OSError: pass
c=json.loads((root/'meteor-config.json').read_text());out['retention_config']={k:c[k] for k in ['cleanup_enabled','retention','raw_retention_days']}
for path,r in mr.inventory_records(root,c):
 if not Path(r['iq']).is_file():continue
 try:
  v=mr.classify(r,c);v.pop('frequency_evaluation',None)
  out['satellite'].append(dict(path=str(path.relative_to(root)),iq=r['iq'],state=r.get('state'),**v))
 except Exception as e:out['satellite'].append(dict(iq=r.get('iq'),error=str(e)))
for proc in Path('/proc').glob('[0-9]*'):
 try:
  cmd=(proc/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')
  for fd in (proc/'fd').iterdir():
   try:
    target=os.readlink(fd)
    if str(root) in target:out['open_files'].append(dict(pid=proc.name,target=target,cmd=cmd))
   except OSError:pass
 except OSError:pass
for cat in ['atis','tower']:
 for d in (root/'recordings'/cat).iterdir():
  if not d.is_dir():continue
  wavs=list(d.glob('*.wav'))
  if not wavs:continue
  row=dict(path=str(d.relative_to(root)),wav_bytes=sum(p.stat().st_size for p in wavs),allocated=sum(p.stat().st_blocks*512 for p in wavs),markers=[p.name for p in d.iterdir() if p.name in ['tower-pin.json','keep','KEEP','.keep','protected.json','reference.json','atis-human-reference.json']])
  try:
   m=json.loads((d/'capture.json').read_text());row['capture']={k:v for k,v in m.items() if k in ['kind','source','pinned','keep','protected','reference','permanent_reference','reference_sample','status']}
  except Exception as e:row['error']=str(e)
  out['audio'].append(row)
print(json.dumps(out))
