#!/usr/bin/env python3
"""Hash-bound engineering disposition only; deliberately never modifies native."""
import json,pathlib,gzip,hashlib,argparse,collections
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);a=ap.parse_args();raw=gzip.decompress(a.native.read_bytes());sha=hashlib.sha256(raw).hexdigest();assert sha=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';n=json.loads(raw)
projection=json.loads((p/'combined-v35-projection.json').read_text());assert projection['nativeSha256']==sha
sc={q['source_component_id']:q['name'] for q in n if q['type']=='source_component'};nets={q['subcircuit_connectivity_map_key']:q['name'] for q in n if q['type']=='source_net'};ports=collections.defaultdict(list)
for q in n:
 if q['type']=='source_port' and q.get('subcircuit_connectivity_map_key') in nets:ports[nets[q['subcircuit_connectivity_map_key']]].append(dict(component=sc[q['source_component_id']],sourcePortId=q['source_port_id']))
eco=json.loads((p/'source-port-eco.json').read_text());retired=set(eco['retireOwnedNames']);rebound={q['sourcePortId'] for q in eco['operations'] if q['newNet']=='ADV_1V8_STAR'}
oldrails={'ADV_DVDD_1V8','ADV_AVDD_1V8','ADV_PLL_1V8'};equivalence={rail:all(q['component'] in retired or q['sourcePortId'] in rebound for q in ports[rail]) for rail in oldrails};assert all(equivalence.values())
orphan={rail:ports[rail] for rail in ['ADV_1V8_RAW','ADV_1V8_FB'] if ports[rail] and all(q['component'] in retired for q in ports[rail])}
index={}
for q in n:
 key=q['type']+'_id'
 if key in q:index[q[key]]=q
rows=[]
for x in projection['findings']:
 foreign=x['foreign'];ident=foreign['ref'].rsplit(':',1)[0] if foreign['type']=='pcb_trace' else foreign['ref'];rec=index[ident];rail=foreign['net']
 if x['net']=='ADV_1V8_STAR' and rail in oldrails and equivalence[rail]:action='EXPLICIT_SOURCE_AND_METAL_STAR_REBIND_MAKES_SAME_NET'
 elif rail in orphan:action='REMOVE_OR_REPLACE_PROVEN_ALL_PORTS_RETIRED_POWER_NET_METAL'
 else:action='REROUTE_RETAINED_NATIVE_METAL_OR_MOVE_NEW_LAND_NO_LOAD_REMOVAL'
 rows.append(dict(newPad=x['pad'],newNet=x['net'],nativeId=ident,nativeNet=rail,recordSha256=hashlib.sha256(json.dumps(rec,sort_keys=True,separators=(',',':')).encode()).hexdigest(),action=action))
via=[]
for x in projection['foreignDrillFindings']:
 v=index[x['via']];rail=v['net_name'];attached=[]
 for t in n:
  if t['type']=='pcb_trace' and t.get('net_name')==rail:
   if any(z.get('route_type')=='wire' and abs(z['x']-v['x'])<1e-6 and abs(z['y']-v['y'])<1e-6 for z in t['route']):attached.append(t['pcb_trace_id'])
 via.append(dict(newPad=x['pad'],nativeViaId=x['via'],nativeNet=rail,xyMm=[v['x'],v['y']],recordSha256=hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest(),action='RETIRE_WITH_OWNED_ORPHAN_POWER_NET' if rail in orphan else 'RELOCATE_RETAINED_VIA_AND_REROUTE_ALL_ATTACHED_TRACES_OR_MOVE_NEW_PAD',attachedTracesRequiringExactEndpointReview=sorted(set(attached)),nativeCopperNotModified=True))
r=dict(kind='V35_COLLISION_DISPOSITION_REQUIRES_INTEGRATOR_ENGINEERING_NOT_PASS',nativeSha256=sha,fragmentSha256=projection['fragmentSha256'],sourceEcoSha256=hashlib.sha256((p/'source-port-eco.json').read_bytes()).hexdigest(),oldDomainAllPortsExplicitlyReboundOrRetired=equivalence,provenRetiredPowerNetSourcePorts=orphan,copperFindings=rows,drillFindings=via,actionCounts=dict(collections.Counter(q['action'] for q in rows)),drillActionCounts=dict(collections.Counter(q['action'] for q in via)),protectedDdrExcludedFromReroute=True,anyActualCopperChanged=False,actualConnectivityAndFullPowerRerunRequiredAfterIntegration=True,manufacturingApproval=False)
(p/'collision-disposition.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'copper':r['actionCounts'],'drill':r['drillActionCounts']},indent=2))
