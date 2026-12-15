#!/usr/bin/env python3
"""Actual analytic DFM distinguishes rounded clearance from an outer rectangular bound."""
import pathlib,json,subprocess,sys,tempfile,argparse,hashlib,math,shutil
p=argparse.ArgumentParser();p.add_argument('module',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);results=[]
with tempfile.TemporaryDirectory(prefix='hdmi-rounded-dfm-') as t:
 t=pathlib.Path(t);(t/'plan.json').write_text(json.dumps(dict(edge={'x0':-2,'x1':2,'y0':-2,'y1':2},ballNet={},parts=[{'name':'A','nets':{'pin1':'N'}},{'name':'B','nets':{'pin1':'M'}}],pins=[])));(t/'routes.json').write_text(json.dumps({'nets':{}}))
 for name in ['audit-native-dfm.py','native_pad_geometry.py']:shutil.copyfile(a.module/name,t/name)
 for radius,expected in [(0.,False),(.05,True)]:
  rows=[dict(type='pcb_board',pcb_board_id='board',outline=[{'x':-2,'y':-2},{'x':2,'y':-2},{'x':2,'y':2},{'x':-2,'y':2}])]
  for name,x,y in [('A',0.,0.),('B',.833,.358)]:
   rows.extend([dict(type='source_component',source_component_id='s'+name,name=name),dict(type='source_port',source_port_id='sp'+name,source_component_id='s'+name,name='pin1',port_hints=['pin1']),dict(type='pcb_component',pcb_component_id='pc'+name,source_component_id='s'+name),dict(type='pcb_port',pcb_port_id='pp'+name,source_port_id='sp'+name),dict(type='pcb_smtpad',pcb_smtpad_id='pad'+name,pcb_component_id='pc'+name,pcb_port_id='pp'+name,layer='top',x=x,y=y,**({'shape':'rect','width':1.4,'height':.45,'corner_radius':radius} if name=='A' else {'shape':'circle','radius':.05}))])
  raw=json.dumps(rows).encode();f=t/'fixture.json';f.write_bytes(raw);z=subprocess.run([sys.executable,str(a.module/'audit-native-dfm.py'),str(f),str(t),'--expected-native-sha256',hashlib.sha256(raw).hexdigest()],capture_output=True,text=True);r=json.loads(z.stdout);assert r['passed']==expected and z.returncode==(0 if expected else 1)
  distance=r['minimumByRule']['differentNetSmdPadSpacing']['minimumMm'];analytic=math.sqrt(2*(.183 if radius else .133)**2)-(.1 if radius else .05);assert math.isclose(distance,analytic,abs_tol=1e-10)
  results.append(dict(cornerRadiusMm=radius,expectedDfmPass=expected,actualPass=r['passed'],analyticPadGapMm=distance,requiredMm=.15,padGeometrySha256=r['padGeometrySha256']));(a.output/('dfm-rounded.json' if radius else 'dfm-square.json')).write_text(json.dumps(r,indent=2)+'\n')
  # A 1mm NPTH beside that pad: nominal0.2mm project guard, no other copper.
  holes=[q for q in rows if q['type']=='pcb_board' or q.get('source_component_id')=='sA' or q.get('pcb_component_id')=='pcA' or q.get('source_port_id')=='spA'];holes.append(dict(type='pcb_hole',pcb_hole_id='mount',x=1.188,y=.713,hole_diameter=1.0));hb=json.dumps(holes).encode();f.write_bytes(hb)
  z=subprocess.run([sys.executable,str(a.module/'audit-npth-all-copper.py'),str(f),str(t),'--expected-native-sha256',hashlib.sha256(hb).hexdigest()],capture_output=True,text=True);assert z.stdout,z.stderr;n=json.loads(z.stdout);assert n['passed']==expected and z.returncode==(0 if expected else 1)
  (a.output/('npth-rounded.json' if radius else 'npth-square.json')).write_text(json.dumps(n,indent=2)+'\n');results[-1].update(npthActualPass=n['passed'],npthGapMm=n['minimumByCopperKind']['pad']['gapMm'],npthRequiredMm=.2)
out=dict(scope=__doc__,cases=results,allPassed=True,fullBoardCamPassed=False,manufacturingApproval=False);(a.output/'dfm-controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
