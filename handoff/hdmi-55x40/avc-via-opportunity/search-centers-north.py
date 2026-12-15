#!/usr/bin/env python3
"""Read-only fine TOP AVC translations/quarterturns; prioritize fewer retained drill conflicts before expensive copper tests."""
import argparse,pathlib,gzip,json,hashlib,math,sys,collections
import numpy as np
from shapely.affinity import rotate
from shapely import STRtree
from shapely.geometry import Point,LineString,Polygon,box
p=argparse.ArgumentParser();p.add_argument('native');p.add_argument('helper');p.add_argument('catalogue');p.add_argument('out');a=p.parse_args();b=gzip.decompress(pathlib.Path(a.native).read_bytes());assert hashlib.sha256(b).hexdigest()=='9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7';r=json.loads(b);sys.path.insert(0,a.helper);from native_pad_geometry import smtpad_core_radius,IMPLEMENTATION_SHA256
assert IMPLEMENTATION_SHA256=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c';cid='pcb_component_adv_U_VIDEO_ISO';pc=next(q for q in r if q.get('pcb_component_id')==cid and q['type']=='pcb_component');assert pc['layer']=='bottom' and pc['center']==dict(x=-17.6,y=-13.5)
sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};nn={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')}
def net(q):
 k=sp.get(pp.get(q.get('pcb_port_id'),{}).get('source_port_id'),{}).get('subcircuit_connectivity_map_key');return nn.get(k,'UNRESOLVED:'+str(k)+(':'+q['pcb_smtpad_id'] if k is None else ''))
def ddr(n):return n.startswith('DDR_') or n.startswith('VREF') or n=='VDDS_DDR'
pads=[q for q in r if q['type']=='pcb_smtpad' and q.get('pcb_component_id')==cid];assert len(pads)==83 and all(q['shape']=='circle' and q['radius']==.125 for q in pads);xy=np.array([[q['x']+17.6,q['y']+13.5] for q in pads])*np.array([-1,1]);nets=[net(q) for q in pads];holes=[q for q in r if q['type'] in ['pcb_via','pcb_hole']];hv=np.array([[q['x'],q['y']] for q in holes]);hr=np.array([q['hole_diameter']/2 for q in holes]);hid=[q.get('pcb_via_id',q.get('pcb_hole_id')) for q in holes];ranked=[];hist=collections.Counter()
cb=pathlib.Path(a.catalogue).read_bytes();assert hashlib.sha256(cb).hexdigest()=='24ef27ed4afacd580464f7a8e7dc16d62ea08fdc31bef3f78fc79703b0f8b39e';catalogue=json.loads(cb);src={q['source_component_id']:q for q in r if q['type']=='source_component'};bodies=[];unknown=[]
for q in r:
 if q['type']!='pcb_component' or q['pcb_component_id']==cid or q['layer']!='top':continue
 source=src[q['source_component_id']];entry=catalogue['byMpn'].get(source.get('manufacturer_part_number'));fallback=catalogue['byBaselineSource'].get(source['source_component_id']);sd=hashlib.sha256(json.dumps(source,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 if entry is None and fallback and fallback['sourceComponentSha256']==sd:entry=fallback
 if entry is None:unknown.append(dict(ref=source['name'],center=q['center'],mpn=source.get('manufacturer_part_number')));continue
 x,y=q['center']['x'],q['center']['y'];w,h=entry['bodyMaxMm'];bodies.append((source['name'],rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),q.get('rotation',0),origin=(x,y))))
bt=STRtree([q[1] for q in bodies]);edge=Polygon([(q['x'],q['y']) for q in next(q for q in r if q['type']=='pcb_board')['outline']]).buffer(-.2);mounts=[Point(q['x'],q['y']) for q in holes if q['type']=='pcb_hole'];reject=collections.Counter()
for rot in [90,270]:
 ang=math.radians(rot);m=np.array([[math.cos(ang),-math.sin(ang)],[math.sin(ang),math.cos(ang)]])
 for ix in range(-24,17):
  for iy in range(0,53):
   x,y=-16+ix*.025,-15.5+iy*.025
   body=box(x-5.05,y-2.3,x+5.05,y+2.3)
   if not edge.covers(body) or any(body.distance(mp)<2.45-1e-9 for mp in mounts):reject['boardOrMount']+=1;continue
   if any(body.distance(bodies[int(j)][1])<.1-1e-9 for j in bt.query(body.buffer(.101))):reject['knownBody']+=1;continue
   pts=xy@m.T+np.array([x,y]);gap=np.sqrt(np.sum((pts[:,None,:]-hv[None,:,:])**2,axis=2))-.125-hr[None,:];pi,hi=np.where(gap<.2-1e-9);uniq=sorted(set(hi));hist[len(uniq)]+=1;ranked.append(dict(centerMm=[x,y],rotation=rot,mirrorX=True,distanceMm=math.hypot(ix*.025,iy*.025),drillConflictObjects=len(uniq),drillConflictPairs=len(pi),drillWitnesses=[dict(id=hid[h],minimumPadGapMm=float(gap[:,h].min())) for h in uniq],minimumAllDrillPadGapMm=float(gap.min())))
ranked.sort(key=lambda q:(q['drillConflictObjects'],q['drillConflictPairs'],q['distanceMm']))
cu=[];guards=[]
def add(q,kind,n,ly,g,rr=0,seg=None):
 assert g.is_valid
 obj=dict(id=q.get(q['type']+'_id'),kind=kind,net=n,layer=ly,core=g,radius=rr,segment=seg)
 if ly=='top':cu.append(obj)
 if ddr(n) and kind!='pour':guards.append(obj)
for q in r:
 t=q['type']
 if t=='pcb_smtpad' and q.get('pcb_component_id')!=cid:g,rr=smtpad_core_radius(q);add(q,'pad',net(q),q['layer'],g,rr)
 elif t=='pcb_trace':
  for i,(u,v) in enumerate(zip(q['route'],q['route'][1:])):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):add(q,'track',q['net_name'],u['layer'],LineString([(u['x'],u['y']),(v['x'],v['y'])]),max(u['width'],v['width'])/2,i)
 elif t=='pcb_via':
  for ly in q['layers']:add(q,'via',q['net_name'],ly,Point(q['x'],q['y']),q['outer_diameter']/2)
 elif t=='pcb_copper_pour':
  z=q['brep_shape'];add(q,'pour',q['net_name'],q['layer'],Polygon([(w['x'],w['y']) for w in z['outer_ring']['vertices']],[[(w['x'],w['y']) for w in h['vertices']] for h in z.get('inner_rings',[])]))
def broad(q):return q['core'].buffer(q['radius'],quad_segs=32) if q['radius'] else q['core']
ct=STRtree([broad(q) for q in cu]);gt=STRtree([broad(q) for q in guards]);tested=[]
for z in ranked[:160]:
 rot,x,y=z['rotation'],*z['centerMm'];ang=math.radians(rot);m=np.array([[math.cos(ang),-math.sin(ang)],[math.sin(ang),math.cos(ang)]]);pts=xy@m.T+np.array([x,y]);ch=[];dh=[]
 for i,(px,py) in enumerate(pts):
  pt=Point(px,py)
  for j in ct.query(pt.buffer(.28)):
   q=cu[int(j)];gap=pt.distance(q['core'])-q['radius']-.125;minimum=.15 if q['kind']=='pad' else .1
   if nets[i]!=q['net'] and gap<minimum-1e-9:ch.append(dict(pad=pads[i]['pcb_smtpad_id'],foreign=q['id'],kind=q['kind'],net=q['net'],segment=q['segment'],gapMm=gap))
  for j in gt.query(pt.buffer(.63)):
   q=guards[int(j)];gap=pt.distance(q['core'])-q['radius']-.125
   if gap<.5-1e-9:dh.append(dict(pad=pads[i]['pcb_smtpad_id'],foreign=q['id'],net=q['net'],layer=q['layer'],gapMm=gap))
 tested.append(z|dict(foreignTopCopperFindings=len(ch),foreignTopCopperWitnesses=ch[:12],ddrPadTrackViaFindings=len(dh),ddrWitnesses=dh[:12],knownBodyBoardMountScreenPassed=True,localUnknownBodyRefs=[q for q in unknown if box(x-5.05,y-2.3,x+5.05,y+2.3).distance(Point(q['center']['x'],q['center']['y']))<2],returnPathsAndUnknownBodiesNotQualified=True))
tested.sort(key=lambda q:(q['foreignTopCopperFindings']+q['ddrPadTrackViaFindings']>0,q['drillConflictObjects'],q['drillConflictPairs'],q['distanceMm']))
out=dict(scope=__doc__,nativeSha256=hashlib.sha256(b).hexdigest(),scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),padHelperSha256=IMPLEMENTATION_SHA256,catalogueSha256=hashlib.sha256(cb).hexdigest(),bodyMountRejectCounts=dict(reject),engineeringMountHeadRadiusMm=2.45,centerWindowMm=dict(x=[-16.6,-15.6],y=[-15.5,-14.2]),gridMm=.025,rotations=[90,270],poses=len(ranked),allRetainedDrills=len(holes),drillConflictsHistogram=dict(hist),copperAndDdrTestedTopRanked=160,best=tested[:16],limitations=['No nativeedit; finiteprojectiononly','All retaineddrills preserved atactualpositions','Only160drill-rankedposes getforeignTOPmetal andall-layerDDRpad/trace/via checks; not exhaustiveglobalsearch','Knownr3bodies/boardedge/engineering2.45mountheadscreen included; unknownbodies/paste/CPL/source-return notqualified','Not a jointlyrouteddesign ormanufacturingapproval'],manufacturingHold=True)
pathlib.Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(histogram=dict(hist),best=[{k:q[k] for k in ['centerMm','rotation','drillConflictObjects','drillConflictPairs','foreignTopCopperFindings','ddrPadTrackViaFindings','drillWitnesses']} for q in tested[:3]])))
