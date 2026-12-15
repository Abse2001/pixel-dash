from pathlib import Path
import json,gzip,tarfile,shutil,hashlib,os,time
cache=Path('/workspace/hdmi-adv-bsp-build/output/build/linux-6.12.117');stage=Path('/workspace/hdmi-release-build/output/build/linux-6.12.117');plan=json.loads(Path('/workspace/hdmi-ms-original-evidence/ms-kernel-selective-restore-plan.json').read_text());archive=Path('/workspace/hdmi-release-build/buildroot-2025.02.20/dl/linux/linux-6.12.117.tar.xz');H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();guard=2*1024**3;estimate=plan['selectedExistingCloneAllocatedBytes']+plan['neededPrunedSourceLogicalBytes']+250*1024**2
assert shutil.disk_usage(stage.parent).free>=guard+estimate,'Insufficient guard+measured staging+CAM reserve';assert not stage.exists();assert H(archive)=='74e99aa5e60e242e0a165fed8cb2ea0d054bf7a401f01861d403d75733456613'
def ignore(src,names):
 rel=Path(src).relative_to(cache)
 if not rel.parts:return ['Documentation']if 'Documentation'in names else []
 if rel==Path('arch'):return [n for n in names if n!='arm'and(Path(src)/n).is_dir()]
 return []
shutil.copytree(cache,stage,symlinks=True,ignore=ignore);assert shutil.disk_usage(stage).free>=guard,'Guard after disposable cache copy'
wanted=plan['neededFiles'];restored=[]
with tarfile.open(archive,'r|xz')as t:
 for member in t:
  rel='/'.join(Path(member.name).parts[1:])
  if not member.isfile()or rel not in wanted:continue
  p=stage/rel;assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);data=t.extractfile(member).read();assert hashlib.sha256(data).hexdigest()==wanted[rel]['sha256'];p.write_bytes(data);restored.append(rel)
assert len(restored)==len(wanted);ret=Path('/workspace/hdmi-release-build/retained-linux-build-source');restoredModified={}
for rel in ['drivers/gpu/drm/tilcdc/tilcdc_crtc.c','drivers/gpu/drm/tilcdc/tilcdc_drv.c','drivers/gpu/drm/tilcdc/tilcdc_drv.h','drivers/gpu/drm/tilcdc/tilcdc_external.c','.config','arch/arm/boot/dts/ti/omap/am3354-cm4.dts']:
 p=stage/rel;s=ret/rel;assert s.exists();before=H(p);shutil.copyfile(s,p);assert H(p)==H(s);os.utime(p,None);restoredModified[rel]={'copiedCacheBeforeSha256':before,'exactRetainedMSAfterSha256':H(p)}
# Force new driver compilation after restoring source; never reuse modified ADV objects.
removed=[]
for name in ['tilcdc_crtc.o','tilcdc_drv.o','tilcdc_external.o']:
 p=stage/'drivers/gpu/drm/tilcdc'/name
 if p.exists():removed.append({'path':str(p.relative_to(stage)),'sha256':H(p)});p.unlink()
for rel in ['.stamp_patched','.stamp_configured','.stamp_built','.stamp_target_installed','.stamp_images_installed','.stamp_installed','.stamp_kconfig_fixup_done']:
 p=stage/rel
 if p.exists():p.unlink()
assert shutil.disk_usage(stage).free>=guard
r=dict(scope='Disposable common-source compiled-cache clone; exact MS config/DTS and all four modified driver files restored before MS-only patch/build. No ADV image or configuration adoption.',stage=str(stage),cache=str(cache),sourceArchiveSha256=H(archive),excludedFromDisposableClone=plan['excludedFromDisposableBuildClone'],restoredPrunedArchiveIdenticalFiles=len(restored),restoredPrunedSourceLogicalBytes=plan['neededPrunedSourceLogicalBytes'],restoredModifiedFiles=restoredModified,removedCopiedDriverObjectsToForceBuild=removed,oldMS103ImageAndOriginalADVCacheUntouched=True,freeBytes=shutil.disk_usage(stage).free,realNewBuildCompleted=False)
Path('/workspace/hdmi-ms-original-evidence/ms-kernel-cache-staging.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
