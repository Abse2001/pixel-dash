#!/usr/bin/env python3
"""Recheck reported courtyard pairs using native placements and explicit conservative bodies. Does not approve assembly process."""
import argparse,ast,gzip,hashlib,json
from pathlib import Path
from shapely.geometry import box
from shapely.affinity import rotate
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('plan',type=Path);p.add_argument('legacy',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
def sha(b):return hashlib.sha256(b).hexdigest()
b=a.native.read_bytes();c=json.loads(b);pb=a.plan.read_bytes();plan=json.loads(gzip.decompress(pb) if a.plan.suffix=='.gz' else pb)
# Reuse the documented conservative maximum-body table, never execute old checker.
tree=ast.parse(a.legacy.read_text());sizes=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(n,ast.Name) and n.id=='sizes' for n in x.targets))
# Explicit native-only passive MPN package contracts, not guessed from footprint bounds.
extra={'CC0402JRNPO9BN270':(1.1,.6),'GRM0335C1H200JA01D':(.66,.36),'0402CG220J500NT':(1.1,.6)}
s={r['source_component_id']:r for r in c if r['type']=='source_component'};pc={r['pcb_component_id']:r for r in c if r['type']=='pcb_component'};parts={r['name']:r for r in plan['parts']}
rows=[];errors=[]
def body(q,src):
 recipe=parts.get(src['name'],{}).get('part');mpn=src.get('manufacturer_part_number')
 dims=extra.get(mpn) if recipe=='native-source-map-only' else sizes.get(recipe)
 if dims is None:raise ValueError('Unsupported maximum body: '+src['name']+' '+str(recipe)+' '+str(mpn))
 x,y=q['center']['x'],q['center']['y'];w,h=dims
 return rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),q['rotation'],origin=(x,y)),dims
for r in c:
 if 'error' not in r['type']:continue
 if r['type']!='pcb_courtyard_overlap_error':errors.append({'reason':'Unsupported diagnostic','type':r['type']});continue
 try:
  q1,q2=[pc[k] for k in r['pcb_component_ids']];s1,s2=[s[q['source_component_id']] for q in (q1,q2)];b1,d1=body(q1,s1);b2,d2=body(q2,s2);gap=b1.distance(b2);area=b1.intersection(b2).area
  passed=q1['layer']!=q2['layer'] or (area==0 and gap>=.1-1e-9)
  row={'parts':[s1['name'],s2['name']],'bodyMm':[d1,d2],'gapMm':gap,'overlapMm2':area,'sameSide':q1['layer']==q2['layer'],'passed':passed};rows.append(row)
  if not passed:errors.append(row)
 except (KeyError,ValueError) as exc:errors.append({'reason':str(exc)})
report={'passed':not errors,'nativeSha256':sha(b),'recipeSha256':sha(pb),'legacyTableSha256':sha(a.legacy.read_bytes()),'checkerSha256':sha(Path(__file__).read_bytes()),'reportedPairs':len(rows),'minimumBodyGapMm':min((r['gapMm'] for r in rows if r['sameSide']),default=None),'failures':errors,'checks':rows,'extraMpnBodyContractsMm':extra,'manufacturingApproval':False,'scope':'Only reported courtyard diagnostic pairs, using actual native placement and existing conservative body table plus explicitly named passive package envelopes; no blanket acceptance of every component pair or assembly process.'}
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2));raise SystemExit(bool(errors))
