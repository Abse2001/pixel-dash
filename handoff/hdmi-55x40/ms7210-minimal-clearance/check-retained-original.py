"""Compare exact original/current native records; no inferred signal qualification."""
import argparse,gzip,hashlib,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest();C=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('candidate',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
def read(p):
 b=p.read_bytes();b=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;return b,json.loads(b)
ob,old=read(a.original);nb,new=read(a.candidate);assert H(ob)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';assert H(nb)=='0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a'
sources={q['source_component_id']:q for q in old if q['type']=='source_component'};names={q['pcb_component_id']:sources[q['source_component_id']]['name']for q in old if q['type']=='pcb_component'}
checks=[]
def same(name,predicate):
 before=[q for q in old if predicate(q)];after=[q for q in new if predicate(q)];ok=before==after;checks.append(dict(check=name,passed=ok,records=len(before),beforeProjectionSha256=H(C(before)),afterProjectionSha256=H(C(after))));assert ok,name
same('Complete logical source ports/traces/nets',lambda q:q['type']in {'source_port','source_trace','source_net'})
same('Board and all actual drill/via records',lambda q:q['type']in {'pcb_board','pcb_hole','pcb_plated_hole','pcb_via'})
same('Processor, DDR, HDMI transmitter and connector physical records',lambda q:names.get(q.get('pcb_component_id'))in {'U1','U_DDR','U_HDMI','J1','J2'})
ddr=lambda n:n.startswith(('DDR_','VREF'))or n=='VDDS_DDR'
same('All explicit DDR/VREF/VDDS_DDR trace/via/pour copper records',lambda q:q['type']in {'pcb_trace','pcb_via','pcb_copper_pour'}and ddr(q.get('net_name','')))
lane_names=sorted({q['net_name']for q in old if q['type']in {'pcb_trace','pcb_via','pcb_copper_pour'}and q.get('net_name','').startswith('HDMI0_')and q['net_name'].endswith(('_P','_N'))})
assert len(lane_names)==8,lane_names
same('All eight explicit HDMI differential conductor copper records',lambda q:q['type']in {'pcb_trace','pcb_via','pcb_copper_pour'}and q.get('net_name')in lane_names)
oldmap={q.get(q['type']+'_id'):q for q in old if q.get(q['type']+'_id')};newmap={q.get(q['type']+'_id'):q for q in new if q.get(q['type']+'_id')}
removed=set(oldmap)-set(newmap);added=set(newmap)-set(oldmap);changed={k for k in oldmap.keys()&newmap.keys()if oldmap[k]!=newmap[k]}
assert removed=={'source_net_57_'+str(i)for i in range(17,22)}
assert added=={'ms_release_runpg_cm4_3v3_local'}|{'ms_release_tie_pcb_smtpad_'+str(i)for i in [1210,1211,1281,1282,1280,1242,779]}
changed_pours={k for k in changed if oldmap[k]['type']=='pcb_copper_pour'};assert changed_pours=={'m_pour_'+str(i)for i in [2979,3034,3228,2950,3243]}
assert not any(oldmap[k]['type']=='pcb_trace'for k in changed)
changed_sources={k for k in changed if oldmap[k]['type']=='source_component'};assert changed_sources=={'source_component_166','source_component_168'}
for k in changed_sources:assert {f for f in set(oldmap[k])|set(newmap[k])if oldmap[k].get(f)!=newmap[k].get(f)}=={'manufacturer_part_number','supplier_part_numbers'}
owners=sorted({names[oldmap[k]['pcb_component_id']]for k in changed if oldmap[k]['type']=='pcb_component'})
assert len(owners)==12 and all(n.startswith(('R_','C_'))for n in owners)
report=dict(scope=__doc__,originalNativeSha256=H(ob),candidateNativeSha256=H(nb),producerSha256=H(Path(__file__).read_bytes()),checks=checks,hdmiDifferentialNetNames=lane_names,changedPassiveOwners=owners,changedSourceIds=sorted(changed_sources),changedPourIds=sorted(changed_pours),removedTraceIds=sorted(removed),addedTraceIds=sorted(added),allAssertionsPassed=True,legacyRenderedFreezePassed=False,physicalSignalQualificationPassed=False,manufacturingApproval=False)
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(passed=True,retainedChecks=len(checks),hdmiDifferentialNetNames=lane_names,changedPassiveOwners=owners)))
