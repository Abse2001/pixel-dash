#!/usr/bin/env python3
"""Bounded actual ADV diagnostic BSP build. Uses optional already-installed host-tools prefix."""
import os,subprocess,time,shutil,json,resource,signal,argparse,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build_dir',type=Path);p.add_argument('--host-tools',type=Path);a=p.parse_args();r=a.build_dir.resolve();r.mkdir(parents=True,exist_ok=True)
root=Path(__file__).resolve().parents[3];env=dict(os.environ,JOBS='2')
if a.host_tools:
 prefix=a.host_tools.resolve();env['PATH']=str(prefix/'usr/bin')+os.pathsep+env['PATH'];env['LD_LIBRARY_PATH']=str(prefix/'usr/lib/x86_64-linux-gnu')+(os.pathsep+env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
cmd=[str(root/'software/am3354-cm4-adv7513-vga/build.sh'),str(r)];attempt=len(list(r.glob('attempt-*.json')))+1;logpath=r/f'build-attempt-{attempt:02}.log';start=time.monotonic();abort=None
with logpath.open('wb') as log:
 child=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
 while child.poll() is None:
  free=shutil.disk_usage(r).free
  if free<3*1024**3:abort='disk reserve <3GiB';os.killpg(child.pid,signal.SIGTERM);child.wait();break
  (r/'run-status.json').write_text(json.dumps({'state':'running','pid':child.pid,'elapsedSeconds':round(time.monotonic()-start,2),'freeBytes':free,'command':cmd,'jobs':2,'log':str(logpath)},indent=2)+'\n');time.sleep(5)
d={'state':'completed','exitCode':child.returncode,'abortReason':abort,'elapsedSeconds':round(time.monotonic()-start,2),'command':cmd,'jobs':2,'maxChildRssKiB':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,'hardwareBooted':False,'videoAutoEnable':False,'logSha256':hashlib.sha256(logpath.read_bytes()).hexdigest()};s=json.dumps(d,indent=2)+'\n';(r/'run-status.json').write_text(s);(r/f'attempt-{attempt:02}.json').write_text(s);print(s);raise SystemExit(child.returncode or bool(abort))
