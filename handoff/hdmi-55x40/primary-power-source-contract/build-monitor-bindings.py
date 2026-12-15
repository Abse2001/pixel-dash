#!/usr/bin/env python3
"""Actual v50 endpoint bindings; physical remote-sense wiring remains held."""
import pathlib,json,gzip,hashlib,collections,argparse
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);a=ap.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();canonical=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
b=gzip.decompress(a.native.read_bytes());c=json.loads((p/'contract.json').read_text());assert sha(b)==c['basisNativeSha256'];native=json.loads(b);intent=json.loads((p/'source-intent.circuit.json').read_text());combined=json.loads((p/'combined-95parts.fragment.json').read_text());ballbytes=(p/'cpu-zcz-balls.json').read_bytes();assert sha(ballbytes)=='8fba9c80e852589cbac01452f42641aa9ddf3453cca70e5e6f12721e46897676';balls=json.loads(ballbytes);assert balls['N5']=='VDDSHV6'
ns={q['source_component_id']:q for q in native if q['type']=='source_component'};ss={q['source_component_id']:q for q in intent if q['type']=='source_component'};ports={q['source_port_id']:q for q in intent if q['type']=='source_port'};original={q['source_port_id']:q for q in native if q['type']=='source_port'};labels={q['subcircuit_connectivity_map_key']:q['name']for q in intent if q['type']=='source_net'}
lookup={(ss[q['source_component_id']]['name'],q['name']):q for q in ports.values()};oldhints=json.loads((p/'inputs/quiet-source-eco.json').read_text())['eightActualMonitorBindings']
def pin(component,name):
 hits=[q for q in ports.values()if ss[q['source_component_id']]['name']==component and(str(q['pin_number'])==str(name)or q['name']==str(name)or str(name)in q.get('port_hints',[]))];assert len(hits)==1,(component,name);return hits[0]
def endpoint(q):
 source=original.get(q['source_port_id']);physical=native if source is not None else combined;pp=[z for z in physical if z['type']=='pcb_port'and z.get('source_port_id')==q['source_port_id']];assert pp
 pads=[z for z in physical if z['type']=='pcb_smtpad'and z.get('pcb_port_id')in{u['pcb_port_id']for u in pp}];assert pads
 return dict(component=ss[q['source_component_id']]['name'],sourcePortId=q['source_port_id'],authoredPinName=q['name'],nativeNumericPin=q['pin_number'],intendedNet=labels[q['subcircuit_connectivity_map_key']],actualNativeSourcePortSha256=sha(canonical(source))if source else None,intendedSourcePortSha256=sha(canonical(q)),physicalBasis='actual_v50'if source else 'proposed95_uninstalled',pcbPorts=[dict(id=z['pcb_port_id'],sha256=sha(canonical(z)),x=z['x'],y=z['y'],layers=z['layers'])for z in pp],smtPads=[dict(id=z['pcb_smtpad_id'],sha256=sha(canonical(z)),geometry={k:z[k]for k in['x','y','width','height','radius','shape','layer','ccw_rotation','corner_radius']if k in z})for z in pads])
gpio=pin('U1','N5');assert labels[gpio['subcircuit_connectivity_map_key']]=='GPIO_IO'
channel_rules={'A.V1_GPIO':('U_VIDEO_PG_A','V1','GPIO_IO',None),'A.V2_RAW_VCCA':('U_VIDEO_PG_A','V2','CM4_3V3',None),'A.V3_ADV_DVDD':('U_VIDEO_PG_A','V3','ADV_1V8_STAR','R_VIDEO_SENSE_D_UP'),'A.V4_ADV_AVDD':('U_VIDEO_PG_A','V4','ADV_1V8_STAR','R_VIDEO_SENSE_A_UP'),'B.V1_ADV_PLL':('U_VIDEO_PG_B','V1','ADV_1V8_STAR','R_VIDEO_SENSE_P_UP'),'B.V2_VIN':('U_VIDEO_PG_B','V2','VIN_5V',None),'B.V3_ADV_3V3':('U_VIDEO_PG_B','V3','ADV_3V3','R_VIDEO_SENSE_ADV3_UP'),'B.V4_WEST_AVC_VCCB':('U_VIDEO_PG_B','V4','ADV_1V8_STAR','R_VIDEO_SENSE_B_UP')}
bindings={}
for channel,(chip,signal,expected,divider)in channel_rules.items():
 monitor=pin(chip,signal);monitor_net=labels[monitor['subcircuit_connectivity_map_key']]
 if channel=='A.V1_GPIO':points=[gpio];chosen=gpio
 elif channel=='B.V2_VIN':points=[pin('U_LS',1)];chosen=pin(chip,'VCC')
 else:
  points=[ports[q['sourcePortId']]for q in oldhints[channel]]
  chosen=next(q for q in points if q['name']=='51')if channel=='A.V3_ADV_DVDD'else points[0]
 assert all(labels[q['subcircuit_connectivity_map_key']]==expected for q in points),(channel,expected)
 div=None
 if divider:
  up=pin(divider,1);down=pin(divider,2);assert labels[up['subcircuit_connectivity_map_key']]==expected and labels[down['subcircuit_connectivity_map_key']]==monitor_net
  div=dict(component=divider,remoteRailPort=endpoint(up),monitorNodeSourcePortId=down['source_port_id'])
 else:assert monitor_net==expected
 bindings[channel]=dict(monitorComponent=chip,monitorSignal=signal,monitorInputSourcePortId=monitor['source_port_id'],monitorInputIntendedNet=monitor_net,monitorInputSha256=sha(canonical(monitor)),intendedEndpointNet=expected,requiredPhysicalTapSourcePortId=chosen['source_port_id'],requiredPhysicalTap=endpoint(chosen),allSupplyPointsToVerify=[endpoint(q)for q in points],divider=div,kelvinRoutingImplemented=False,allGroupEndpointDcAndCaptureValidationRequired=True)
 bindings[channel]['actualNativeSupplyAnchors']=[endpoint(q)for q in points]
 if channel=='B.V2_VIN':bindings[channel]['routeFromActualVinAnchorToProposedMonitorVccAndSenseRequired']=True
hv6=[]
for ball in sorted(k for k,v in balls.items()if v=='VDDSHV6'):
 q=pin('U1',ball);assert labels[q['subcircuit_connectivity_map_key']]=='GPIO_IO';hv6.append(endpoint(q))
assert len(hv6)==9 and len(bindings)==8
assert ports['source_port_305']['name']=='V17'and labels[ports['source_port_305']['subcircuit_connectivity_map_key']]=='SW_ADV_VIDEO_OE_N'
out=dict(kind='EIGHT_REAL_POWER_ENDPOINT_BINDINGS_NOT_ROUTING_EVIDENCE',basisNativeSha256=c['basisNativeSha256'],sourceIntentSha256=sha((p/'source-intent.circuit.json').read_bytes()),combinedFragmentSha256=c['combinedFragmentSha256'],cpuZczBallMapSha256=sha((p/'cpu-zcz-balls.json').read_bytes()),cpuBallMapPrimary='TIAM335xSPRS717LZCZpowerpinmap;N5actualVDDSHV6supply',historicalV17GpioTapHintRejected=True,oldV17IsSoftwareControlNotPower=True,gpioMonitorNowActualCpuHv6N5=True,allNineCpuHv6SupplyPoints=hv6,bindings=bindings,requiredGpioSelectorToCpuTapDropMaximumV=.008,dropIsEngineeringAcceptanceNotFreshDcProof=True,sameStarNetDoesNotProveFourRemoteEndpointRoutes=True,actualMountedReceiverPin51EvidenceStillMissing=True,physicalRoutingImplemented=False,manufacturingApproval=False)
(p/'eight-monitor-bindings.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(channels=len(bindings),hv6SupplyPoints=len(hv6),gpioTap=gpio['source_port_id'],dvddTap=bindings['A.V3_ADV_DVDD']['requiredPhysicalTapSourcePortId'],physicalRoutingImplemented=False)))
