#!/usr/bin/env python3
import json,pathlib,hashlib,argparse
from shapely.geometry import box
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('--fragment',type=pathlib.Path);ap.add_argument('--out',type=pathlib.Path);args=ap.parse_args();raw=(args.fragment or p/'pg-application.fragment.json').read_bytes();n=json.loads(raw);ports={q['source_port_id']:q for q in n if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in n if q['type']=='pcb_port'}
net=lambda q:ports[pp[q['pcb_port_id']]['source_port_id']].get('subcircuit_connectivity_map_key','NC:'+q['pcb_port_id'])
rect=lambda q:box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2)
pads=[q for q in n if q['type']=='pcb_smtpad'];pcs=[q for q in n if q['type']=='pcb_component'];bad=[];mind=999;minb=999;joins=[]
for i,a in enumerate(pads):
 for b in pads[i+1:]:
  if a['layer']!=b['layer'] or a['pcb_port_id']==b['pcb_port_id']:continue
  gap=rect(a).distance(rect(b))
  if net(a)==net(b):
   if gap==0:joins.append([a['pcb_smtpad_id'],b['pcb_smtpad_id'],net(a)])
   continue
  mind=min(mind,gap)
  if gap<.125-1e-9:bad.append(dict(type='differentNetPadGap',a=a['pcb_smtpad_id'],b=b['pcb_smtpad_id'],gapMm=gap))
for i,a in enumerate(pcs):
 for b in pcs[i+1:]:
  if a['layer']!=b['layer']:continue
  aa=dict(x=a['center']['x'],y=a['center']['y'],width=a['width'],height=a['height']);bb=dict(x=b['center']['x'],y=b['center']['y'],width=b['width'],height=b['height']);gap=rect(aa).distance(rect(bb));minb=min(minb,gap)
  if gap<.125-1e-9:bad.append(dict(type='sameSideBodyGap',a=a['pcb_component_id'],b=b['pcb_component_id'],gapMm=gap))
r=dict(fragmentSha256=hashlib.sha256(raw).hexdigest(),componentCount=len(pcs),padRectangleCount=len(pads),minimumDifferentNetPadGapMm=mind,minimumBodyGapMm=minb,intentionalSameNetJoinedLands=joins,failures=bad,scope='Fragmentonly; no fullnative/copper/DDR/drill/height/thermalqualification',manufacturingReady=False)
(args.out or p/'pg-application.local-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));raise SystemExit(bool(bad))
