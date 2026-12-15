from pathlib import Path
import subprocess,os,time,json,resource,shutil,hashlib
carrier=os.environ.get('CARRIER_LOAD','3.3');assert carrier in ('3.3','1.8');root=Path(__file__).resolve().parent;mod=root/'module';status=root/('dc-run-carrier'+carrier+'.json');log=root/('dc-default33-carrier'+carrier+'.log');start=time.monotonic();guard=2*1024**3
assert shutil.disk_usage(root).free>=guard,'Disk guard before start'
raw=mod/'dist/module.circuit.json';expected='0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a';assert hashlib.file_digest(raw.open('rb'),'sha256').hexdigest()==expected
cmd=['/workspace/hdmi-exact/venv/bin/python',str(mod/'check-rail-drop.py')];env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',GPIO_OPTION='3.3',CARRIER_LOAD=carrier,COPPER_TEMP='85',IR_PITCH='.025');env.pop('RAILS',None);env.pop('RAIL_DIAGNOSTIC_PROGRESS',None)
def limit():resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
meta=dict(command=cmd,nativeSha256=expected,solverSha256=hashlib.file_digest((mod/'check-rail-drop.py').open('rb'),'sha256').hexdigest(),state='running',memoryCapBytes=8*1024**3,diskGuardBytes=guard,physicalEvidence=False)
with log.open('w')as f:
 child=subprocess.Popen(cmd,cwd=mod,env=env,stdout=f,stderr=subprocess.STDOUT,preexec_fn=limit);meta['pid']=child.pid;status.write_text(json.dumps(meta,indent=2)+'\n')
 while child.poll()is None:
  if shutil.disk_usage(root).free<guard:meta['guardAbort']='Disk below2GiB';child.terminate();child.wait();break
  time.sleep(2)
 meta.update(state='completed'if child.returncode==0 else 'failed',exitCode=child.returncode,elapsedSeconds=time.monotonic()-start,maxChildRssKiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,freeDiskBytes=shutil.disk_usage(root).free,logSha256=hashlib.file_digest(log.open('rb'),'sha256').hexdigest());status.write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(meta));raise SystemExit(child.returncode)
