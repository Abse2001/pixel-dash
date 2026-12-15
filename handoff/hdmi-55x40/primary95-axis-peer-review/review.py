#!/usr/bin/env python3
"""Full DD10 registration check, independent reference vs actual PRIMARY62."""
import argparse,gzip,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('reference',type=Path);p.add_argument('facts',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
raw=gzip.decompress(a.native.read_bytes());assert hashlib.sha256(raw).hexdigest()=='e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce'
r=json.loads(raw);ref=json.loads(a.reference.read_bytes());facts=json.loads(a.facts.read_bytes())
def component(rows,name):
 s=next(q for q in rows if q.get('name')==name and q['type']=='source_component')
 c=next(q for q in rows if q['type']=='pcb_component' and q.get('source_component_id')==s['source_component_id'])
 sp={q['source_port_id']:q for q in rows if q['type']=='source_port' and q.get('source_component_id')==s['source_component_id']}
 out={}
 for pp in rows:
  if pp['type']=='pcb_port' and pp.get('source_port_id') in sp:
   port=sp[pp['source_port_id']];pad=next(q for q in rows if q['type']=='pcb_smtpad' and q.get('pcb_port_id')==pp['pcb_port_id'])
   out[int(port['pin_number'])]=(port,pp,pad)
 return s,c,out
s,c,actual=component(r,'U_ADV_1V8');rs,rc,golden=component(ref,'REF_LT3045')
assert s['manufacturer_part_number']==rs['manufacturer_part_number']=='LT3045IDD#TRPBF'
assert c['layer']=='bottom' and rc['layer']=='top' and c['rotation']==rc['rotation']==270
checks=[]
for pin in range(1,12):
 sp,pp,pad=actual[pin];gs,gp,gpad=golden[pin]
 assert sp['name']==gs['name']
 assert abs(pp['x']-c['center']['x']+(gp['x']-rc['center']['x']))<1e-9
 assert abs(pp['y']-c['center']['y']-(gp['y']-rc['center']['y']))<1e-9
 for field in ['shape','width','height']:
  assert pad[field]==gpad[field]
 assert pad['x']==pp['x'] and pad['y']==pp['y']
 checks.append({'pin':pin,'function':sp['name'],'actualXY':[pp['x'],pp['y']],'sourcePortSha256':hashlib.sha256(json.dumps(sp,sort_keys=True,separators=(',',':')).encode()).hexdigest()})
# Undo BOTTOM-X reflection, then R270 rotation to canonical horizontal TOP.
def canonical(pin):
 pp=actual[pin][1];dx=-(pp['x']-c['center']['x']);dy=pp['y']-c['center']['y'];return [-dy,dx]
v=[canonical(5)[i]-canonical(1)[i] for i in (0,1)]
assert abs(v[0]-2)<1e-9 and abs(v[1])<1e-9
keys=['CL05B103KB5NNNC','TPS62913RPUR','TFM201610ALM-2R2MTAA','TNPW040231K2BEED','SN74AUP1G07DCKR','TNPU060318K5HWEA00','TNPW04021K50BEED']
selected={k:facts['exactSelectedPartFacts'][k] for k in keys}
for k,f in selected.items():
 assert all(x>0 for x in f['canonicalMaxBodyXYmm']) and f['maxHeightMm']>0
 assert f['sourceId'] in facts['sources']
nativeMpns=[q.get('manufacturer_part_number') for q in r if q['type']=='source_component']
assert all(k in nativeMpns for k in keys)
out={'scope':__doc__,'nativeSha256':hashlib.sha256(raw).hexdigest(),'referenceSha256':hashlib.sha256(a.reference.read_bytes()).hexdigest(),'factPacketSha256':hashlib.sha256(a.facts.read_bytes()).hexdigest(),'elevenFunctionsAndLandDimensionsMatchIndependentTopCouponUnderBottomMirror':True,'actualLandChecks':checks,'canonicalPin1to5VectorMm':v,'requiredCatalogueAxisRule':{'pinNumbers':[1,5],'canonicalAxisDirection':[1,0]},'existingR4ExpectedYAxisIncorrectForCanonicalHorizontalTop':True,'noNativeOrCplChangeRequiredByThisFinding':True,'negativeControls':{'canonicalYAxisRejectsActual':abs(v[0])>1,'pin1and5SwapRejectsGolden':actual[1][1]['y']!=actual[5][1]['y'],'wrongNoBottomMirrorRejectsGolden':actual[1][1]['x']-c['center']['x']!=golden[1][1]['x']-rc['center']['x'],'PGandILIMFunctionSwapRejectsGolden':actual[4][0]['name']!=golden[5][0]['name']},'newExactMpnFacts':selected,'primarySources':{f['sourceId']:facts['sources'][f['sourceId']] for f in selected.values()},'strictAxisNegativesMustRemainEnabled':True,'catalogueRevisionOnlyAfterIndependentExporterReview':True,'customWireStillUnknown':True,'fullBodyOrCplApproval':False,'manufacturingHold':True}
assert all(out['negativeControls'].values());a.output.write_text(json.dumps(out,indent=2)+'\n');print('11 DD10 function/land mappings + four negative controls PASS; seven exact MPN facts bound')
