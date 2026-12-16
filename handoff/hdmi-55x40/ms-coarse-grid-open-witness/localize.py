"""Read-only native/operator via-grid witness; no EM and no board writes."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import pathlib,sys,json,gzip,hashlib
p=pathlib.Path('/workspace/hdmi-ms-common4f-grounded-ep-aabb')
# Reuse only exact saved-operator edge graph decoding prefix, never its audit/output portion.
code=pathlib.Path(__file__).with_name('saved-operator-graph-prefix.py').read_text();assert hashlib.sha256(code.encode()).hexdigest()=='873f58479c66805423781f46022117075bb90c2a5f8180a12c6153fbafa8f2c6'
sys.argv=['localize',str(p)];exec(compile(code,'saved-operator-graph-prefix','exec'))
native=pathlib.Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz');nb=gzip.decompress(native.read_bytes());assert hashlib.sha256(nb).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';board=json.loads(nb);top=json.loads((p/'pec-topology.json').read_text());result=[]
for v in board:
 if v['type']!='pcb_via' or v.get('net_name')not in ['HDMI0_TX0_P','HDMI0_CLK_P']:continue
 x,y=v['x'],v['y'];ri=v['hole_diameter']/2;ro=ri+float(json.loads((p/'receipt.json').read_text())['assumptions']['viaWallEngineeringAssumptionMm']);assert ro<=v['outer_diameter']/2
 ix=np.flatnonzero(abs(coords[0]-x)<=.14);iy=np.flatnonzero(abs(coords[1]-y)<=.14);iz=np.flatnonzero((coords[2][:-1]>=-.5162001)&(coords[2][1:]<=.5162001));cols=[]
 for i in ix:
  for j in iy:
   rad=float(np.hypot(coords[0][i]-x,coords[1][j]-y));flags=pec[iz,j,i,2]
   if ri-1e-9<=rad<=ro+1e-9 or flags.any():cols.append({'XYmm':[float(coords[0][i]),float(coords[1][j])],'radiusMm':rad,'insideDeclaredCircularBarrelAnnulus':bool(ri<=rad<=ro),'verticalPecEdgeCount':int(flags.sum()),'verticalZIntervals':[[float(coords[2][k]),float(coords[2][k+1])]for k in iz[flags]],'components':sorted(set(int(labels[node([i,j,k])])for k in iz[flags]))})
 # All local PEC nodes at each relevant layer, with observed component roots.
 layers={}
 for ly,z in [('top',.4987),('inner3',-.109),('bottom',-.4987)]:
  k=index([x,y,z])[2];rows=[]
  for i in ix:
   for j in iy:
    root=int(labels[node([i,j,k])]);
    if ((coords[0][i]-x)**2+(coords[1][j]-y)**2)**.5<=.126:rows.append({'XYmm':[float(coords[0][i]),float(coords[1][j])],'component':root,'outgoingPecAxes':np.flatnonzero(pec[k,j,i,:]).tolist()})
  layers[ly]={'actualZmm':float(coords[2][k]),'nodesWithinLandRadius':rows}
 lane=v['net_name'].split('_')[1];source=top['terminals']['source_'+lane]['P']['pecComponent'];receiver=top['terminals']['receiver_'+lane]['P']['pecComponent'];result.append({'viaId':v['pcb_via_id'],'net':v['net_name'],'nativeXYmm':[x,y],'nativeHoleMm':v['hole_diameter'],'nativeLandMm':v['outer_diameter'],'declaredBarrelInnerOuterRadiusMm':[ri,ro],'sourceComponent':source,'receiverComponent':receiver,'nearbyXlinesMm':coords[0][ix].tolist(),'nearbyYlinesMm':coords[1][iy].tolist(),'annulusOrPecColumns':cols,'layerSamples':layers,'proposedBarrelMidwallXY':[x+(ri+ro)/2,y]})
out={'scope':'Saved numerical graph/native barrel witness only; not native connectivity failure or proposed copper edit.','nativeSha256':hashlib.sha256(nb).hexdigest(),'operatorSha256':hashlib.sha256(raw).hexdigest(),'graphPrefixSourceSha256':hashlib.sha256(code.encode()).hexdigest(),'viaWallMm':float(json.loads((p/'receipt.json').read_text())['assumptions']['viaWallEngineeringAssumptionMm']),'vias':result}
pathlib.Path('/workspace/hdmi-ms-open-localization/via-grid-witness.json').write_text(json.dumps(out,indent=2)+'\n')
# Local native centerline segments versus actual in-copper PEC grid edges on inner3.
from shapely.geometry import LineString,Point
zidx=index([0,0,-.109])[2];segments=[]
for tr in board:
 if tr['type']!='pcb_trace' or tr.get('net_name')not in ['HDMI0_TX0_P','HDMI0_CLK_P']:continue
 for sn,(a,b)in enumerate(zip(tr['route'],tr['route'][1:])):
  if a.get('layer')!='inner3' or b.get('layer')!='inner3':continue
  line=LineString([(a['x'],a['y']),(b['x'],b['y'])]);w=min(a['width'],b['width']);region=line.buffer(w/2);xmin,ymin,xmax,ymax=region.bounds;es=[]
  for ax in [0,1]:
   xx=(coords[0][:-1]+coords[0][1:])/2 if ax==0 else coords[0]; yy=coords[1]if ax==0 else(coords[1][:-1]+coords[1][1:])/2
   for i in np.flatnonzero((xx>=xmin)&(xx<=xmax)):
    for j in np.flatnonzero((yy>=ymin)&(yy<=ymax)):
     if region.covers(Point(float(xx[i]),float(yy[j]))):
      es.append({'axis':ax,'midpointMm':[float(xx[i]),float(yy[j])],'isPEC':bool(pec[zidx,j,i,ax]),'component':int(labels[node([i,j,zidx])]),'nodeXYZindex':[int(i),int(j),int(zidx)]})
  roots=sorted(set(q['component']for q in es if q['isPEC']));segments.append({'traceId':tr['pcb_trace_id'],'net':tr['net_name'],'segment':sn,'Amm':[a['x'],a['y']],'Bmm':[b['x'],b['y']],'widthMm':w,'lengthMm':line.length,'gridEdgesWithMidpointInNativeSegment':len(es),'pecEdgeCount':sum(q['isPEC']for q in es),'pecRoots':roots,'allSelectedEdges':es})
pathlib.Path('/workspace/hdmi-ms-open-localization/inner3-segment-witness.json').write_text(json.dumps({'nativeSha256':out['nativeSha256'],'operatorSha256':out['operatorSha256'],'actualInner3GridZmm':float(coords[2][zidx]),'segments':segments},indent=2)+'\n')
print(json.dumps([dict((k,q[k])for k in ['traceId','segment','Amm','Bmm','pecEdgeCount','pecRoots'])for q in segments],indent=2))
