#!/usr/bin/env python3
import json,pathlib,hashlib,itertools
from shapely.geometry import box,LineString
p=pathlib.Path(__file__).with_name('power-cluster.fragment.json');raw=p.read_bytes();r=json.loads(raw);sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};labels={q['source_net_id']:q['name'] for q in r if q['type']=='source_net'};net={port:labels[q['connected_source_net_ids'][0]] for q in r if q['type']=='source_trace' for port in q['connected_source_port_ids']};objs=[]
for q in r:
 if q['type']=='pcb_smtpad':
  source=pp[q['pcb_port_id']]['source_port_id'];objs.append((q['pcb_smtpad_id'],net.get(source,'DNC'),box(q['x']-q['width']/2,q['y']-q['height']/2,q['x']+q['width']/2,q['y']+q['height']/2),'pad',q['pcb_component_id']))
 if q['type']=='pcb_trace':
  for a,b in zip(q['route'],q['route'][1:]):objs.append((q['pcb_trace_id'],q['net_name'],LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2),'trace',None))
fail=[];minforeign=100
for a,b in itertools.combinations(objs,2):
 if a[1]==b[1] and not (a[3]==b[3]=='pad' and a[4]!=b[4]):continue
 gap=a[2].distance(b[2]);req=.15 if a[3]==b[3]=='pad' else .1 if 'pad' in [a[3],b[3]] else .09
 if a[1]!=b[1]:minforeign=min(minforeign,gap)
 if gap<req-1e-6:fail.append(dict(a=a[0],b=b[0],gapMm=gap,minimumMm=req))
report=dict(fragmentSha256=hashlib.sha256(raw).hexdigest(),failures=fail,passed=not fail,minimumForeignCopperGapMm=minforeign,scope='Internal fragment copper only; not complete-board DRC, population, production test or sourcing approval.',manufacturingReady=False)
p.with_name('local-copper-audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));raise SystemExit(bool(fail))
