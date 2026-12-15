#!/usr/bin/env python3
"""Bounded read-only joint packing of recorded held62 clear passive poses."""
import argparse,functools,hashlib,json,math,time
from pathlib import Path
from shapely.geometry import box
from shapely.affinity import rotate
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('contract',type=Path);p.add_argument('poses',type=Path);p.add_argument('output',type=Path);p.add_argument('--extra',type=Path,action='append',default=[]);p.add_argument('--seconds',type=float,default=40);a=p.parse_args()
c=json.loads(a.contract.read_bytes());raw=a.poses.read_bytes();s=json.loads(raw);assert s['contractSha256']==H(a.contract.read_bytes())and s['nativeSha256']==c['nativeSha256']
parts={q['ref']:q for q in c['parts']};sites={q['ref']:q['nearestClear']for q in s['results']};assert set(sites)==set(parts)
extraHashes=[]
for path in a.extra:
 eraw=path.read_bytes();extraHashes.append(H(eraw));extra=json.loads(eraw)
 assert extra['nativeSha256']==s['nativeSha256']and extra['contractSha256']==s['contractSha256']
 for q in extra['results']:
  assert q['ref']in sites
  sites[q['ref']]=q['nearestClear']
geo={};sid={};ids={};number=0
for ref,arr in sites.items():
 ids[ref]=[]
 for index,q in enumerate(arr):
  x,y=q['centerMm'];angle=q['rotation'];part=parts[ref];w,h=part['bodyMaxMm'][:2];pw,ph=part['landTemplate']['padDimensionsMm']
  b=rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),angle,origin=(x,y));pads=[]
  for v in q['pads']:
   px,py=v['centerMm'];pads.append(rotate(box(px-pw/2,py-ph/2,px+pw/2,py+ph/2),angle,origin=(px,py)))
  geo[number]=(q['side'],b,pads);sid[number]=(ref,index);ids[ref].append(number);number+=1
@functools.lru_cache(maxsize=400000)
def compatible(i,j):
 si,bi,pi=geo[i];sj,bj,pj=geo[j]
 if si!=sj:return True
 return bi.distance(bj)>=.1-1e-9 and all(x.distance(y)>=.15-1e-9 for x in pi for y in pj)
visits=0;best={};solution=None;start=time.monotonic();timed=False
def solve(chosen,domains):
 global visits,best,solution,timed
 visits+=1
 if len(chosen)>len(best):best=chosen.copy()
 if not domains:solution=chosen.copy();return True
 if visits>=1000000 or time.monotonic()-start>a.seconds:timed=True;return False
 ref=min(domains,key=lambda r:(len(domains[r]),0 if parts[r]['kind']=='capacitor'else 1,r))
 for i in domains[ref]:
  rest={r:[j for j in arr if compatible(min(i,j),max(i,j))]for r,arr in domains.items()if r!=ref}
  if any(not arr for arr in rest.values()):continue
  chosen[ref]=i
  if solve(chosen,rest):return True
  chosen.pop(ref)
  if timed:return False
 return False
eligible={ref:arr for ref,arr in ids.items()if arr}
pairConflicts=[]
names=sorted(eligible)
for index,left in enumerate(names):
 for right in names[index+1:]:
  if not any(compatible(min(i,j),max(i,j))for i in eligible[left]for j in eligible[right]):pairConflicts.append([left,right])
solve({},eligible)
selected=solution if solution is not None else best
checks=[]
for i in selected.values():
 for j in selected.values():
  if i<j:assert compatible(i,j)
out=dict(scope=__doc__,producerSha256=H(Path(__file__).read_bytes()),contractSha256=H(a.contract.read_bytes()),poseInputSha256=H(raw),extraPoseInputSha256=extraHashes,nativeSha256=s['nativeSha256'],candidateCounts={r:len(arr)for r,arr in sites.items()},
 all46JointPackFound=solution is not None and len(solution)==46,eligibleSubsetPacked=solution is not None,
 missingIndividualSites=[ref for ref,arr in ids.items()if not arr],eligibleCount=len(eligible),
 unavoidableRecordedCandidatePairConflicts=pairConflicts,
 boundedSearchExhausted=solution is None and not timed,limitReached=timed,visits=visits,elapsedSeconds=time.monotonic()-start,
 selected=[dict(ref=r,**sites[r][sid[i][1]])for r,i in sorted(selected.items())],selectedCount=len(selected),
 limits=['Read-only independent candidate packing, not native placement or routes','Uses only up to24 recorded nearest clear poses per part; no-fit is not proof of infeasibility',
 'Same-side body gap.1mm and all intercomponent assembly lands.15mm including same-net lands','No new vias; current fixed copper and all438 protected regions screened by upstream pose producer',
 'Manufacturing mask/paste, new routes, decoupling return/loop, SI and final complete export gates remain'],manufacturingHold=True)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items()if k in ['all46JointPackFound','selectedCount','visits','limitReached','elapsedSeconds']}))
