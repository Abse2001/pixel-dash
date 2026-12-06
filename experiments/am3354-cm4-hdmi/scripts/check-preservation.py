"""Read-only exact original hard-copper and protected-plane preservation gate."""
import json,sys,hashlib
from pathlib import Path
from collections import defaultdict
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
O=Path('/workspace/cm4-hdmi-preserved');R=Path('/workspace/pixel-dash/source/pipeline/module');M=Path(sys.argv[1]);policy=json.loads(Path('/workspace/cm4-six-lcd-reroute/strict-preservation-policy.json').read_text())
for path,sha in policy['immutableSourceSha256'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha,'Immutable source changed: '+path
old=json.loads((R/'dist/module.circuit.json').read_text());new=json.loads((M/'dist/module.circuit.json').read_text());hard={};errors=[]
for typ in ['pcb_trace','pcb_via','pcb_smtpad']:
 a={q[typ+'_id']:q for q in old if q['type']==typ};b={q[typ+'_id']:q for q in new if q['type']==typ};changed=[k for k,v in a.items() if b.get(k)!=v];hard[typ]=dict(originalCount=len(a),unchangedCount=len(a)-len(changed),changedOrMissing=changed)
 if changed:errors.append(dict(kind='original-hard-copper-changed',type=typ,ids=changed))
def pours(path):
 d=defaultdict(list)
 for p in json.loads(path.read_text()):d[(p['layer'],p['net'])].append(Polygon([(v['x'],v['y']) for v in p['outer']], [[(v['x'],v['y']) for v in h] for h in p.get('holes',[])]))
 return {k:unary_union(v) for k,v in d.items()}
a=pours(R/'pours.json');b=pours(M/'pours.json');lock=json.loads((R/'ddr/frozen-layout.json').read_text());regions={l:box(*lock['protectedBoxMm']) for l in ['top','inner1','inner2','inner3','inner4','bottom']};s=json.loads((R/'frozen-inputs/protected-secondary.json').read_text())
for l in regions:regions[l]=unary_union([regions[l]]+[Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in s['windows'] if w['layer']==l])
diffs=[]
for key in a.keys()|b.keys():
 x=a.get(key,Polygon()).intersection(regions[key[0]]);y=b.get(key,Polygon()).intersection(regions[key[0]]);area=x.symmetric_difference(y).area
 if area>1e-9:diffs.append(dict(layer=key[0],net=key[1],changedAreaMm2=area))
if diffs:errors.append(dict(kind='protected-plane-changed',differences=diffs))
oldids={q['pcb_via_id'] for q in old if q['type']=='pcb_via'};drills=[dict(id=q['pcb_via_id'],net=q['net_name'],x=q['x']-50.2,y=q['y']+17) for q in new if q['type']=='pcb_via' and q['pcb_via_id'] not in oldids and lock['protectedBoxMm'][0]<=q['x']-50.2<=lock['protectedBoxMm'][2] and lock['protectedBoxMm'][1]<=q['y']+17<=lock['protectedBoxMm'][3]]
r=dict(pass_=not errors,originalHardCopper=hard,protectedPlaneChanges=diffs,extraDrillsInsideDdrBox=drills,circuitSha256=hashlib.sha256((M/'dist/module.circuit.json').read_bytes()).hexdigest(),sourcePoursSha256=hashlib.sha256((R/'pours.json').read_bytes()).hexdigest(),errors=errors,scope='Exact original hard copper and original protected plane geometry. Not connectivity, power, full SI, mechanical or software approval.')
(M/'dist/preservation.json').write_text(json.dumps(r,indent=2));print(json.dumps(dict(pass_=r['pass_'],originalCounts={k:v['unchangedCount'] for k,v in hard.items()},protectedPlaneChangeCount=len(diffs),extraDrillsInsideDdrBox=drills)));raise SystemExit(0 if r['pass_'] else 1)
