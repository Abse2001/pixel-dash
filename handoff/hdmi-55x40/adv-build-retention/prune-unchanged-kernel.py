#!/usr/bin/env python3
"""Remove only byte-verified archive-identical extractedC/H copies; keep live edits."""
import pathlib,tarfile,hashlib,json,gzip,shutil,os,time
root=pathlib.Path('/workspace/hdmi-adv-bsp-build/output/build/linux-6.12.117');archive=pathlib.Path('/workspace/hdmi-adv-bsp-build/buildroot-2025.02.20/dl/linux/linux-6.12.117.tar.xz');out=pathlib.Path(__file__).parent
assert not (out/'prune-receipt.json').exists(),'Prunereceiptalreadyexists;neveroverwritetheonlyrestoreinventory'
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert root.is_dir() and archive.is_file();archiveSha=sha(archive)
criticalPrefixes=['drivers/gpu/drm/bridge/adv7511/','drivers/gpu/drm/tilcdc/','arch/arm/mach-omap2/','drivers/clk/ti/']
criticalFiles={'drivers/mfd/tps65217.c','drivers/regulator/tps65217-regulator.c','drivers/mmc/host/sdhci-omap.c','drivers/i2c/busses/i2c-omap.c'}
images=pathlib.Path('/workspace/hdmi-adv-bsp-build/output/images');before={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in images.iterdir() if p.is_file() and not p.is_symlink()};(out/'images-before.json').write_text(json.dumps(before,indent=2)+'\n')
modified=[];kept=[];candidates=[];missing=0;total=0
with tarfile.open(archive,mode='r|xz') as tf:
 for m in tf:
  parts=pathlib.PurePosixPath(m.name).parts
  if not m.isfile() or len(parts)<2 or pathlib.PurePosixPath(m.name).suffix not in ['.c','.h']:continue
  assert parts[0]=='linux-6.12.117' and '..'not in parts
  rel='/'.join(parts[1:]);f=root/rel
  if not f.is_file() or f.is_symlink():missing+=1;continue
  stockHash=hashlib.file_digest(tf.extractfile(m),'sha256').hexdigest();liveHash=sha(f);item=dict(path=rel,bytes=f.stat().st_size,sha256=liveHash)
  if stockHash!=liveHash:
   item['archiveSha256']=stockHash;modified.append(item)
  elif rel in criticalFiles or any(rel.startswith(x) for x in criticalPrefixes):kept.append(item)
  else:candidates.append(item);total+=item['bytes']
# Retain ALLchanged/new source and explicit criticalbuilt-source material separately as well.
allArchiveNames={x['path'] for x in candidates+modified+kept}
new=[]
for f in root.rglob('*'):
 if f.is_file() and not f.is_symlink() and f.suffix in ['.c','.h'] and f.relative_to(root).as_posix() not in allArchiveNames:new.append(dict(path=f.relative_to(root).as_posix(),bytes=f.stat().st_size,sha256=sha(f)))
for item in modified+kept+new:
 target=out/'retained-linux-source'/item['path'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/item['path'],target);assert sha(target)==item['sha256']
for rel in ['.config','System.map','Makefile','include/config/kernel.release','arch/arm/boot/dts/ti/omap/am3354-cm4.dts']:
 f=root/rel
 if f.is_file():target=out/'retained-linux-source'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
validation=images/'bsp-validation.json'
if validation.exists():shutil.copy2(validation,out/'bsp-validation-before.json')
(out/'preserved-source-inventory.json').write_text(json.dumps(dict(archiveSha256=archiveSha,modified=modified,new=new,critical=kept),indent=2)+'\n')
with gzip.open(out/'pruned-archive-identical-ch.jsonl.gz','wt') as f:
 for item in candidates:f.write(json.dumps(item,separators=(',',':'))+'\n')
# Check again immediatelybeforeunlink; anyconcurrenteditstaysinplaceandisreported.
removed=0;removedBytes=0;late=[]
for item in candidates:
 f=root/item['path']
 if not f.is_file() or f.is_symlink() or sha(f)!=item['sha256']:late.append(item['path']);continue
 f.unlink();removed+=1;removedBytes+=item['bytes']
after={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in images.iterdir() if p.is_file() and not p.is_symlink()};assert after==before,'Finalimageschangedunexpectedly'
receipt=dict(kind='EXACT_ARCHIVE_DUPLICATE_KERNEL_SOURCE_PRUNING_NOT_BUILD_OR_IMAGE_CHANGE',archive=str(archive),archiveBytes=archive.stat().st_size,archiveSha256=archiveSha,liveKernel=str(root),modifiedSourceFilesPreserved=len(modified),newSourceFilesPreserved=len(new),criticalUnmodifiedSourcesPreserved=len(kept),archiveMembersPreviouslyMissing=missing,removedArchiveIdenticalCAndHFiles=removed,removedLogicalBytes=removedBytes,lateChangesNotRemoved=late,inventorySha256=sha(out/'pruned-archive-identical-ch.jsonl.gz'),finalImagesByteIdentical=True,freeBytes=shutil.disk_usage('/workspace').free,fullArchivePreserved=True,projectPatchInputsConfigsDtsAndFinalArtifactsRetained=True,sourceTreePrunedRequiresRestoreBeforeKernelRebuild=True,hardwareBooted=False)
(out/'prune-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');(root/'SOURCE_PRUNED.RESTORE_FIRST').write_text('Onlyarchive-identicalC/Hcopiespruned. Restorewith /workspace/hdmi-adv-build-retention/restore-pruned-kernel.py beforekernelrebuild. Exacttarball, ALLmodified/newC/H, configs,DTS,maps,imagespreserved.\n');print(json.dumps(receipt,indent=2))
