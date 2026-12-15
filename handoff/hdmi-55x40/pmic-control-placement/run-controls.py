#!/usr/bin/env python3
"""Reject selected geometry collisions, incomplete poses and wrong native binding."""
import json,pathlib,tempfile,subprocess,sys,argparse,copy
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('--reserve',type=pathlib.Path,action='append',default=[]);p.add_argument('--body-facts',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent.parent/'package-body-facts/reviewed-package-facts.json');a=p.parse_args();here=pathlib.Path(__file__).parent;proposal=json.loads((here/'result.json').read_bytes());results=[]
with tempfile.TemporaryDirectory(prefix='hdmi-control-pose-') as t:
 t=pathlib.Path(t)
 for case in ['fixed-pmic-body-collision','missing-selected-part','wrong-native-binding']:
  q=copy.deepcopy(proposal)
  if case=='fixed-pmic-body-collision':q['selected'][0].update(centerMm=[20.2,6.5],side='top')
  elif case=='missing-selected-part':q['selected'].pop()
  else:q['nativeSha256']='0'*64
  f=t/(case+'.json');o=t/(case+'-report.json');f.write_text(json.dumps(q));cmd=[sys.executable,str(here/'audit-selected.py'),str(a.native),str(f),str(o),'--body-facts',str(a.body_facts)]
  for z in a.reserve:cmd+=['--reserve',str(z)]
  z=subprocess.run(cmd,capture_output=True,text=True);r=json.loads(o.read_bytes()) if o.exists() else None
  detected=z.returncode!=0 and (r is None or not r['selectedScopedGeometryPassed']);results.append(dict(case=case,detected=detected,returncode=z.returncode,reportWritten=r is not None,findingExamples=r['findings'][:3] if r else [],rejectionBeforeOutput=r is None))
out=dict(scope=__doc__,cases=results,allRejected=all(q['detected'] for q in results),manufacturingApproval=False);(here/'negative-controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'allRejected':out['allRejected'],'count':len(results)}));raise SystemExit(not out['allRejected'])
