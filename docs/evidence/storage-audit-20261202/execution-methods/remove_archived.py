"""Exact approved-manifest removal, gated by verified off-device archive receipt."""
import os,sys,json,time,hashlib,contextlib,fcntl,stat
from pathlib import Path
R=Path('/root/rf-watchkeeper');sys.path.insert(0,str(R))
import meteor_retention as mr
request=json.load(sys.stdin);mode=request['mode'];receipt=request['receipt'];pre=request['preflight'];targets=receipt['targets']
assert len(targets)==58 and sum(v['set']=='A' for v in targets.values())==45 and sum(v['set']=='B' for v in targets.values())==13
assert receipt['sqlite_integrity']=='ok' and len(receipt['restoration_trials'])==2
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def same(p,v):
 s=p.lstat();return stat.S_ISREG(s.st_mode) and not p.is_symlink() and (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink)==(v['device'],v['inode'],v['size'],v['mtime_ns'],1)
for name,v in targets.items():
 p=R/name
 assert '..' not in Path(name).parts and not Path(name).is_absolute() and p.resolve().is_relative_to(R)
 assert (v['set']=='A' and p.parent==R/'recordings/satellite' and p.suffix=='.cu8') or (v['set']=='B' and p.is_relative_to(R/'evaluation/atis-model-bakeoff-20261007'))
 assert same(p,v),name+' changed'
 if v['set']=='A':assert name not in {str(Path('recordings/satellite')/n) for n in json.loads((R/'data/meteor-auto/retention-protected.json').read_text())}
if mode=='check':
 for name,v in pre['baseline'].items():assert sha(R/name)==v['sha256'],'preserved dependency/reference changed: '+name
 for name,v in targets.items():assert sha(R/name)==v['sha256'],'archive/source checksum mismatch: '+name
 import sqlite3
 real=sqlite3.connect;sqlite3.connect=lambda path,*a,**kw:real('file:'+str(path)+'?mode=ro',uri=True)
 config=json.loads((R/'meteor-config.json').read_text());records={r['iq']:(p,r) for p,r in mr.inventory_records(R,config)}
 classified={}
 for name,v in targets.items():
  if v['set']!='A':continue
  path,r=records[str(R/name)];state=mr.classify(r,config)
  assert state['disposition']=='PROTECTED' and state['reason']=='Useful channel products preserved, including historical/crash outputs' and state['raw_unchanged'] and state['age_days']>=14,name
  assert r.get('state') not in mr.ACTIVE and not r.get('pinned') and not state['explicitly_protected'],name
  classified[name]=dict(record=str(path),state=r.get('state'),reason=state['reason'])
 print(json.dumps(dict(checked_at=time.time(),targets_checked=len(targets),baseline_checked=len(pre['baseline']),classified=classified,source_manifest_sha256=receipt['source_manifest_sha256'],disk_before=os.statvfs(R)._asdict() if hasattr(os.statvfs(R),'_asdict') else dict(block_size=os.statvfs(R).f_frsize,available_blocks=os.statvfs(R).f_bavail))))
elif mode=='apply':
 check=request['check'];assert time.time()-check['checked_at']<300
 assert check['targets_checked']==58 and check['source_manifest_sha256']==receipt['source_manifest_sha256']
 # Take existing authoritative shared locks only for final checks and unlinks.
 with mr.locks(R),contextlib.ExitStack() as stack:
  for name,v in targets.items():
   p=R/name;assert same(p,v),name
   f=stack.enter_context(p.open('rb'));fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  for name,classification in check['classified'].items():
   r=json.loads(Path(classification['record']).read_text())
   assert r.get('state') not in mr.ACTIVE and not r.get('pinned') and not r.get('reference') and not r.get('regression') and not r.get('explicit_protection'),name
   capture=r.get('capture',{});assert not capture.get('reference') and not capture.get('regression') and not str(capture.get('source','')).startswith('imported') and not str(r.get('source','')).startswith('imported'),name
  for name in targets:assert not mr.open_elsewhere(R/name),'open reader: '+name
  # Durable local and off-device receipts preserve approval and restoration path.
  folder=R/'data/manual-archive-20261202';folder.mkdir(exist_ok=True)
  eventlog=folder/'events.jsonl';intent=dict(event='approved_archive_removal_intent',time=time.time(),archive=receipt['archive'],source_manifest_sha256=receipt['source_manifest_sha256'],files=targets,approval='User approved published A+B proposal and PC archive destination in audit chat')
  with (folder/'verified-receipt.json').open('x') as out:json.dump(dict(receipt=receipt,check=check,intent=intent),out,indent=2);out.flush();os.fsync(out.fileno())
  removed=[]
  with eventlog.open('a') as log:
   for name,v in targets.items():
    p=R/name;assert same(p,v),name
    entry=dict(event='unlink_intent',path=name,sha256=v['sha256'],size=v['size'],allocated=v['allocated'],time=time.time());log.write(json.dumps(entry)+'\n');log.flush();os.fsync(log.fileno())
    p.unlink();entry['event']='archived_original_removed';log.write(json.dumps(entry)+'\n');log.flush();os.fsync(log.fileno());removed.append(entry);print(json.dumps(entry),flush=True)
  for parent in {str((R/name).parent) for name in targets}:
   fd=os.open(parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  result=dict(finished_at=time.time(),files_removed=len(removed),allocated_bytes_removed=sum(x['allocated'] for x in removed),logical_bytes_removed=sum(x['size'] for x in removed),archive=receipt['archive'],receipt=str(folder/'verified-receipt.json'))
  with (folder/'result.json').open('x') as out:json.dump(result,out,indent=2);out.flush();os.fsync(out.fileno())
  print(json.dumps(dict(event='completed',**result)),flush=True)
else:raise ValueError('check or apply required')
