#!/usr/bin/env python3
"""Translate reviewed limiter cohort out of actual DDR collisions; no source/pin-map changes."""
import argparse,gzip,hashlib,importlib.util,json,shutil,copy
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);p.add_argument('--center',nargs=2,type=float,default=[13.8,-10.7]);p.add_argument('--unroute-carrier-power',action='store_true');p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());r=json.loads(raw);sha=lambda b:hashlib.sha256(b).hexdigest();ids={'pcb_component_aux300_'+x for x in ['U_CARRIER_LIMIT','R_CARRIER_ILIM','C_CARRIER_LIMIT_IN']};origin=next(q['center'] for q in r if q['type']=='pcb_component' and q['pcb_component_id']=='pcb_component_aux300_U_CARRIER_LIMIT');dx,dy=a.center[0]-origin['x'],a.center[1]-origin['y'];changed=[];old=copy.deepcopy(r)
for q in r:
 if q.get('pcb_component_id') not in ids:continue
 changed.append(dict(type=q['type'],id=q.get(q['type']+'_id')))
 for k in ['center','footprint_origin','position']:
  if isinstance(q.get(k),dict) and 'x' in q[k]:q[k]['x']+=dx;q[k]['y']+=dy
 if 'x' in q and 'y' in q:q['x']+=dx;q['y']+=dy
 if q.get('shape')=='polygon':
  for v in q['points']:v['x']+=dx;v['y']+=dy
assert all(a==b for a,b in zip(old,r) if a.get('pcb_component_id') not in ids)
removed_routes=[q for q in r if a.unroute_carrier_power and q['type']=='pcb_trace' and q['pcb_trace_id'] in ['pcb_trace_adv_carrier_i2c_1','pcb_trace_adv_carrier_i2c_8']];r=[q for q in r if q not in removed_routes]
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));pads=json.loads((a.directory/'placed-pads.json').read_bytes())
for q in pads:
 if q['ref'] in ['U_CARRIER_LIMIT','R_CARRIER_ILIM','C_CARRIER_LIMIT_IN']:q['x']+=dx;q['y']+=dy
(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);base=a.base_native.read_bytes();patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));receipt=dict(inputSha256=sha(raw),candidateSha256=sha(b),translationMm=[dx,dy],newCenters={q['pcb_component_id']:q['center'] for q in r if q['type']=='pcb_component' and q['pcb_component_id'] in ids},unroutedCarrierPowerTraceIds=[q['pcb_trace_id'] for q in removed_routes],changedRecords=changed,otherRecordsSourceAndPinMapsUnchanged=True,manufacturingHold=True);(a.output/'limiter-move-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='changedRecords'},indent=2))
