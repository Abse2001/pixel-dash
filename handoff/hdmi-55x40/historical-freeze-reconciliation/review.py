#!/usr/bin/env python3
"""Read-only full inherited pour-mismatch inventory; no baseline or guard changes."""
import argparse,hashlib,json,sys,importlib.util,gzip,subprocess
from pathlib import Path
from collections import defaultdict,Counter
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('native',type=Path);p.add_argument('output',type=Path);a=p.parse_args();m=a.repo/'source/pipeline/module';h=lambda b:hashlib.sha256(b).hexdigest()
inputs={str(x.relative_to(a.repo)):h(x.read_bytes()) for x in [m/'check-package-copper-freeze.py',m/'check-ddr-freeze.py',m/'frozen-inputs/baseline-model.json.gz',m/'frozen-inputs/protected-secondary.json',m/'ddr/frozen-layout.json',m/'ddr/reference-revision.json',a.repo/'source/pipeline/checks/ddr_cam.py']}
s=importlib.util.spec_from_file_location('freeze',m/'check-ddr-freeze.py');freeze=importlib.util.module_from_spec(s);s.loader.exec_module(freeze);sys.path.insert(0,str(a.repo/'source/pipeline/checks'));from ddr_cam import filled_region
base=json.loads(gzip.decompress((m/'frozen-inputs/baseline-model.json.gz').read_bytes()));lock=json.loads((m/'ddr/frozen-layout.json').read_bytes());sec=json.loads((m/'frozen-inputs/protected-secondary.json').read_bytes());ledger=json.loads((m/'ddr/reference-revision.json').read_bytes());raw=a.native.read_bytes();raw=gzip.decompress(raw) if a.native.suffix=='.gz' else raw;assert h(raw)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';native=json.loads(raw)
old=freeze.copper_net_names(base['pours']);e=base['plan']['edge'];cx,cy=(e['x0']+e['x1'])/2,(e['y0']+e['y1'])/2
new=[]
for r in native:
 if r['type']=='pcb_copper_pour':
  z=r['brep_shape'];new.append(dict(net=r['net_name'],layer=r['layer'],outer=[dict(x=v['x']+cx,y=v['y']+cy) for v in z['outer_ring']['vertices']],holes=[[dict(x=v['x']+cx,y=v['y']+cy) for v in q['vertices']] for q in z['inner_rings']]))
def geometry(rows):
 groups=defaultdict(list)
 for q in rows:
  poly=Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in ring] for ring in q.get('holes',[])])
  if not poly.is_valid:poly=filled_region(poly)
  net='SD_PWR_ON' if q['net']=='SD_PWR_ON_OUT' else q['net'];groups[q['layer'],net].append(poly)
 return {key:unary_union(polys) for key,polys in groups.items()}
for w in sec['windows']:assert freeze.digest(freeze.pour_geometry([q for q in old if q['layer']==w['layer']],w['box'],corridor=w['polygon']))==w['signature']
assert freeze.digest(freeze.pour_geometry(old,lock['protectedBoxMm']))==lock['signatures']['Reference and adjacent inner copper']
left,right=geometry(old),geometry(freeze.copper_net_names(new));windows=[dict(name='DDR',region=box(*lock['protectedBoxMm']),layer=None)]+[dict(name=w['net'],region=Polygon([(v['x'],v['y']) for v in w['polygon']]),layer=w['layer']) for w in sec['windows']];checks=0;fails=[]
for i,w in enumerate(windows):
 for key in sorted(left.keys()|right.keys()):
  if w['layer'] and key[0]!=w['layer']:continue
  x=left.get(key,Polygon()).intersection(w['region']);y=right.get(key,Polygon()).intersection(w['region'])
  if x.is_empty and y.is_empty:continue
  checks+=1;area=x.symmetric_difference(y).area;dist=None if x.is_empty!=y.is_empty else x.hausdorff_distance(y)
  if area>1e-10 or dist is None or dist>1e-9:fails.append(dict(windowIndex=i,window=w['name'],layer=key[0],net=key[1],changedAreaMm2=area,hausdorffMm=dist,oneSideEmpty=dist is None))
canon=lambda r:h(json.dumps(r,sort_keys=True,separators=(',',':')).encode());matches=[]
for q in ledger['nativeChanges']:
 r=next(r for r in native if r['type']==q['type'] and r[q['type']+'_id']==q['id']);matches.append(dict(type=q['type'],id=q['id'],matchesApprovedPost=canon(r)==q['post']))
assert all(r['matchesApprovedPost'] for r in matches)
result=dict(scope=__doc__,producerSha256=h(Path(__file__).read_bytes()),inputsSha256=inputs,nativeSha256=h(raw),baselineCommit=base['commit'],ledgerValidatedNativeSha256=ledger['validatedNativeSha256'],oldPourCount=len(old),nativePourCount=len(new),windows=len(windows),checks=checks,failures=fails,failureCount=len(fails),ddrFailureCount=sum(r['windowIndex']==0 for r in fails),secondaryFailureCount=sum(r['windowIndex']!=0 for r in fails),approvedLedgerMatches=matches,physicalBaselineSelfChecksPassed=True,uncoveredAttribution='18 post-record digests authenticate only their named records; pre-record bytes/full native13876615 and intermediate audit artifacts are not supplied by this ledger. Remaining baseline-to-native metal differences cannot be authorized from its hashes alone.',guardFailureWaived=False,manufacturingApproval=False)
a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(json.dumps({k:result[k] for k in ['checks','failureCount','ddrFailureCount','secondaryFailureCount','oldPourCount','nativePourCount']}))
