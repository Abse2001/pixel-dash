#!/usr/bin/env python3
"""Refresh cached U-Boot/Linux inputs, then execute the actual current MS7210 BSP build entry point."""
import argparse,os,subprocess,signal,time,shutil,json,resource,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build_dir',type=Path);p.add_argument('--host-tools',type=Path);a=p.parse_args();work=a.build_dir.resolve();root=Path(__file__).resolve().parents[3];board=root/'software/am3354-cm4';br=work/'buildroot-2025.02.20';out=work/'output';env=dict(os.environ,JOBS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
if a.host_tools:
 prefix=a.host_tools.resolve();env['PATH']=str(prefix/'usr/bin')+os.pathsep+env['PATH'];env['LD_LIBRARY_PATH']=str(prefix/'usr/lib/x86_64-linux-gnu')+(os.pathsep+env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
commands=[['make','-C',str(br),'O='+str(out),'BR2_EXTERNAL='+str(board),'am3354_cm4_defconfig'],['make','-C',str(br),'O='+str(out),'BR2_EXTERNAL='+str(board),'uboot-dirclean'],['make','-C',str(br),'O='+str(out),'BR2_EXTERNAL='+str(board),'-j2','linux-reconfigure'],[str(board/'build.sh'),str(work)]]
start=time.monotonic();results=[];abort=None
with (work/'current-cap-replay.log').open('wb') as log:
 for command in commands:
  log.write(('\nCOMMAND '+repr(command)+'\n').encode());log.flush();child=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  while child.poll() is None:
   free=shutil.disk_usage(work).free
   if free<3*1024**3:abort='Free disk below3GiB';os.killpg(child.pid,signal.SIGTERM);child.wait();break
   (work/'current-cap-replay-status.json').write_text(json.dumps({'state':'running','pid':child.pid,'elapsedSeconds':round(time.monotonic()-start,2),'command':command,'freeBytes':free},indent=2)+'\n');time.sleep(5)
  results.append({'command':command,'exitCode':child.returncode})
  if child.returncode or abort:break
report={'state':'completed','steps':results,'passedEntryPoint':len(results)==4 and all(x['exitCode']==0 for x in results) and not abort,'elapsedSeconds':round(time.monotonic()-start,2),'abortReason':abort,'maxChildRssKiB':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,'logSha256':hashlib.sha256((work/'current-cap-replay.log').read_bytes()).hexdigest(),'hardwareBootTested':False,'manufacturingApproval':False};(work/'current-cap-replay-status.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));raise SystemExit(not report['passedEntryPoint'])
