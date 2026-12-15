#!/usr/bin/env python3
"""One guarded PRIMARY source graph and ownership plan; never writes native."""
import argparse,pathlib,json,gzip,hashlib,collections,copy
p=pathlib.Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);a=ap.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
NATIVE='0fa3a2baf4b42e91e3c89d20781a40e35b84653e8091c593e67bbf8781bd6609'
b=a.native.read_bytes();b=gzip.decompress(b) if a.native.suffix=='.gz' else b;assert sha(b)==NATIVE,'Wrong stable native'
native=json.loads(b);manifest=json.loads((p/'inputs/manifest.json').read_text());inputs={}
for name,h in manifest.items():
 raw=(p/'inputs'/name).read_bytes();assert sha(raw)==h,(name,'input changed');inputs[name]=json.loads(raw)
assert len(manifest)==13
native_sc={q['source_component_id']:q for q in native if q['type']=='source_component'};byname={q['name']:q for q in native_sc.values()};assert len(byname)==len(native_sc)
native_sp={q['source_port_id']:q for q in native if q['type']=='source_port'};native_nets={q['source_net_id']:q for q in native if q['type']=='source_net'}
net_by_name=collections.defaultdict(list)
for q in native_nets.values():net_by_name[q['name']].append(q)
def old_label(port):
 labels={q['name'] for q in native_nets.values() if q.get('subcircuit_connectivity_map_key')==port.get('subcircuit_connectivity_map_key')};assert len(labels)<=1,(port,'ambiguous native label');return next(iter(labels),None)
already=inputs['already-retired-1v8-ledger.json']['retireNames'];assert len(already)==15 and not set(already)&set(byname),'Already retired1.8 owners unexpectedly present'
cohorts={'AUX_CARRIER':copy.deepcopy(inputs['carrier.fragment.json']),'RAW_INTERNAL':copy.deepcopy(inputs['raw.fragment.json']),'QUIET_STAR_PG':copy.deepcopy(inputs['quiet-pg.fragment.json'])}
assert [sum(q['type']=='source_component' for q in cohorts[k]) for k in cohorts]==[28,11,56]
# Authoritative quiet input remains intact; only this combined pose uses reviewed A0 opportunity.
quiet=cohorts['QUIET_STAR_PG'];a0=next(q for q in quiet if q['type']=='source_component' and q['name']=='C_ADV_STAR_A0');pc=next(q for q in quiet if q['type']=='pcb_component' and q['source_component_id']==a0['source_component_id']);assert pc['center']=={'x':15.4,'y':-11.25};pc['center']['x']=13.4;pc['footprint_origin']['x']=13.4
for q in quiet:
 if q.get('pcb_component_id')==pc['pcb_component_id'] and 'x'in q:q['x']-=2.
owner={};newrows=[];component_semantics=[]
for cohort,rows in cohorts.items():
 for q in rows:
  if q['type']=='source_component':
   assert q['name'] not in owner;owner[q['name']]=cohort
   if q['name']=='FB_ADV_INPUT':
    fields={k:q[k] for k in ['functional_type','impedance_ohms_at_100mhz','dcr_reference_max_ohm']};assert fields['functional_type']=='ferrite_bead' and 'inductance'not in q
    component_semantics.append(dict(component=q['name'],sourceComponentId=q['source_component_id'],exactMpn=q['manufacturer_part_number'],unsupportedCircuitJsonFieldsPreservedOutsideCircuit=fields,classificationNotTenMicroHenryInductor=True))
    for k in fields:q.pop(k)
 newrows.extend(rows)
assert len(owner)==95
old_requested=set(owner)|set(inputs['old-raw-retire-names.json'])|set(inputs['quiet-source-eco.json']['retireOwnedNames'])
assert not old_requested&set(already),'Do not retire removed1.8 cohort twice'
retiring_names=old_requested&set(byname);retiring_sids={byname[n]['source_component_id'] for n in retiring_names};retiring_ports={i for i,q in native_sp.items() if q['source_component_id'] in retiring_sids}
retire=[]
for name in sorted(retiring_names):
 s=byname[name];pcs={q['pcb_component_id'] for q in native if q['type']=='pcb_component' and q.get('source_component_id')==s['source_component_id']};portids={i for i,q in native_sp.items() if q['source_component_id']==s['source_component_id']};owned=[]
 for q in native:
  if q.get('source_component_id')==s['source_component_id'] or q.get('pcb_component_id')in pcs or q.get('source_port_id')in portids:
   if q['type'] in ['source_component','source_port','pcb_component','pcb_port','pcb_smtpad','pcb_solder_paste','pcb_solder_mask','pcb_silkscreen_path','pcb_silkscreen_text','pcb_courtyard_outline','cad_component']:
    owned.append(dict(type=q['type'],id=q.get(q['type']+'_id'),sha256=sha(canon(q))))
 retire.append(dict(name=name,cohort=owner.get(name,'RAW_INTERNAL' if name in inputs['old-raw-retire-names.json'] else 'QUIET_STAR_PG'),oldSourceComponentId=s['source_component_id'],oldSourceComponentSha256=sha(canon(s)),action='replace_owner' if name in owner else 'retire_superseded_owner',ownedRecords=owned,attachedCopperNotSilentlyDeleted=True))
assert len(retire)==len({q['name'] for q in retire})
declared={};canonical_nets={};net_actions=[]
def net(name):
 if name not in canonical_nets:
  matches=net_by_name.get(name,[]);keys={q.get('subcircuit_connectivity_map_key') for q in matches};assert len(keys)<=1,(name,'ambiguous existing net')
  if matches:
   assert len(matches)==1,(name,'duplicate native net declaration');q=copy.deepcopy(matches[0]);mode='reuse_existing_net_id_once'
  else:q=dict(type='source_net',source_net_id='source_net_primary_power_'+name,name=name,subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key='primary_power_'+name,member_source_group_ids=['source_group_0']);mode='install_new_net_once'
  q.setdefault('member_source_group_ids',['source_group_0']);canonical_nets[name]=q;net_actions.append(dict(name=name,sourceNetId=q['source_net_id'],connectivityKey=q['subcircuit_connectivity_map_key'],action=mode))
 return canonical_nets[name]
# Canonicalize shared names so three fragments do not create three GND/RAW supplies.
combined=[]
for rows in cohorts.values():
 labels={q['subcircuit_connectivity_map_key']:q['name'] for q in rows if q['type']=='source_net'};netids={q['source_net_id']:q['name'] for q in rows if q['type']=='source_net'}
 for q in rows:
  if q['type']=='source_net':net(q['name']);continue
  if q.get('subcircuit_connectivity_map_key') in labels:q['subcircuit_connectivity_map_key']=net(labels[q['subcircuit_connectivity_map_key']])['subcircuit_connectivity_map_key']
  if q['type']=='source_trace':q['connected_source_net_ids']=[net(netids[i])['source_net_id'] for i in q.get('connected_source_net_ids',[])]
  if q['type']=='source_component':q['source_group_id']='source_group_0'
  combined.append(q)
port_operations=[]
for op in inputs['quiet-source-eco.json']['operations']:
 old=native_sp[op['sourcePortId']];assert old['source_component_id']==byname[op['component']]['source_component_id']
 assert str(old['pin_number'])==op['pin'] or old['name']==op['pin'] or op['pin']in old.get('port_hints',[])
 archived=copy.deepcopy(old);metadata_normalized=False
 if sha(canon(archived))!=op['expectedOldSourcePortSha256']:
  # Native schema work canonically numbered BGA balls; prove this is the ONLY change.
  archived['pin_number']=op['pin'];assert sha(canon(archived))==op['expectedOldSourcePortSha256'],(op['component'],op['pin'],'not merely ordinal metadata')
  metadata_normalized=True
 assert old_label(old)==op['expectedOldNet'],op
 assert old['source_component_id'] not in retiring_sids
 after=copy.deepcopy(old);after['subcircuit_connectivity_map_key']=net(op['newNet'])['subcircuit_connectivity_map_key'];declared[old['source_port_id']]=after
 port_operations.append(dict(component=op['component'],pin=op['pin'],nativeNumericPin=old['pin_number'],sourcePortId=old['source_port_id'],beforeSha256=sha(canon(old)),archivedPortSha256=op['expectedOldSourcePortSha256'],onlyOrdinalMetadataChangedSinceArchivedPort=metadata_normalized,oldNet=op['expectedOldNet'],newNet=op['newNet'],after=after))
assert len(port_operations)==54 and len(declared)==54
component_operations=[]
mpn_ops=inputs['quiet-source-eco.json']['existingBypassSourceMpnOperations']+[inputs['quiet-source-eco.json']['existingHardwarePullupSourceMpnOperation']]+inputs['iso-bypass-proposal.json']['operations']
for op in mpn_ops:
 name=op['component'];s=byname[name];assert s['source_component_id']not in retiring_sids
 expected=op.get('oldSourceSha256',op.get('expectedOldSourceComponentSha256'));assert sha(canon(s))==expected,(name,'source changed')
 after=copy.deepcopy(s);after['manufacturer_part_number']=op['newMpn'];after.pop('supplier_part_numbers',None)
 component_operations.append(dict(component=name,sourceComponentId=s['source_component_id'],beforeSha256=expected,after=after,clearSupplierCodesUntilExactStockVerified=True))
assert len(component_operations)==20 and len({q['component'] for q in component_operations})==20
unit_normalizations=[]
for name in ['L_PMIC1','L_PMIC2','L_PMIC3']:
 s=byname[name];assert s['ftype']=='simple_inductor' and s['inductance']=='2.2uH' and s['manufacturer_part_number']=='LQM2HPN2R2MG0L'
 after=copy.deepcopy(s);after['inductance']=2.2e-6
 unit_normalizations.append(dict(component=name,sourceComponentId=s['source_component_id'],beforeSha256=sha(canon(s)),after=after,onlyUnitRepresentationChanged=True,pinMpnAndPhysicalGeometryUnchanged=True))
# Newly selected10n exact primary; no guessed custom-harness height.
facts=copy.deepcopy(inputs['body-facts.json']);facts['sources']['cap-CL05B103KB5NNNC']=dict(url='https://product.samsungsem.com/part/download.do',postFields='masterKey=CL05B103KB5NNN&type=specsheet',productPage='https://product.samsungsem.com/mlcc/CL05B103KB5NNN.do',sha256='66f3cb9cdf1326e1ab55a91a57814bab13f76429433f078fb40ada3d34f020f8',issued='DEC.04.2026',pdfPage1VisuallyReviewed=True)
facts['exactSelectedPartFacts']['CL05B103KB5NNNC']=dict(canonicalMaxBodyXYmm=[1.05,.55],maxHeightMm=.55,sourceId='cap-CL05B103KB5NNNC',capacitanceFarad=10e-9,voltageV=50,tolerance=.10,dielectric='X7R',temperatureRangeC=[-55,125],axisContract='TOPXlength/Ywidth;worldrotation90swapsXY;BOTTOMreflectionpreservesdimensions',stockVerified=False)
newsc={q['source_component_id']:q for q in combined if q['type']=='source_component'};body_updates=[];unknown=[]
for q in combined:
 if q['type']=='pcb_component':
  src=newsc[q['source_component_id']];f=facts['exactSelectedPartFacts'].get(src['manufacturer_part_number'])
  if not f:unknown.append(dict(component=src['name'],mpn=src['manufacturer_part_number'],reason='customharnessnotmanufacturerpackage'));continue
  body=f['canonicalMaxBodyXYmm'];body=body[::-1] if q.get('rotation',0)%180==90 else body
  if [q['width'],q['height']]!=body:body_updates.append(dict(component=src['name'],before=[q['width'],q['height']],after=body));q['width'],q['height']=body
combined.extend(copy.deepcopy(list(canonical_nets.values())))
ids=[q[q['type']+'_id'] for q in combined if q['type']+'_id'in q];assert len(ids)==len(set(ids))
combined_sp={q['source_port_id']:q for q in combined if q['type']=='source_port'}
retained=[];trace_edits=[];metadata_normalizations=[];source_component_after={q['sourceComponentId']:q['after'] for q in component_operations+unit_normalizations}
for q in native:
 if not q['type'].startswith('source_'):continue
 if q['type']=='source_component_internal_connection':assert q['source_component_id']not in retiring_sids and not set(q['source_port_ids'])&retiring_ports
 if q['type']=='source_project_metadata'and'source_project_metadata_id'in q:
  # SDK defines a singleton without an ID; preserve the unused legacy ID losslessly in sidecar.
  assert sum('source_project_metadata_id'in z for z in native)==1
  before=q;q=copy.deepcopy(q);oldid=q.pop('source_project_metadata_id')
  metadata_normalizations.append(dict(type=q['type'],beforeSha256=sha(canon(before)),removedUnsupportedField='source_project_metadata_id',originalValue=oldid,after=q,notReferencedByAnyOtherNativeRecord=True))
 if q['type']=='source_component':
  if q['source_component_id']in retiring_sids:continue
  q=copy.deepcopy(source_component_after.get(q['source_component_id'],q))
 elif q['type']=='source_port':
  if q['source_port_id']in retiring_ports:continue
  q=copy.deepcopy(declared.get(q['source_port_id'],q))
 elif q['type']=='source_trace':
  before=q;oldports=q.get('connected_source_port_ids',[]);removed=[i for i in oldports if i in retiring_ports or i in declared]
  if removed:
   q=copy.deepcopy(q);q['connected_source_port_ids']=[i for i in oldports if i not in removed]
   trace_edits.append(dict(sourceTraceId=q['source_trace_id'],beforeSha256=sha(canon(before)),removedSourcePortIds=removed,after=q,copperReferencingTraceMustBeReviewedSeparately=True))
 retained.append(q)
# All retained moved ports join exactly their intended canonical net via explicit new traces.
for name in sorted({q['newNet'] for q in port_operations}):
 nn=net(name);pps=[q['sourcePortId'] for q in port_operations if q['newNet']==name];combined.append(dict(type='source_trace',source_trace_id='source_trace_primary_retained_'+name,connected_source_port_ids=pps,connected_source_net_ids=[nn['source_net_id']],subcircuit_id='subcircuit_source_group_1',subcircuit_connectivity_map_key=nn['subcircuit_connectivity_map_key']))
# New net declarations created late by retained-port changes are still emitted once.
present={q['source_net_id'] for q in combined if q['type']=='source_net'}
combined.extend(copy.deepcopy(q) for q in canonical_nets.values() if q['source_net_id']not in present)
source_only=[q for q in combined if q['type'] in ['source_component','source_port','source_net','source_trace']]
existing_net_ids={q['source_net_id'] for q in retained if q['type']=='source_net'}
source_only=[q for q in source_only if q['type']!='source_net' or q['source_net_id']not in existing_net_ids]
intent=retained+source_only
names=[q['name'] for q in intent if q['type']=='source_component'];assert len(names)==len(set(names))
allports={q['source_port_id']:q for q in intent if q['type']=='source_port'};allsc={q['source_component_id']:q for q in intent if q['type']=='source_component'};allnets={q['source_net_id']:q for q in intent if q['type']=='source_net'}
for q in intent:
 if q['type']=='source_trace':assert set(q.get('connected_source_port_ids',[]))<=allports.keys() and set(q.get('connected_source_net_ids',[]))<=allnets.keys()
assert not any(q['source_component_id']in retiring_sids for q in allports.values())
for name in ['U_CPU_COLD','C_CPU_COLD','R_CPU_PORZ','R_GPIO_3V3','R_PU_RUN_PG']:
 orig=byname[name];assert next(q for q in intent if q['type']=='source_component' and q['name']==name)==orig
 for pid,q in native_sp.items():
  if q['source_component_id']==orig['source_component_id']:assert allports[pid]==q,(name,'stableGPIO/reset changed')
assert byname['U_CPU_COLD']['manufacturer_part_number']=='SN74LVC1G17DBVR'
pg3=next(q for q in native_sp.values() if q['source_component_id']==byname['U_CM4_PG3']['source_component_id'] and str(q['pin_number'])=='1');assert old_label(pg3)=='RUN_PG'
for pin in [77,79,81,83,85,87,88,90]:
 q=next(q for q in native_sp.values() if q['source_component_id']==byname['J1']['source_component_id'] and str(q['pin_number'])==str(pin));assert old_label(q)=='AUX300_ISOLATED_J1_'+str(pin)
for name,data in [('combined-95parts.fragment.json',combined),('source-intent.circuit.json',intent),('body-facts.json',facts)]:
 (p/name).write_text(json.dumps(data,separators=(',',':'))+'\n')
ownership=dict(kind='ONE_TIME_PRIMARY_POWER_OWNERSHIP',basisNativeSha256=NATIVE,newOwnerCohorts=owner,newOwners=95,replaceOrRetireCurrentNativeOwners=retire,alreadyRetired1v8OwnersVerifiedAbsent=already,historicalSupersededOwnersAlreadyAbsent=sorted((set(inputs['old-raw-retire-names.json'])|set(inputs['quiet-source-eco.json']['retireOwnedNames']))-set(byname)-set(owner)),newOwnersNotYetInstalled=sorted(set(owner)-set(byname)),existingRetainedPortOperations=port_operations,existingRetainedComponentOperations=component_operations,touchedSourceTraceRebindings=trace_edits,canonicalNetActions=net_actions,retainedLadv3Owner=dict(component='L_ADV_3',mpnSelection='HELD;noimplicitXGL5030adoption',inputReboundByExplicitPortOperation=True,dcNoiseStartupAndGeometryQualified=False),existingCpuGpioResetAndPg3SourcePreserved=True,bodyMetadataUpdatesOnlyInCombinedCandidate=body_updates,unqualifiedNewBodyOwners=unknown,obsoleteInstructionsSuperseded=['RestoreoriginalsixpartTLV62569rawcohort','InstallTPS62824precisestage','Keepremoved1v8buck/PG1/dischargedump','PG3->EN1V8->PG1->RUN_PGchain','InstalloldTLV758ADVregulatorandthree10uH1v8filters','DirecthostGPIOtohardwareOEor10kSWdisablepullup','AdoptRAW_GPIO_HV_3V312orRTCresetproposal'],allCopperAndManufacturingActionsHeld=True,manufacturingApproval=False)
(p/'ownership-contract.json').write_text(json.dumps(ownership,indent=2)+'\n')
ownership['existingInductorUnitNormalizations']=unit_normalizations
ownership['singletonMetadataNormalizations']=metadata_normalizations
(p/'ownership-contract.json').write_text(json.dumps(ownership,indent=2)+'\n')
(p/'component-semantics.json').write_text(json.dumps(dict(kind='LOSSLESS_FERRITE_ANNOTATIONS_NOT_ACCEPTED_BY_CIRCUIT_JSON_SCHEMA',components=component_semantics,manufacturingApproval=False),indent=2)+'\n')
summary=dict(kind='PRIMARY_AUX300_3V3_COMBINED_POWER_SOURCE_CONTRACT',basisNativeSha256=NATIVE,inputSha256=manifest,basisSourceRowsCanonicalSha256=sha(canon(sorted([q for q in native if q['type'].startswith('source_')],key=lambda q:(q['type'],str(q.get(q['type']+'_id','')))))),builderSha256=sha(pathlib.Path(__file__).read_bytes()),newOwners=95,sourceOwnerCount=len(names),retainedPortChanges=len(port_operations),retainedComponentMpnChanges=len(component_operations),canonicalPowerNets=len(canonical_nets),sourceIntentSha256=sha((p/'source-intent.circuit.json').read_bytes()),combinedFragmentSha256=sha((p/'combined-95parts.fragment.json').read_bytes()),ownershipContractSha256=sha((p/'ownership-contract.json').read_bytes()),bodyFactsSha256=sha((p/'body-facts.json').read_bytes()),converterEnableDependency='VIN_5V powersTPS62913; PMICVDD3V3->retainedR_GPIO_3V3->GPIO_IO enablesTPS62913;RAWdoesNOTsupplyGPIO_IO',carrierOutput='200mAexternal+16mAinternal;300mAceilingnot300mAusable',raw='TPS62913internal3V296;notGPIOfeed',carrier='LT3041dedicated3V32453throughTPS2553limiter',adv='LT3045quiet1V820star;PG8endpointchannels;AUP+TMUXhardwareOE',a0CombinedPose=[13.4,-11.25,'bottom'],currentSourceOnlyProjectionConsistent=True,allPartsProcurementResolved=False,physicalNativeAdopted=False,hardwareBooted=False,manufacturingApproval=False)
(p/'contract.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
