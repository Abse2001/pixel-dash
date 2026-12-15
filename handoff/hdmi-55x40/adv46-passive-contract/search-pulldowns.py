#!/usr/bin/env python3
"""Read-only translator-side pulldown placement opportunities on held62.

No joint placement or routing is claimed. Copper pours may be reported as
explicit rework witnesses; fixed metal, drills and protected regions may not.
"""
import argparse,collections,gzip,hashlib,json,math,sys
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
from shapely import STRtree
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('contract',type=Path);p.add_argument('primary',type=Path);p.add_argument('module',type=Path);p.add_argument('output',type=Path);p.add_argument('--only',default='');p.add_argument('--step',type=float,default=.2);p.add_argument('--radius',type=float,default=2.6);a=p.parse_args()
assert 0<a.step<=.2 and 0<a.radius<=4
raw=gzip.decompress(a.native.read_bytes());assert H(raw)=='e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce';r=json.loads(raw)
cb=a.contract.read_bytes();assert H(cb)=='47dd59362e1d1988f0f6475408231d9c49950423320dac4297a14939bd65cab5';contract=json.loads(cb)
fb=(a.primary/'body-facts.json').read_bytes();assert H(fb)=='18f1a10f3ee61ffd68b25a79b59e9bd5311f943bb8468f6b77b59381f405a968';facts=json.loads(fb)['exactSelectedPartFacts']
kb=(a.primary/'catalogue-r4.json').read_bytes();assert H(kb)=='c90f7895888733e97e076aa9c98cfbc228e3d8abea55cf9cbb354b810fe46640';cat=json.loads(kb)
sys.path.insert(0,str(a.module));from native_pad_geometry import smtpad_core_radius,IMPLEMENTATION_SHA256
assert IMPLEMENTATION_SHA256=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
src={q['source_component_id']:q for q in r if q['type']=='source_component'};sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};nets={q.get('subcircuit_connectivity_map_key'):q['name']for q in r if q['type']=='source_net'}
cu=[];holes=[];bodies=[];unknown=[]
for q in r:
 t=q['type'];ident=q.get(t+'_id')
 if t=='pcb_smtpad':
  g,rad=smtpad_core_radius(q);port=sp.get(pp.get(q.get('pcb_port_id'),{}).get('source_port_id'),{});cu.append(dict(id=ident,kind='pad',net=nets.get(port.get('subcircuit_connectivity_map_key'),'UNRESOLVED:'+ident),layer=q['layer'],core=g,radius=rad))
 elif t=='pcb_via':
  for layer in q['layers']:cu.append(dict(id=ident,kind='via',net=q['net_name'],layer=layer,core=Point(q['x'],q['y']),radius=q['outer_diameter']/2))
 elif t=='pcb_trace':
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire'and u['layer']==v['layer']and(u['x'],u['y'])!=(v['x'],v['y']):cu.append(dict(id=ident,kind='track',net=q['net_name'],layer=u['layer'],core=LineString([(u['x'],u['y']),(v['x'],v['y'])]),radius=max(u['width'],v['width'])/2))
 elif t=='pcb_copper_pour':
  z=q['brep_shape'];cu.append(dict(id=ident,kind='pour',net=q['net_name'],layer=q['layer'],core=Polygon([(v['x'],v['y'])for v in z['outer_ring']['vertices']], [[(v['x'],v['y'])for v in ring['vertices']]for ring in z.get('inner_rings',[])]),radius=0))
 if t in ['pcb_via','pcb_hole']:holes.append((ident,Point(q['x'],q['y']),q['hole_diameter']/2))
 if t=='pcb_component':
  s=src[q['source_component_id']];mpn=s.get('manufacturer_part_number');f=facts.get(mpn);dims=f.get('canonicalMaxBodyXYmm')if f else None
  if dims is None:
   entry=cat['byMpn'].get(mpn);base=cat['byBaselineSource'].get(s['source_component_id'])
   if entry is None and base and base['sourceComponentSha256']==H(json.dumps(s,sort_keys=True,separators=(',',':')).encode()):entry=base
   dims=entry.get('bodyMaxMm')if entry else None
  if dims is None:unknown.append(dict(ref=s['name'],layer=q['layer'],center=q['center']));continue
  x,y=q['center']['x'],q['center']['y'];w,hh=dims;bodies.append(dict(ref=s['name'],layer=q['layer'],core=rotate(box(x-w/2,y-hh/2,x+w/2,y+hh/2),q.get('rotation',0),origin=(x,y))))
fixed={side:[q for q in cu if q['layer']==side]for side in ['top','bottom']};trees={s:STRtree([q['core'].buffer(q['radius'],quad_segs=32)if q['radius']else q['core']for q in arr])for s,arr in fixed.items()}
bs={s:[q for q in bodies if q['layer']==s]for s in fixed};bt={s:STRtree([q['core']for q in arr])for s,arr in bs.items()};ht=STRtree([q[1]for q in holes]);maxhr=max(q[2]for q in holes)
edge=Polygon([(v['x'],v['y'])for v in next(q for q in r if q['type']=='pcb_board')['outline']]);mounts=[pt for ident,pt,rad in holes if ident.startswith('pcb_hole')]
frozen=(a.module/'ddr/frozen-layout.json').read_bytes();secondary=(a.module/'frozen-inputs/protected-secondary.json').read_bytes()
assert H(frozen)=='4e6483b82ac82cc4fe8e79bbf7c23d141e0e8b2be22051818dc8ae8d647a531a'and H(secondary)=='c163bd03549d01f3cade256ff759aabb896a4378f2be4d9bf9aee64dd9a50ced'
regions=[translate(box(*json.loads(frozen)['protectedBoxMm']),50.2,-17)]+[translate(Polygon([(v['x'],v['y'])for v in w['polygon']]),50.2,-17)for w in json.loads(secondary)['windows']]
ddr=[q for q in cu if q['kind']!='pour'and(q['net'].startswith('DDR_')or q['net'].startswith('VREF')or q['net']=='VDDS_DDR')]
regions.append(unary_union([q['core'].buffer(q['radius']/math.cos(math.pi/256),quad_segs=64)if q['radius']else q['core']for q in ddr]).buffer(.5));roi=unary_union(regions)
results=[]
parts=[q for q in contract['parts']if q['ref'].startswith('R_ISO_OFF_')and int(q['ref'].rsplit('_',1)[1])<19 and(not a.only or q['ref']in a.only.split(','))]
anchorOverrides=[]
for part in parts:
 peers=[q for q in sp.values()if q['source_component_id']=='source_component_adv_U_VIDEO_ISO'and q.get('subcircuit_connectivity_map_key')==part['pins'][0]['netKey']]
 assert len(peers)==1,(part['ref'],len(peers))
 peer=peers[0];physical=[q for q in pp.values()if q['source_port_id']==peer['source_port_id']];assert len(physical)==1;physical=physical[0]
 anchor=dict(ref='U_VIDEO_ISO',pin=peer['name'],sourcePortId=peer['source_port_id'],sourcePortSha256=H(json.dumps(peer,sort_keys=True,separators=(',',':')).encode()),pcbPortSha256=H(json.dumps(physical,sort_keys=True,separators=(',',':')).encode()),centerMm=[physical['x'],physical['y']],layers=physical['layers'],net=nets[peer['subcircuit_connectivity_map_key']])
 anchorOverrides.append(dict(ref=part['ref'],originalPhysicalAnchors=part['physicalAnchors'],alternativeSignalEndpoint=anchor))
 part=dict(part,physicalAnchors=[anchor])
 count=collections.Counter();clear=[];soft=[];w,hh=part['bodyMaxMm'][:2];pw,ph=part['landTemplate']['padDimensionsMm'];ax=sum(q['centerMm'][0]for q in part['physicalAnchors'])/len(part['physicalAnchors']);ay=sum(q['centerMm'][1]for q in part['physicalAnchors'])/len(part['physicalAnchors'])
 # A bounded local grid, rounded on a common board grid. No origin coupons.
 cx=round(ax/a.step)*a.step;cy=round(ay/a.step)*a.step;n=math.floor(a.radius/a.step)
 for ix in range(-n,n+1):
  for iy in range(-n,n+1):
   x=round(cx+ix*a.step,6);y=round(cy+iy*a.step,6)
   for side in ['top','bottom']:
    for angle in [0,90,180,270]:
     count['scanned']+=1;body=rotate(box(x-w/2,y-hh/2,x+w/2,y+hh/2),angle,origin=(x,y))
     if not edge.buffer(-.2).covers(body)or any(body.distance(pt)<2.45-1e-9 for pt in mounts):count['edgeOrHead']+=1;continue
     if any(body.distance(bs[side][int(j)]['core'])<.1-1e-9 for j in bt[side].query(body.buffer(.101))):count['body']+=1;continue
     cuts=[];hard=False;pads=[];th=math.radians(angle)
     for pin,local in zip(part['pins'],[part['landTemplate']['pin1'],part['landTemplate']['pin2']]):
      dx,dy=local;dx=-dx if side=='bottom'else dx;px=x+dx*math.cos(th)-dy*math.sin(th);py=y+dx*math.sin(th)+dy*math.cos(th);g=rotate(box(px-pw/2,py-ph/2,px+pw/2,py+ph/2),angle,origin=(px,py));pads.append(dict(pin=pin['pin'],net=pin['net'],centerMm=[px,py]))
      if g.intersects(roi):hard=True;count['protected']+=1;break
      if any(g.distance(holes[int(j)][1])-holes[int(j)][2]<.2-1e-9 for j in ht.query(g.buffer(maxhr+.201))):hard=True;count['drill']+=1;break
      for j in trees[side].query(g.buffer(.156)):
       q=fixed[side][int(j)]
       # A new passive may connect to existing same-net tracks/pours. It may
       # not silently share another component's assembly land, even on GND.
       if q['net']==pin['net']and q['kind']!='pad':continue
       gap=g.distance(q['core'])-q['radius'];limit=.15 if q['kind']=='pad'else .1
       if gap<limit-1e-9:
        if q['kind']=='pour':cuts.append(dict(pin=pin['pin'],id=q['id'],net=q['net'],gapMm=gap))
        else:hard=True;count['fixedMetal']+=1;break
      if hard:break
     if hard:continue
     # Advisory future REXT transfer-via/resistor reservations (not actual native).
     if any(math.dist(q['centerMm'],(13.22,-10.55))<.8 for q in pads):count['futureRefReservation']+=1;continue
     if side=='bottom'and body.distance(box(11.75,-11.375,12.5,-10.325))<.1:count['futureRextReservation']+=1;continue
     # Unknown custom body has no credible envelope: do not claim a pass nearby.
     if any(q['layer']==side and body.distance(Point(q['center']['x'],q['center']['y']))<3 for q in unknown):count['unknownNear']+=1;continue
     d=min(math.dist(pad['centerMm'],anchor['centerMm'])for pad in pads for anchor in part['physicalAnchors']if pad['net']==anchor['net'])
     rec=dict(centerMm=[x,y],side=side,rotation=angle,pads=pads,minimumMatchingAnchorDistanceMm=d,foreignPourWitnesses=cuts)
     if cuts:count['pourRework']+=1;soft.append(rec)
     else:count['scopedClear']+=1;clear.append(rec)
 clear.sort(key=lambda q:q['minimumMatchingAnchorDistanceMm']);soft.sort(key=lambda q:(len({z['id']for z in q['foreignPourWitnesses']}),q['minimumMatchingAnchorDistanceMm']))
 results.append(dict(ref=part['ref'],counts=dict(count),nearestClear=clear[:24],nearestPourRework=soft[:12]));print(json.dumps(dict(ref=part['ref'],counts=dict(count),nearest=clear[0]['centerMm']if clear else None)),flush=True)
out=dict(scope=__doc__,producerSha256=H(Path(__file__).read_bytes()),nativeSha256=H(raw),contractSha256=H(cb),helperSha256=IMPLEMENTATION_SHA256,bodyFactsSha256=H(fb),bodyCatalogueSha256=H(kb),protectionSha256=[H(frozen),H(secondary)],gridStepMm=a.step,gridRadiusMm=a.radius,protectedRegions=len(regions),unknownBodyContracts=unknown,placementAnchorOverrides=anchorOverrides,results=results,
 limits=['No native/source/copper/guard write','Only independent part poses, not joint placement','Locality rank is geometric, not inductance or signal-integrity qualification','All current62 fixed copper retained; existing current62 failures remain','Actual62 quiet-west-cap and TOP REXT positions may change; any result must be rebound to the new native','Unknown body avoidance radius3mm is a screening reservation, not a manufacturer envelope','Paste/mask/assembly/topology/routing/return-path checks remain'],manufacturingHold=True)
a.output.write_text(json.dumps(out,indent=2)+'\n')
