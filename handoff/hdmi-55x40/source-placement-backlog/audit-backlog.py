#!/usr/bin/env python3
"""Exact v35 authored-source placement backlog; no native mutation or gate exemptions."""
import argparse,collections,csv,gzip,hashlib,json,math,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('native_gzip',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw=gzip.decompress(a.native_gzip.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();canon=lambda q:sha(json.dumps(q,sort_keys=True,separators=(',',':')).encode());assert sha(raw)=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';n=json.loads(raw);source_rows=[q for q in n if q['type']=='source_component'];s={q['source_component_id']:q for q in source_rows};assert len(source_rows)==len(s)==291 and len({q['name'] for q in s.values()})==291;pc=collections.defaultdict(list);ports=collections.defaultdict(list);cohorts=collections.defaultdict(list);labels=collections.defaultdict(set)
for q in n:
 if q['type']=='pcb_component':pc[q['source_component_id']].append(q)
 if q['type']=='source_port':
  ports[q['source_component_id']].append(q)
  if q.get('subcircuit_connectivity_map_key'):cohorts[q['subcircuit_connectivity_map_key']].append(q)
 if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key'):labels[q['subcircuit_connectivity_map_key']].add(q['name'])
unplaced={sid:q for sid,q in s.items() if not pc[sid]};assert len(unplaced)==56
proposal_path='handoff/hdmi-55x40/adv-passive-proposal/passive-catalog.proposed.json';pr=(a.repository/proposal_path).read_bytes();proposals={q['ref']:q for q in json.loads(pr)['selections']};candidate_path='handoff/hdmi-55x40/adv7513-candidate/adv7513-isolated-vga.json';cr=(a.repository/candidate_path).read_bytes();intent={q['ref']:q for q in json.loads(cr)['components']};byname={q['name']:sid for sid,q in s.items()};entries=[];keys=set();roles=collections.Counter()
retire_power={'L_ADV_D','L_ADV_A','L_ADV_P','C_ADV_D','C_ADV_A','C_ADV_P'};eco_needed={'R_VIDEO_OE','L_ADV_3'}|{f'C_ISO_A{i}' for i in range(5)}|{f'C_ADV_PIN{i}' for i in [1,11,31,51,12,13,15,19,25]}|{f'C_ISO_B{i}' for i in range(5)}
def role(ref):
 if ref=='R_ADV_REXT':return 'ADV external reference resistor','SI passive placement'
 if ref=='R_ADV_PCLK':return 'Isolated PCLK series damping','SI passive placement / timing review'
 if re.fullmatch(r'L_ADV_[DAP3]',ref):return 'Original LC filter series element','Power topology / PDN'
 if re.fullmatch(r'C_ADV_[DAP3]',ref):return 'Original domain bulk/filter capacitor','Power topology / SI local bypass placement'
 if re.fullmatch(r'C_ADV_PIN\d+',ref):return 'ADV local supply-pin bypass','SI passive placement / power source ECO'
 if ref in ['R_ADV_SDA','R_ADV_SCL']:return 'Host-side I2C pull-up','SI passive placement'
 if ref in ['R_ADV_DDCSDA','R_ADV_DDCSCL']:return 'Connector DDC pull-up','SI passive placement'
 if ref=='R_ADV_HPD':return 'HPD pulldown','SI passive placement'
 if ref=='R_VIDEO_OE':return 'Original shared active-low video-OE pull-up; ECO required','Power PG / SW-HW isolation'
 if re.fullmatch(r'R_ISO_OFF_\d+',ref):return 'Isolated receiver-signal inactive pulldown','SI passive placement'
 if re.fullmatch(r'C_ISO_[AB]\d',ref):return 'AVC local supply bypass','SI passive placement / power source ECO'
 raise ValueError('Unclassified actual source '+ref)
for sid,q in sorted(unplaced.items(),key=lambda kv:kv[1]['name']):
 ref=q['name'];pp=sorted(ports[sid],key=lambda x:x['pin_number']);assert len(pp)==2 and [v['pin_number'] for v in pp]==[1,2];assert q.get('ftype') in ['simple_resistor','simple_capacitor','simple_inductor'];value=q.get({'simple_resistor':'resistance','simple_capacitor':'capacitance','simple_inductor':'inductance'}[q['ftype']]);assert isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value) and value>0;assert ref in proposals and ref in intent;annotation,owner=role(ref);roles[annotation]+=1;terminal=[]
 for port in pp:
  k=port['subcircuit_connectivity_map_key'];assert len(labels[k])==1;kname=next(iter(labels[k]));keys.add(k);peers=cohorts[k];terminal.append(dict(nativePort=port,sourcePortSha256=canon(port),netName=kname,netKey=k,cohortPorts=len(peers),placedPeerPorts=sum(bool(pc[z['source_component_id']]) for z in peers if z['source_component_id']!=sid),unplacedPeerPorts=sum(not pc[z['source_component_id']] for z in peers if z['source_component_id']!=sid)))
 declared=intent[ref]['pins'];assert {str(v['nativePort']['pin_number']):v['netName'] for v in terminal}==declared,ref
 prop=proposals[ref];assert prop['nominalSI']==value,ref
 disposition='Power quiet-star candidate proposes explicit retirement; not applied' if ref in retire_power else 'Required authored hardware lacks native placement'
 if ref=='R_VIDEO_OE':disposition='Old10k shared-OE software/reset hypothesis invalid; proposed reuse as isolated HW pull-up requires exact SW/HW source ECO, not simple placement'
 elif ref=='L_ADV_3':disposition='Remaining original10uH3V3 filter; proposed input rail ECO and independent PDN/topology qualification required'
 held=ref in {'C_ADV_D','C_ADV_A','C_ADV_P','R_VIDEO_OE','L_ADV_D','L_ADV_A','L_ADV_P','L_ADV_3'}
 entries.append(dict(reference=ref,heldFromImmediatePlacementPlanning=held,planningScope='48 R/C eligible only for planning; eight held pending power/OE disposition',source=q,sourceComponentSha256=canon(q),currentPcbComponentCount=0,currentManufacturerPartNumber=q.get('manufacturer_part_number'),nativeNominalSI=value,role=annotation,workstreamOwner=owner,terminals=terminal,originalCandidateRefBound=True,proposedPart=prop,proposedPartCurrentlyNativeAdopted=False,sourceEcoPending=ref in eco_needed,powerRetirementProposed=ref in retire_power,disposition=disposition))
assert all(e['currentManufacturerPartNumber'] is None for e in entries)
# Topology repetitions are diagnostics, not deletion authority; e.g. local bypasses intentionally share rails.
signatures=collections.defaultdict(list)
for sid,q in s.items():
 if len(ports[sid])!=2 or q.get('ftype') not in ['simple_resistor','simple_capacitor','simple_inductor']:continue
 signatures[(q['ftype'],tuple(sorted(x['subcircuit_connectivity_map_key'] for x in ports[sid])))].append(dict(reference=q['name'],sourceComponentId=sid,placed=bool(pc[sid]),nominalSI=q.get('resistance',q.get('capacitance',q.get('inductance')))))
repeated=[dict(kind=t,keys=list(k),netNames=[sorted(labels[z]) for z in k],members=v,automaticDeletionAuthorized=False) for (t,k),v in signatures.items() if len(v)>1 and any(q['sourceComponentId'] in unplaced for q in v)];assert not any(q['kind']=='simple_resistor' for q in repeated)
# Actual authored local-cap names must match the intended ADV pin rail; pin location still needs geometry.
for e in entries:
 ref=e['reference'];match=re.fullmatch(r'C_ADV_PIN(\d+)',ref)
 if match:
  target=next(q for q in ports[byname['U_HDMI_ADV']] if q['pin_number']==int(match[1]));assert target['subcircuit_connectivity_map_key']==e['terminals'][0]['netKey'];e['actualAdvSupplyTargetPortId']=target['source_port_id']
 # TI NMU supply balls are five per side; A1 is unused6OE, not an extra supply pin.
 if re.fullmatch(r'C_ISO_[AB]\d',ref):
  bank=ref[6];i=int(ref[-1]);ball=['B','D','H','L','N'][i]+('4' if bank=='A' else '3');target=next(q for q in ports[byname['U_VIDEO_ISO']] if q['name']==ball);assert target['subcircuit_connectivity_map_key']==e['terminals'][0]['netKey'];e['suggestedLocalSupplyTarget']=dict(ball=ball,sourcePortId=target['source_port_id'],assignmentScope='Placement planning association, not an authored distance or mounted bypass proof')
netcohorts=[]
for k in sorted(keys):
 pp=cohorts[k];netcohorts.append(dict(key=k,names=sorted(labels[k]),cohortPortSetSha256=canon(sorted(pp,key=lambda q:q['source_port_id'])),portCount=len(pp),ports=[] if labels[k]=={'GND'} else [dict(reference=s[z['source_component_id']]['name'],sourcePortId=z['source_port_id'],pin=z['pin_number'],name=z['name'],placed=bool(pc[z['source_component_id']])) for z in pp]))
summary=dict(nativeSha256=sha(raw),checkerSha256=sha(Path(__file__).read_bytes()),sourceComponents=len(s),pcbComponents=sum(map(len,pc.values())),unplaced=56,resistors=sum(q['source']['ftype']=='simple_resistor' for q in entries),capacitors=sum(q['source']['ftype']=='simple_capacitor' for q in entries),inductors=sum(q['source']['ftype']=='simple_inductor' for q in entries),allCurrentUnplacedMpnsMissing=True,immediateRcPlanningSubset=48,heldPlanningSubset=8,duplicateReferenceOrIdFound=False,duplicateTwoTerminalResistorCohortsFound=False,topologicallyRepeatedCapacitorsAreNotDeletionEvidence=True,roles=dict(roles),futureSiSurvivorSubset='Current48 R/C planning plus8held. Conditional future49R/C only after threebulk/threeLretirements AND exactoldOE→HWOEreuse ECO; plus one remaining3V3inductor; excludes entirely new power/PG hardware',proposalInputsSha256={proposal_path:sha(pr),candidate_path:sha(cr)},sourceGraphModified=False,manufacturingApproval=False)
a.output.mkdir(parents=True,exist_ok=True)
for name,data in [('backlog.json',entries),('net-cohorts.json',netcohorts),('repeated-topology.json',repeated),('summary.json',summary)]:(a.output/name).write_text(json.dumps(data,indent=2)+'\n')
with (a.output/'backlog.csv').open('w') as f:
 wr=csv.DictWriter(f,fieldnames=['reference','sourceComponentId','nativeNominalSI','role','owner','pinsAndNets','proposedMpn','heldFromImmediatePlanning','disposition']);wr.writeheader()
 for e in entries:wr.writerow(dict(reference=e['reference'],sourceComponentId=e['source']['source_component_id'],nativeNominalSI=e['nativeNominalSI'],role=e['role'],owner=e['workstreamOwner'],pinsAndNets='; '.join(str(x['nativePort']['pin_number'])+':'+x['netName'] for x in e['terminals']),proposedMpn=e['proposedPart'].get('mpn'),heldFromImmediatePlanning=e['heldFromImmediatePlacementPlanning'],disposition=e['disposition']))
print(json.dumps(summary))
