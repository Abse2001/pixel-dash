from pathlib import Path
import json,gzip,hashlib,math,collections,resource,signal
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30));signal.alarm(180)
from shapely.geometry import LineString,Point,Polygon,shape
from shapely.ops import unary_union
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();receipt=S/'contact-repair-geometry-final.json.gz';r=json.load(gzip.open(receipt));assert len(r['rows'])==127 and r['all127Passed']
for name,h in r['sourceAndInputSha256'].items():assert sha(S/name)==h
cu=json.load(open(S/'repair-inputs/copper.json'));base=json.load(open(S/'inputs4f/copper.json'));assert {k:v for k,v in cu.items()if k!='nativeSignalPours'}==base
raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());N=hashlib.sha256(raw).hexdigest();assert N==r['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';native=json.loads(raw);npours={p['pcb_copper_pour_id']:p for p in native if p['type']=='pcb_copper_pour'};nvias={p['pcb_via_id']:p for p in native if p['type']=='pcb_via'}
# Reconstruct ALL wire segments directly from currentnative, not an inputmanifestassertion.
tr=[]
for v in native:
 if v['type']!='pcb_trace':continue
 for a,b in zip(v['route'],v['route'][1:]):
  if a['route_type']==b['route_type']=='wire'and a['layer']==b['layer']and(a['x'],a['y'])!=(b['x'],b['y']):tr.append({'net':v['net_name'],'layer':a['layer'],'w':a['width'],'pts':[{'x':a['x'],'y':a['y']},{'x':b['x'],'y':b['y']}],'nativeId':v['pcb_trace_id']})
assert len(tr)==21181 and tr==cu['traces'];assert sha(S/'repair-inputs/pads.json')==sha(S/'inputs4f/pads.json')
pads=json.load(open(S/'repair-inputs/pads.json'))['pads'];padlookup=collections.defaultdict(list)
for p in pads:padlookup[(p['net'],p['ref'],p['layer'])].append(p)
pours={}
for p in cu['nativeSignalPours']:
 n=npours[p['nativeId']];b=n['brep_shape'];g=Polygon([(q['x'],q['y'])for q in b['outer_ring']['vertices']],[[ (q['x'],q['y'])for q in z['vertices']]for z in b['inner_rings']]);assert n['net_name']==p['net']and n['layer']==p['layer'];assert g.is_valid and g.equals(shape(p['polygon']));pours[p['nativeId']]=(p,g)
cache={}
def wire(i):
 if i not in cache:
  t=tr[i];l=LineString([(x['x'],x['y'])for x in t['pts']]);cache[i]=(t,l,l.buffer(t['w']/2,quad_segs=32))
 return cache[i]
counts=collections.Counter();maxdist=0.;nets=[]
for row in r['rows']:
 n=row['net'];assert row['allPadsAndModeledMetalConnected']and row['unreachableNodes']==[]
 for proof in row['nativeContactProofs']:
  kind=proof['kind'];counts[kind]+=1;ly=proof['layer']
  if kind=='wire-wire':
   i,j=proof['wireIndices'];a,al,ap=wire(i);b,bl,bp=wire(j);assert a['net']==b['net']==n and a['layer']==b['layer']==ly;assert proof['nativeIds']==[a['nativeId'],b['nativeId']];assert ap.intersects(bp)
   points=proof['points'];assert al.distance(Point(points[0]))<1e-9 and bl.distance(Point(points[1]))<1e-9
   co=proof['provenBridgeCoordinates'];bridge=Point(co[0])if len(co)==1 else LineString(co);assert unary_union([ap,bp]).covers(bridge);maxdist=max(maxdist,proof['separationMm'])
  elif kind=='wire-pour':
   a,l,g=wire(proof['wireIndex']);p,pg=pours[proof['nativePourId']];assert a['net']==p['net']==n and a['layer']==p['layer']==ly;assert g.intersects(pg);co=proof['provenBridgeCoordinates'];bridge=Point(co[0])if len(co)==1 else LineString(co);assert unary_union([g,pg]).covers(bridge)
  elif kind=='pad-pour':
   p,pg=pours[proof['nativePourId']];assert p['net']==n and p['layer']==ly;assert any(shape(q['nativePolygon']).intersects(pg)for q in padlookup[(n,proof['ref'],ly)])
  elif kind=='annular-via-pour':
   p,pg=pours[proof['nativePourId']];v=nvias[proof['nativeViaId']];assert v['net_name']==n==p['net']and ly in v['layers']and ly==p['layer'];g=Point(v['x'],v['y']).buffer(v['outer_diameter']/2,quad_segs=32).difference(Point(v['x'],v['y']).buffer(v['hole_diameter']/2,quad_segs=32));assert g.intersects(pg)
  else:raise AssertionError(kind)
 nets.append(n)
out={'scope':'Independent actual4f geometry re-read of ALL saved added-contact proofs; no field/channel solve or activewrites. Connectivity booleans not treated as sufficient geometry proof.','nativeSha256':N,'all21181WireSegmentsRebuiltFromNativeAndExact':True,'all42NativeSignalPourGeometriesExact':len(pours)==42,'padsInputByteEqualToBound4f':True,'nets':len(nets),'proofCountsIndependentlyChecked':dict(counts),'allAddedContactIntersectionsAndBridgeCoverageRecomputed':True,'maximumCenterlineContactSeparationMm':maxdist,'sourceInputHashesMatchExecutedAudit':True,'receiptSha256':sha(receipt),'sourceSha256':r['sourceAndInputSha256'],'limits':['Continuoussignalpoursareideal-lumpedcontacts; spreadingR/L/returnplane physics notqualified.','Wireandannularpolygons use32segmentarcs matchingdeclaredadapter; notsolder/processapproval.','All127graphconnectivityclaims still require independentfinalnetlistbranch/source/responseadmission; geometryproofalone notnumerical/electricalpass.'],'physicalPass':False};(P/'native-contact-geometry-peer.json').write_text(json.dumps(out,indent=2)+'\n');print(sha(P/'native-contact-geometry-peer.json'),dict(counts))
