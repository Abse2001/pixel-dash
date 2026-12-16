#!/usr/bin/env python3
"""Verify retained optional files; restore missing targets only, never overwrite changed files."""
import argparse,pathlib,json,hashlib,tarfile,shutil,os,tempfile
p=argparse.ArgumentParser();p.add_argument('manifest',type=pathlib.Path);p.add_argument('--target',type=pathlib.Path);p.add_argument('--only',action='append',default=[]);p.add_argument('--restore',action='store_true');a=p.parse_args();m=json.loads(a.manifest.read_bytes());root=(a.target or pathlib.Path(m['root'])).resolve();H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();selected=[]
for g in m['groups']:
 arc=pathlib.Path(g['archive']);assert H(arc)==g['archiveSha256']
 for q in g['records']:
  if not a.only or q['path'] in a.only:selected.append((g,q))
assert selected and (not a.only or set(a.only)=={q['path'] for g,q in selected});needed=0
for g,q in selected:
 rel=pathlib.Path(q['path']);assert not rel.is_absolute() and '..' not in rel.parts;dest=root/rel;assert root in dest.resolve().parents
 if dest.exists():assert dest.is_file() and not dest.is_symlink() and H(dest)==q['sha256'],'Changed target refused'
 else:needed+=max(q['allocatedBytes'],((q['bytes']+4095)//4096)*4096)
existing=root
while not existing.exists():existing=existing.parent
if a.restore:assert shutil.disk_usage(existing).free-needed>2**31,'Restore violates2GiB guard'
restored=[]
for g,q in selected:
 with tarfile.open(g['archive']) as t:
  member=t.getmember(q['path']);assert member.isfile() and member.size==q['bytes'];data=t.extractfile(member).read();assert hashlib.sha256(data).hexdigest()==q['sha256']
 dest=root/q['path']
 if a.restore and not dest.exists():
  dest.parent.mkdir(parents=True,exist_ok=True);assert dest.parent.resolve()==root or root in dest.parent.resolve().parents
  with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:f.write(data);temp=pathlib.Path(f.name)
  assert H(temp)==q['sha256'];temp.chmod(q['mode']);os.utime(temp,ns=(q['mtimeNs'],q['mtimeNs']));temp.rename(dest);assert H(dest)==q['sha256'];restored.append(q['path'])
print(json.dumps({'verifiedSelectedFiles':len(selected),'restoredFiles':restored,'changedTargetsOverwritten':False,'restoreRequested':a.restore}))
