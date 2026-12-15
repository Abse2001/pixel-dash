#!/usr/bin/env python3
"""Source-bound PRIMARY AUX300-3V3 retirement ledger; no native writes."""
import json,gzip,hashlib,pathlib,collections,argparse
p=argparse.ArgumentParser();p.add_argument('native');p.add_argument('out');a=p.parse_args();raw=gzip.decompress(pathlib.Path(a.native).read_bytes());sha=hashlib.sha256(raw).hexdigest();assert sha=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';rows=json.loads(raw)
def digest(q):return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def ident(q):return q[q['type']+'_id']
src={q['source_component_id']:q for q in rows if q['type']=='source_component'};refs={q['name']:q for q in src.values()};ports=[q for q in rows if q['type']=='source_port'];byref=collections.defaultdict(dict)
for q in ports:byref[src[q['source_component_id']]['name']][q['pin_number']]=q
netrows={q['subcircuit_connectivity_map_key']:q for q in rows if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};names={k:q['name'] for k,q in netrows.items()}
retire=['U_CM4_1V8','L_CM4_1V8','C_CM4_1V8_IN','C_CM4_1V8_OUT','R_CM4_1V8_FB1','R_CM4_1V8_FB2','R_CM4_EN1V8','C_CM4_EN1V8','U_CM4_PG1','C_CM4_PG1','Q_CARRIER_DISCHARGE','U_CARRIER_DISCHARGE','C_CARRIER_DISCHARGE','R_CARRIER_DUMP','R_DUMP_GATE'];assert all(x in refs for x in retire)
rsc={refs[n]['source_component_id'] for n in retire};rpc={q['pcb_component_id'] for q in rows if q['type']=='pcb_component' and q['source_component_id'] in rsc};rport={q['source_port_id'] for q in ports if q['source_component_id'] in rsc}
def endpoint(q):return dict(ref=src[q['source_component_id']]['name'],pin=q['pin_number'],id=q['source_port_id'],key=q.get('subcircuit_connectivity_map_key'),net=names.get(q.get('subcircuit_connectivity_map_key')),sha256=digest(q))
def onkey(k):return [endpoint(q) for q in ports if q.get('subcircuit_connectivity_map_key')==k]
iso=[]
for n in [77,79,81,83,85,87,88,90]:
 q=byref['J1'][n];key=q['subcircuit_connectivity_map_key'];assert names[key]==f'AUX300_ISOLATED_J1_{n}';assert len(onkey(key))==1;iso.append(endpoint(q))
assert len({q['key'] for q in iso})==8
pg=byref['U_CM4_PG3'][1];runkey=byref['R_PU_RUN_PG'][1]['subcircuit_connectivity_map_key'];assert names[runkey]=='RUN_PG';assert names[pg['subcircuit_connectivity_map_key']]=='CM4_EN1V8';assert names[byref['U_CM4_PG3'][5]['subcircuit_connectivity_map_key']]=='CARRIER_3V3_LIMITED';assert names[byref['U_CM4_PG3'][6]['subcircuit_connectivity_map_key']]=='VDDS_RTC';assert names[byref['U_CM4_PG3'][3]['subcircuit_connectivity_map_key']]=='VDDS_RTC'
private={};coppernames=['CM4_1V8','CM4_FB1','CM4_EN1V8','CM4_DUMP_GATE','CM4_DUMP_DRAIN']
for n in coppernames:
 k=next(k for k,v in names.items() if v==n);eps=onkey(k);survivors=[q for q in eps if q['ref'] not in retire];assert not survivors or n=='CM4_EN1V8' and [(q['ref'],q['pin']) for q in survivors]==[('U_CM4_PG3',1)];private[n]=dict(key=k,endpoints=eps,survivorsBeforeRebind=survivors)
sw=byref['U_CM4_1V8'][3]['subcircuit_connectivity_map_key'];assert sw==byref['L_CM4_1V8'][1]['subcircuit_connectivity_map_key'];assert {(q['ref'],q['pin']) for q in onkey(sw)}=={('U_CM4_1V8',3),('L_CM4_1V8',1)};private['CM4_SW1']=dict(key=sw,endpoints=onkey(sw),sourceNetLabelAbsent=sw not in names,survivorsBeforeRebind=[]);coppernames.append('CM4_SW1')
pgnew=dict(pg,subcircuit_connectivity_map_key=runkey);owned=[];interactions=[];copper=[]
for q in rows:
 t=q['type'];own=(t=='source_component' and ident(q) in rsc) or (q.get('source_component_id') in rsc) or (q.get('pcb_component_id') in rpc)
 if own:owned.append(dict(type=t,id=ident(q),sha256=digest(q)))
 if t=='source_trace' and set(q.get('connected_source_port_ids',[]))&rport:
  old=q['connected_source_port_ids'];surv=[x for x in old if x not in rport];interactions.append(dict(id=ident(q),sha256=digest(q),oldPortIds=old,survivingPortIds=surv,key=q.get('subcircuit_connectivity_map_key'),net=names.get(q.get('subcircuit_connectivity_map_key')),action='Rebuild remaining intent from reviewed port netkeys; never retain dangling sourceport references'))
 if t in ['pcb_trace','pcb_via','pcb_copper_pour'] and q.get('net_name') in coppernames:copper.append(dict(type=t,id=ident(q),net=q['net_name'],sha256=digest(q)))
contracts={n:[endpoint(q) for q in ports if names.get(q.get('subcircuit_connectivity_map_key'))==n] for n in ['RUN_PG','CM4_1V8','CM4_EN1V8']}
pgafter=[q for q in contracts['RUN_PG'] if q['ref'] not in retire]+[endpoint(pgnew)]
assert {q['ref'] for q in contracts['CM4_1V8']}=={'L_CM4_1V8','C_CM4_1V8_OUT','R_CM4_1V8_FB1','U_CM4_PG1','R_CARRIER_DUMP'}
out=dict(scope=__doc__,nativeSha256=sha,scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),profile='PRIMARY AUX300-3V3 only; 200mA external allocation,300mA ceiling; original600mA/1.8Vvariants separate',retireNames=retire,sourceComponents={n:dict(id=refs[n]['source_component_id'],sha256=digest(refs[n]),source=refs[n],ports=[endpoint(q) for q in byref[n].values()]) for n in retire},isolatedHeaderPorts=iso,privateNets=private,portRebind=dict(old=pg,new=pgnew),unchangedPg3Sense=endpoint(byref['U_CM4_PG3'][5]),unchangedPg3Vdd=endpoint(byref['U_CM4_PG3'][6]),beforeContracts=contracts,proposedRunPgEndpoints=pgafter,ownedNativeRecords=owned,ownedNativeTypes=dict(collections.Counter(q['type'] for q in owned)),affectedSourceTraces=interactions,privateNetCopperRecords=copper,privateNetCopperTypes=dict(collections.Counter(q['type'] for q in copper)),cautions=['Ledger only: no source/native/copper deletion or fabrication approval','All15component owners must retire atomically with PG3RSTrebind','No global VIN5/GND/VDDS_RTC/CM4_3V3 copper is owned by this ledger','Affected source_trace rows require sourceintent rebuild, never dangling references','PG3RESET activeLOW now directly joins RUN_PG, removing old unusedPG1 intermediate delay; currentlimiter/brownout/boot sequencing requires fresh review/capture','U_CM4_PG3 SENSE already LIMITED3.3; not a new raw-rail sense assumption','Old integration keepRaw R_CM4_EN1V8/U_CARRIER_DISCHARGE and PG3→PG1sequence contracts must be explicitly superseded','All retained source/net/drill/copper/height/CAM gates must rerun on actual common revision','Eight header source singleton keys do not prove physical copper isolation; actual connectivity and injection tests remain required'],nativeModified=False,retirementApprovedForProfileOnly=False,manufacturingHold=True)
pathlib.Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(retireParts=len(retire),owned=out['ownedNativeTypes'],privateCopper=out['privateNetCopperTypes'],affectedSourceTraces=len(interactions),runBefore=len(contracts['RUN_PG']),runAfter=len(pgafter))))
