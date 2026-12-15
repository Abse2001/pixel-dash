import os,subprocess,time,json,signal,shutil
from pathlib import Path
root=Path('/workspace/hdmi-ms-original-evidence');env=os.environ.copy();env['PATH']='/workspace/hdmi-host-tools/root/usr/bin:'+env['PATH'];env['JOBS']='1';env['LD_LIBRARY_PATH']='/workspace/hdmi-host-tools/root/usr/lib/x86_64-linux-gnu'
base=['make','-C','/workspace/hdmi-release-build/buildroot-2025.02.20','O=/workspace/hdmi-release-build/output','BR2_EXTERNAL=/workspace/hdmi-ms-clock-fix/software/am3354-cm4','-j1']
steps=[('reconfigure',base+['linux']),('entrypoint',['/workspace/hdmi-ms-clock-fix/software/am3354-cm4/build.sh','/workspace/hdmi-release-build'])]
receipt={'scope':'Actual original MS clock-polarity patch rebuild, one compiler job; preserve previous MS103 image independently','guardBytes':2*1024**3,'steps':[]};status=root/'ms-clock-build-status.json'
for name,cmd in steps:
 row={'step':name,'command':cmd,'started':time.time(),'log':str(root/f'ms-clock-{name}.log')};receipt['steps'].append(row);status.write_text(json.dumps(receipt,indent=2)+'\n')
 with open(row['log'],'w')as log:
  p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True);row['pid']=p.pid;minimum=shutil.disk_usage('/workspace').free
  while p.poll() is None:
   free=shutil.disk_usage('/workspace').free;minimum=min(minimum,free)
   if free<2*1024**3:row['diskGuardTriggered']=free;os.killpg(p.pid,signal.SIGTERM);p.wait();break
   time.sleep(2)
 row.update(exitCode=p.returncode,finished=time.time(),minimumFreeBytes=minimum);status.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(row),flush=True)
 if p.returncode:raise SystemExit(p.returncode)
receipt['completed']=True;status.write_text(json.dumps(receipt,indent=2)+'\n')
