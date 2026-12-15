#!/usr/bin/env python3
"""Inventory overlapping actual exported paste apertures, without treating same-net joins as process approval."""
import argparse,hashlib,json
from pathlib import Path
from gerbonara.rs274x import GerberFile
from shapely.geometry import box,Polygon
p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('artwork',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw=a.input.read_bytes();rows=json.loads(raw);pads={q['pcb_smtpad_id']:q for q in rows if q['type']=='pcb_smtpad'};ports={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'};sp={q['source_port_id']:q for q in rows if q['type']=='source_port'};source={q['source_component_id']:q['name'] for q in rows if q['type']=='source_component'};names={q['pcb_component_id']:source[q['source_component_id']] for q in rows if q['type']=='pcb_component'};mapped=[];inputs={};errors=[]
def sha(b):return hashlib.sha256(b).hexdigest()
for side,label in [('top','F'),('bottom','B')]:
 f=a.artwork/(label+'_Paste.gbr');inputs[f.name]=sha(f.read_bytes());objects=GerberFile.open(f).objects;actual=[]
 for o in objects:
  if type(o).__name__=='Flash':g=box(o.x-o.aperture.w/2,o.y-o.aperture.h/2,o.x+o.aperture.w/2,o.y+o.aperture.h/2)
  elif type(o).__name__=='Region' and all(x is None for x in o.arc_centers):g=Polygon(o.outline)
  else:raise ValueError('Unreviewed paste primitive')
  actual.append(g)
 for q in rows:
  if q['type']!='pcb_solder_paste' or q['layer']!=side:continue
  expected=box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2) if q['shape']=='rect' else Polygon([(v['x'],v['y']) for v in q['points']]);matches=[g for g in actual if g.hausdorff_distance(expected)<2e-6 and abs(g.area-expected.area)<2e-5];assert len(matches)==1,'Paste-owner association ambiguous';g=matches[0];actual.remove(g);pad=pads[q['pcb_smtpad_id']];net=sp[ports[pad['pcb_port_id']]['source_port_id']].get('subcircuit_connectivity_map_key','NC:'+pad['pcb_port_id']);mapped.append((side,q,names[q['pcb_component_id']],net,g))
 assert not actual
hits=[]
for i,(side,q,name,net,g) in enumerate(mapped):
 for side2,q2,name2,net2,g2 in mapped[i+1:]:
  if side!=side2:continue
  area=g.intersection(g2).area
  if area<=1e-8:continue
  item={'side':side,'apertures':[q['pcb_solder_paste_id'],q2['pcb_solder_paste_id']],'components':[name,name2],'sourceConnectivityKeys':[net,net2],'overlapAreaMm2':area,'sameNet':net==net2};hits.append(item)
  if net!=net2:errors.append(item)
r={'inputSha256':sha(raw),'checkerSha256':sha(Path(__file__).read_bytes()),'actualPasteGerberSha256':inputs,'actualAperturesMapped':len(mapped),'overlapPairs':hits,'foreignNetOverlapCount':len(errors),'allOverlapsClassifiedSameNet':not errors,'stencilDepositionQualified':False,'overlapOrWickingProcessHold':bool(hits),'manufacturingApproval':False};a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'apertures':len(mapped),'overlapPairs':len(hits),'foreignNetOverlaps':len(errors),'processQualified':False}));raise SystemExit(bool(errors))
