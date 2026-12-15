from pathlib import Path
import os,json,subprocess,hashlib,time,resource,shutil,signal
root=Path(__file__).resolve().parent;script=root/'si/ddr_actual_ms.py';assert hashlib.sha256(script.read_bytes()).hexdigest()=='c47a5af8f8f39e5f529f2acac5cd632ee55a7b18106e0d212f94d29293545a4e';env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',DDR_STACKUP='JLC06101H-3313',NB='100',DQ_BITS='120');[env.pop(k,None)for k in('NETS','SKEW_ONLY','PER_NET')];cmd=['/workspace/hdmi-exact/venv/bin/python',str(script)];start=time.time();guard=2*1024**3;assert shutil.disk_usage(root).free>=guard
r={'scope':'Static analytical actual-MS configuration/capacitance/Rext sensitivities only; unchanged stock math and thresholds. Not measured qualification.','command':cmd,'scriptSha256':hashlib.sha256(script.read_bytes()).hexdigest(),'sourceCaseContractSha256':hashlib.sha256((root/'case-contract.json').read_bytes()).hexdigest(),'environment':{k:env[k]for k in('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','DDR_STACKUP','NB','DQ_BITS')},'guardBytes':guard,'memoryCapBytes':8*1024**3,'started':start,'state':'running','hardwareTested':False};status=root/'run-status.json'
def limit():resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
with(root/'solver.log').open('w')as log:
 p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,cwd=root/'si',preexec_fn=limit,start_new_session=True);r['pid']=p.pid;status.write_text(json.dumps(r,indent=2)+'\n');minimum=shutil.disk_usage(root).free
 while p.poll()is None:
  free=shutil.disk_usage(root).free;minimum=min(minimum,free)
  if free<guard:r['guardAbort']=free;os.killpg(p.pid,signal.SIGTERM);p.wait();break
  time.sleep(2)
r.update(exitCode=p.returncode,elapsedSeconds=time.time()-start,maxChildRssKiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,minimumFreeBytes=minimum,logSha256=hashlib.sha256((root/'solver.log').read_bytes()).hexdigest());text=(root/'solver.log').read_text();lines=[v for v in text.splitlines()if v.startswith('ACTUAL_MS_CASE_RESULTS ')];complete=p.returncode==0 and len(lines)==1
if complete:
 summary=json.loads(lines[0].split(' ',1)[1]);r.update(state='completed',analyticalAllRequestedStaticCasesPass=summary['allRequestedStaticCasesPass'],evaluatedCases=len(summary['cases']),DQSanalogWaveformCoverage=False);(root/'case-results.json').write_text(json.dumps(summary,indent=2)+'\n')
else:r['state']='incomplete-or-failed'
status.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True);raise SystemExit(0 if complete else 1)
