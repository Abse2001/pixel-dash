#!/usr/bin/env python3
from pathlib import Path
import gzip,hashlib,json,subprocess,tempfile,shutil,copy
base=Path(__file__).resolve().parent;tool=base/'check-dqs-completion.py';text=gzip.decompress((base/'solver.log.gz').read_bytes()).decode();tail=next(x for x in text.splitlines()if x.startswith('DQS_CASE_RESULTS '));r0=json.loads(tail.split(' ',1)[1]);results=[]
with tempfile.TemporaryDirectory()as td:
 d=Path(td);(d/'source').mkdir();shutil.copyfile(base/'source/dqs_actual_ms.py',d/'source/dqs_actual_ms.py')
 for name in('positive','missingMarkerExit0','missingCase','emptyCases','falsePass','wrongRon','coupledShrunkContract'):
  r=copy.deepcopy(r0);c=json.loads((base/'case-contract.json').read_text());s=json.loads((base/'run-status.json').read_text());t=text
  if name=='missingMarkerExit0':t=t.replace(tail,'')
  elif name=='missingCase':r['cases'].pop()
  elif name=='emptyCases':r['cases']=[]
  elif name=='falsePass':r['cases'][0]['passed']=False
  elif name=='wrongRon':r['cases'][0]['case']['Rs']=40
  elif name=='coupledShrunkContract':
   c['legs']=c['legs'][:1];old=next(x for x in t.splitlines()if x.startswith('DQS_CASE_CONTRACT '));t=t.replace(old,'DQS_CASE_CONTRACT '+json.dumps(c));r['cases']=r['cases'][:13];r['caseCount']=13;s['caseCount']=13
  if name!='missingMarkerExit0':t=t.replace(tail,'DQS_CASE_RESULTS '+json.dumps(r))
  s['logSha256']=hashlib.sha256(t.encode()).hexdigest();(d/'solver.log.gz').write_bytes(gzip.compress(t.encode(),mtime=0));(d/'run-status.json').write_text(json.dumps(s));(d/'case-contract.json').write_text((base/'case-contract.json').read_text()if name!='coupledShrunkContract'else json.dumps(c))
  q=subprocess.run(['python',str(tool),str(d)],capture_output=True,text=True);assert(q.returncode==0)==(name=='positive'),(name,q.stderr);results.append({'case':name,'exitCode':q.returncode,'rejected':q.returncode!=0})
print(json.dumps({'allControlsPassed':True,'controls':results,'syntheticOnly':True,'originalRunUnchanged':True},indent=2))
