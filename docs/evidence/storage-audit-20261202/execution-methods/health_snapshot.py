import os,sys,json,time,subprocess,sqlite3,hashlib,urllib.request
from pathlib import Path
R=Path('/root/rf-watchkeeper');request=json.load(sys.stdin)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
v=os.statvfs(R);out=dict(time=time.time(),disk=dict(total=v.f_blocks*v.f_frsize,available=v.f_bavail*v.f_frsize,used=(v.f_blocks-v.f_bfree)*v.f_frsize),services={},pinned={},satellite_raws=[])
for name in ['scheduler','dashboard','atis-process','atis-shadow','interpreter']:
 out['services'][name]=subprocess.check_output(['systemctl','show','rf-watchkeeper-'+name+'.service','-p','ActiveState','-p','MainPID','-p','NRestarts'],text=True).splitlines()
for name in ['meteor-cleanup','audio-retention']:
 out['services'][name]=subprocess.check_output(['systemctl','show','rf-watchkeeper-'+name+'.timer','-p','ActiveState','-p','UnitFileState','-p','LastTriggerUSec'],text=True).splitlines()
for name in request.get('pinned_paths',[]):
 p=R/name;s=p.stat();out['pinned'][name]=dict(size=s.st_size,sha256=sha(p))
for p in (R/'recordings/satellite').glob('*.cu8'):
 s=p.stat();out['satellite_raws'].append(dict(path=str(p.relative_to(R)),size=s.st_size,allocated=s.st_blocks*512))
db=sqlite3.connect('file:'+str(R/'data/watchkeeper-meteor.db')+'?mode=ro',uri=True)
out['meteor_database']={table:db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0] for table in ['meteor_passes','meteor_images']}
out['meteor_database']['image_paths_missing']=sum(not Path(row[0]).is_file() for row in db.execute('SELECT path FROM meteor_images'))
out['image_rows']=db.execute('SELECT id,pass_id,product,path,width,height FROM meteor_images ORDER BY id').fetchall()
sample=db.execute("SELECT id FROM meteor_images WHERE pass_id LIKE 'import-m23-20260920%' ORDER BY id LIMIT 1").fetchone()
db.close()
if request.get('expected_removed'):
 out['approved_originals_absent']=sum(not (R/name).exists() for name in request['expected_removed'])
 out['approved_originals_count']=len(request['expected_removed'])
 assert out['approved_originals_absent']==out['approved_originals_count']
 out['baseline_mismatches']=[name for name,v in request['baseline'].items() if not (R/name).is_file() or sha(R/name)!=v['sha256']]
 out['baseline_checked']=len(request['baseline']);assert not out['baseline_mismatches']
 out['inputs_json_present']=(R/'evaluation/atis-model-bakeoff-20261007/inputs.json').is_file()
 if request.get('before_image_rows'):
  current={row[0]:row for row in out['image_rows']};out['prior_image_rows_preserved']=all(current.get(row[0])==tuple(row) for row in request['before_image_rows']);assert out['prior_image_rows_preserved']
for route in ['/']+(['/api/meteor/image/'+str(sample[0])] if sample else [])+['/api/meteor']:
 try:
  with urllib.request.urlopen('http://127.0.0.1:8080'+route,timeout=45) as response:
   data=response.read();out.setdefault('http',{})[route]=dict(status=response.status,bytes=len(data))
   if route=='/api/meteor':
    payload=json.loads(data);out['http'][route]['top_keys']=list(payload) if isinstance(payload,dict) else ['list']
 except Exception as e:out.setdefault('http',{})[route]=dict(error=str(e))
print(json.dumps(out))
