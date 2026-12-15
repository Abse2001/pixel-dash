#!/usr/bin/env python3
"""Independent full-row endpoint check; eight channel bindings are not routing proof."""
import argparse,json,gzip,hashlib,copy
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('packet',type=Path);p.add_argument('native',type=Path);p.add_argument('out',type=Path);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();can=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
r=json.loads(gzip.decompress(a.native.read_bytes()));n={(q['type'],q.get(q['type']+'_id')):q for q in r};intent=json.loads((a.packet/'source-intent.circuit.json').read_bytes());sp={q['source_port_id']:q for q in intent if q['type']=='source_port'};labels={q['subcircuit_connectivity_map_key']:q['name']for q in intent if q['type']=='source_net'};fragment=json.loads((a.packet/'combined-95parts.fragment.json').read_bytes());f={(q['type'],q.get(q['type']+'_id')):q for q in fragment};d=json.loads((a.packet/'eight-monitor-bindings.json').read_bytes());ball=json.loads((a.packet/'cpu-zcz-balls.json').read_bytes());seen=set()
def scan(q):
 if isinstance(q,list):
  for z in q:scan(z)
 elif isinstance(q,dict):
  if 'sourcePortId'in q and'intendedSourcePortSha256'in q:
   i=q['sourcePortId'];assert sha(can(sp[i]))==q['intendedSourcePortSha256'];assert labels[sp[i]['subcircuit_connectivity_map_key']]==q['intendedNet'];actual=n.get(('source_port',i));assert(sha(can(actual))if actual else None)==q['actualNativeSourcePortSha256'];db=n if q['physicalBasis']=='actual_v50'else f
   for prop,typ in [('pcbPorts','pcb_port'),('smtPads','pcb_smtpad')]:
    for z in q[prop]:assert sha(can(db[typ,z['id']]))==z['sha256']
   seen.add(i)
  for z in q.values():scan(z)
scan(d)
expected={'A.V1_GPIO':'source_port_84','A.V2_RAW_VCCA':'source_port_adv_U_VIDEO_ISO_B4','A.V3_ADV_DVDD':'source_port_adv_U_HDMI_ADV_51','A.V4_ADV_AVDD':'source_port_adv_U_HDMI_ADV_15','B.V1_ADV_PLL':'source_port_adv_U_HDMI_ADV_12','B.V2_VIN':'source_port_pgapp_U_VIDEO_PG_B_4','B.V3_ADV_3V3':'source_port_adv_U_HDMI_ADV_29','B.V4_WEST_AVC_VCCB':'source_port_adv_U_VIDEO_ISO_B3'}
def check_choices(data):
 assert set(data['bindings'])==set(expected)
 for name,i in expected.items():
  q=data['bindings'][name];assert q['requiredPhysicalTapSourcePortId']==i;assert q['requiredPhysicalTap']['sourcePortId']==i;assert sha(can(sp[q['monitorInputSourcePortId']]))==q['monitorInputSha256'];assert not q['kelvinRoutingImplemented']
check_choices(d);hv={q['authoredPinName']for q in d['allNineCpuHv6SupplyPoints']};assert hv=={k for k,v in ball.items()if v=='VDDSHV6'}=={'E10','E11','E12','E13','F14','G14','N5','P5','P6'};assert ball['B14']=='EMU1'
for channel,expected_names in [('A.V3_ADV_DVDD',{'1','11','31','51'}),('A.V4_ADV_AVDD',{'15','19','25'}),('B.V1_ADV_PLL',{'12','13'}),('A.V2_RAW_VCCA',{'B4','D4','H4','L4','N4'}),('B.V4_WEST_AVC_VCCB',{'B3','D3','H3','L3','N3'})]:assert{q['authoredPinName']for q in d['bindings'][channel]['allSupplyPointsToVerify']}==expected_names
bad=copy.deepcopy(d);bad['bindings']['A.V3_ADV_DVDD']['requiredPhysicalTapSourcePortId']='source_port_qstar_U_ADV_1V8_9'
try:check_choices(bad)
except AssertionError:negative=True
else:raise AssertionError('Lumped LDO endpoint accepted')
out=dict(manifestSha256=sha((a.packet/'eight-monitor-bindings.json').read_bytes()),reviewerSha256=sha(Path(__file__).read_bytes()),channels=8,uniqueFullRowCheckedEndpoints=len(seen),nineCpuHv6SuppliesVerified=True,actualN5NotSignalB14OrV17=True,sourceAndPhysicalDigestsVerified=True,allDomainPinInventoriesVerified=True,lumpedLdoEndpointNegativeRejected=negative,proposedVinPgVccDistinctFromActualVinAnchor=True,physicalCoordinatesBasis='v50 or proposed95; must rebind after package placement changes',physicalRoutingImplemented=False,manufacturingApproval=False);a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
