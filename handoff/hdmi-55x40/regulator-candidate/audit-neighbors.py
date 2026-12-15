#!/usr/bin/env python3
import json,hashlib,pathlib,math,argparse
from shapely.geometry import box
from shapely.affinity import rotate
parser=argparse.ArgumentParser();parser.add_argument('native',type=pathlib.Path);args=parser.parse_args();p=args.native;raw=p.read_bytes();b=json.loads(raw);s={r['source_component_id']:r for r in b if r['type']=='source_component'};pc=[r for r in b if r['type']=='pcb_component'];ldo=next(r for r in pc if s[r['source_component_id']]['name']=='U_GPIO_1V8');x,y=ldo['center'].values();target=box(x-1.1,y-1.1,x+1.1,y+1.1)
contracts={'TPS3808G18DBVR':(3.15,3.1),'CL10A106KP8NNNC':(1.75,.95),'CL05A475MP5NRNC':(1.15,.65),'PESD5V0S1UL,315':(1.02,.62),'0402WGF2702TCE':(1.05,.55),'RB751S40T1G':(1.7,.9),'RC0201FR-0733RL':(.66,.36),'0402CG220J500NT':(1.1,.6),'0201WMF4870TEE':(.66,.36),'MS7210':(9.2,9.2)}
rows=[];unknown=[]
for q in pc:
 if q is ldo or q['layer']!=ldo['layer'] or q.get('do_not_place'):continue
 src=s[q['source_component_id']];cx,cy=q['center']['x'],q['center']['y'];foot=rotate(box(cx-q['width']/2,cy-q['height']/2,cx+q['width']/2,cy+q['height']/2),q['rotation'],origin=(cx,cy))
 if target.distance(foot)>2 and math.hypot(cx-x,cy-y)>5:continue
 dims=contracts.get(src.get('manufacturer_part_number'))
 if dims is None:unknown.append(src['name']);continue
 w,h=dims;body=rotate(box(cx-w/2,cy-h/2,cx+w/2,cy+h/2),q['rotation'],origin=(cx,cy));gap=target.distance(body);rows.append(dict(part=src['name'],mpn=src.get('manufacturer_part_number'),maximumBodyMm=dims,gapMm=gap,passed=gap>=.1 and target.intersection(body).area==0))
r=dict(nativeSha256=hashlib.sha256(raw).hexdigest(),ldoConservativeBodyMm=[2.2,2.2],scope='Every same-side placed component within 5mm centre distance or 2mm of the native footprint envelope. Explicit package envelopes, no inference from component footprint dimensions for acceptance.',unresolvedNeighbors=unknown,checks=rows,passed=not unknown and all(x['passed'] for x in rows),manufacturingApproval=False)
pathlib.Path(__file__).with_name('neighbor-body-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(not r['passed'])
