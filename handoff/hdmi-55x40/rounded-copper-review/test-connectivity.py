#!/usr/bin/env python3
"""Real radius-aware connectivity checker: rounded-only gap cannot borrow square corners."""
import pathlib,json,subprocess,sys,tempfile,os,shutil,argparse,hashlib
p=argparse.ArgumentParser();p.add_argument('module',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
def fixture(radius,endpoint):
 out=[dict(type='pcb_board',pcb_board_id='board',outline=[{'x':-2,'y':-2},{'x':2,'y':-2},{'x':2,'y':2},{'x':-2,'y':2}])]
 for name,x,y,shape in [('A',0.,0.,'rect'),('B',1.4,.525,'circle')]:
  out.extend([dict(type='source_component',source_component_id='s'+name,name=name),dict(type='source_port',source_port_id='sp'+name,source_component_id='s'+name,name='pin1',port_hints=['pin1'],pin_number=1),dict(type='pcb_component',pcb_component_id='pc'+name,source_component_id='s'+name),dict(type='pcb_port',pcb_port_id='pp'+name,source_port_id='sp'+name),dict(type='pcb_smtpad',pcb_smtpad_id='pad'+name,pcb_component_id='pc'+name,pcb_port_id='pp'+name,shape=shape,x=x,y=y,layer='top',**({'width':1.4,'height':.45,'corner_radius':radius} if shape=='rect' else {'radius':.15}))])
 out.append(dict(type='pcb_trace',pcb_trace_id='route',net_name='N',route=[dict(route_type='wire',layer='top',width=.09,x=1.4,y=.525),dict(route_type='wire',layer='top',width=.09,x=endpoint[0],y=endpoint[1])]))
 return out
cases=[('square-corner-contact',0.,(.73,.255),True),('same-path-rounded-pad-disconnected',.05,(.73,.255),False),('rounded-pad-real-edge-contact',.05,(.65,.19),True),('invalid-radius-fails-closed',.4,(.65,.19),None)]
results=[]
with tempfile.TemporaryDirectory(prefix='hdmi-rounded-connectivity-') as td:
 root=pathlib.Path(td)
 for f in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','native_pad_geometry.py']:shutil.copyfile(a.module/f,root/f)
 (root/'ddr').mkdir();(root/'frozen-inputs').mkdir();(root/'dist').mkdir()
 plan=dict(edge={'x0':-2,'x1':2,'y0':-2,'y1':2},ballNet={},parts=[{'name':n,'nets':{'pin1':'N'}} for n in ['A','B']],pins=[],holes=[])
 for f,q in [('plan.json',plan),('routes.json',{'nets':{}}),('pours.json',{}),('ddr/frozen-layout.json',{'protectedBoxMm':[-1,-1,1,1]}),('frozen-inputs/protected-secondary.json',{'windows':[]})]:(root/f).write_text(json.dumps(q))
 for name,radius,end,expected in cases:
  f=root/(name+'.json');o=root/(name+'-result.json');data=json.dumps(fixture(radius,end)).encode();f.write_bytes(data);env=dict(os.environ,FEASIBILITY_CIRCUIT=str(f),EXACT_REPORT=str(o));z=subprocess.run([sys.executable,str(root/'check-rendered-connectivity.py')],env=env,capture_output=True,text=True);report=json.loads(o.read_bytes()) if o.exists() else None
  ok=(z.returncode!=0 and report is None and 'corner_radius outside physical bounds' in z.stderr) if expected is None else (report is not None and report['pass_']==expected and z.returncode==(0 if expected else 1))
  results.append(dict(case=name,expectedConnected=expected,passed=ok,returncode=z.returncode,disconnectedNets=report.get('disconnectedNets') if report else None,inputSha256=hashlib.sha256(data).hexdigest(),padGeometrySha256=report.get('padGeometrySha256') if report else None));(a.output/(name+'.circuit.json')).write_bytes(data)
  if report:(a.output/(name+'-report.json')).write_text(json.dumps(report,indent=2)+'\n')
  if not ok:raise RuntimeError(name+'\n'+z.stdout+z.stderr)
out=dict(scope=__doc__,cases=results,allPassed=True,physicalQualification=False,manufacturingApproval=False);(a.output/'connectivity-controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'allPassed':True,'cases':len(results)}))
