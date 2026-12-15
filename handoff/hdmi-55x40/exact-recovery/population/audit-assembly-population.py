#!/usr/bin/env python3
"""Review population intent from exact fitted native bytes and the preserved assembly recipe.
Outputs native-placement engineering inventory, not an approved BOM/CPL or purchasing instruction.
"""
import argparse,csv,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('voltage',choices=['1.8','3.3']);p.add_argument('native',type=Path);p.add_argument('plan',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
raw=a.native.read_bytes();sha=hashlib.sha256(raw).hexdigest();expected={'1.8':'850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33','3.3':'5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e'}
if sha!=expected[a.voltage]:raise SystemExit('BLOCKED: fitted native digest mismatch')
plan_raw=a.plan.read_bytes()
if hashlib.sha256(plan_raw).hexdigest()!='ff47bd4b24f109919329f8a59fa1887af64621531c1e0125aa17b56f9ec7b4e9':raise SystemExit('BLOCKED: preserved recipe digest mismatch')
c=json.loads(raw);plan=json.loads(plan_raw);parts={r['name']:r for r in plan['parts']};source={r['source_component_id']:r for r in c if r['type']=='source_component'};component={r['source_component_id']:r for r in c if r['type']=='pcb_component'};records=[];unresolved=[];missing=[];resolved=[]
for ident,s in source.items():
 name=s['name'];q=component.get(ident)
 if q is None:unresolved.append({'ref':name,'reason':'No native PCB component'});continue
 recipe=parts.get(name,{});mpn=s.get('manufacturer_part_number','');reasons=[]
 if name.startswith('TP_') or recipe.get('part')=='TESTPOINT':reasons.append('testpoint/trace-anchor recipe')
 if recipe.get('part')=='DNP_C0402':reasons.append('preserved DNP_C0402 recipe')
 if recipe.get('dnp') and name not in ('R_GPIO_1V8','R_GPIO_3V3'):reasons.append('preserved recipe dnp flag')
 if name in ('R_GPIO_1V8','R_GPIO_3V3') and name!=('R_GPIO_1V8' if a.voltage=='1.8' else 'R_GPIO_3V3'):reasons.append('unselected voltage selector')
 if q.get('do_not_place'):reasons.append('native PCB do_not_place')
 if mpn.upper()=='DNP':
  if not reasons:unresolved.append({'ref':name,'reason':'MPN DNP conflicts with placement flag and lacks explicit recipe'})
  reasons.append('source MPN DNP')
  if recipe.get('part')=='DNP_C0402' and not q.get('do_not_place'):resolved.append({'ref':name,'resolution':'Explicit preserved DNP_C0402 recipe and source MPN DNP govern assembly exclusion; false generic PCB flag retained unchanged.'})
 populate=not reasons
 codes=s.get('supplier_part_numbers',{}).get('jlcpcb',[])
 if populate and not mpn:unresolved.append({'ref':name,'reason':'Populated source lacks MPN'})
 if populate and not codes:missing.append({'ref':name,'manufacturerPartNumber':mpn,'resistanceOhm':s.get('resistance'),'capacitanceF':s.get('capacitance')})
 records.append(dict(ref=name,populate=populate,manufacturerPartNumber=mpn,jlcpcbCodes=codes,nativeCenter=q.get('center'),nativeRotation=q.get('rotation'),nativeSide=q.get('layer'),nativeDoNotPlace=q.get('do_not_place'),recipePart=recipe.get('part'),decisionEvidence=reasons or ['real MPN, no exclusion in preserved recipe/native flags']))
selected=[r['ref'] for r in records if r['populate'] and r['ref'] in ('R_GPIO_1V8','R_GPIO_3V3')]
if selected!=['R_GPIO_1V8' if a.voltage=='1.8' else 'R_GPIO_3V3']:unresolved.append({'reason':'Selector population inconsistent','selected':selected})
a.output.mkdir(parents=True,exist_ok=True)
report=dict(nativeSha256=sha,planSha256=hashlib.sha256(a.plan.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),voltage=a.voltage,components=len(records),populated=sum(r['populate'] for r in records),excluded=sum(not r['populate'] for r in records),resolvedDnpMetadata=resolved,unresolvedIntent=unresolved,missingSupplierCodes=missing,populationIntentConsistent=not unresolved,sourcingComplete=not missing,manufacturingApproval=False,scope=__doc__,limitations=['Native coordinates/rotation are recorded for engineering review only; factory component zero-angle and library package orientation are not qualified.','Missing supplier codes are not filled with donor values or inferred substitutes.','No order, contact, component substitution, native-byte edit or assembly approval occurs.'])
(a.output/'population-review.json').write_text(json.dumps(report,indent=2)+'\n');(a.output/'native-population-inventory.json').write_text(json.dumps(records,indent=2)+'\n')
with (a.output/'native-population-inventory.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Reference','Populate','Manufacturer part','JLCPCB codes','Native X mm','Native Y mm','Native side','Native rotation degrees','Decision evidence'])
 for r in records:
  xy=r['nativeCenter'] or {};w.writerow([r['ref'],r['populate'],r['manufacturerPartNumber'],';'.join(r['jlcpcbCodes']),xy.get('x'),xy.get('y'),r['nativeSide'],r['nativeRotation'],';'.join(r['decisionEvidence'])])
print(json.dumps(report,indent=2));raise SystemExit(bool(unresolved))
