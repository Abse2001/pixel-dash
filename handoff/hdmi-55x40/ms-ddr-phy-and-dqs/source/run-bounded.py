from pathlib import Path
import os,json,subprocess,hashlib,time,resource,shutil,signal,itertools
root=Path(__file__).resolve().parent;script=root/'si/dqs_actual_ms.py';expected='bc4a6e4c223cec65ce668f77f56a48ebb1752c36b8073c03d0df713c35678416';assert hashlib.sha256(script.read_bytes()).hexdigest()==expected
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',DDR_STACKUP='JLC06101H-3313');guard=2*1024**3;assert shutil.disk_usage(root).free>=guard
r={'state':'running','scope':'52periodicDQSlegtemplateanalyticalcases; notpairedsetuphold/PVT/hardwarequalification','scriptSha256':expected,'started':time.time(),'threads':1,'memoryCapBytes':8*1024**3,'diskGuardBytes':guard,'hardwareTested':False}
def limit():resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
with(root/'solver.log').open('w')as log:
 p=subprocess.Popen(['/workspace/hdmi-exact/venv/bin/python',str(script)],cwd=root/'si',env=env,stdout=log,stderr=subprocess.STDOUT,preexec_fn=limit,start_new_session=True);r['pid']=p.pid;(root/'run-status.json').write_text(json.dumps(r,indent=2)+'\n');minimum=shutil.disk_usage(root).free
 while p.poll()is None:
  free=shutil.disk_usage(root).free;minimum=min(minimum,free)
  if free<guard:r['guardAbort']=free;os.killpg(p.pid,signal.SIGTERM);p.wait();break
  time.sleep(2)
r.update(exitCode=p.returncode,elapsedSeconds=time.time()-r['started'],minimumFreeBytes=minimum,maxChildRssKiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,logSha256=hashlib.sha256((root/'solver.log').read_bytes()).hexdigest());text=(root/'solver.log').read_text();line=[x for x in text.splitlines()if x.startswith('DQS_CASE_RESULTS ')]
if p.returncode==0 and len(line)==1:
 summary=json.loads(line[0].split(' ',1)[1]);cases=summary['cases'];assert len(cases)==52 and all(type(q['passed'])is bool for q in cases)
 key=lambda q:(q['mode'],q['templateLeg'],q['case']['Rs'],round(q['case']['Cdie'],24),q['case']['Rtt']);actual=[key(q)for q in cases];want=[]
 for leg in('DDR_DQS0','DDR_DQSn0','DDR_DQS1','DDR_DQSn1'):
  want += [('write',leg,rs,round(cd,24),rtt)for rs,cd,rtt in itertools.product((43.21204272,43.912,44.61722672),(2.3e-12,3.7e-12),(120.0,60.0))];want.append(('read',leg,40.0,2.5e-12,None))
 assert len(set(actual))==52 and set(actual)==set(want);assert summary['allRequestedPeriodicCasesPass']==all(q['passed']for q in cases);r.update(state='completed',coverageValidated=True,caseCount=52,analyticalAllRequestedPeriodicCasesPass=summary['allRequestedPeriodicCasesPass']);(root/'case-results.json').write_text(json.dumps(summary,indent=2)+'\n')
else:r['state']='incomplete-or-failed'
(root/'run-status.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True);raise SystemExit(0 if r['state']=='completed'else 1)
