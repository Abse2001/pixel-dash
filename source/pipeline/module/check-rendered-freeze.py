"""Compare physical lands against the downloaded published 1 mm board, independently of current footprints."""
import json,sys,math
from pathlib import Path
R=Path(__file__).resolve().parent

def geometry(circuit,refs):
 names={q['source_component_id']:q['name'] for q in circuit if q['type']=='source_component'}
 components={q['pcb_component_id']:names.get(q.get('source_component_id')) for q in circuit if q['type']=='pcb_component'}
 result={name:[] for name in refs}
 for q in circuit:
  if q['type']!='pcb_smtpad':continue
  name=components.get(q['pcb_component_id'])
  if name not in result:continue
  if q['shape']=='circle':row=[q['layer'],'circle',q['x'],q['y'],q['radius']]
  else:
   a=math.radians(q.get('ccw_rotation',0));c,s=math.cos(a),math.sin(a)
   corners=sorted((round(q['x']+dx*c-dy*s,9),round(q['y']+dx*s+dy*c,9)) for dx in (-q['width']/2,q['width']/2) for dy in (-q['height']/2,q['height']/2))
   row=[q['layer'],'polygon',*sum((list(v) for v in corners),[])]
  result[name].append([round(v,9) if isinstance(v,(int,float)) else v for v in row])
 return {k:sorted(v) for k,v in result.items()}

if __name__=='__main__':
 lock=json.loads((R/'frozen-inputs/published-pad-lock.json').read_text());path=Path(sys.argv[1]) if len(sys.argv)>1 else R/'dist/module.circuit.json'
 cj=json.loads(path.read_text());actual=geometry(cj,lock['lands'])
 # HDMI board (owner-approved): parts listed in hdmi/parts.py MOVED (the SYSBOOT strap resistors, moved onto their
 # LCD lines in the tab) may change position; they keep their land count. CPU, DDR and the CM4 headers never move.
 sys.path.insert(0,str(R/'hdmi'));from parts import MOVED
 bad=[name for name,lands in lock['lands'].items() if name not in MOVED and actual.get(name)!=lands]
 bad+=[name+' (may not move)' for name in MOVED if name in ('U1','U_DDR','J1','J2')]
 bad+=[name+' (land count changed)' for name in MOVED if name in lock['lands'] and len(actual.get(name,[]))!=len(lock['lands'][name])]
 board=next(q for q in cj if q['type']=='pcb_board')
 # HDMI board: the CM4 55 x 40 mm rectangle plus the approved tab south of J2 (hdmi/parts.py OUTLINE)
 out=board.get('outline')
 if out:
  from shapely.geometry import Polygon,box
  P=Polygon([(p['x'],p['y']) for p in out])
  if not P.buffer(1e-6).contains(box(-27.5,-20,27.5,20)):bad.append('CM4 55 x 40 mm area not inside the outline')
 elif (board['width'],board['height'])!=(55,40):bad.append('board dimensions')
 if (board['num_layers'],board['thickness'])!=(6,1):bad.append('board layers/thickness')
 if bad:
  print('FAIL RENDERED FREEZE: original physical lands changed: '+', '.join(bad));raise SystemExit(1)
 print('PASS RENDERED FREEZE: '+str(sum(len(v) for k,v in actual.items() if k not in MOVED))+' original lands preserved on '+str(len([k for k in actual if k not in MOVED]))+' components, including CPU, DDR and both CM4 headers; moved by design: '+', '.join(sorted(MOVED))+'.')
