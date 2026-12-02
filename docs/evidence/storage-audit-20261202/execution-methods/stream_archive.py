import os,sys,json,tarfile,hashlib,time,io,sqlite3,stat
from pathlib import Path
R=Path('/root/rf-watchkeeper');p=json.load(sys.stdin);out=sys.stdout.buffer
hashes={};total=0
class Reader:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def read(self,n):
  b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
def same(s,v):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink)==(v['device'],v['inode'],v['size'],v['mtime_ns'],v['nlink'])
with tarfile.open(fileobj=out,mode='w|',format=tarfile.PAX_FORMAT) as tar:
 for name,v in p['files'].items():
  path=R/name
  assert not path.is_symlink() and path.is_file(),name
  if name in p['targets']:assert same(path.stat(),p['targets'][name]),name+' changed'
  with path.open('rb') as f:
   s=os.fstat(f.fileno());reader=Reader(f);info=tarfile.TarInfo(name);info.size=s.st_size;info.mtime=s.st_mtime;info.mode=stat.S_IMODE(s.st_mode)
   tar.addfile(info,reader)
   assert reader.n==s.st_size,name
   if name in p['targets']:assert same(path.stat(),p['targets'][name]),name+' changed during transfer'
   hashes[name]=dict(size=reader.n,sha256=reader.h.hexdigest(),source_inode=s.st_ino,source_mtime_ns=s.st_mtime_ns)
   total+=reader.n
  if name in p['targets']:print('archived '+name,file=sys.stderr,flush=True)
 src=sqlite3.connect('file:'+str(R/p['db'])+'?mode=ro',uri=True);db=sqlite3.connect(':memory:');src.backup(db);blob=db.serialize();db.close();src.close()
 info=tarfile.TarInfo(p['db']);info.size=len(blob);tar.addfile(info,io.BytesIO(blob));hashes[p['db']]=dict(size=len(blob),sha256=hashlib.sha256(blob).hexdigest(),consistent_sqlite_backup=True)
 manifest=json.dumps(dict(finished_at=time.time(),files=hashes,symlinks=p['symlinks'],source='iq-9075-evk',total_streamed_bytes=total+len(blob))).encode()
 info=tarfile.TarInfo('__archive__/source-manifest.json');info.size=len(manifest);tar.addfile(info,io.BytesIO(manifest))
