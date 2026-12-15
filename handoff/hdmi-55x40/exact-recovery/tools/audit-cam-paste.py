import json,hashlib,sys
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);work_root=p.parse_args().work_root
sys.path.insert(0,str(work_root/'project/source/pipeline/checks'));from ddr_cam import artwork
from shapely.geometry import box
from shapely.affinity import rotate
r=work_root;native=json.loads((r/'restored/layout-zero-clearance.circuit.json').read_bytes());src={q['source_component_id']:q['name'] for q in native if q['type']=='source_component'};comps={q['pcb_component_id']:src[q['source_component_id']] for q in native if q['type']=='pcb_component'};pads=[q for q in native if q['type']=='pcb_smtpad' and comps.get(q['pcb_component_id']) in ('J1','J2') and any(h.startswith('pin') and h[3:].isdigit() and 1<=int(h[3:])<=100 for h in q.get('port_hints',[]))];assert len(pads)==200 and all(q['layer']=='bottom' and q['shape']=='rect' for q in pads)
for voltage in ['1.8','3.3']:
 path=r/'checks'/('cam-'+voltage);p=artwork(path/'module-gerbers.zip','B_Paste.gbr');ratios=[]
 for q in pads:
  g=rotate(box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2),q.get('ccw_rotation',0),origin=(q['x'],q['y']));ratios.append(g.intersection(p).area/g.area)
 d={'archiveSha256':hashlib.sha256((path/'module-gerbers.zip').read_bytes()).hexdigest(),'connectorPads':len(pads),'minimumActualPasteCoverageFraction':min(ratios),'maximumActualPasteCoverageFraction':max(ratios),'allWithin0_79to0_81':all(.79<=x<=.81 for x in ratios),'scope':'Actual parsed B_Paste Gerber intersection against exact unchanged J1/J2 rectangular lands; no LR directives on this layer; coverage only, not stencil process approval'};(path/'connector-paste-coverage.json').write_text(json.dumps(d,indent=2)+'\n');print(voltage,d)
