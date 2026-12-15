#!/usr/bin/env python3
"""Boundary/numeric and stale-DC controls for the actual shared SMT primitive loader."""
import pathlib,json,sys,math,copy,tempfile,hashlib,subprocess,argparse,shutil
p=argparse.ArgumentParser();p.add_argument('module',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();sys.path.insert(0,str(a.module));import native_pad_geometry as g
base=dict(shape='rect',x=0.,y=0.,width=1.4,height=.45,corner_radius=.05);cases=[]
for name,key,value in [('nan-radius','corner_radius',float('nan')),('infinite-radius','corner_radius',float('inf')),('negative-radius','corner_radius',-.01),('excess-radius','corner_radius',.226),('ignored-alias','rect_border_radius',.05),('boolean-width','width',True),('ignored-rect-rotation','ccw_rotation',90)]:
 q=dict(base);q[key]=value
 try:g.smtpad_core_radius(q)
 except ValueError:cases.append(dict(case=name,rejected=True));continue
 raise AssertionError(name+' accepted')
# Degenerate inner cores are intentional exact capsules/discs, not invalid boxes.
for w,h in [(1.,1.),(2.,1.),(1.,2.)]:
 q=dict(base,width=w,height=h,corner_radius=.5);core,rad=g.smtpad_core_radius(q);poly=g.smtpad_polygon(q,quad_segs=128);assert core.is_valid and not poly.is_empty and math.isclose(rad,.5)
q=dict(base,shape='rotated_rect',ccw_rotation=37.);area=g.smtpad_polygon(q,quad_segs=128).area;target=1.4*.45-(4-math.pi)*.05**2;assert abs(area-target)<3e-7
with tempfile.TemporaryDirectory(prefix='hdmi-rounded-dc-') as td:
 t=pathlib.Path(td);(t/'dist').mkdir();shutil.copyfile(a.module/'check-rail-drop.py',t/'check-rail-drop.py');shutil.copyfile(a.module/'native_pad_geometry.py',t/'native_pad_geometry.py');raw=json.dumps([dict(base,type='pcb_smtpad')]).encode();(t/'dist/module.circuit.json').write_bytes(raw);(t/'plan.json').write_text('{}');(t/'dist/exact-native-connectivity.json').write_text(json.dumps(dict(pass_=True,circuitSha256=hashlib.sha256(raw).hexdigest(),inputsSha256={})))
 z=subprocess.run([sys.executable,str(t/'check-rail-drop.py')],capture_output=True,text=True);assert z.returncode!=0 and 'Rounded-pad DC requires fresh radius-aware connectivity evidence' in z.stderr,z.stdout+z.stderr
 cases.append(dict(case='supplied-old-style-positive-receipt-rejected-before-DC',rejected=True,returncode=z.returncode,solverInvoked=False))
out=dict(scope=__doc__,padGeometrySha256=g.IMPLEMENTATION_SHA256,negativeControls=cases,allRejected=True,degenerateCoreCasesPassed=3,rotatedAreaErrorMm2=abs(area-target),physicalQualification=False,manufacturingApproval=False);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'allRejected':True,'negatives':len(cases),'degenerateCores':3}))
