#!/usr/bin/env python3
"""Transfer only reviewed single-cap placement; regenerate cuts/routes separately."""
import copy,gzip,hashlib,importlib.util,json
from pathlib import Path
h=lambda b:hashlib.sha256(b).hexdigest();src=Path('/workspace/hdmi-adv-cpu-schmitt-source-v47');trial=Path('/workspace/hdmi-adv-body-route-cpu-v38');out=Path('/workspace/hdmi-adv-cpu-cap-placement-v48');raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert h(raw)=='159e3e53524a98406107c306c79804f008a31b5db4138a5ced94250ebb0528d7';prior=gzip.decompress((trial/'native-floorplan.circuit.json.gz').read_bytes());assert h(prior)=='822d97498a36dc744af91f3f2222b8fd9cd27b0fee159e01c51cdd3dc40ca41e';r=json.loads(raw);before=copy.deepcopy(r);rr=json.loads(prior);s=next(q for q in r if q['type']=='source_component' and q['name']=='C_CPU_COLD');sid=s['source_component_id'];assert s==next(q for q in rr if q['type']=='source_component' and q['source_component_id']==sid);ports=[q for q in r if q['type']=='source_port' and q['source_component_id']==sid];assert ports==[q for q in rr if q['type']=='source_port' and q['source_component_id']==sid];cid=next(q['pcb_component_id'] for q in r if q['type']=='pcb_component' and q['source_component_id']==sid);ident=lambda q:(q['type'],q.get(q['type']+'_id'));projection={ident(q):q for q in rr if q.get('pcb_component_id')==cid};assert len(projection)==19;changed=[]
for i,q in enumerate(r):
 if q.get('pcb_component_id')==cid:r[i]=copy.deepcopy(projection[ident(q)]);changed.append(ident(q))
# Old real conductors remain; remove obsolete terminal-coordinate hints only.
pp={q['pcb_port_id'] for q in r if q['type']=='pcb_port' and q['pcb_component_id']==cid};detached=[]
for q in r:
 if q['type']!='pcb_trace':continue
 fields=[]
 for item in q['route']:
  for k in ['start_pcb_port_id','end_pcb_port_id']:
   if item.get(k) in pp:fields.append(k);item.pop(k)
 if isinstance(q.get('connectsTo'),list):
  beforelist=q['connectsTo'];q['connectsTo']=[v for v in beforelist if v not in pp]
  if q['connectsTo']!=beforelist:fields.append('connectsTo')
 if fields:detached.append(dict(id=q['pcb_trace_id'],fields=fields))
assert [q for q in before if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')]
for typ in ['pcb_via','pcb_copper_pour']:assert [q for q in before if q['type']==typ]==[q for q in r if q['type']==typ]
strip=lambda q:[{k:v for k,v in t.items() if k not in ['start_pcb_port_id','end_pcb_port_id']} for t in q['route']];oldtr={q['pcb_trace_id']:q for q in before if q['type']=='pcb_trace'}
for q in r:
 if q['type']=='pcb_trace':assert q['net_name']==oldtr[q['pcb_trace_id']]['net_name'] and strip(q)==strip(oldtr[q['pcb_trace_id']])
here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r);out.mkdir(exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));placed=[q for q in json.load(open(src/'placed-pads.json')) if q['ref']!='C_CPU_COLD'];placed += [q for q in json.load(open(trial/'placed-pads.json')) if q['ref']=='C_CPU_COLD'];assert len([q for q in placed if q['ref']=='C_CPU_COLD'])==2;(out/'placed-pads.json').write_text(json.dumps(placed,indent=2)+'\n');spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);original=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();patch=m.create(original,b);assert m.restore(original,patch)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(patch),mtime=0));receipt=dict(inputSha256=h(raw),projectionReferenceSha256=h(prior),candidateSha256=h(b),producerSha256=h(Path(__file__).read_bytes()),changedOwnedPhysicalRows=changed,detachedMetadataOnly=detached,allSourceRowsUnchanged=True,allExistingConductorGeometryUnchanged=True,noSiblingPoursOrRoutesImported=True,approvedDdrLedgerPassed=True,capMaxHeightMm=.55,matedClearanceNotPhysicallyQualified=True,routeExtensionsRequired=True,fullNativeElectricalPassed=False,manufacturingHold=True);(out/'cpu-cap-projection-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(h(b))
