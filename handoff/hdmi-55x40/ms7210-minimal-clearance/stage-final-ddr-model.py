#!/usr/bin/env python3
"""Stage separately named analytical route input with only the native DQS1 jog; never edit frozen source."""
import argparse,collections,copy,gzip,hashlib,json,pathlib,shutil
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--repository',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[3]);a=p.parse_args();root=a.repository.resolve();mod=root/'source/pipeline/module';ddr=mod/'ddr'
def sha(b):return hashlib.sha256(b).hexdigest()
b=a.native.read_bytes();b=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;assert sha(b)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';native=json.loads(b);raw=(ddr/'ddr-cpu-ram.routed.json').read_bytes();assert sha(raw)=='09fd4ae8e3576e8f91df137a2935ea65a7adbab35bd43a0753491e4327753866';block=json.loads(raw);before=copy.deepcopy(block);names=json.loads((ddr/'net-names.json').read_bytes());edge=json.loads((mod/'plan.json').read_bytes())['edge'];cx=(edge['x0']+edge['x1'])/2;cy=(edge['y0']+edge['y1'])/2
# Exact source/native difference found by the independent binding audit, used only after revalidation below.
start=(-2.6417,-2.909);end=(-2.1001,-2.909)
nodes=[start,(-2.4801,-2.909),(-2.3801,-2.927),(-2.2201,-2.927),(-2.1201,-2.909),end]
changed=[]
for ti,t in enumerate(block['traces']):
 if not t['pcb_trace_id'].startswith('ddr_lane_') or names[t['connection_name']]!='DDR_DQS1':continue
 for i,(u,v) in enumerate(zip(t['route'],t['route'][1:])):
  xy=lambda q:(round(q['x']-cx,8),round(q['y']-cy,8))
  if u.get('layer')==v.get('layer')=='top' and (xy(u),xy(v)) in [(start,end),(end,start)]:
   seq=nodes if xy(u)==start else nodes[::-1]
   insert=[dict(u,x=x+cx,y=y+cy) for x,y in seq[1:-1]];t['route'][i+1:i+1]=insert;changed.append(dict(traceIndex=ti,traceId=t['pcb_trace_id'],segmentIndex=i,nativeNodesMm=seq));break
assert len(changed)==1
# Prove every pre-existing node/object is unchanged apart from these four inserted wire nodes.
rollback=copy.deepcopy(block);d=changed[0];del rollback['traces'][d['traceIndex']]['route'][d['segmentIndex']+1:d['segmentIndex']+5];assert rollback==before

def segments(qs,cx=0,cy=0):
 out=[]
 for q in qs:
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer']:
    z=tuple(sorted(((round(u['x']-cx,8),round(u['y']-cy,8)),(round(v['x']-cx,8),round(v['y']-cy,8)))))
    if z[0]!=z[1]:out.append((u['layer'],*z))
 return collections.Counter(out)
verified=[]
for t in block['traces']:
 if t['pcb_trace_id'].startswith('ddr_lane_'):
  net=names[t['connection_name']];n=[q for q in native if q['type']=='pcb_trace' and q.get('net_name')==net];assert segments([t],cx,cy)==segments(n),net;verified.append(net)
assert len(verified)==50
assert not a.output.exists(),'Use a new isolated output directory'
(a.output/'si').mkdir(parents=True);(a.output/'ddr').mkdir()
inputs={}
for f in (mod/'si').glob('*.py'):
 shutil.copyfile(f,a.output/'si'/f.name);inputs[str(f.relative_to(root))]=sha(f.read_bytes())
shutil.copyfile(ddr/'net-names.json',a.output/'ddr/net-names.json');out=json.dumps(block,separators=(',',':')).encode();(a.output/'ddr/ddr-cpu-ram.routed.json').write_bytes(out)
report=dict(scope='Separate analytical input with final native wire-centerline projection; original frozen source and ledger untouched; native physical via/reference limitations retained',nativeSha256=sha(b),approvedSourceSha256=sha(raw),analysisRouteSha256=sha(out),nativeWireSegmentNetMatches=verified,coordinateQuantizationMm=1e-8,changes=changed,rollbackEqualsApprovedSource=True,copiedUnmodifiedSolverHashes=inputs,runCommand='DDR_STACKUP=JLC06101H-3313 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 si/ddr_si3.py',frozenManifestUpdated=False,fullNativeModelPassed=False)
(a.output/'input-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
