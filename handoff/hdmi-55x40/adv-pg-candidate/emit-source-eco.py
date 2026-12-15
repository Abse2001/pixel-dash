#!/usr/bin/env python3
"""Digest-bound, review-only source-port ECO; never edits native copper/source."""
import json,gzip,hashlib,pathlib,argparse
p=pathlib.Path(__file__).parent;a=argparse.ArgumentParser();a.add_argument('native',type=pathlib.Path);args=a.parse_args()
b=args.native.read_bytes();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
sha=hashlib.sha256(b).hexdigest();assert sha=='8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3'
n=json.loads(b);sc={q['source_component_id']:q['name'] for q in n if q['type']=='source_component'}
ports={(sc[q['source_component_id']],q['name']):q for q in n if q['type']=='source_port'}
nets={q['subcircuit_connectivity_map_key']:q['name'] for q in n if q['type']=='source_net' and 'subcircuit_connectivity_map_key' in q}
ops=[]
def edit(comp,pin,old,new):
 q=ports[(comp,pin)];actual=nets[q['subcircuit_connectivity_map_key']];assert actual==old,(comp,pin,actual,old)
 ops.append(dict(component=comp,pin=pin,sourcePortId=q['source_port_id'],
  expectedOldSourcePortSha256=hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
  expectedOldNet=old,newNet=new))
for pin in ['B4','D4','H4','L4','N4','A1','P1','P2','P3','P4','P5','P6']:edit('U_VIDEO_ISO',pin,'GPIO_IO','CM4_3V3')
for i in range(5):edit('C_ISO_A'+str(i),'1','GPIO_IO','CM4_3V3')
edit('R_VIDEO_OE','1','GPIO_IO','CM4_3V3')
edit('U1','V17','ADV_VIDEO_OE_N','SW_ADV_VIDEO_OE_N')
for pin in ['A2','A3','A4','A5','A6']:edit('U_VIDEO_ISO',pin,'ADV_VIDEO_OE_N','HW_ADV_VIDEO_OE_N')
edit('R_VIDEO_OE','2','ADV_VIDEO_OE_N','HW_ADV_VIDEO_OE_N')
edit('L_ADV_3','1','VDD_3V3','CARRIER_LDO_3V3')
receivers={}
for rail,pins in [('ADV_DVDD_1V8',['1','11','31','51']),('ADV_AVDD_1V8',['15','19','25']),('ADV_PLL_1V8',['12','13']),('ADV_3V3',['29'])]:
 receivers[rail]=[]
 for pin in pins:
  q=ports[('U_HDMI_ADV',pin)];assert nets[q['subcircuit_connectivity_map_key']]==rail
  pp=next(t for t in n if t['type']=='pcb_port' and t.get('source_port_id')==q['source_port_id'])
  pads=[{k:t[k] for k in ['x','y','width','height','layer'] if k in t} for t in n if t['type']=='pcb_smtpad' and t.get('pcb_port_id')==pp['pcb_port_id']]
  receivers[rail].append(dict(sourcePortId=q['source_port_id'],pin=pin,padRectangles=pads))
result=dict(kind='REVIEW_ONLY_SOURCE_ECO_NO_NATIVE_MODIFIED',basisNativeSha256=sha,operations=ops,
 receiverEndpointMonitorBindings=receivers,monitorVccbAlsoSharesReceiverDvddNet=True,
 sourceTracesAndNativeMetalMustBeReboundTogether=True,oldSharedAdvVideoOeNetMustHaveZeroRemainingPorts=True,
 standaloneSourceRenameIsForbidden=True,mandatoryNewPartsContract='source-netlist-contract.json',
 mandatoryNewAdvLdoFragmentSha256=json.loads((p/'adv-ldo.fragment-contract.json').read_text())['fragmentSha256'],
 mandatoryCarrierLdoPreLimiterSource=True,physicalPass=False,manufacturingReady=False)
straps=[]
for i in range(16):
 name='R_SYSBOOT'+str(i);q=ports[(name,'pin2')]
 c=next(t for t in n if t['type']=='source_component' and t['name']==name)
 assert c['resistance']==1800
 rail=nets[q['subcircuit_connectivity_map_key']];assert rail in ['GPIO_IO','GND']
 straps.append(dict(component=name,resistanceOhm=c['resistance'],pin2Rail=rail,sourcePortId=q['source_port_id']))
assert sum(q['pin2Rail']=='GPIO_IO' for q in straps)==5
result['actualBootstrapSourceTapInventory']=straps
(p/'source-port-eco.json').write_text(json.dumps(result,indent=2)+'\n');print('Verifiedsourceoperations',len(ops),'receiverdomains',len(receivers))
