#!/usr/bin/env python3
"""Audit preserved DDR ledger and stock-model geometric binding without changing frozen files."""
import argparse,collections,copy,gzip,hashlib,importlib.util,json,pathlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=pathlib.Path);a=p.parse_args();root=pathlib.Path(__file__).resolve().parents[3];mod=root/'source/pipeline/module';ddr=mod/'ddr'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(q):return json.dumps(q,sort_keys=True,separators=(',',':')).encode()
b=a.native.read_bytes();h=sha(b);assert h=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';native=json.loads(b)
spec=importlib.util.spec_from_file_location('existing_reference_checker',ddr/'check-reference-revision.py');check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check);check.check(native)
ledger=json.loads((ddr/'reference-revision.json').read_bytes());manifest=json.loads((ddr/'frozen-layout.json').read_bytes());files={}
for rel,want in manifest['files'].items():
 f=root/rel;actual=sha(f.read_bytes()) if f.is_file() else None;files[rel]=dict(expectedSha256=want,actualSha256=actual,matches=want==actual)
negative=copy.deepcopy(native);target=next(q for q in ledger['nativeChanges'] if q['type']=='pcb_copper_pour');record=next(q for q in negative if q['type']==target['type'] and q.get(q['type']+'_id')==target['id']);record['_audit_mutation']=True
try:check.check(negative)
except ValueError as e:negative_result=str(e)
else:raise AssertionError('existing checker accepted a changed approved plane')
block=json.loads((ddr/'ddr-cpu-ram.routed.json').read_bytes());names=json.loads((ddr/'net-names.json').read_bytes());edge=json.loads((mod/'plan.json').read_bytes())['edge'];cx=(edge['x0']+edge['x1'])/2;cy=(edge['y0']+edge['y1'])/2
source={names[t['connection_name']]:t for t in block['traces'] if t['pcb_trace_id'].startswith('ddr_lane_')}
ns=collections.defaultdict(list)
for q in native:
 if q['type']=='pcb_trace' and q.get('net_name','').startswith('DDR_'):ns[q['net_name']].append(q)
def seg(qs,cx=0,cy=0):
 out=[]
 for q in qs:
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer']:
    a=(round(u['x']-cx,8),round(u['y']-cy,8));b=(round(v['x']-cx,8),round(v['y']-cy,8))
    if a!=b:out.append((u['layer'],*sorted((a,b))))
 return collections.Counter(out)
def rows(c):return [dict(geometry=list(k),multiplicity=n) for k,n in sorted(c.items())]
comparison={}
for net,q in source.items():
 s=seg([q],cx,cy);n=seg(ns[net]);comparison[net]=dict(stockSourceWireSegments=sum(s.values()),nativeWireSegments=sum(n.values()),sameQuantizedWireSegmentMultiset=s==n,sourceOnlySegments=rows(s-n),nativeOnlySegments=rows(n-s))
sv=collections.Counter((names[t['connection_name']],round(q['x']-cx,8),round(q['y']-cy,8)) for t in block['traces'] if t['pcb_trace_id'].startswith('ddr_lane_') for q in t['route'] if q['route_type']=='via')
nv=collections.Counter((q['net_name'],round(q['x'],8),round(q['y'],8)) for q in native if q['type']=='pcb_via' and q.get('net_name','').startswith('DDR_'))
old=json.loads(gzip.decompress((root/'handoff/hdmi-55x40/layout-118.circuit.json.gz').read_bytes()));oldmap={(q['type'],q.get(q['type']+'_id')):q for q in old};inventory={}
for typ in ['pcb_trace','pcb_via']:
 q=sorted([q for q in native if q['type']==typ and q.get('net_name','').startswith('DDR_')],key=lambda q:q[typ+'_id']);inventory[typ]=dict(records=len(q),canonicalSha256=sha(canon(q)),changedFrom118=[x[typ+'_id'] for x in q if x!=oldmap.get((typ,x[typ+'_id']))])
print(json.dumps(dict(scope='Existing reference checker and complete stock-model/native geometry binding audit; no changed frozen baseline, no full-wave or physical acceptance',nativeSha256=h,ledgerValidatedNativeSha256=ledger['validatedNativeSha256'],ledgerNativeChanges=len(ledger['nativeChanges']),approvedRecordsDigestCheckPassed=True,negativeChangedPlaneRejected=negative_result,manifestFileChecks=files,allManifestFilesMatch=all(q['matches'] for q in files.values()),declaredBuildCoordinateTranslationMm=[cx,cy],coordinateQuantizationMm=1e-8,nativeDdrInventory=inventory,stockNetCount=len(source),wireSegmentMatchingNetCount=sum(x['sameQuantizedWireSegmentMultiset'] for x in comparison.values()),perNetWireComparison=comparison,stockRoutedViaLocations=sum(sv.values()),nativeDdrViaLocations=sum(nv.values()),stockOnlyViaLocations=rows(sv-nv),nativeOnlyViaLocations=rows(nv-sv),modelLimit='Stock solver consumes wire-node coordinates, ideal layer transitions and fixed0.25pF vias, not native via lands/barrels or final reference pours',exactBoardModelPassed=False),indent=2))
