#!/usr/bin/env python3
"""Real converter negatives for ignored/missing radius and duplicated package copper."""
import pathlib,json,subprocess,sys,tempfile,argparse,copy
p=argparse.ArgumentParser();p.add_argument('converter',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).parent;reference=json.loads((here/'after.circuit.json').read_bytes());result=[]
with tempfile.TemporaryDirectory(prefix='hdmi-rounded-cam-') as t:
 t=pathlib.Path(t)
 for name in ['missing-radius','wrong-radius','duplicate-Cu-position']:
  r=copy.deepcopy(reference);pads=[q for q in r if q['type']=='pcb_smtpad']
  if name=='missing-radius':pads[0].pop('corner_radius')
  elif name=='wrong-radius':pads[0]['corner_radius']=.04
  else:pads[0]['x'],pads[0]['y']=pads[1]['x'],pads[1]['y']
  f=t/(name+'.json');f.write_text(json.dumps(r));cam=t/name;report=t/(name+'-report.json');z=subprocess.run(['node',str(here.parent/'adv-pg-reference-review/export-coupon.mjs'),str(f),str(cam),str(a.converter)],capture_output=True,text=True);assert z.returncode==0,z.stderr
  k=subprocess.run([sys.executable,str(here/'check-cam.py'),str(here/'after.circuit.json'),str(cam),str(report)],capture_output=True,text=True);q=json.loads(report.read_bytes());assert k.returncode==1 and not q['passed'],name
  result.append(dict(case=name,actualConverterExit=z.returncode,camCheckerExit=k.returncode,rejected=True,errors=q['errors']))
(here/'cam-negative-controls.json').write_text(json.dumps(dict(scope=__doc__,cases=result,allRejected=True,manufacturingApproval=False),indent=2)+'\n');print(json.dumps({'allRejected':True,'cases':len(result)}))
