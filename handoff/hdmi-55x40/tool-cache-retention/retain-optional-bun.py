#!/usr/bin/env python3
"""Retain owned, inactive optional platform binaries; active Bun and project inputs untouched."""
import pathlib,hashlib,json,tarfile,shutil,subprocess,os
base=pathlib.Path('/workspace/hdmi-exact/js-tools/node_modules');out=pathlib.Path('/workspace/hdmi-optional-bun-retention');out.mkdir(exist_ok=True);active=(base/'.bin/bun').resolve();H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();activeHash=H(active);version=subprocess.check_output([str(active),'--version'],text=True).strip();groups=[];start=shutil.disk_usage(base).free
for name in ['bun-linux-x64-musl','bun-linux-x64-musl-baseline','bun-linux-x64-baseline']:
 directory=base/'@oven'/name;arc=out/(name+'.tar.gz');assert directory.is_dir() and not arc.exists();files=[p for p in directory.rglob('*') if p.is_file() and not p.is_symlink()];records=[]
 for p in files:
  assert p.resolve()!=active;s=p.stat();records.append({'path':str(p.relative_to(base)),'sha256':H(p),'bytes':s.st_size,'mode':s.st_mode&0o7777,'mtimeNs':s.st_mtime_ns,'allocatedBytes':s.st_blocks*512,'links':s.st_nlink})
 assert sum(q['bytes'] for q in records)>80000000 and shutil.disk_usage(base).free>2**31+60000000
 with tarfile.open(arc,'w:gz',compresslevel=6) as t:
  for p in files:t.add(p,arcname=str(p.relative_to(base)),recursive=False)
 with tarfile.open(arc) as t:
  for q in records:
   member=t.getmember(q['path']);assert member.isfile() and member.size==q['bytes'];f=t.extractfile(member);h=hashlib.file_digest(f,'sha256').hexdigest();assert h==q['sha256']
 removed=[]
 for q in records:
  if q['bytes']<10000000:continue
  p=base/q['path'];assert p.stat().st_nlink==1 and H(p)==q['sha256'] and p.resolve()!=active;p.unlink();removed.append(q['path'])
 assert removed and shutil.disk_usage(base).free>2**31
 groups.append({'package':name,'archive':str(arc),'archiveSha256':H(arc),'archiveBytes':arc.stat().st_size,'archiveAllocatedBytes':arc.stat().st_blocks*512,'allMembersFullShaReadbackVerified':True,'records':records,'removedOnlyLargeOptionalBinaries':removed,'freeBytesAfter':shutil.disk_usage(base).free})
assert H(active)==activeHash and subprocess.check_output([str(active),'--version'],text=True).strip()==version
r={'scope':'Owned optional Bun platform variant retention only. Active Bun, package metadata, all project/source/native/image/SI files untouched. Archives local, not Git.','root':str(base),'activeBun':str(active),'activeBunSha256':activeHash,'activeBunVersionUnchanged':version,'groups':groups,'netAllocatedReclaimedBytesExcludingReceipt':sum(sum(q['allocatedBytes'] for q in g['records'] if q['path'] in g['removedOnlyLargeOptionalBinaries'])-g['archiveAllocatedBytes'] for g in groups),'freeBytesBefore':start,'freeBytesAfter':shutil.disk_usage(base).free,'observedFilesystemFreeDeltaNotSolelyAttributed':shutil.disk_usage(base).free-start,'restoreRequirement':'Restore optional binary before intentionally selecting that platform variant; do not overwrite modified files.'};(out/'retention.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
