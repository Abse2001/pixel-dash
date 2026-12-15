#!/usr/bin/env python3
"""Only A0 versus three exact future-placement reserves; no native mutation."""
import pathlib,json,hashlib
from shapely.geometry import box
p=pathlib.Path(__file__).parent
f=json.loads((p/'a0-only.fragment.json').read_text());a=next(q for q in f if q['type']=='pcb_component');pads=[q for q in f if q['type']=='pcb_smtpad'];sp={q['source_port_id']:q for q in f if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in f if q['type']=='pcb_port'};nets={q['subcircuit_connectivity_map_key']:q['name'] for q in f if q['type']=='source_net'}
rect=lambda x,y,w,h:box(x-w/2,y-h/2,x+w/2,y+h/2)
ar=rect(a['center']['x'],a['center']['y'],a['width'],a['height'])
reserves=[dict(name='C_BULK_1V8_bottom_preserved_XY',body=[15.8,-11,1.7,.9],pads=[[15.099976,-11,.7999984,.8999982,'VDD_1V8'],[16.500024,-11,.7999984,.8999982,'GND']],basis='SI exact retained pad917/916, port908/909; proposedTOPtoBOTTOM+relative180; no source orXY changes'),dict(name='C_CARRIER_LDO_IN_B_future',body=[12.5,-9.5,1.8,1.0],pads=[[13.2,-9.5,.8,.9,'VIN_5V'],[11.8,-9.5,.8,.9,'GND']],basis='separate carrier closeout candidate, not native adopted'),dict(name='C_BULK_3V3_future_bottom',body=[14,-12.8,1.8,1.0],pads=[[14.7,-12.8,.8,.9,'GPIO_IO'],[13.3,-12.8,.8,.9,'GND']],basis='conservative1.8x1.0envelope exceeds exactCL10A1061.7x.9; separate closeout reserve')]
findings=[];rows=[]
for r in reserves:
 gap=ar.distance(rect(*r['body']));assert gap>=.15-1e-9
 minimum=999
 for q in pads:
  n=nets[sp[pp[q['pcb_port_id']]['source_port_id']]['subcircuit_connectivity_map_key']]
  for x,y,w,h,bn in r['pads']:
   if n==bn:continue
   d=rect(q['x'],q['y'],q['width'],q['height']).distance(rect(x,y,w,h));minimum=min(minimum,d)
   if d<.15-1e-9:findings.append([q['pcb_smtpad_id'],r['name'],d])
 rows.append(dict(reserve=r['name'],bodyGapMm=gap,minimumDifferentNetPadGapMm=minimum))
assert not findings
j=json.loads((p/'v47-projection.json').read_text());assert all(not j[k] for k in ['findings','foreignDrillFindings','projectedDdrGuardPads','bodyEnvelopeFindings','edgeFindings'])
out=dict(fragmentSha256=hashlib.sha256((p/'a0-only.fragment.json').read_bytes()).hexdigest(),preservedAuthoritativeQuietPgFragmentSha256='f077161f84cea6c7a5811306544279d8877699c554204113dad921be3551e321',proposedA0BottomXYmm=[13.4,-11.25],rows=rows,reserves=reserves,actualPinnedV47GeometryFindingsZero=True,globalRetainedCatalogueComplete=j['retainedBodyFactsComplete'],noOtherQuietPgPartsAuditedAgainstNativeByThisSinglePartReceipt=True,sourceAndNativeUnchanged=True,bulkSideflipNotYetAuthorizedOrImplemented=True,physicalPass=False,manufacturingApproval=False)
(p/'future-reserves-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
