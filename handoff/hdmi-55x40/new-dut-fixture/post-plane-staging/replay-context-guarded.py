#!/usr/bin/env python3
"""Bounded actual context extraction. Run only after the coordinator's quiet-window clearance."""
from pathlib import Path
import argparse,os,sys,time,resource,subprocess,hashlib,json,gzip,signal
P=argparse.ArgumentParser();P.add_argument('--repo',type=Path,required=True);P.add_argument('--native',type=Path,required=True);P.add_argument('--python',type=Path,required=True);P.add_argument('--output',type=Path,required=True);P.add_argument('--reference-context',type=Path);P.add_argument('--extra-reserve-mib',type=int,choices=[64,32],default=64);a=P.parse_args()
r=a.repo.resolve();out=a.output.resolve();control=out.with_name(out.name+'-control');assert not out.exists()and not control.exists()
generator=r/'handoff/hdmi-55x40/new-dut-fixture/common-whole-board/extract-common-context.py';helper=r/'source/pipeline/module/native_pad_geometry.py';H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert H(generator)=='c690e07bd71dd147b6209aca3e731aff3b5f0d4960d06751eb9b9fab3202c098';assert H(helper)=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
with gzip.open(a.native,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
free=lambda:os.statvfs(out.parent).f_bavail*os.statvfs(out.parent).f_frsize;FLOOR=2**31+a.extra_reserve_mib*2**20;OUTPUTCAP=44*2**20;prelaunchFree=free()
if a.extra_reserve_mib==32:assert prelaunchFree<=2**31+64*2**20+OUTPUTCAP+128*1024,'Use normal64MiB policy when its prebudget passes'
assert prelaunchFree>FLOOR+OUTPUTCAP+128*1024
assert not any(p.read_text().strip().lower()=='openems'for p in Path('/proc').glob('[0-9]*/comm')if p.exists()),'No EM may be active in this quiet-window test'
control.mkdir();versions=subprocess.check_output([str(a.python),'-c',"import sys,json,shapely,numpy,zlib;print(json.dumps(dict(python=sys.version.split()[0],shapely=shapely.__version__,geos=shapely.geos_version_string,numpy=numpy.__version__,zlib=zlib.ZLIB_RUNTIME_VERSION)))"],text=True);versions=json.loads(versions);assert {k:versions[k]for k in ['python','shapely','geos','numpy']}=={'python':'3.12.14','shapely':'2.1.2','geos':'3.13.1','numpy':'2.5.5'}
cmd=[str(a.python),str(generator),str(a.native),str(out),'--expected-sha256','4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','--pad-helper',str(helper),'--expected-helper-sha256','ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c','--whole-board','--collar-mm','2'];env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');cpu=min(os.sched_getaffinity(0))
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(4*2**30,4*2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(OUTPUTCAP,OUTPUTCAP));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.sched_setaffinity(0,{cpu})
start=time.monotonic();low=free();peak=0;guard=None;profile=[];last=-5
with(control/'stdout.log').open('wb')as log:
 q=subprocess.Popen(cmd,cwd=r,env=env,stdout=log,stderr=subprocess.STDOUT,preexec_fn=limits)
 while q.poll()is None:
  try:s=(Path('/proc')/str(q.pid)/'status').read_text();rss=next((int(v.split()[1])*1024 for v in s.splitlines()if v.startswith('VmRSS:')),0)
  except FileNotFoundError:rss=0
  elapsed=time.monotonic()-start;now=free();low=min(low,now);peak=max(peak,rss)
  if elapsed-last>=1:profile.append({'seconds':elapsed,'rssBytes':rss,'freeBytes':now});last=elapsed
  if rss>3*2**30 or now<FLOOR or elapsed>300:
   guard='RSS3GiB'if rss>3*2**30 else'disk2GiB+selectedExtraReserve'if now<FLOOR else'wall300s';q.terminate()
   try:q.wait(timeout=3)
   except subprocess.TimeoutExpired:q.kill();q.wait(timeout=3)
   break
  time.sleep(.05)
report={'command':cmd,'environmentVersions':versions,'oneCpu':cpu,'addressSpaceCapBytes':4*2**30,'rssGuardBytes':3*2**30,'perFileCapBytes':OUTPUTCAP,'noCoreDump':True,'wallGuardSeconds':300,'diskFloorBytes':FLOOR,'physicalFloorBytes':2**31,'extraReserveMiB':a.extra_reserve_mib,'prelaunchFreeBytes':prelaunchFree,'controlAllowanceBytes':128*1024,'policy':'Default64MiB extra; bounded32MiB fallback only when64MiB prebudget fails. Physical2GiB floor unchanged; not numerical or physical qualification.','nativeSha256':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','generatorSha256':H(generator),'helperSha256':H(helper),'exitCode':q.returncode,'guardStop':guard,'wallSeconds':time.monotonic()-start,'peakObservedRssBytes':peak,'minimumObservedFreeBytes':low,'solverLaunched':False,'rawJSONWritten':False,'replayWrapperSha256':H(Path(__file__)),'pass':False};(control/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
if q.returncode==0 and guard is None:
 target=out/'ALL.json.gz';compressed=H(target)
 with gzip.open(target,'rb')as f:raw=hashlib.file_digest(f,'sha256').hexdigest()
 receipt=json.loads((out/'receipt.json').read_text());assert receipt['nativeSha256']==report['nativeSha256'];report.update(actualRawSha256=raw,actualGzipSha256=compressed,gzipBytes=target.stat().st_size,receiptSha256=H(out/'receipt.json'),passRaw=raw=='3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559',passGzip=compressed=='8e34e16f51760d969a92a33aa68233513a88689b74c6baa24ad7f2e0d9babd16');report['pass']=report['passRaw']and report['passGzip']
 if report['pass']and a.reference_context:
  ref=a.reference_context.resolve();s=target.stat();t=ref.stat();assert H(ref)==compressed and s.st_mode==t.st_mode and s.st_dev==t.st_dev;before=free();tmp=target.with_name('ALL.json.gz.link-tmp');assert not tmp.exists();os.link(ref,tmp);assert H(tmp)==compressed;os.replace(tmp,target);report['completedOutputDedup']={'allPathsAndBytesPreserved':True,'oldInode':s.st_ino,'newInode':target.stat().st_ino,'releasedAllocatedBytes':s.st_blocks*512 if s.st_nlink==1 else 0,'observedFreeIncreaseBytes':free()-before}
report['finalFreeBytes']=free();report['finalDiskGuardRespected']=free()>=FLOOR
if not report['finalDiskGuardRespected']:report['pass']=False
(control/'replay.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));raise SystemExit(0 if report['pass']else 1)
