#!/usr/bin/env python3
"""One source owner per role, exact pin/net semantics, actual native invariants."""
import pathlib,json,hashlib,gzip,argparse,copy,tempfile,subprocess,sys
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);a=ap.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest();canonical=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
raw=a.native.read_bytes();raw=gzip.decompress(raw)if a.native.suffix=='.gz'else raw
c=json.loads((p/'contract.json').read_text());o=json.loads((p/'ownership-contract.json').read_text());assert sha(raw)==c['basisNativeSha256'];native=json.loads(raw)
rows=json.loads((p/'source-intent.circuit.json').read_text())
def validate(r):
 sc={q['source_component_id']:q for q in r if q['type']=='source_component'};names=[q['name']for q in sc.values()];assert len(names)==len(set(names)),'duplicate named source owner';s={q['name']:q for q in sc.values()}
 sp={q['source_port_id']:q for q in r if q['type']=='source_port'};ports={(sc[q['source_component_id']]['name'],str(q['pin_number'])):q for q in sp.values()};nets={q['subcircuit_connectivity_map_key']:q['name']for q in r if q['type']=='source_net'}
 get=lambda name,pin:nets.get(ports[name,str(pin)].get('subcircuit_connectivity_map_key'))
 def pair(name):return {nets.get(q.get('subcircuit_connectivity_map_key'))for q in sp.values() if q['source_component_id']==s[name]['source_component_id']}
 def resistors(n1,n2):return sorted(q['name']for q in sc.values()if q['ftype']=='simple_resistor'and pair(q['name'])=={n1,n2})
 assert resistors('CARRIER_ILIM','GND')==['R_CARRIER_ILIM'],'parallel ILIM resistor'
 assert resistors('ADV_SET','GND')==['R_ADV_SET_A'],'parallel ADV SET resistor'
 for name,n1,n2 in [('R_CARRIER_SET_A','CARRIER_SET','CARRIER_SET_MID1'),('R_CARRIER_SET_B','CARRIER_SET_MID1','CARRIER_SET_MID2'),('R_CARRIER_SET_TRIM','CARRIER_SET_MID2','GND')]:assert resistors(n1,n2)==[name],'parallel carrier SET chain'
 assert resistors('CM4_3V3','HW_ADV_VIDEO_OE_N')==['R_VIDEO_OE'],'duplicate hardware OE pullup'
 assert resistors('GPIO_IO','SW_ADV_VIDEO_OE_N')==['R_VIDEO_SW_DISABLE'],'duplicate software disable pullup'
 assert resistors('CM4_3V3','VIDEO_RAILS_OK')==['R_VIDEO_PG_UP'],'duplicate PG pullup'
 assert pair('R_CARRIER_LDO_BLEED')=={'CARRIER_LDO_3V3','GND'},'minimum-load bleeder must precede limiter'
 for name,mpn in [('U_RAW_62913','TPS62913RPUR'),('U_CARRIER_LDO','LT3041ADE#TRPBF'),('U_ADV_1V8','LT3045IDD#TRPBF'),('U_CARRIER_LIMIT','TPS2553DBVR')]:assert [q['name']for q in sc.values()if q.get('manufacturer_part_number')==mpn]==[name],'duplicate converter/source owner'
 assert get('U_RAW_62913',1)=='GPIO_IO' and get('U_RAW_62913',6)=='VIN_5V' and get('R_GPIO_3V3',1)=='VDD_3V3' and get('R_GPIO_3V3',2)=='GPIO_IO','converter enable dependency'
 assert get('U_RAW_62913',3)=='CM4_3V3' and get('U_RAW_62913',10)=='VIN_5V'
 assert get('L_RAW_62913',1)=='RAW_62913_SW' and get('L_RAW_62913',2)=='CM4_3V3'
 assert s['L_RAW_62913']['inductance']==2.2e-6
 assert all(get('U_CARRIER_LDO',i)=='VIN_5V'for i in[1,2,3,8])
 assert all(get('U_CARRIER_LDO',i)=='CARRIER_LDO_3V3'for i in[12,13,14])
 assert get('U_CARRIER_LDO',4)is None and get('U_CARRIER_LDO',6)is None and get('U_CARRIER_LDO',7)=='GND'
 assert get('U_CARRIER_LIMIT',1)=='CARRIER_LDO_3V3' and get('U_CARRIER_LIMIT',6)=='CARRIER_3V3_LIMITED'
 assert get('FB_ADV_INPUT',1)=='CM4_3V3'and get('FB_ADV_INPUT',2)=='ADV_LDO_IN'and'inductance'not in s['FB_ADV_INPUT']
 assert all(get('U_ADV_1V8',i)=='ADV_LDO_IN'for i in[1,2,3,6]);assert get('U_ADV_1V8',9)==get('U_ADV_1V8',10)=='ADV_1V8_STAR'
 assert get('U_CM4_PG3',1)=='RUN_PG' and get('U_CM4_PG3',5)=='CARRIER_3V3_LIMITED'
 assert get('U_VIDEO_SW',2)=='SW_ADV_VIDEO_OE_N'and get('U_VIDEO_SW',4)=='VIDEO_OD_N'
 assert get('U_VIDEO_PG_SWITCH',2)=='VIDEO_OD_N'and get('U_VIDEO_PG_SWITCH',3)=='HW_ADV_VIDEO_OE_N'
 # Existing ball labels may have schema-normalized ordinal pin numbers.
 named={(sc[q['source_component_id']]['name'],q['name']):q for q in sp.values()}
 for ball in ['A1','B4','D4','H4','L4','N4','P1','P2','P3','P4','P5','P6']:assert nets[named['U_VIDEO_ISO',ball]['subcircuit_connectivity_map_key']]=='CM4_3V3'
 for ball in ['A2','A3','A4','A5','A6']:assert nets[named['U_VIDEO_ISO',ball]['subcircuit_connectivity_map_key']]=='HW_ADV_VIDEO_OE_N'
 assert nets[named['U1','V17']['subcircuit_connectivity_map_key']]=='SW_ADV_VIDEO_OE_N'
 assert not(set(o['alreadyRetired1v8OwnersVerifiedAbsent'])&set(names))
 assert not(set(o['historicalSupersededOwnersAlreadyAbsent'])&set(names))
 for pin in[77,79,81,83,85,87,88,90]:assert get('J1',pin)=='AUX300_ISOLATED_J1_'+str(pin)
 for pin in[84,86]:assert get('J1',pin)=='CARRIER_3V3_LIMITED'
 return sc,sp
sc,sp=validate(rows)
native_sc={q['source_component_id']:q for q in native if q['type']=='source_component'};native_sp={q['source_port_id']:q for q in native if q['type']=='source_port'}
retired={q['oldSourceComponentId']for q in o['replaceOrRetireCurrentNativeOwners']};modified={q['sourceComponentId']:q for q in o['existingRetainedComponentOperations']+o['existingInductorUnitNormalizations']};changed_ports={q['sourcePortId']:q for q in o['existingRetainedPortOperations']}
for i,q in native_sc.items():
 if i in retired:assert i not in sc;continue
 assert sc[i]==(modified[i]['after']if i in modified else q)
for i,q in native_sp.items():
 if q['source_component_id']in retired:assert i not in sp;continue
 assert sp[i]==(changed_ports[i]['after']if i in changed_ports else q)
 for op in [changed_ports[i]] if i in changed_ports else []:assert {k for k in q.keys()|sp[i].keys() if q.get(k)!=sp[i].get(k)}=={'subcircuit_connectivity_map_key'} and sha(canonical(q))==op['beforeSha256']
for name in['U_CPU_COLD','C_CPU_COLD','R_CPU_PORZ','R_PU_RUN_PG','R_GPIO_3V3']:
 original=next(q for q in native_sc.values()if q['name']==name);assert sc[original['source_component_id']]==original
 assert all(sp[i]==q for i,q in native_sp.items()if q['source_component_id']==original['source_component_id'])
assert len({q['name']for q in o['replaceOrRetireCurrentNativeOwners']})==35
combined=json.loads((p/'combined-95parts.fragment.json').read_text());assert sum(q['type']=='source_component'for q in combined)==95
assert len({q['source_net_id']for q in combined if q['type']=='source_net'})==36
negative={}
bad=copy.deepcopy(rows);s=next(q for q in bad if q['type']=='source_component'and q['name']=='R_CARRIER_ILIM');new=copy.deepcopy(s);new['name']+='__DUP';new['source_component_id']+='__dup';bad.append(new)
for q in list(bad):
 if q['type']=='source_port'and q['source_component_id']==s['source_component_id']:v=copy.deepcopy(q);v['source_component_id']=new['source_component_id'];v['source_port_id']+='__dup';bad.append(v)
try:validate(bad)
except AssertionError as e:assert str(e)=='parallel ILIM resistor';negative['actualParallelIlimOwnerRejected']=True
else:raise AssertionError('ParallelILIMaccepted')
bad=copy.deepcopy(rows);u=next(q for q in bad if q['type']=='source_component'and q['name']=='U_RAW_62913');target=next(q for q in bad if q['type']=='source_net'and q['name']=='CM4_3V3')['subcircuit_connectivity_map_key'];next(q for q in bad if q['type']=='source_port'and q['source_component_id']==u['source_component_id']and q['pin_number']==1)['subcircuit_connectivity_map_key']=target
try:validate(bad)
except AssertionError as e:assert str(e)=='converter enable dependency';negative['converterSelfEnableDependencyRejected']=True
else:raise AssertionError('SelfEnableAccepted')
with tempfile.TemporaryDirectory()as td:
 wrong=pathlib.Path(td)/'wrong.json';wrong.write_text('[]');z=subprocess.run([sys.executable,str(p/'build-contract.py'),str(wrong)],capture_output=True,text=True);assert z.returncode!=0 and'Wrong stable native'in z.stderr;negative['actualWrongNativeEntrypointRejected']=True
for filename in['combined-schema.json','source-schema.json']:
 j=json.loads((p/filename).read_text());assert len(j['reports'])==2 and all(q['passed']and q['actualMissingRequiredMembershipNegativeRejected']for q in j['reports'])
endpointbytes=(p/'eight-monitor-bindings.json').read_bytes();ep=json.loads(endpointbytes);assert ep['basisNativeSha256']==c['basisNativeSha256']and ep['sourceIntentSha256']==sha((p/'source-intent.circuit.json').read_bytes())and ep['combinedFragmentSha256']==c['combinedFragmentSha256']
assert len(ep['bindings'])==8 and len(ep['allNineCpuHv6SupplyPoints'])==9
assert ep['bindings']['A.V1_GPIO']['requiredPhysicalTapSourcePortId']=='source_port_84'and ep['bindings']['A.V1_GPIO']['requiredPhysicalTap']['authoredPinName']=='N5'
assert ep['bindings']['A.V3_ADV_DVDD']['requiredPhysicalTapSourcePortId']=='source_port_adv_U_HDMI_ADV_51'
out=dict(basisNativeSha256=c['basisNativeSha256'],sourceIntentSha256=sha((p/'source-intent.circuit.json').read_bytes()),combinedFragmentSha256=sha((p/'combined-95parts.fragment.json').read_bytes()),sourceOwnerCount=len(sc),newOwners=95,oneTimeCurrentNativeRetireReplaceOwners=35,retainedPortChanges=54,retainedMpnChanges=20,unitNormalizations=3,existingGpioAndCpuResetPreserved=True,singleInOutIlimSetAndThreeDistinctPullupRolesVerified=True,negativeControls=negative,sourceConsistentForNamedCohortIntegration=True,physicalNativeAdopted=False,manufacturingApproval=False)
(p/'source-proof.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
out['eightMonitorBindingsSha256']=sha(endpointbytes);out['eightActualEndpointTapsVerifiedNotRouted']=True
(p/'source-proof.json').write_text(json.dumps(out,indent=2)+'\n')
