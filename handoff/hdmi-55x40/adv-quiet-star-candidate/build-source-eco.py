#!/usr/bin/env python3
"""Review-only source delta pinned to v35; no source/copper writes to native."""
import pathlib,json,gzip,hashlib,argparse
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);a=ap.parse_args();raw=a.native.read_bytes();raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw;sha=hashlib.sha256(raw).hexdigest();assert sha=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d'
n=json.loads(raw);sc={q['source_component_id']:q for q in n if q['type']=='source_component'};ports={(sc[q['source_component_id']]['name'],q['name']):q for q in n if q['type']=='source_port'};labels={q['subcircuit_connectivity_map_key']:q['name'] for q in n if q['type']=='source_net'}
old=json.loads((p.parent/'adv-pg-candidate/source-netlist-contract.json').read_text());old['basisNativeSha256']=sha;old['parts']['U_VIDEO_SW']['mpn']='SN74AUP1G07DCKR';old['parts']['U_VIDEO_PG_B']['pins']['13']='VIDEO_SENSE_B'
for suffix,value,mpn,n1,n2 in [('UP',18500,'TNPU060318K5HWEA00','ADV_1V8_STAR','VIDEO_SENSE_B'),('DN',7500,'TNPU06037K50HWEA00','VIDEO_SENSE_B','GND')]:old['parts']['R_VIDEO_SENSE_B_'+suffix]=dict(mpn=mpn,ohm=value,pins={'1':n1,'2':n2})
for tag in ['D','A','P']:
 old['parts']['R_VIDEO_SENSE_'+tag+'_UP'].update(mpn='TNPU060318K5HWEA00',ohm=18500)
 old['parts']['R_VIDEO_SENSE_'+tag+'_UP'].pop('manufacturerOrderDescription',None)
for part in old['parts'].values():
 for pin,net in part['pins'].items():
  if net in ['ADV_DVDD_1V8','ADV_AVDD_1V8','ADV_PLL_1V8']:part['pins'][pin]='ADV_1V8_STAR'
old['hostOdQualificationContract']='aup-host-contract.json'
old.update(kind='QUIET_STAR_PG_EIGHT_CHANNEL_SOURCE_NOT_NATIVE_ADOPTED',retainAllDataSignalsAndBsideRails=False,dataSignalsUnchanged=True,bSideSupplyPortsNowExplicitCommonStar=True,previousSharedRailNameNotRetainedByBlindAlias=True,monitorChannel8UsedForActualWestVccb=True,monitorRAW3SenseMustTapWestVccaB4=True,quietStarFragmentSha256=hashlib.sha256((p/'quiet-star.fragment.json').read_bytes()).hexdigest())
old['existingR_VIDEO_OE'].update(mpn='TNPW040210K0BEED',sourceMpnReviewed=True,stillRequiresActualOwnedPadPlacement=True,proposedTopCenterMm=[-21,-10],manufacturerLandMm=dict(padSize=[.55,.60],centersX=[-.475,.475]))
(p/'source-netlist-contract.json').write_text(json.dumps(old,indent=2)+'\n')
ops=[]
def edit(comp,pin,expected,new):
 q=ports[(comp,pin)];net=labels[q['subcircuit_connectivity_map_key']];assert net==expected,(comp,pin,net,expected)
 ops.append(dict(component=comp,pin=pin,sourcePortId=q['source_port_id'],expectedOldSourcePortSha256=hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest(),expectedOldNet=expected,newNet=new))
for pin in ['B4','D4','H4','L4','N4','A1','P1','P2','P3','P4','P5','P6']:edit('U_VIDEO_ISO',pin,'GPIO_IO','CM4_3V3')
for i in range(5):edit('C_ISO_A'+str(i),'1','GPIO_IO','CM4_3V3')
edit('R_VIDEO_OE','1','GPIO_IO','CM4_3V3');edit('U1','V17','ADV_VIDEO_OE_N','SW_ADV_VIDEO_OE_N')
for pin in ['A2','A3','A4','A5','A6']:edit('U_VIDEO_ISO',pin,'ADV_VIDEO_OE_N','HW_ADV_VIDEO_OE_N')
edit('R_VIDEO_OE','2','ADV_VIDEO_OE_N','HW_ADV_VIDEO_OE_N');edit('L_ADV_3','1','VDD_3V3','CARRIER_LDO_3V3')
retired=set(json.loads((p/'retire-names.json').read_text()));oldrails={'ADV_DVDD_1V8','ADV_AVDD_1V8','ADV_PLL_1V8'}
for (name,pin),q in sorted(ports.items()):
 if name not in retired and labels.get(q.get('subcircuit_connectivity_map_key')) in oldrails:edit(name,pin,labels[q['subcircuit_connectivity_map_key']],'ADV_1V8_STAR')
assert len({q['sourcePortId'] for q in ops})==len(ops)
def endpoint(name,pins):
 out=[]
 for pin in pins:
  q=ports[(name,pin)];pp=next(t for t in n if t['type']=='pcb_port' and t.get('source_port_id')==q['source_port_id']);pads=[{k:t[k] for k in ['x','y','width','height','layer'] if k in t} for t in n if t['type']=='pcb_smtpad' and t.get('pcb_port_id')==pp['pcb_port_id']];assert pads
  out.append(dict(sourcePortId=q['source_port_id'],component=name,pin=pin,padRectangles=pads))
 return out
bindings={'A.V1_GPIO':endpoint('U1',['V17']),'A.V2_RAW_VCCA':endpoint('U_VIDEO_ISO',['B4','D4','H4','L4','N4']),'A.V3_ADV_DVDD':endpoint('U_HDMI_ADV',['1','11','31','51']),'A.V4_ADV_AVDD':endpoint('U_HDMI_ADV',['15','19','25']),'B.V1_ADV_PLL':endpoint('U_HDMI_ADV',['12','13']),'B.V2_VIN':{'sourceNet':'VIN_5V','physicalTapRequiredAtMonitorVcc':True},'B.V3_ADV_3V3':endpoint('U_HDMI_ADV',['29']),'B.V4_WEST_AVC_VCCB':endpoint('U_VIDEO_ISO',['B3','D3','H3','L3','N3'])}
# Nineexisting100nF1.8bypassesgetanexactqualifiedsourcepart,notborrowedstockcodes.
mpnops=[]
for pin in [1,11,31,51,12,13,15,19,25]:
 name='C_ADV_PIN'+str(pin);q=next(q for q in sc.values() if q['name']==name);assert q['capacitance']==100e-9 and not q.get('manufacturer_part_number');mpnops.append(dict(component=name,sourceComponentId=q['source_component_id'],oldSourceSha256=hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest(),newMpn='CL05B104KO5NNNC',clearSupplierPartNumbersUntilExactMpnStockVerified=True,capacitanceUnchangedFarad=100e-9,existingPadsCurrentlyRequirePlacementAndRouting=True,maximumPowerPinToBypassLoopRequiredMm=1.5))
roe=next(q for q in sc.values() if q['name']=='R_VIDEO_OE');assert roe['resistance']==10000 and not roe.get('manufacturer_part_number')
roe_mpn=dict(component='R_VIDEO_OE',sourceComponentId=roe['source_component_id'],oldSourceSha256=hashlib.sha256(json.dumps(roe,sort_keys=True,separators=(',',':')).encode()).hexdigest(),newMpn='TNPW040210K0BEED',clearSupplierPartNumbersUntilExactMpnStockVerified=True,resistanceUnchangedOhm=10000,role='RetainedRAWtoHWOEpullup,notSWresetpullup',sourceRecordReplacedByIdNotDuplicated=True,actualPlacementStillRequired=True)
r=dict(existingHardwarePullupSourceMpnOperation=roe_mpn,kind='V35_QUIET_STAR_REVIEW_ONLY_SOURCE_ECO',basisNativeSha256=sha,quietStarFragmentSha256=hashlib.sha256((p/'quiet-star.fragment.json').read_bytes()).hexdigest(),operations=ops,retireOwnedNames=sorted(retired),existingBypassSourceMpnOperations=mpnops,eightActualMonitorBindings=bindings,sameStarNetHasFourDistinctPhysicalMonitoredEndpoints=True,starNetMustIncludeAllMappedRetainedPortsAndCorrespondingMetal=True,pin51RequiredInDvddMonitorEndpointBinding=True,standaloneSourceRenameForbidden=True,hostDirectToHwOeForbidden=True,allOldSharedOePortsMustBeReboundOrRetired=True,physicalPass=False,manufacturingReady=False)
(p/'source-port-eco.json').write_text(json.dumps(r,indent=2)+'\n');print('sourceoperations',len(ops),'monitorchannels',len(bindings),'bypassMPNoperations',len(mpnops))
