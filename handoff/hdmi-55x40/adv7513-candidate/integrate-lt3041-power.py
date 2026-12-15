#!/usr/bin/env python3
"""UNEXECUTED historical LT3041 integration draft. Compile-only; not adopted, routed or validated. Latest closeout placement and source contracts require review before use."""
import argparse,collections,copy,gzip,hashlib,importlib.util,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('packet',type=Path);p.add_argument('output',type=Path);p.add_argument('--base-native',type=Path,default=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json'));a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();contract=json.loads((a.packet/'integration-contract.json').read_bytes());fb=(a.packet/'replacement-power.fragment.json').read_bytes();rb=(a.packet/'original-raw-buck.fragment.json').read_bytes();assert sha(fb)==contract['replacementFragmentSha256'];assert sha(rb)==contract['rawRestoreFragmentSha256'];fragments=[json.loads(fb),json.loads(rb)];raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());r=json.loads(raw);sc={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};retire_names=set(contract['retireCompletePreciseBuckCohort']+contract['replaceOldAuxAndLimiterOwnedRecordsByName']);retire_sc={k for k,v in sc.items() if v in retire_names};assert len(retire_sc)==len(retire_names);assert not set(contract['restoreOriginalRawBuckExactlyOnce'])&set(sc.values()),'Raw buck already present; do not duplicate';retire_sp={q['source_port_id'] for q in r if q['type']=='source_port' and q['source_component_id'] in retire_sc};retire_pc={q['pcb_component_id'] for q in r if q['type']=='pcb_component' and q['source_component_id'] in retire_sc};retire_pp={q['pcb_port_id'] for q in r if q['type']=='pcb_port' and q['pcb_component_id'] in retire_pc};retire_st={q['source_trace_id'] for q in r if q['type']=='source_trace' and q.get('connected_source_port_ids') and set(q['connected_source_port_ids'])<=retire_sp};removed=[];out=[]
for q in r:
 kill=q.get('source_component_id') in retire_sc or q.get('pcb_component_id') in retire_pc or q.get('source_port_id') in retire_sp or q.get('pcb_port_id') in retire_pp or q['type']=='source_trace' and q['source_trace_id'] in retire_st
 if q['type']=='pcb_trace':kill|=q.get('source_trace_id') in retire_st or bool(set(q.get('connectsTo',[]))&retire_pp) or any(v.get('start_pcb_port_id') in retire_pp or v.get('end_pcb_port_id') in retire_pp for v in q['route'])
 if kill:removed.append(dict(type=q['type'],id=q.get(q['type']+'_id')));continue
 if q['type']=='source_trace':q['connected_source_port_ids']=[v for v in q.get('connected_source_port_ids',[]) if v not in retire_sp]
 out.append(q)
r=out;net_map={q['name']:q for q in r if q['type']=='source_net'};ids_seen={(q['type'],q.get(q['type']+'_id')) for q in r};added=[]
for f in fragments:
 assert not any(q['type'] in ['pcb_trace','pcb_via','pcb_copper_pour'] for q in f),'Never copy global route copper'
 netids={};keys={}
 for q in f:
  if q['type']=='source_net' and q['name'] in net_map:netids[q['source_net_id']]=net_map[q['name']]['source_net_id'];keys[q['subcircuit_connectivity_map_key']]=net_map[q['name']]['subcircuit_connectivity_map_key']
 for q in f:
  if q['type']=='source_net' and q['source_net_id'] in netids:continue
  q=copy.deepcopy(q)
  if q['type']=='source_net':q.setdefault('member_source_group_ids',[])
  for k,v in list(q.items()):
   if k=='subcircuit_connectivity_map_key':q[k]=keys.get(v,v)
   elif k=='source_net_id':q[k]=netids.get(v,v)
   elif k=='connected_source_net_ids':q[k]=[netids.get(v,v) for v in v]
  key=(q['type'],q.get(q['type']+'_id'));assert key not in ids_seen,('Duplicate record',key);ids_seen.add(key);r.append(q);added.append(q)
  if q['type']=='source_net':net_map[q['name']]=q
# Validate endpoint-owned source/PCB references and one part per authored ref.
scs={q['source_component_id']:q for q in r if q['type']=='source_component'};counts=collections.Counter(q['name'] for q in scs.values());assert all(v==1 for v in counts.values());assert all(counts[n]==1 for n in contract['restoreOriginalRawBuckExactlyOnce']);assert not any(counts[n] for n in contract['retireCompletePreciseBuckCohort']);sps={q['source_port_id']:q for q in r if q['type']=='source_port'};pcs={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'};pps={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};nets={q['source_net_id']:q for q in r if q['type']=='source_net'}
for q in r:
 if q['type']=='source_port':assert q['source_component_id'] in scs
 if q['type']=='pcb_component':assert q['source_component_id'] in scs
 if q['type']=='pcb_port':assert q['source_port_id'] in sps and q['pcb_component_id'] in pcs
 if q['type']=='pcb_smtpad':assert q['pcb_component_id'] in pcs and (not q.get('pcb_port_id') or q['pcb_port_id'] in pps)
 if q['type']=='source_trace':assert set(q.get('connected_source_port_ids',[]))<=sps.keys() and set(q.get('connected_source_net_ids',[]))<=nets.keys()
# Build actual new/moved pad-screen inputs after namespace/net identity rebinding.
labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};pads=[q for q in json.loads((a.directory/'placed-pads.json').read_bytes()) if q['ref'] not in retire_names]
for q in added:
 if q['type']=='pcb_smtpad':
  po=sps[pps[q['pcb_port_id']]['source_port_id']];ref=scs[pcs[q['pcb_component_id']]['source_component_id']]['name'];net=labels.get(po.get('subcircuit_connectivity_map_key'),'NC:'+ref+'.'+po['name']);pads.append(dict(pcbSmtpadId=q['pcb_smtpad_id'],ref=ref,pin=str(po['pin_number']),net=net,layer=q['layer'],x=q['x'],y=q['y'],width=q['width'],height=q['height'],shape=q['shape']))
here=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);d.check(r);original=json.loads(a.base_native.read_bytes());frozen=[q for q in original if q['type'] in ['pcb_board','pcb_hole'] or q['type'] in ['pcb_trace','pcb_via'] and q.get('net_name','').startswith('DDR_') or q['type'] in ['pcb_smtpad','pcb_port'] and q.get('pcb_component_id') in ['pcb_component_0','pcb_component_1','pcb_component_2','pcb_component_3']];lookup={(q['type'],q.get(q['type']+'_id')):q for q in r};assert all(lookup.get((q['type'],q.get(q['type']+'_id')))==q for q in frozen)
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(a.output/'placed-pads.json').write_text(json.dumps(pads,indent=2)+'\n');spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);base=a.base_native.read_bytes();patch=d.create(base,b);assert d.restore(base,patch)==b;(a.output/'candidate.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));receipt=dict(profile=contract['profile'],inputNativeSha256=sha(raw),projectionReferenceNativeSha256=contract['nativeReferenceSha256'],replacementFragmentSha256=sha(fb),rawRestoreFragmentSha256=sha(rb),integrationContractSha256=sha((a.packet/'integration-contract.json').read_bytes()),candidateSha256=sha(b),retiredPreciseParts=contract['retireCompletePreciseBuckCohort'],replacedAuxParts=contract['replaceOldAuxAndLimiterOwnedRecordsByName'],restoredRawParts=contract['restoreOriginalRawBuckExactlyOnce'],removedOwnedRecords=removed,addedRecordCount=len(added),physicalNewMovedPads=len(pads),protectedOriginalObjectsUnchanged=len(frozen),approvedDdrLedgerPassed=True,noCopiedGlobalRoutes=True,newPowerLocallyUnrouted=True,manufacturingPasteOverlayPending=True,powerDCPassed=False,globalConnectivityPassed=False,fullDrcPassed=False,manufacturingHold=True);(a.output/'lt3041-integration-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='removedOwnedRecords'},indent=2))
