#!/usr/bin/env python3
"""Read-only nearest rigid BOTTOM AVC translation; actual retained drills are not presumed movable."""
import pathlib,json,gzip,hashlib,math,sys,argparse
import numpy as np
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('catalogue',type=pathlib.Path);p.add_argument('primitive_module',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();raw=gzip.decompress(a.native.read_bytes());assert hashlib.sha256(raw).hexdigest()=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';cb=a.catalogue.read_bytes();assert hashlib.sha256(cb).hexdigest()=='01520fc4171ffde52e10db26cbd1cfd5931251f8e9078f43ed65ec7d7c5889c4';cat=json.loads(cb);r=json.loads(raw);sys.path.insert(0,str(a.primitive_module));from native_pad_geometry import smtpad_core_radius,IMPLEMENTATION_SHA256
assert IMPLEMENTATION_SHA256=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
src={q['source_component_id']:q for q in r if q['type']=='source_component'};pcs={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'};names={k:src[v['source_component_id']]['name'] for k,v in pcs.items()};sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};labels={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')}
avc=next(q for q in pcs.values() if names[q['pcb_component_id']]=='U_VIDEO_ISO');cid=avc['pcb_component_id'];assert avc['layer']=='bottom' and avc['rotation']==0;cx,cy=avc['center']['x'],avc['center']['y'];assert (cx,cy)==(-17.6,-13.5);bodywh=cat['byMpn']['SN74AVC24T245NMUR']['bodyMaxMm'];assert bodywh==[4.6,10.1]
def net(q):
 port=pp.get(q.get('pcb_port_id'),{});s=sp.get(port.get('source_port_id'),{});return labels.get(s.get('subcircuit_connectivity_map_key'),'unresolved:'+q['pcb_smtpad_id'])
pads=[q for q in r if q['type']=='pcb_smtpad' and q.get('pcb_component_id')==cid];assert len(pads)==83 and all(q['shape']=='circle' for q in pads);xy=np.array([[q['x']-cx,q['y']-cy] for q in pads]);rad=np.array([q['radius'] for q in pads]);nets=[net(q) for q in pads]
fixed=[];ddr=[];bodies=[];unknown=[];drills=[];mount=[]
for q in r:
 t=q['type']
 if t=='pcb_component' and q['pcb_component_id']!=cid and q['layer']=='bottom' and not names[q['pcb_component_id']].startswith('TP_'):
  s=src[q['source_component_id']];entry=cat['byMpn'].get(s.get('manufacturer_part_number'));binding=cat['byBaselineSource'].get(s['source_component_id']);canon=hashlib.sha256(json.dumps(s,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  if entry is None and binding and binding['sourceComponentSha256']==canon:entry=binding
  if any(v['sourceComponentId']==s['source_component_id'] and v['sourceComponentSha256']==canon and v['pcbComponentSha256']==hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest() for v in cat['reviewedUnpopulatedComponents']):continue
  x,y=q['center']['x'],q['center']['y']
  if entry:
   w,h=entry['bodyMaxMm'];g=rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),q.get('rotation',0),origin=(x,y))
  else:w,h=q['width'],q['height'];g=box(x-w/2,y-h/2,x+w/2,y+h/2);unknown.append(names[q['pcb_component_id']])
  bodies.append((names[q['pcb_component_id']],g))
 if t=='pcb_smtpad':
  n=net(q);g,rr=smtpad_core_radius(q)
  if q.get('pcb_component_id')!=cid and q['layer']=='bottom':fixed.append((q['pcb_smtpad_id'],n,g,rr))
  if n.startswith('DDR_'):ddr.append((q['pcb_smtpad_id'],g,rr))
 if t in ['pcb_via','pcb_hole']:
  ident=q.get('pcb_via_id',q.get('pcb_hole_id'));hole=q['hole_diameter'];drills.append(dict(id=ident,x=q['x'],y=q['y'],radius=hole/2,net=q.get('net_name','NPTH')))
  if t=='pcb_hole':mount.append((ident,Point(q['x'],q['y']),hole/2))
  if t=='pcb_via' and q['net_name'].startswith('DDR_'):ddr.append((ident,Point(q['x'],q['y']),q['outer_diameter']/2))
 if t=='pcb_trace' and q.get('net_name','').startswith('DDR_'):
  for i,(u,v) in enumerate(zip(q['route'],q['route'][1:])):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):ddr.append((q['pcb_trace_id']+':'+str(i),LineString([(u['x'],u['y']),(v['x'],v['y'])]),u['width']/2))
bt=STRtree([q[1] for q in bodies]);pt=STRtree([q[2] for q in fixed]);dt=STRtree([q[1] for q in ddr]);pmax=max(q[3] for q in fixed);dmax=max(q[2] for q in ddr);dv=np.array([[q['x'],q['y']] for q in drills]);dr=np.array([q['radius'] for q in drills]);edge=box(-27.3,-19.8,27.3,19.8);results=[];blocked=[];counters={k:0 for k in ['scanned','bodyOrMountRejected','fixedPadRejected','ddrRejected','drillRejected','qualifiedScopedPoses']}
poses=[(x/10,y/10) for x in range(-230,-89) for y in range(-147,-99)];poses.sort(key=lambda z:math.dist(z,(cx,cy)))
for x,y in poses:
 counters['scanned']+=1;b=box(x-bodywh[0]/2,y-bodywh[1]/2,x+bodywh[0]/2,y+bodywh[1]/2)
 if not edge.covers(b) or any(b.distance(bodies[int(j)][1])<.1-1e-9 for j in bt.query(b.buffer(.101))) or any(b.distance(g)<max(rr+.5,2.45)-1e-9 for _,g,rr in mount):counters['bodyOrMountRejected']+=1;continue
 points=xy+np.array([x,y]);badpad=[];badddr=[]
 for i,(px,py) in enumerate(points):
  point=Point(px,py)
  for j in pt.query(point.buffer(.15+rad[i]+pmax)):
   ident,n,g,rr=fixed[int(j)]
   if n!=nets[i] and point.distance(g)-rr-rad[i]<.15-1e-9:badpad.append(ident)
  if badpad:break
  for j in dt.query(point.buffer(.5+rad[i]+dmax)):
   ident,g,rr=ddr[int(j)]
   dd=point.distance(g)-rr-rad[i]
   if dd<.5-1e-9:badddr.append(dict(id=ident,pad=pads[i]['pcb_smtpad_id'],padNet=nets[i],gapMm=dd))
 if badpad:counters['fixedPadRejected']+=1;continue
 gap=np.sqrt(np.sum((points[:,None,:]-dv[None,:,:])**2,axis=2))-rad[:,None]-dr[None,:];pi,vi=np.where(gap<.2-1e-9);hit={}
 for padidx,viaidx in zip(pi,vi):
  v=drills[int(viaidx)];ident=v['id'];d=float(gap[padidx,viaidx])
  if ident not in hit or d<hit[ident]['minimumPadGapMm']:hit[ident]=dict(v,minimumPadGapMm=d,pad=pads[int(padidx)]['pcb_smtpad_id'])
 item=dict(centerMm=[x,y],translationMm=[x-cx,y-cy],distanceMm=math.dist((x,y),(cx,cy)),retainedDrillPadConflicts=len(pi),blockingDrills=list(hit.values()),minimumAllDrillToPadGapMm=float(gap.min()),reviewedAndFallbackBodyScreenPassed=True,allFixedForeignPadsAndProjectedDdrPassed=not badddr,ddrGuardFindings=badddr)
 if badddr:counters['ddrRejected']+=1;blocked.append(item);continue
 if len(pi):counters['drillRejected']+=1
 else:counters['qualifiedScopedPoses']+=1
 results.append(item)
results.sort(key=lambda q:(q['retainedDrillPadConflicts'],q['distanceMm']));best=results[:12];blocked.sort(key=lambda q:(len(q['ddrGuardFindings']),q['retainedDrillPadConflicts'],q['distanceMm']))
out=dict(scope=__doc__,nativeSha256=hashlib.sha256(raw).hexdigest(),catalogueSha256=hashlib.sha256(cb).hexdigest(),scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),padHelperSha256=IMPLEMENTATION_SHA256,searchWindowMm=dict(x=[-23,-9],y=[-14.7,-10]),gridMm=.1,sourceRef='U_VIDEO_ISO',fixedDdrBulk='C_BULK_DDR_RAM2',rigidPads=83,rotationAndLayerUnchanged=True,counters=counters,best=best,leastBlockedByDdr=blocked[:5],unqualifiedFixedBodiesUsingOnlyNativeEnvelope=unknown,limits=['Finite search window is not proof of global infeasibility','NonDDRtrace/vialand/pour cuts and all net reconnections remain separate','Native envelopes for unresolved fixed parts are only opportunity bounds, not primary body proofs','Mounthead2.45mm radius is an engineering opportunity target, not vendor acceptance','No retained drill is declared obsolete or movable by this result'],wholeBoardPlacementPassed=False,inputNativeModified=False,manufacturingHold=True);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'counters':counters,'best':[{k:v for k,v in q.items() if k!='blockingDrills'} for q in best[:2]],'blocked':[{k:v for k,v in q.items() if k not in ['blockingDrills','ddrGuardFindings']} for q in blocked[:2]]},indent=2))
