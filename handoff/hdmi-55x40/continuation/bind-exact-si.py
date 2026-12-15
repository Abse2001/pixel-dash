#!/usr/bin/env python3
"""Bind saved SI provenance to restored exact native bytes; survey authored TMDS records."""
import argparse,gzip,hashlib,json,math,pathlib,tarfile,io
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=pathlib.Path);p.add_argument('--transfer-receipt',type=pathlib.Path,required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=a.native.read_bytes()
if a.native.suffix=='.gz':raw=gzip.decompress(raw)
h=sha(raw);assert h=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
r=json.loads(raw);old=json.loads(gzip.decompress((root/'layout-118.circuit.json.gz').read_bytes()))
with tarfile.open(root/'recovered-tmds/tx2-separate-pilot-evidence.tar.gz') as t:
 receipt=json.load(t.extractfile('tx2-separate-pilot-run/receipt.json')); plan=json.load(t.extractfile('tx2-separate-pilot-plan.json'))
 b=t.extractfile('tx2-separate-pilot-run/raw-captures.tar.gz').read()
trans=json.loads(a.transfer_receipt.read_bytes());assert trans==receipt
assert plan['native']==h and receipt['deckSha256']==plan['deckSha256'] and sha(b)==receipt['archiveSha256']
with tarfile.open(fileobj=io.BytesIO(b)) as t:
 for n,x in receipt['rawSha256'].items():assert sha(t.extractfile(n).read())==x

def key(x):return (x['type'],x.get(x['type']+'_id'))
oldmap={key(x):x for x in old if x.get(x['type']+'_id') is not None}
lanes={}
for lane in ['TX0','TX1','TX2','CLK']:
 legs={}
 for leg in ['P','N']:
  net=f'HDMI0_{lane}_{leg}';tr=[x for x in r if x['type']=='pcb_trace' and x.get('net_name')==net]
  lens={};count=0;width=set();changed=[]
  for x in tr:
   if oldmap.get(key(x))!=x:changed.append(x['pcb_trace_id'])
   for u,v in zip(x['route'],x['route'][1:]):
    if u.get('route_type')==v.get('route_type')=='wire' and u.get('layer')==v.get('layer'):
     layer=u['layer'];d=math.hypot(v['x']-u['x'],v['y']-u['y']);lens[layer]=lens.get(layer,0)+d;count+=1;width.add(u['width'])
  legs[leg]=dict(traceRecords=len(tr),canonicalTraceRecordsSha256=sha(canon(sorted(tr,key=lambda x:x['pcb_trace_id']))),changedFrom118=changed,sameLayerCenterlineLengthMm=sum(lens.values()),lengthByLayerMm=lens,wireSegments=count,widthsMm=sorted(width),method='Sum consecutive same-layer wire node distances, excluding vias, pad extents and fixture tabs; not electrical delay')
 lanes[lane]=dict(legs=legs,absoluteCenterlineLengthDifferenceMm=abs(legs['P']['sameLayerCenterlineLengthMm']-legs['N']['sameLayerCenterlineLengthMm']))
pours=[]
for x in r:
 if x['type']=='pcb_copper_pour' and oldmap.get(key(x))!=x:
  pours.append(dict(id=x['pcb_copper_pour_id'],net=x.get('net_name'),layer=x.get('layer'),canonicalSha256=sha(canon(x))))
print(json.dumps(dict(scope='Exact native identity and archival metadata binding plus authored TMDS geometry inventory; no deck extraction replay or calibrated electrical acceptance',nativeSha256=h,nativeBytes=len(raw),nativeRecords=len(r),transferPilotReceiptCanonicalSha256=sha(canon(trans)),transferReceiptEqualsSealedReceipt=True,pilotNativeIdentityMatchesRestoredBytes=True,pilotRawHashesVerified=len(receipt['rawSha256']),pilotDeckSha256=plan['deckSha256'],deckBytesRecovered=False,lanes=lanes,changedPoursFrom118=pours,returnPathsElectricallyVerified=False,complianceEstablished=False),indent=2))
