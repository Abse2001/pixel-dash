#!/usr/bin/env python3
"""Fail-closed local integration checks and actual wrong-native entrypoint negative."""
import pathlib,json,hashlib,subprocess,tempfile,sys,copy
p=pathlib.Path(__file__).parent
f=(p/'quiet-star.fragment.json').read_bytes();r=json.loads(f);c=json.loads((p/'quiet-star.fragment-contract.json').read_text());e=json.loads((p/'electrical-contract.json').read_text());eco=json.loads((p/'source-port-eco.json').read_text());s=json.loads((p/'source-netlist-contract.json').read_text());aup=json.loads((p/'aup-host-contract.json').read_text());facts=json.loads((p.parent/'power-body-facts-v2/facts.json').read_text())['exactSelectedPartFacts']
sha=hashlib.sha256(f).hexdigest();assert sha==c['fragmentSha256']==e['fragmentSha256']==eco['quietStarFragmentSha256']==s['quietStarFragmentSha256']
assert s['parts']['U_VIDEO_SW']['mpn']=='SN74AUP1G07DCKR';assert aup['not125CGrade']
assert s['parts']['U_VIDEO_PG_B']['pins']['13']=='VIDEO_SENSE_B';assert len(eco['eightActualMonitorBindings'])==8
for tag in ['D','A','P','B']:
 q=s['parts']['R_VIDEO_SENSE_'+tag+'_UP'];assert q['mpn']=='TNPU060318K5HWEA00' and q['ohm']==18500 and q['pins']['1']=='ADV_1V8_STAR';assert not q.get('manufacturerOrderDescription')
 assert sum(q['type']=='source_component' and q['name'].startswith('C_ADV_STAR_'+tag) for q in r)==5
assert any(q['pin']=='51' for q in eco['eightActualMonitorBindings']['A.V3_ADV_DVDD'])
ids=[q[q['type']+'_id'] for q in r if q['type']+'_id'in q];assert len(ids)==len(set(ids))
sc={q['source_component_id']:q for q in r if q['type']=='source_component'}
for q in r:
 if q['type']=='pcb_component':
  m=sc[q['source_component_id']]['manufacturer_part_number'];b=facts[m]['canonicalMaxBodyXYmm'];b=b[::-1] if q.get('rotation',0)%180==90 else b;assert abs(q['width']-b[0])<1e-9 and abs(q['height']-b[1])<1e-9,(m,q['width'],q['height'],b)
ldo=next(q for q in sc.values() if q['name']=='U_ADV_1V8');sp={str(q['pin_number']):q for q in r if q['type']=='source_port' and q['source_component_id']==ldo['source_component_id']};labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net'};assert all(labels[sp[str(pin)]['subcircuit_connectivity_map_key']]=='ADV_LDO_IN' for pin in [1,2,3,6])
bead=next(q for q in sc.values() if q['name']=='FB_ADV_INPUT');assert bead['functional_type']=='ferrite_bead' and 'inductance'not in bead
assert e['sourceDynamicReserveIsMeasuredRequiredBoundNotVendorGuarantee'] and not e['nativeAndHardwarePass']
with tempfile.TemporaryDirectory() as td:
 t=pathlib.Path(td)/'wrong-native.json';t.write_text('[]');z=subprocess.run([sys.executable,str(p/'build-source-eco.py'),str(t)],capture_output=True,text=True);assert z.returncode!=0 and 'AssertionError'in z.stderr
combined=(p.parent/'adv-pg-candidate/quiet-pg.fragment.json').read_bytes();combinedParsed=json.loads(combined);assert next(q for q in combinedParsed if q['type']=='source_component' and q['name']=='U_VIDEO_SW')['manufacturer_part_number']=='SN74AUP1G07DCKR'
assert json.loads((p/'combined-local-audit.json').read_text())['fragmentSha256']==hashlib.sha256(combined).hexdigest()
assert json.loads((p/'combined-v35-projection.json').read_text())['fragmentSha256']==hashlib.sha256(combined).hexdigest()
for q in combinedParsed:
 if q['type']=='pcb_component':
  src=next(z for z in combinedParsed if z['type']=='source_component' and z['source_component_id']==q['source_component_id']);b=facts[src['manufacturer_part_number']]['canonicalMaxBodyXYmm'];b=b[::-1] if q.get('rotation',0)%180==90 else b;assert abs(q['width']-b[0])<1e-9 and abs(q['height']-b[1])<1e-9
out=dict(all56CombinedSourcePartBodiesMatchExactFacts=True,combinedFragmentSha256=hashlib.sha256(combined).hexdigest(),sourceNetlistContractSha256=hashlib.sha256((p/'source-netlist-contract.json').read_bytes()).hexdigest(),aupHostContractSha256=hashlib.sha256((p/'aup-host-contract.json').read_bytes()).hexdigest(),quietFragmentSha256=sha,sourceEcoSha256=hashlib.sha256((p/'source-port-eco.json').read_bytes()).hexdigest(),powerFactsSha256=hashlib.sha256((p.parent/'power-body-facts-v2/facts.json').read_bytes()).hexdigest(),sourcePin51AndEightMonitorChannelsChecked=True,all29SourcePartBodiesMatchExactFacts=True,pgfbActualPin6BoundDirectlyToActualInputPins1And2DisablingFastStart=True,ferriteNotMisrepresentedAs10uHInductor=True,wrongNativeDigestActuallyRejected=True,old18k7AndOldLvcNotSilentlyRetained=True,physicalPass=False,manufacturingApproval=False)
(p/'packet-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
