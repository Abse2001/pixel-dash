import os,subprocess,time,json,hashlib
from pathlib import Path
b=Path('/workspace/hdmi-ms-108-build');out=Path('/workspace/hdmi-release-build/output/images')
def free():s=os.statvfs('/workspace');return s.f_bavail*s.f_frsize
assert free()>2*1024**3,free()
core=['MLO','u-boot.img','zImage','am3354-cm4.dtb','u-boot-spl.bin']
start={'started':time.time(),'initialFreeBytes':free(),'beforeCoreSha256':{x:hashlib.sha256((out/x).read_bytes()).hexdigest()for x in core},'command':['sh','/workspace/hdmi-ms-clock-fix/software/am3354-cm4/build.sh','/workspace/hdmi-release-build'],'jobs':1,'minimumFreeBytes':2*1024**3}
(b/'status.json').write_text(json.dumps(start,indent=2)+'\n')
with (b/'build.log').open('wb')as log:
 p=subprocess.Popen(start['command'],env={**os.environ,'JOBS':'1','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','PATH':'/workspace/hdmi-host-tools/root/usr/bin:'+os.environ['PATH'],'LD_LIBRARY_PATH':'/workspace/hdmi-host-tools/root/usr/lib/x86_64-linux-gnu'},stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 start['pid']=p.pid;(b/'status.json').write_text(json.dumps(start,indent=2)+'\n')
 while p.poll()is None:
  if free()<2*1024**3:
   import signal;os.killpg(p.pid,signal.SIGTERM);start['diskGuardStopped']=True;break
  time.sleep(2)
 rc=p.wait()
start.update(finished=time.time(),exitCode=rc,finalFreeBytes=free(),afterCoreSha256={x:hashlib.sha256((out/x).read_bytes()).hexdigest()for x in core});(b/'status.json').write_text(json.dumps(start,indent=2)+'\n');print(json.dumps(start));raise SystemExit(rc)
