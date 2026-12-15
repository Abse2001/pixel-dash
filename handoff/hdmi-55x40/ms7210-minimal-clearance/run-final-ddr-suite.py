#!/usr/bin/env python3
"""Run copied unmodified default supplier DDR suite with one-thread and disk/time guards."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys,time
p=argparse.ArgumentParser(description=__doc__);p.add_argument('analysis_directory',type=pathlib.Path);p.add_argument('--wait-for-pid',type=int);p.add_argument('--repository',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[3]);a=p.parse_args();d=a.analysis_directory.resolve();receipt=json.loads((d/'input-receipt.json').read_bytes());root=a.repository.resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha((d/'ddr/ddr-cpu-ram.routed.json').read_bytes())==receipt['analysisRouteSha256']
for rel,h in receipt['copiedUnmodifiedSolverHashes'].items():
 assert sha((root/rel).read_bytes())==h
 assert sha((d/'si'/pathlib.Path(rel).name).read_bytes())==h
assert not (d/'solver.log').exists(),'Never overwrite prior solver captures'
status=d/'run-status.json'
def save(q):
 tmp=d/'run-status.tmp';tmp.write_text(json.dumps(q,indent=2)+'\n');tmp.replace(status)
if a.wait_for_pid:
 deadline=time.monotonic()+3600
 while pathlib.Path(f'/proc/{a.wait_for_pid}/cmdline').exists():
  try:cmd=pathlib.Path(f'/proc/{a.wait_for_pid}/cmdline').read_bytes()
  except FileNotFoundError:break
  if b'ddr_si3.py' not in cmd:break
  if time.monotonic()>deadline:raise SystemExit('prior solver wait exceeded one hour')
  save(dict(state='waiting for prior DDR suite',pid=a.wait_for_pid,analysisRouteSha256=receipt['analysisRouteSha256']));time.sleep(5)
assert shutil.disk_usage(d).free>=2**31,'Need 2 GiB free reserve'
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',DDR_STACKUP='JLC06101H-3313')
for name in ['NB','NETS','DQ_BITS','SKEW_ONLY','PER_NET']:env.pop(name,None)
command=[sys.executable,str(d/'si/ddr_si3.py')];start=time.monotonic();abort=None
with (d/'solver.log').open('xb') as log:
 proc=subprocess.Popen(command,cwd=d,env=env,stdout=log,stderr=subprocess.STDOUT)
 while proc.poll() is None:
  if shutil.disk_usage(d).free<2**31:abort='free disk below 2 GiB'
  if time.monotonic()-start>3600:abort='one hour suite runtime cap'
  save(dict(state='running',pid=proc.pid,elapsedSeconds=round(time.monotonic()-start,3),analysisRouteSha256=receipt['analysisRouteSha256'],freeBytes=shutil.disk_usage(d).free))
  if abort:
   proc.terminate()
   try:proc.wait(timeout=20)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
   break
  time.sleep(5)
 code=proc.wait()
b=(d/'solver.log').read_bytes();passed=code==0 and b'RESULT: PASS' in b and abort is None
report=dict(state='completed' if passed else 'blocked or failed',exitCode=code,abortReason=abort,elapsedSeconds=round(time.monotonic()-start,3),stockDefaultSuiteModelPassed=passed,nativeSha256=receipt['nativeSha256'],analysisRouteSha256=receipt['analysisRouteSha256'],solverLogSha256=sha(b),solverLogBytes=len(b),command=command,environment={k:env[k] for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','DDR_STACKUP']},defaultNb=100,defaultDataBits=120,netsOverride=False,fullNativeElectricalPassed=False,scope='Unmodified stock suite on exact native wire projection; ideal reference and nominal physical-via limitations remain')
save(report);print(json.dumps(report,indent=2));raise SystemExit(0 if passed else 1)
