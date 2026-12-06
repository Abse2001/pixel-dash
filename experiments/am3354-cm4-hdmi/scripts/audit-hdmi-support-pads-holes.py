"""Independent new supportpad Cu and old-hole-to-new-Cu audit, read-only."""
from pathlib import Path
import json,sys,hashlib
import shapely
from shapely.geometry import Point,LineString,box,Polygon
from shapely.affinity import rotate
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');M=D/'models/hdmi-support-partial-routes-v2';ns={'__file__':str(M/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns);ts=json.loads((D/'hdmi-support-routes-v2/accepted.json').read_text());issues=[];padcount=0;wirecount=0;fields={};holes={};minimumCu=1e9;minimumHole=1e9
for q in ns['cj']:
 if q['type']!='pcb_smtpad' or not q['pcb_component_id'].startswith('HDMI_SUPPORT_'):continue
 ref=ns['pc'][q['pcb_component_id']];port=ns['pp'][q['pcb_port_id']];net=ns['padnet'][ref+'.'+port['name']];layer=q['layer'];x,y=q['x']+ns['cx'],q['y']+ns['cy'];g=rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y));key=(layer,net)
 if key not in fields:fields[key]=unary_union([g for (l,n),g in ns['metal'].items() if l==layer and n!=net])
 gap=g.distance(fields[key]);minimumCu=min(minimumCu,gap)
 if gap<.1-1e-6:issues.append(dict(kind='newpad-to-foreign-Cu',pad=q['pcb_smtpad_id'],gapMm=gap))
 for v in ns['vias']:
  if layer not in v['layers'] or v['net']==net:continue
  hg=g.distance(Point(v['x'],v['y']))-v['hole']/2;minimumHole=min(minimumHole,hg)
  if hg<.2-1e-6:issues.append(dict(kind='old-hole-to-new-pad',pad=q['pcb_smtpad_id'],gapMm=hg,via=v))
 padcount+=1
for t in ts:
 for a,b in zip(t['route'],t['route'][1:]):
  g=LineString([(a['x'],a['y']),(b['x'],b['y'])]);r=a['width']/2
  for v in ns['vias']:
   if a['layer'] not in v['layers'] or v['net']==t['source_trace_id']:continue
   hg=g.distance(Point(v['x'],v['y']))-r-v['hole']/2;minimumHole=min(minimumHole,hg)
   if hg<.2-1e-6:issues.append(dict(kind='old-hole-to-new-wire',trace=t['pcb_trace_id'],gapMm=hg,via=v))
  wirecount+=1
report=dict(pass_=not issues,issueCount=len(issues),issues=issues,newPadsChecked=padcount,newWireSegmentsChecked=wirecount,minimumNewPadForeignCuGapMm=minimumCu,minimumOldHoleToNewCuGapMm=minimumHole,circuitSha256=hashlib.sha256((M/'dist/module.circuit.json').read_bytes()).hexdigest(),scope='Physical spacing only; not SI/electrical/mechanical/manufacturing approval');(M/'dist/support-pads-holes-audit.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='issues'}),flush=True)
