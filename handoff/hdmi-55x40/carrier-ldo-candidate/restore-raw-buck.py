#!/usr/bin/env python3
"""Extract original raw3.3buck owned geometry/source, never original global routes."""
import argparse,gzip,hashlib,json,pathlib,copy
p=argparse.ArgumentParser();p.add_argument('original',type=pathlib.Path);a=p.parse_args();raw=a.original.read_bytes();raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw;sha=hashlib.sha256(raw).hexdigest();assert sha=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';n=json.loads(raw);here=pathlib.Path(__file__).parent
names={'U_CM4_3V3','L_CM4_3V3','C_CM4_3V3_IN','C_CM4_3V3_OUT','R_CM4_3V3_FB1','R_CM4_3V3_FB2'};sc={q['source_component_id']:q for q in n if q['type']=='source_component' and q['name'] in names};assert len(sc)==6
pc={q['pcb_component_id']:q for q in n if q['type']=='pcb_component' and q['source_component_id'] in sc};sp={q['source_port_id']:q for q in n if q['type']=='source_port' and q['source_component_id'] in sc};pp={q['pcb_port_id']:q for q in n if q['type']=='pcb_port' and q['source_port_id'] in sp}
selected=[copy.deepcopy(q) for q in n if (q['type']=='source_component' and q.get('source_component_id') in sc) or (q['type']=='source_port' and q.get('source_port_id') in sp) or q.get('pcb_component_id') in pc or (q['type']=='pcb_port' and q.get('pcb_port_id') in pp)]
labels={q['subcircuit_connectivity_map_key']:q['name'] for q in n if q['type']=='source_net' and 'subcircuit_connectivity_map_key' in q};traces=[q for q in n if q['type']=='source_trace'];portnets={}
for q in n:
 if q['type']=='pcb_trace' and q.get('subcircuit_connectivity_map_key'):
  k=q['subcircuit_connectivity_map_key'];v=q['net_name']
  assert k not in labels or labels[k]==v,(k,labels.get(k),v)
  labels[k]=v

planpath=here.parents[2]/'source/pipeline/module/plan.json'
planraw=planpath.read_bytes();authored=json.loads(planraw);authoredparts={q['name']:q for q in authored['parts'] if q['name'] in names};assert len(authoredparts)==6
sourcefallback=[]
for ident,q in sp.items():
 keys={t['subcircuit_connectivity_map_key'] for t in traces if ident in t.get('connected_source_port_ids',[]) and 'subcircuit_connectivity_map_key' in t}
 if q.get('subcircuit_connectivity_map_key'):keys.add(q['subcircuit_connectivity_map_key'])
 assert len(keys)==1,(ident,keys)
 key=next(iter(keys));component=sc[q['source_component_id']]['name'];expected=authoredparts[component]['nets']['pin'+str(q['pin_number'])]
 if key in labels:assert labels[key]==expected,(component,q['pin_number'],labels[key],expected)
 else:sourcefallback.append(dict(port=ident,component=component,pin=q['pin_number'],nativeConnectivityKey=key,authoredNet=expected))
 portnets[ident]=expected
netids={v:'source_net_auxraw_'+v for v in set(portnets.values())}
ids={q[q['type']+'_id']:'auxraw_'+q[q['type']+'_id'] for q in selected if q['type']+'_id' in q}
corrections=[]
for q in selected:
 if q['type']=='source_component' and q['name']=='L_CM4_3V3':
  before=copy.deepcopy(q);q['ftype']='simple_inductor';q['inductance']=2.2e-6
  if q!=before:corrections.append(dict(name=q['name'],before=before,after=copy.deepcopy(q),basis='ExactMFRLQM2HPN2R2MG0L denotes2.2uH; componentgeometryunchanged'))
 if q['type']=='source_port':q['subcircuit_connectivity_map_key']='auxraw_'+portnets[q['source_port_id']]
 for k,v in list(q.items()):
  if isinstance(v,str) and v in ids:q[k]=ids[v]
for name,ident in netids.items():selected.append(dict(type='source_net',source_net_id=ident,name=name,subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key='auxraw_'+name))
for port,name in portnets.items():selected.append(dict(type='source_trace',source_trace_id='source_trace_auxraw_'+port,connected_source_port_ids=[ids[port]],connected_source_net_ids=[netids[name]],subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key='auxraw_'+name))
assert not any(q['type'] in ['pcb_trace','pcb_via','pcb_copper_pour'] for q in selected),'No globalcopper restoration allowed'
out=json.dumps(selected,separators=(',',':')).encode();(here/'original-raw-buck.fragment.json').write_bytes(out);receipt=dict(originalNativeSha256=sha,fragmentSha256=hashlib.sha256(out).hexdigest(),restoredComponentNames=sorted(names),recordCount=len(selected),componentSourceCorrections=corrections,authoredPlanSha256=hashlib.sha256(planraw).hexdigest(),unlabeledNativeKeyBindingsFromAuthoredSource=sourcefallback,globalRoutesViasPoursCopied=False,newIdsNamespaced=True,allExistingGlobalNetsRequireRebindingByReviewedIntegration=True,manufacturingApproval=False)
(here/'authored-raw-source-contract.json').write_text(json.dumps(authoredparts,indent=2)+'\n');(here/'original-raw-buck.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
