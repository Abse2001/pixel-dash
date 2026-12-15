#!/usr/bin/env python3
import json,pathlib,hashlib,copy
p=pathlib.Path(__file__).parent
raw=(p/'internal-raw.fragment.json').read_bytes();r=json.loads(raw)
def validate(n):
 sc={q['name']:q for q in n if q['type']=='source_component'}
 assert len(sc)==7
 assert sc['U_RAW_INTERNAL']['manufacturer_part_number']=='TPS62824ADMQR'
 assert sc['L_RAW_INTERNAL']['ftype']=='simple_inductor' and sc['L_RAW_INTERNAL']['inductance']==.47e-6
 assert sc['L_RAW_INTERNAL']['manufacturer_part_number']=='TFM201610ALM-R47MTAA'
 assert sc['C_RAW_INTERNAL_FF']['manufacturer_part_number']=='CL05C102JB5NNNC'
 ports={str(q['pin_number']):q for q in n if q['type']=='source_port' and q['source_component_id']==sc['U_RAW_INTERNAL']['source_component_id']}
 labels={q['subcircuit_connectivity_map_key']:q['name'] for q in n if q['type']=='source_net'}
 expected={1:('EN','GPIO_IO'),2:('PG',None),3:('FB','RAW_INTERNAL_FB'),4:('GND','GND'),5:('SW','RAW_INTERNAL_SW'),6:('VIN','VIN_5V')}
 for pin,(name,net) in expected.items():
  q=ports[str(pin)];assert q['name']==name;assert labels.get(q.get('subcircuit_connectivity_map_key'))==net
 ids=[q[q['type']+'_id'] for q in n if q['type']+'_id'in q];assert len(ids)==len(set(ids))
 assert not any(q['type'] in ['pcb_trace','pcb_via','pcb_solder_paste'] for q in n)
validate(r)
facts=json.loads((p/'body-facts.json').read_text())['exactSelectedPartFacts']
sources={q['source_component_id']:q for q in r if q['type']=='source_component'}
for q in r:
 if q['type']=='pcb_component':
  src=sources[q['source_component_id']];fact=facts[src['manufacturer_part_number']];body=fact['canonicalMaxBodyXYmm'];body=body[::-1] if q['rotation']%180==90 else body
  assert abs(body[0]-q['width'])<1e-9 and abs(body[1]-q['height'])<1e-9
bad=copy.deepcopy(r)
next(q for q in bad if q['type']=='source_component' and q['name']=='U_RAW_INTERNAL')['manufacturer_part_number']='TPS62824DMQR'
try:validate(bad)
except AssertionError:part_rejected=True
else:raise AssertionError('PFM substitution accepted')
bad=copy.deepcopy(r)
next(q for q in bad if q['type']=='source_port' and q.get('name')=='SW')['subcircuit_connectivity_map_key']='internalraw_VIN_5V'
try:validate(bad)
except AssertionError:pin_rejected=True
else:raise AssertionError('SW tied VIN accepted')
c=json.loads((p/'fragment-contract.json').read_text());e=json.loads((p/'electrical-contract.json').read_text());a=json.loads((p/'local-audit.json').read_text());digest=hashlib.sha256(raw).hexdigest()
assert c['fragmentSha256']==e['fragmentSha256']==a['fragmentSha256']==digest and not a['failures']
out=dict(fragmentSha256=digest,bodyFactsSha256=hashlib.sha256((p/'body-facts.json').read_bytes()).hexdigest(),allSevenBodiesMatchExactFacts=True,actualPinFunctionsAndNetsChecked=True,forcedPwmPartSubstitutionNegativeControl=part_rejected,swToVinNegativeControl=pin_rejected,inductorNumericSemanticsChecked=True,localAuditPassed=True,fullNativePass=False,hardwarePass=False,manufacturingApproval=False)
(p/'packet-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
