from pathlib import Path
import os,lzma,hashlib,json,shutil
R=Path('/workspace/hdmi-release-build/output');D=Path('/workspace/hdmi-wholeboard-power/firmware-replay');floor=2**30
for n in ['build','host','target']:(D/n).symlink_to(R/n,target_is_directory=True)if not(D/n).exists()else None
for f in(R/'images').iterdir():
 if f.is_file()and f.name not in ['bsp-validation.json','sdcard.img']:(D/'images'/f.name).symlink_to(f)if not(D/'images'/f.name).exists()else None
src=R/'images/sdcard.img.xz';dst=D/'images/sdcard.img';h=hashlib.sha256();count=0
with lzma.open(src,'rb')as inp,dst.open('wb')as out:
 while b:=inp.read(1024*1024):
  assert shutil.disk_usage(D).free>=floor+len(b),'diskfloor';h.update(b);count+=len(b)
  if not any(b):out.seek(len(b),1)
  else:out.write(b)
 out.truncate(count)
r={'sourceCompressedSha256':hashlib.sha256(src.read_bytes()).hexdigest(),'rawSha256':h.hexdigest(),'rawBytes':count,'sparseAllocatedBytes':dst.stat().st_blocks*512,'sourceUnmodified':True};assert r['rawSha256']=='b243d8e6b82398ad724a7f521c072ffb2218abc4b38f42ef07a136aa74c0915b';(D/'restore-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
