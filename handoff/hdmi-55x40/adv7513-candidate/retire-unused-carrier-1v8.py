#!/usr/bin/env python3
"""Held PRIMARY AUX300-3V3 ECO; exact independently reviewed ownership only."""
import argparse,collections,copy,gzip,hashlib,importlib.util,json,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
base=Path('/workspace/hdmi-adv-combined-primary-v35/native-floorplan.circuit.json.gz');raw=gzip.decompress(base.read_bytes());assert sha(raw)=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d'
lp=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/unused-carrier-1v8-review/ledger.json');lb=lp.read_bytes();assert sha(lb)=='be5409c70de92eb4f962bf5832d6088c4526107ff159fb31920266d16e4dee06';l=json.loads(lb);peer=json.load(open('/workspace/hdmi-retirement-peer-closure.json'));assert peer['sourceClosurePassed'] and peer['nativeSha256']==sha(raw)
r=json.loads(raw);before=copy.deepcopy(r);ident=lambda q:(q['type'],q.get(q['type']+'_id'));idx={ident(q):q for q in r};owned=l['ownedNativeRecords']+l['privateNetCopperRecords'];remove={(q['type'],q['id']) for q in owned}
for q in owned:assert sha(canon(idx[(q['type'],q['id'])]))==q['sha256'],q
retired_ports={q['id'] for q in l['ownedNativeRecords'] if q['type']=='source_port'};retired_pcbports={q['id'] for q in l['ownedNativeRecords'] if q['type']=='pcb_port'}
private_keys={q['key'] for q in peer['privateCohorts'].values()};private_nets={q['source_net_id'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key') in private_keys};affected={q['id']:q for q in l['affectedSourceTraces']};changes=[];out=[];removed_traces=set()
for q in r:
 if ident(q) in remove:continue
 if q['type']=='source_net' and q['source_net_id'] in private_nets:continue
 z=copy.deepcopy(q)
 if q['type']=='source_trace' and (q['source_trace_id']=='source_trace_904' or (not q.get('connected_source_port_ids') and set(q.get('connected_source_net_ids',[])) and set(q['connected_source_net_ids'])<=private_nets)):
  assert q['source_trace_id']=='source_trace_904' or not q['connected_source_port_ids'];removed_traces.add(q['source_trace_id']);changes.append(dict(id=q['source_trace_id'],action='remove exhausted private-net interaction; PG3 separately rebound'));continue
 if q['type']=='source_port' and q['source_port_id']=='source_port_1066':assert q==l['portRebind']['old'];z=l['portRebind']['new']
 if q['type']=='source_trace' and q['source_trace_id'] in affected:
  assert sha(canon(q))==affected[q['source_trace_id']]['sha256']
  z['connected_source_port_ids']=[x for x in q.get('connected_source_port_ids',[]) if x not in retired_ports and x!='source_port_1066']
  z['connected_source_net_ids']=[x for x in q.get('connected_source_net_ids',[]) if x not in private_nets]
  if len(z['connected_source_port_ids'])+len(z['connected_source_net_ids'])<2:removed_traces.add(q['source_trace_id']);changes.append(dict(id=q['source_trace_id'],action='remove exhausted interaction'));continue
  z['display_name']='Retained source interaction after PRIMARY3V3 owner retirement';changes.append(dict(id=q['source_trace_id'],action='retain surviving interaction'))
 out.append(z)
# PG3 RESET joins the existing named RUN_PG, not the private old EN network.
run=next(q for q in out if q['type']=='source_net' and q['name']=='RUN_PG');out.append(dict(type='source_trace',source_trace_id='source_trace_primary3v3_pg3_runpg',connected_source_port_ids=['source_port_1066'],connected_source_net_ids=[run['source_net_id']],subcircuit_id='subcircuit_source_group_1',display_name='PRIMARY AUX300-3V3 PG3 RESET to RUN_PG',subcircuit_connectivity_map_key=run['subcircuit_connectivity_map_key']))
# Surviving real global conductors are unchanged. Detach only deleted semantic endpoint hints.
detached=[]
for q in out:
 if q['type']!='pcb_trace':continue
 fields=[]
 if q.get('source_trace_id') in removed_traces:fields.append('source_trace_id');q.pop('source_trace_id')
 if q.get('connection_name') in removed_traces:fields.append('connection_name');q.pop('connection_name')
 if 'connectsTo' in q:q['connectsTo']=[x for x in q['connectsTo'] if x not in retired_pcbports]
 for v in q['route']:
  for k in ['start_pcb_port_id','end_pcb_port_id']:
   if v.get(k) in retired_pcbports:fields.append(k);v.pop(k)
 if fields:detached.append(dict(id=q['pcb_trace_id'],fields=fields))
# No dangling source/physical ownership and no global conductor removal/movement.
sp={q['source_port_id']:q for q in out if q['type']=='source_port'};sn={q['source_net_id'] for q in out if q['type']=='source_net'};sc={q['source_component_id'] for q in out if q['type']=='source_component'};pp={q['pcb_port_id'] for q in out if q['type']=='pcb_port'}
for q in out:
 if q['type']=='source_trace':assert all(x in sp for x in q['connected_source_port_ids']) and all(x in sn for x in q['connected_source_net_ids']),q
 if q['type']=='source_port':assert q['source_component_id'] in sc
 if q['type']=='pcb_port':assert q['source_port_id'] in sp
 if q['type']=='pcb_smtpad' and q.get('pcb_port_id'):assert q['pcb_port_id'] in pp
assert sorted(q['source_port_id'] for q in out if q['type']=='source_port' and q.get('subcircuit_connectivity_map_key')==run['subcircuit_connectivity_map_key'])==sorted(q['id'] for q in l['proposedRunPgEndpoints'])
newidx={ident(q):q for q in out};globalcount=0
for q in before:
 if q['type'] in ['pcb_via','pcb_copper_pour','pcb_trace'] and ident(q) not in remove:
  z=newidx[ident(q)]
  if q['type']=='pcb_trace':
   strip=lambda x:[{k:v for k,v in t.items() if k not in ['start_pcb_port_id','end_pcb_port_id']} for t in x['route']]
   assert strip(q)==strip(z) and q['net_name']==z['net_name']
  else:assert z==q
  globalcount+=1
here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(out)
a.output.mkdir(exist_ok=False,parents=True);b=json.dumps(out,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));placed=json.load(open(base.parent/'placed-pads.json'));(a.output/'placed-pads.json').write_text(json.dumps([q for q in placed if q['ref'] not in l['retireNames']],indent=2)+'\n');spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);original=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();d=m.create(original,b);assert m.restore(original,d)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(d),mtime=0))
receipt=dict(inputSha256=sha(raw),candidateSha256=sha(b),ledgerSha256=sha(lb),producerSha256=sha(Path(__file__).read_bytes()),profile='HELD PRIMARY AUX300-3V3 ONLY',retiredParts=l['retireNames'],retiredPorts=len(retired_ports),privateCopperCounts=l['privateNetCopperTypes'],rebuiltSourceInteractions=changes,retainedGlobalConductorRecords=globalcount,detachedDeletedSemanticHints=detached,runPgEndpointCount=9,noDanglingSourceReferences=True,approvedDdrLedgerPassed=True,pg3ResetRouteStillRequired=True,actualLt3041PowerNotYetAdopted=True,fullNativeElectricalPassed=False,manufacturingHold=True);(a.output/'retirement-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['rebuiltSourceInteractions','detachedDeletedSemanticHints']},indent=2))
