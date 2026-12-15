#!/usr/bin/env python3
"""Exact guarded application producer. DEFAULT DRY RUN; SI owns --output."""
import argparse,pathlib,json,gzip,hashlib,collections,shutil
p=pathlib.Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);ap.add_argument('--expected-input-sha256');ap.add_argument('--output',type=pathlib.Path);a=ap.parse_args()
if a.output:assert a.output.resolve()!=a.native.resolve(),'Refusing overwrite input'
sha=lambda b:hashlib.sha256(b).hexdigest();canonical=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
c=json.loads((p/'contract.json').read_text());proof=json.loads((p/'source-proof.json').read_text());obytes=(p/'ownership-contract.json').read_bytes();assert sha(obytes)==c['ownershipContractSha256'],'Ownership contract hash mismatch';o=json.loads(obytes);intentbytes=(p/'source-intent.circuit.json').read_bytes();fragmentbytes=(p/'combined-95parts.fragment.json').read_bytes()
assert sha(intentbytes)==c['sourceIntentSha256']==proof['sourceIntentSha256'];assert sha(fragmentbytes)==c['combinedFragmentSha256']==proof['combinedFragmentSha256']
assert proof['sourceConsistentForNamedCohortIntegration']and proof['newOwners']==95 and proof['oneTimeCurrentNativeRetireReplaceOwners']==35 and not proof['manufacturingApproval']
assert all(proof['negativeControls'].values())and proof['basisNativeSha256']==c['basisNativeSha256']
assert proof['eightActualEndpointTapsVerifiedNotRouted']and sha((p/'eight-monitor-bindings.json').read_bytes())==proof['eightMonitorBindingsSha256'],'Endpoint binding manifest missing or changed'
b=a.native.read_bytes();b=gzip.decompress(b)if a.native.suffix=='.gz'else b;inputsha=sha(b);assert inputsha==(a.expected_input_sha256 or c['basisNativeSha256']),'Wrong explicit input SHA'
native=json.loads(b);source_rows=[q for q in native if q['type'].startswith('source_')];source_signature=sha(canonical(sorted(source_rows,key=lambda q:(q['type'],str(q.get(q['type']+'_id',''))))))
assert source_signature==c['basisSourceRowsCanonicalSha256'],'Source changed or contract already applied; no force override'
records={(q['type'],q.get(q['type']+'_id')):q for q in native if q['type']+'_id'in q};remove=set()
for owner in o['replaceOrRetireCurrentNativeOwners']:
 for item in owner['ownedRecords']:
  key=item['type'],item['id'];assert key in records and sha(canonical(records[key]))==item['sha256'],('Owned record changed',key)
  if item['type'].startswith('pcb_')or item['type']=='cad_component':assert key not in remove;remove.add(key)
assert len(o['replaceOrRetireCurrentNativeOwners'])==35
physical=[q for q in native if not q['type'].startswith('source_')and(q['type'],q.get(q['type']+'_id'))not in remove]
newphysical=[q for q in json.loads(fragmentbytes)if q['type'].startswith('pcb_')]
out=json.loads(intentbytes)+physical+newphysical
ids=[(q['type'],q[q['type']+'_id'])for q in out if q['type']+'_id'in q];assert len(ids)==len(set(ids)),'Duplicate native IDs'
sources={q['source_component_id']for q in out if q['type']=='source_component'};sourceports={q['source_port_id']for q in out if q['type']=='source_port'};pcs={q['pcb_component_id']for q in out if q['type']=='pcb_component'};pps={q['pcb_port_id']for q in out if q['type']=='pcb_port'};pads={q['pcb_smtpad_id']for q in out if q['type']=='pcb_smtpad'};traces={q['source_trace_id']for q in out if q['type']=='source_trace'}
refs={'source_component_id':sources,'source_port_id':sourceports,'pcb_component_id':pcs,'pcb_port_id':pps,'pcb_smtpad_id':pads,'source_trace_id':traces}
for q in out:
 for field,allowed in refs.items():
  if field in q and q[field]is not None and q['type']+'_id'!=field:assert q[field]in allowed,('Dangling reference',q['type'],field,q[field])
# ALL unchanged physical rows are preserved byte-for-value; no copper cuts or relabels.
for q in native:
 if q['type']in['pcb_trace','pcb_via','pcb_copper_pour','pcb_hole']:assert q in physical
source_names={q['source_component_id']:q['name']for q in native if q['type']=='source_component'};protected={q['pcb_component_id']for q in native if q['type']=='pcb_component'and source_names[q['source_component_id']]in['U1','U_DDR']}
for q in native:
 if q.get('pcb_component_id')in protected:assert q in physical,'Protected CPU/DDR physical row changed'
encoded=json.dumps(out,separators=(',',':')).encode();unplaced=sorted(q['name']for q in out if q['type']=='source_component'and q['source_component_id']not in{z['source_component_id']for z in out if z['type']=='pcb_component'})
if a.output:
 assert a.output.resolve()!=a.native.resolve(),'Refusing overwrite input';assert not a.output.exists(),'Refusing overwrite existing output';assert a.output.parent.is_dir(),'Create separate integration directory first'
 payload=gzip.compress(encoded,compresslevel=6,mtime=0)if a.output.suffix=='.gz'else encoded
 assert shutil.disk_usage(a.output.parent).free-len(payload)>2*1024**3,'2GiB disk guard'
 a.output.write_bytes(payload)
report=dict(kind='EXACT_PRIMARY_POWER_APPLICATION_PRODUCER',inputSha256=inputsha,basisNativeSha256=c['basisNativeSha256'],sourceEquivalentExplicitRebind=inputsha!=c['basisNativeSha256'],allSourceRowsAnd35OwnedRecordsHashBound=True,sourceIntentSha256=c['sourceIntentSha256'],combinedFragmentSha256=c['combinedFragmentSha256'],candidateJsonSha256=sha(encoded),candidateJsonBytes=len(encoded),candidateRecords=len(out),newPhysicalOwners=95,currentNativeOwnersRetiredOnce=35,allOriginalTracesViasPoursHolesPreserved=True,protectedCpuDdrPhysicalRowsPreserved=True,remainingUnplacedCount=len(unplaced),remainingUnplacedNames=unplaced,dryRun=a.output is None,outputWritten=str(a.output)if a.output else None,knownGeometryFailuresNotWaived=True,noNetCopperRelabelOrAutomaticDanglingNetRemoval=True,nativeConnectivityDrcCamAndMountedEvidenceStillRequired=True,manufacturingApproval=False)
report['endpointManifestPhysicalBasisSha256']=c['basisNativeSha256'];report['refreshEndpointCoordinatesBeforeRoutingReboundNative']=inputsha!=c['basisNativeSha256']
print(json.dumps(report,indent=2))
