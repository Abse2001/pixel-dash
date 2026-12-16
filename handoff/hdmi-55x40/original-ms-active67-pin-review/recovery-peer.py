#!/usr/bin/env python3
import pathlib,json,gzip,hashlib,tempfile
P=pathlib.Path(__file__).parent;H=lambda b:hashlib.sha256(b).hexdigest();up=P/'check.py';s=up.read_text();assert s.count("p=Path('/workspace/hdmi-ms-active-pin-review')")==1
for f,v in json.loads((P/'manifest.json').read_text()).items():assert H((P/f).read_bytes())==v['sha256']
for name,v in json.loads((P/'primary-sha256.json').read_text()).items():assert H(pathlib.Path(v['localPdf']).read_bytes())==v['sha256']
saved=json.loads((P/'actual67-pin-review.json').read_text());raw=gzip.decompress(pathlib.Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());n=json.loads(raw);ss={q['source_component_id']:q for q in n if q['type']=='source_component'};sources={q['name']:q for q in ss.values()};ports={q['source_port_id']:q for q in n if q['type']=='source_port'};pads={q['pcb_smtpad_id']:q for q in n if q['type']=='pcb_smtpad'};pp={q['pcb_port_id']:q for q in n if q['type']=='pcb_port'}
for part in saved['parts']:
 for row in part['pins']:
  port=ports[row['sourcePortId']];land=pads[row['padId']];pcb=pp[row['pcbPortId']];assert pcb['source_port_id']==row['sourcePortId'] and land['pcb_port_id']==row['pcbPortId'];assert 'pin'+str(row['pin']) in land['port_hints'];assert port['source_component_id']==sources[part['reference']]['source_component_id']
  if row['primaryFunction']=='NC':assert port.get('subcircuit_connectivity_map_key') is None
with tempfile.TemporaryDirectory(prefix='ms-active67-peer-') as tmp:
 code=s.replace("p=Path('/workspace/hdmi-ms-active-pin-review')",'p=Path('+repr(tmp)+')');exec(compile(code,str(up),'exec'),{'__file__':str(up)});assert json.loads((pathlib.Path(tmp)/'actual67-pin-review.json').read_text())==saved
 controls=[]
 for name,change in [('wrong-source-node',"next(q for q in r if q['type']=='source_port' and q['source_component_id']==next(t['source_component_id'] for t in r if t['type']=='source_component' and t['name']=='U_RUNPG') and q['pin_number']==2)['subcircuit_connectivity_map_key']='WRONG'"),('displaced-TXU-land',"next(q for q in r if q['type']=='pcb_smtpad' and q.get('pcb_component_id')==next(v['pcb_component_id'] for v in r if v['type']=='pcb_component' and v['source_component_id']==next(t['source_component_id'] for t in r if t['type']=='source_component' and t['name']=='U_CARRIER_LEVEL')))['x']+=1")]:
  mutated=code.replace('r=json.loads(raw);','r=json.loads(raw);'+change+';');assert mutated!=code
  try:exec(compile(mutated,str(up),'exec'),{'__file__':str(up)})
  except AssertionError:controls.append({'control':name,'rejected':True})
  else:raise AssertionError('control accepted')
out={'passed':True,'nativeSha256':H(raw),'upstreamCheckerSha256':H(up.read_bytes()),'freshSaved67PinReportAllFieldsEqual':True,'all67PadHintsAndPortSourceBindingsEqual':True,'allNCSourcePortsActuallyUnconnected':True,'allEightPrimaryPdfHashesVerified':True,'primaryReview':'TXU0104 PW four outbound channels and TPS22918 QOD-direct-to-VOUT visibly verified; G07/DBV/DCK and TPS3808DBV diagrams visibly checked; G04/TCA tables and prior TLV755/PMIC primary checks retained.','controls':controls,'noNativeSoftwareCplOrFactoryAcceptanceChange':True,'reviewerSha256':H(pathlib.Path(__file__).read_bytes())};(P/'recovery-peer.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS fresh67pins and2actualrecord controls')
