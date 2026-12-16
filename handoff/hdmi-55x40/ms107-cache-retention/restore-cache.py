#!/usr/bin/env python3
"""Verify retained cache archives, optionally restore missing files; refuses changed targets."""
from pathlib import Path
import argparse,json,gzip,hashlib,tarfile,os,shutil,tempfile
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--archives',type=Path,required=True);p.add_argument('--target',type=Path);p.add_argument('--restore',action='store_true');p.add_argument('--only',action='append',default=[]);a=p.parse_args();raw=a.manifest.read_bytes();m=json.loads(gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw);root=(a.target or Path(m['root'])).resolve();H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();selected=[]
for g in m['groups']:
 path=a.archives/Path(g['archive']).name;assert H(path)==g['archiveSha256'];by={q['path']:q for q in g['records']};selected.extend((g,q)for q in g['records']if not a.only or q['path']in a.only)
 for q in g['records']:
  rel=Path(q['path']);assert not rel.is_absolute()and'..'not in rel.parts
assert selected and(not a.only or set(a.only)=={q['path']for g,q in selected})
required=0
for g,q in selected:
 dest=root/q['path'];assert root in dest.resolve().parents
 if dest.exists():assert dest.is_file()and not dest.is_symlink()and H(dest)==q['sha256'],('Changed target, refuse overwrite',str(dest))
 else:required+=max(q['allocatedBytes'],((q['bytes']+4095)//4096)*4096)
if a.restore:
 existing=root
 while not existing.exists():existing=existing.parent
 assert shutil.disk_usage(existing).free-required>=2*1024**3,'Restore would violate2GiB free-space guard'
restored=[];verified=[]
for g in m['groups']:
 wanted={q['path']:q for gg,q in selected if gg['name']==g['name']}
 if not wanted:continue
 with tarfile.open(a.archives/Path(g['archive']).name,'r:gz')as t:
  for member in t:
   q=wanted.get(member.name)
   if q is None:continue
   assert member.isfile()and member.size==q['bytes'];data=t.extractfile(member).read();assert hashlib.sha256(data).hexdigest()==q['sha256'];verified.append(member.name);dest=root/q['path']
   if a.restore and not dest.exists():
    dest.parent.mkdir(parents=True,exist_ok=True);assert root in dest.parent.resolve().parents or dest.parent.resolve()==root
    with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False,prefix='.restore-cache-')as f:f.write(data);temp=Path(f.name)
    assert H(temp)==q['sha256'];temp.chmod(q['mode']);os.utime(temp,ns=(q['mtimeNs'],q['mtimeNs']));temp.rename(dest);assert H(dest)==q['sha256'];restored.append(q['path'])
assert len(verified)==len(selected)
print(json.dumps({'verifiedFiles':len(verified),'restoredFiles':len(restored),'restoredPaths':restored,'restoreRequested':a.restore,'target':str(root),'changedTargetsOverwritten':False,'scope':'Exact retained bytes/mode/mtime only; no image/source changes or rebuild claim.'},indent=2))
