"""Review the conservative courtyard overlaps on the pre-HDMI and HDMI boards against maximum body envelopes.

This checks physical interference, not a factory's preferred placement courtyard.
All electrical pad clearances are checked separately. Sizes are millimetres and
include conservative package/tolerance allowances above nominal 0201/0402/0603
and TXM3225 bodies; unsupported packages are never waived automatically.
"""
from pathlib import Path
import hashlib,json,os
from shapely.geometry import box
from shapely.affinity import rotate
R=Path(__file__).resolve().parent
circuit=R/'dist/module.circuit.json';cj=json.loads(circuit.read_text());plan=json.loads((R/'plan.json').read_text())
sizes={'C100N_0201':(.66,.36),'C20P_0201':(.66,.36),'R240_0201':(.66,.36),
       'C100N_0402':(1.1,.6),'C1U_0402':(1.1,.6),'C15P_0402':(1.1,.6),'C27P_0402':(1.1,.6),'C22P_0402':(1.1,.6),
       'R1K_0402':(1.05,.55),'R49R9_0402':(1.05,.55),
       'C10U_0603':(1.75,.95),'XTAL_24M':(3.3,2.6),
       # DF40 uses the existing layout envelope. The fitted Nexperia ESD diode is SOD882 (datasheet Fig. 10).
       'DF40_100':(21.6,3.4),'RB751S40T1G':(1.7,.9),'PESD5V0S1UL':(1.02,.62),
       # HDMI variant: MS7210 Figure 7 QFN-64 9x9 mm body (+0.1 mm per edge) and its passives
       'MS7210':(9.2,9.2),'C2U2_0402':(1.1,.6),'R4K7_0402':(1.05,.55),'R10K_0402':(1.05,.55),'R1K8_0402':(1.05,.55),
       'R100K_0402':(1.05,.55),'R27K_0402':(1.05,.55),'R5K6_0402':(1.05,.55),'R1K8_0201':(.66,.36),'TLV75533PDRVR':(2.2,2.2),'FB90_0402':(1.05,.55),'R33_0201':(.66,.36),'TLV75512PDRVR':(2.2,2.2),'TLV75512PDBVR':(3.15,3.10)}
sc={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'}
pc={q['pcb_component_id']:q for q in cj if q['type']=='pcb_component'}
parts={q['name']:q for q in plan['parts']};rows=[];failures=[]
def body(part):
 w,h=sizes[part['part']];x,y=part['x'],part['y']
 return rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),part['rot'],origin=(x,y))
for error in (q for q in cj if 'error' in q['type']):
 if error['type']!='pcb_courtyard_overlap_error':
  failures.append(error);continue
 a,b=[parts[sc[pc[key]['source_component_id']]] for key in error['pcb_component_ids']]
 if a['part'] not in sizes or b['part'] not in sizes:
  failures.append(dict(reason='Unknown body envelope',parts=[a['name'],b['name']]));continue
 first,second=body(a),body(b);gap=first.distance(second);area=first.intersection(second).area
 passed=a['layer']!=b['layer'] or (area==0 and gap>=.1)
 row=dict(parts=[a['name'],b['name']],gapMm=gap,overlapMm2=area,passed=passed)
 rows.append(row)
 if not passed:failures.append(row)
hdmi=any(q['type']=='source_component' and q['name']=='U_HDMI' for q in cj)
pair_manifest=R/'hdmi/reviewed-courtyard-pairs.txt'
if hdmi:
 expected=sorted(tuple(line.split()) for line in pair_manifest.read_text().splitlines())
 observed=sorted(tuple(sorted(row['parts'])) for row in rows)
 if observed!=expected:
  failures.append(dict(reason='Courtyard diagnostic pairs changed; review required',
                       unexpected=sorted(set(observed)-set(expected)),
                       missing=sorted(set(expected)-set(observed))))
elif len(rows)!=104:
 failures.append(dict(reason='Courtyard diagnostic count changed; review required',count=len(rows)))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=dict(passed=not failures,circuitSha256=sha(circuit),checkerSha256=sha(Path(__file__)),
 reviewedPairsSha256=sha(pair_manifest) if hdmi else None,
 bodyEnvelopesMm=sizes,minimumRequiredBodyGapMm=.1,minimumObservedBodyGapMm=min(q['gapMm'] for q in rows),
 scope='Geometric body interference review; factory assembly process/courtyard approval remains separate',checks=rows,failures=failures)
(R/'dist/courtyard-exceptions.json').write_text(json.dumps(report,indent=2)+'\n')
print(('PASS' if not failures else 'FAIL'),len(rows),'courtyard exceptions; minimum conservative body gap',report['minimumObservedBodyGapMm'],'mm')
raise SystemExit(bool(failures))
