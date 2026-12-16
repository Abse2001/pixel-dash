#!/usr/bin/env python3
"""Losslessly retain only this stream's completed Linux cache; never authoritative project or image inputs."""
from pathlib import Path
import tarfile,gzip,json,hashlib,shutil,os,time
root=Path('/workspace/hdmi-release-build/output/build/linux-6.12.117');out=Path('/workspace/hdmi-ms107-cache-retention');H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
critical={'drivers/gpu/drm/tilcdc/tilcdc_crtc.c','drivers/gpu/drm/tilcdc/tilcdc_drv.c','drivers/gpu/drm/tilcdc/tilcdc_drv.h','drivers/gpu/drm/tilcdc/tilcdc_external.c','drivers/gpu/drm/tilcdc/tilcdc_regs.h','drivers/video/of_display_timing.c','drivers/gpu/drm/drm_modes.c','drivers/gpu/drm/panel/panel-simple.c','include/drm/drm_connector.h','.config','System.map','arch/arm/boot/zImage','arch/arm/boot/dts/ti/omap/am3354-cm4.dts'}
files=[p for p in root.rglob('*')if p.is_file()and not p.is_symlink()];protected=lambda p:str(p.relative_to(root))in critical or str(p.relative_to(root)).startswith('drivers/gpu/drm/tilcdc/')
start=shutil.disk_usage(out).free;manifest={'scope':__doc__,'root':str(root),'beforeFreeBytes':start,'criticalPathsExcluded':sorted(critical),'criticalBeforeSha256':{s:H(root/s)for s in critical},'groups':[],'started':time.time()};status=out/'manifest.json';status.write_text(json.dumps(manifest,indent=2)+'\n')
def group(name,selected):
 selected=sorted(selected,key=lambda p:str(p));records=[]
 for p in selected:
  assert root in p.parents and not protected(p);s=p.stat();records.append({'path':str(p.relative_to(root)),'bytes':s.st_size,'allocatedBytes':s.st_blocks*512,'sha256':H(p),'mode':s.st_mode&0o777,'mtimeNs':s.st_mtime_ns})
 if not records:return
 archive=out/(name+'.tar.gz');assert not archive.exists()
 with archive.open('wb')as f,gzip.GzipFile(filename='',fileobj=f,mode='wb',compresslevel=6,mtime=0)as z,tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT)as t:
  for q in records:t.add(root/q['path'],arcname=q['path'],recursive=False)
 by={q['path']:q for q in records};seen=set()
 with tarfile.open(archive,'r:gz')as t:
  for m in t:
   assert m.isfile()and m.name in by and m.name not in seen;seen.add(m.name);q=by[m.name];assert m.size==q['bytes'];assert hashlib.file_digest(t.extractfile(m),'sha256').hexdigest()==q['sha256']
 assert seen==set(by)
 # Refuse deletion if a concurrent user changed any original after capture.
 for q in records:assert H(root/q['path'])==q['sha256']
 g={'name':name,'archive':str(archive),'archiveSha256':H(archive),'archiveBytes':archive.stat().st_size,'rawLogicalBytes':sum(q['bytes']for q in records),'rawAllocatedBytes':sum(q['allocatedBytes']for q in records),'allArchiveMembersFullSha256Verified':True,'records':records,'removed':False};manifest['groups'].append(g);status.write_text(json.dumps(manifest,indent=2)+'\n')
 for q in records:(root/q['path']).unlink()
 g.update(removed=True,freeBytesAfter=shutil.disk_usage(out).free);manifest['currentFreeBytes']=g['freeBytesAfter'];manifest['netFreeIncreaseBytes']=g['freeBytesAfter']-start;status.write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({k:v for k,v in g.items()if k!='records'}),flush=True)
group('01-derived-command-cache',[p for p in files if p.suffix=='.cmd'and not protected(p)])
group('02-derived-link-intermediates',[p for p in files if p.exists()and not protected(p)and(p.name in('vmlinux','.tmp_vmlinux1','.tmp_vmlinux2','Image'))])
# Remove only copied source bytes exactly matching the already pinned upstream archive.
wanted={str(p.relative_to(root)):p for p in files if p.exists()and not protected(p)and p.suffix in('.c','.h','.S','.json')and not str(p.relative_to(root)).startswith(('include/generated/','arch/arm/include/generated/'))};same=[]
with tarfile.open('/workspace/hdmi-release-build/buildroot-2025.02.20/dl/linux/linux-6.12.117.tar.xz')as t:
 for m in t:
  rel='/'.join(Path(m.name).parts[1:]);p=wanted.get(rel)
  if p is not None and m.isfile()and m.size==p.stat().st_size and hashlib.file_digest(t.extractfile(m),'sha256').hexdigest()==H(p):same.append(p)
group('03-archive-identical-copied-sources',same)
# Objects are useful cache, so keep them if the first verified batches already reclaimed the target.
if manifest.get('netFreeIncreaseBytes',0)<150*1024**2:group('04-derived-objects',[p for p in files if p.exists()and p.suffix in('.o','.a')and not protected(p)])
manifest['criticalAfterSha256']={s:H(root/s)for s in critical};assert manifest['criticalBeforeSha256']==manifest['criticalAfterSha256'];manifest.update(completed=True,finished=time.time(),currentFreeBytes=shutil.disk_usage(out).free);status.write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({k:v for k,v in manifest.items()if k not in('groups','criticalBeforeSha256','criticalAfterSha256')}),flush=True)
