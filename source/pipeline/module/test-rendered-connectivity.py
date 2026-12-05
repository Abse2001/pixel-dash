"""Regression checks for real annular-pad and trace-to-plane contacts, including gaps."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent
def fixture(edge,trace_end=None):
 out=[]
 for i,ref in enumerate(['R_GPIO_3V3','C_GPIO_LDO_IN']):
  x=float(i)
  out.extend([dict(type='source_component',source_component_id='s'+str(i),name=ref),dict(type='source_port',source_port_id='p'+str(i),source_component_id='s'+str(i),name='pin1',port_hints=['pin1']),dict(type='pcb_component',pcb_component_id='c'+str(i),source_component_id='s'+str(i)),dict(type='pcb_port',pcb_port_id='pp'+str(i),source_port_id='p'+str(i)),dict(type='pcb_smtpad',pcb_component_id='c'+str(i),pcb_port_id='pp'+str(i),shape='circle',x=x,y=0.,radius=.05,layer='top')])
  out.append(dict(type='pcb_via',pcb_via_id='v'+str(i),x=x,y=0.,outer_diameter=.3,hole_diameter=.1,net_name='VDD_3V3',layers=['top','inner1','inner2','inner3','inner4','bottom']))
 layer='inner1' if trace_end is None else 'top'
 out.append(dict(type='pcb_copper_pour',layer=layer,net_name='VDD_3V3',brep_shape=dict(outer_ring=dict(vertices=[dict(x=edge,y=-.1),dict(x=1.1,y=-.1),dict(x=1.1,y=.1),dict(x=edge,y=.1)]),inner_rings=[])))
 if trace_end is not None:out.append(dict(type='pcb_trace',pcb_trace_id='trace',net_name='VDD_3V3',route=[dict(route_type='wire',x=0.,y=0.,width=.1,layer='top'),dict(route_type='wire',x=trace_end,y=0.,width=.1,layer='top')]))
 return out
cases=[('annulus contacts plane beyond centre',fixture(.1),True),('10 um annulus-to-plane gap',fixture(.16),False),('trace enters plane without a via at the junction',fixture(.4,.5),True),('10 um trace-to-plane gap',fixture(.4,.34),False)]
results=[]
with tempfile.TemporaryDirectory(prefix='cm4-copper-regression-') as td:
 td=Path(td)
 for i,(name,cj,expected) in enumerate(cases):
  circuit=td/(str(i)+'.json');report=td/(str(i)+'-result.json');circuit.write_text(json.dumps(cj))
  env=dict(os.environ,FEASIBILITY_CIRCUIT=str(circuit),EXACT_REPORT=str(report));q=subprocess.run([sys.executable,str(R/'check-rendered-connectivity.py')],env=env,text=True,capture_output=True)
  if not report.exists():raise RuntimeError(q.stdout+q.stderr)
  result=json.loads(report.read_text());ok=result['pass_']==expected and q.returncode==(0 if expected else 1)
  results.append(dict(case=name,passed=ok,checkerPassed=result['pass_']));print(('PASS ' if ok else 'FAIL ')+name,flush=True)
(R/'dist/rendered-connectivity-regressions.json').write_text(json.dumps(results,indent=2)+'\n')
if not all(q['passed'] for q in results):raise SystemExit(1)
