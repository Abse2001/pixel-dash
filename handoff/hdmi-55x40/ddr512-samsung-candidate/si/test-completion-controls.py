#!/usr/bin/env python3
import argparse,json,subprocess,tempfile,copy,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('actual',type=Path);p.add_argument('stock',type=Path);a=p.parse_args();tool=Path(__file__).with_name('check-actual-completion.py');text=(a.actual/'solver.log').read_text();status=json.loads((a.actual/'run-status.json').read_text());marker=next(x for x in text.splitlines()if x.startswith('ACTUAL_MS_CASE_RESULTS '));base=json.loads(marker.split(' ',1)[1]);cases=[]
with tempfile.TemporaryDirectory()as d:
 root=Path(d);(root/'case-contract.json').write_bytes((a.actual/'case-contract.json').read_bytes())
 for name in('positive','missingMarkerExit0','missingCase','emptyCases','wrongResultText','falsePass','roundedProcessorRon','validModelFail'):
  r=copy.deepcopy(base);s=copy.deepcopy(status);t=text;expected=0 if name in('positive','validModelFail')else 1
  if name=='missingMarkerExit0':t=t.replace(marker,'')
  elif name=='missingCase':r['cases'].pop()
  elif name=='emptyCases':r['cases']=[]
  elif name=='wrongResultText':t=t.replace('RESULT: PASS -','RESULT: FAIL -')
  elif name in('falsePass','validModelFail'):
   r['cases'][0]['passed']=False
   if name=='validModelFail':r['allRequestedStaticCasesPass']=False;s['analyticalAllRequestedStaticCasesPass']=False;t=t.replace('RESULT: PASS -','RESULT: FAIL -')
  elif name=='roundedProcessorRon':r['cases'][0]['case']['Rs']=40
  if name!='missingMarkerExit0':t=t.replace(marker,'ACTUAL_MS_CASE_RESULTS '+json.dumps(r))
  s['logSha256']=hashlib.sha256(t.encode()).hexdigest()  # Coherent synthetic log container; deeper verdict/coverage checks still apply.
  (root/'solver.log').write_text(t);(root/'run-status.json').write_text(json.dumps(s));v=subprocess.run(['python',str(tool),str(root),str(a.stock)],capture_output=True,text=True);assert (v.returncode==0)==(expected==0),(name,v.stderr)
  result=json.loads(v.stdout)if v.returncode==0 else {'rejected':True}
  if name=='validModelFail':assert result['completedCoverageValidated']and not result['allRequestedStaticCasesPass']
  cases.append({'case':name,'exitCode':v.returncode,'result':result})
print(json.dumps({'allControlsPassed':True,'syntheticMutationsOnly':True,'originalRunUntouched':True,'controls':cases},indent=2))
