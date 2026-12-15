#!/usr/bin/env python3
import pathlib,json,hashlib,copy
p=pathlib.Path(__file__).parent
raw=(p/'raw62913.fragment.json').read_bytes();r=json.loads(raw);ref=json.loads((p/'inputs/reference-contract.json').read_text());contract=json.loads((p/'fragment-contract.json').read_text());facts=json.loads((p/'body-facts.json').read_text())['exactSelectedPartFacts']
def validate(rows):
 sc={q['source_component_id']:q for q in rows if q['type']=='source_component'};s=next(q for q in sc.values() if q['name']=='U_RAW_62913');pc=next(q for q in rows if q['type']=='pcb_component' and q['source_component_id']==s['source_component_id']);ports={str(q['pin_number']):q for q in rows if q['type']=='source_port' and q['source_component_id']==s['source_component_id']};pp={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'}
 labels={q['subcircuit_connectivity_map_key']:q['name'] for q in rows if q['type']=='source_net'}
 expected={1:'GPIO_IO',2:'RAW_62913_SW',3:'CM4_3V3',4:'GND',5:None,6:'VIN_5V',7:'GND',8:'RAW_62913_NR',9:'RAW_62913_FB',10:'VIN_5V'}
 assert set(ports)=={str(k) for k in range(1,11)}
 for pin,q in ports.items():assert q['name']==ref['pins'][pin] and labels.get(q.get('subcircuit_connectivity_map_key'))==expected[int(pin)]
 pads=[q for q in rows if q['type']=='pcb_smtpad' and q['pcb_component_id']==pc['pcb_component_id']];assert len(pads)==10
 for q in pads:
  pin=str(next(z for z in ports.values() if z['source_port_id']==pp[q['pcb_port_id']]['source_port_id'])['pin_number']);land=ref['canonicalTopLands'][pin]
  assert abs(q['x']-pc['center']['x']-land['centerMm'][0])<1e-12 and abs(q['y']-pc['center']['y']-land['centerMm'][1])<1e-12
  assert q['width']==land['widthMm'] and q['height']==land['heightMm'] and q['corner_radius']==.05 and q['soldermask_margin']==.025
 for q in rows:
  if q['type']=='pcb_component':
   f=facts[sc[q['source_component_id']]['manufacturer_part_number']];body=f['canonicalMaxBodyXYmm'];body=body[::-1] if q.get('rotation',0)%180==90 else body;assert abs(q['width']-body[0])<1e-9 and abs(q['height']-body[1])<1e-9
 assert not any(q['type'] in ['pcb_trace','pcb_via','pcb_solder_paste'] for q in rows)
 ids=[q[q['type']+'_id'] for q in rows if q['type']+'_id'in q];assert len(ids)==len(set(ids))
validate(r)
bad=copy.deepcopy(r);q=next(q for q in bad if q['type']=='pcb_smtpad' and q['pcb_component_id'].endswith('U_RAW_62913'));q['x']-=1.75
try:validate(bad)
except AssertionError:mirrorRejected=True
else:raise AssertionError('WrongTOPmirroraccepted')
bad=copy.deepcopy(r);next(q for q in bad if q['type']=='source_port' and q['name']=='S_CONF')['subcircuit_connectivity_map_key']='raw62913_GND'
try:validate(bad)
except AssertionError:sconfRejected=True
else:raise AssertionError('Wrongfmodeselected')
assert hashlib.sha256(raw).hexdigest()==contract['fragmentSha256'];local=json.loads((p/'local-audit.json').read_text());assert not local['failures'] and local['fragmentSha256']==contract['fragmentSha256']
out=dict(fragmentSha256=contract['fragmentSha256'],referenceContractSha256=contract['referenceContractSha256'],actualTenLandsFunctionsNetsAndRoundedFieldsChecked=True,allElevenBodiesMatchExactSelectedFacts=True,topMirrorNegativeRejected=mirrorRejected,wrongFrequencyModeNegativeRejected=sconfRejected,sourceAndNativeAdopted=False,manufacturingApproval=False)
(p/'packet-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
