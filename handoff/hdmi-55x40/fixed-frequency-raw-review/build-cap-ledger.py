#!/usr/bin/env python3
"""Actual source-bound CONDITIONAL future RAW capacitor graph, no CAD writes."""
import pathlib,json,gzip,hashlib,collections,argparse
p=pathlib.Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);a=ap.parse_args()
def sha(b):return hashlib.sha256(b).hexdigest()
native=gzip.decompress(a.native.read_bytes());assert sha(native)=='159e3e53524a98406107c306c79804f008a31b5db4138a5ced94250ebb0528d7'
r=json.loads(native);sc={q['source_component_id']:q for q in r if q['type']=='source_component'};byname={q['name']:q for q in sc.values()};ports=collections.defaultdict(list);labels=collections.defaultdict(set)
for q in r:
 if q['type']=='source_port':ports[q['source_component_id']].append(q)
 if q['type']=='source_net':labels[q.get('subcircuit_connectivity_map_key')].add(q['name'])
quietpath=p.parent/'adv-pg-candidate/quiet-pg.fragment.json';qb=quietpath.read_bytes();assert sha(qb)=='f077161f84cea6c7a5811306544279d8877699c554204113dad921be3551e321';qr=json.loads(qb);qsc={q['source_component_id']:q for q in qr if q['type']=='source_component'};qlabel={q['subcircuit_connectivity_map_key']:q['name'] for q in qr if q['type']=='source_net'};qports=collections.defaultdict(list)
for q in qr:
 if q['type']=='source_port':qports[q['source_component_id']].append(q)
qp=[]
for sid,s in qsc.items():
 if s.get('ftype')=='simple_capacitor' and any(qlabel.get(q.get('subcircuit_connectivity_map_key'))=='ADV_LDO_IN' for q in qports[sid]):qp.append(s)
assert {q['name'] for q in qp}=={'C_ADV_1V8_IN_A','C_ADV_1V8_IN_B'}
ecoPath=p.parent/'adv-quiet-star-candidate/source-port-eco.json';eb=ecoPath.read_bytes();eco=json.loads(eb)
rows=[dict(name='C_RAW_62913_OUT_'+i,source='newTPS62913sourcecontract',mpn='CL31B226KPHNNNE',nominalFarad=22e-6,upperTolerance=.1,net='CM4_3V3',newUnplaced=True) for i in 'ABCD']
rows.extend(dict(name=q['name'],source='hashpinnedquietPG',mpn=q['manufacturer_part_number'],nominalFarad=q['capacitance'],upperTolerance=.2,net='ADV_LDO_IN',afterInputBeadConservativelyCountedAsRawCap=True) for q in qp)
mpnops=[]
for name in ['C_ISO_A'+str(i) for i in range(5)]+['C_ISO_B'+str(i) for i in range(5)]:
 s=byname[name];assert s['ftype']=='simple_capacitor' and s['capacitance']==100e-9
 op=next(q for q in eco['operations'] if q['component']==name and q['pin']=='1');assert op['newNet']==('CM4_3V3' if '_A'in name else 'ADV_1V8_STAR')
 assert any(q['source_port_id']==op['sourcePortId'] and sha(json.dumps(q,sort_keys=True,separators=(',',':')).encode())==op['expectedOldSourcePortSha256'] for q in ports[s['source_component_id']])
 mpnops.append(dict(component=name,expectedOldSourceComponentSha256=sha(json.dumps(s,sort_keys=True,separators=(',',':')).encode()),oldMpn=s.get('manufacturer_part_number'),newMpn='CL05B104KO5NNNC',capacitanceUnchangedFarad=100e-9,sourcePortAndPhysicalChangesAuthorized=False,clearSupplierIdsUntilVerified=True))
 if '_A'in name:rows.append(dict(name=name,source='conditionalECOonactualv47',mpn='CL05B104KO5NNNC',nominalFarad=100e-9,upperTolerance=.1,net='CM4_3V3',newExactMpnProposalNotYetAdopted=True))
rg=byname['R_GPIO_3V3'];rgports=ports[rg['source_component_id']];rgNets={next(iter(labels[q['subcircuit_connectivity_map_key']])) for q in rgports};assert rgNets=={'GPIO_IO','VDD_3V3'} and rg['resistance']==0
actualRawCaps=[]
for sid,s in sc.items():
 if s.get('ftype')=='simple_capacitor' and any('CM4_3V3'in labels[q.get('subcircuit_connectivity_map_key')] for q in ports[sid]):actualRawCaps.append(s['name'])
disposition={'C_ADV_1V8_IN':'retired old TLV758 cohort, replaced by two quiet input caps','C_CARRIER_LIMIT_IN':'new carrierLDO fragment rebinds this cap to CARRIER_LDO_3V3, notRAW','C_PRECISE_OUT_A':'retire old precise buck','C_PRECISE_OUT_B':'retire old precise buck','C_PRECISE_OUT_C':'retire old precise buck','C_PRECISE_FF':'retire old precise buck'}
assert set(actualRawCaps)==set(disposition)
upper=sum(q['nominalFarad']*(1+q['upperTolerance']) for q in rows);temperatureUpper=upper*1.15;assert temperatureUpper<200e-6
out=dict(kind='CONDITIONAL_NEW_PROFILE_RAW_CAPACITOR_LEDGER_NOT_COMMON_NATIVE',nativeSha256=sha(native),quietPgSha256=sha(qb),sourceEcoSha256=sha(eb),rows=rows,totalNominalFarad=sum(q['nominalFarad'] for q in rows),nominalPlusToleranceUpperFarad=upper,nominalPlusToleranceAndX7r15PercentUpperFarad=temperatureUpper,temperatureCapacitanceMultiplier=1.15,requiredMaximumFarad=200e-6,headroomBeforeParasiticOrUninventoriedCapsFarad=200e-6-temperatureUpper,oldActualRawCapDispositions=disposition,carrierLt3041SixInputCapsAreVin5NotRaw=True,twoNotSixLt3045InputsInAuthoritativeQuietPacket=True,regulatorOutputsAndNrSetCapsNotPassivelyAddedAcrossRaw=True,rgpioSourceRecordSha256=sha(json.dumps(rg,sort_keys=True,separators=(',',':')).encode()),rgpioEndpoints=sorted(rgNets),gpioIoIsNotRawSupply=True,copperParasiticAndActualHotBiasValuesNotGuaranteed=True,allOldCohortRetirementsAndNewSourceBindingsRequiredBeforeUse=True,actualSourceGraphUpdated=False,physicalPass=False,manufacturingApproval=False)
(p/'raw-cap-ledger.json').write_text(json.dumps(out,indent=2)+'\n');(p/'iso-bypass-source-proposal.json').write_text(json.dumps(dict(kind='EXACT_BYPASS_MPN_PROPOSAL_NO_ADOPTION',nativeSha256=sha(native),operations=mpnops,primaryFactPacket='../power-body-facts-v2/facts.json',sameReviewed100n16VX7R0402ForBoth3v3And1v8=True,primaryBodyMaxMm=[1.05,.55,.55],loopRequiredMaxMm=1.5,stockVerified=False,physicalPass=False,manufacturingApproval=False),indent=2)+'\n');print(json.dumps(out))
