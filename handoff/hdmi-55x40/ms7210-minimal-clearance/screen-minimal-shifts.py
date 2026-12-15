#!/usr/bin/env python3
"""Original MS7210 minimal same-side same-angle passive shifts; no native mutation.

Transport existing actual land shapes and source-pin identity. All original
tracks/vias/pours remain fixed. New lands obey all438 protected regions on all
layers, not only the layer of the protected reference window.
"""
import argparse,collections,gzip,hashlib,json,math,sys
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,box
from shapely.affinity import rotate,translate,scale
from shapely.ops import unary_union
from shapely import STRtree
H=lambda b:hashlib.sha256(b).hexdigest();C=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('catalogue',type=Path);p.add_argument('module',type=Path);p.add_argument('identityFacts',type=Path);p.add_argument('output',type=Path);p.add_argument('--owners',default='R_HDMI_SCL_PU,C_PMIC_OUT3,R_GLOBAL_EN,R_PU_RUN_PG,C_CM4_3V3_IN,C_CM4_1V8_IN,C_CM4_1V8_OUT,R_CM4_1V8_FB1,C_CPU_COLD,C_HDMI_1V2_IN,C_HDMI_3V3_OUT,C_HDMI_3V3_IN');p.add_argument('--step',type=float,default=.05);p.add_argument('--radius',type=float,default=.5);p.add_argument('--historical-box-mode',choices=['strict','report'],default='strict');p.add_argument('--outer-pad-bore-mode',choices=['strict','copper-spacing'],default='strict');p.add_argument('--connection-mode',choices=['preserve','repair'],default='preserve');a=p.parse_args()
assert 0<a.step<=.5 and 0<a.radius<=6
raw=a.native.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw;assert H(raw)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';r=json.loads(raw)
cb=a.catalogue.read_bytes();assert H(cb)=='c013f111b474866dafa31371aebc676e7d924693274f8b34271701afc0bc85cc';cat=json.loads(cb)
identityBytes=a.identityFacts.read_bytes();identity=json.loads(identityBytes);assert identity['basisNativeSha256']==H(raw)
sourceById={q['source_component_id']:q for q in r if q['type']=='source_component'}
for fact in identity['facts'].values():
 if fact.get('bodyProfileEligible')and not fact.get('sourceCorrectionNeeded'):
  assert fact['reference']in ['C_LS_CT','R_CM4_3V3_FB1','R_CM4_3V3_FB2']
  assert fact['bodyMaxMm']==[1.05,.55]
  assert H(C(sourceById[fact['sourceComponentId']]))==fact['sourceComponentSha256']
  assert sourceById[fact['sourceComponentId']]['manufacturer_part_number']==fact['exactMpn']
  cat['byMpn'][fact['exactMpn']]=dict(bodyMaxMm=fact['bodyMaxMm'],heightMaxMm=fact['heightMaxMm'],basis='Explicit primary identity facts under review; source unchanged')
sys.path.insert(0,str(a.module));from native_pad_geometry import smtpad_core_radius,IMPLEMENTATION_SHA256
assert IMPLEMENTATION_SHA256=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
src={q['source_component_id']:q for q in r if q['type']=='source_component'};sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};nets={q.get('subcircuit_connectivity_map_key'):q['name']for q in r if q['type']=='source_net'};pcs={src[q['source_component_id']]['name']:q for q in r if q['type']=='pcb_component'}
def padnet(q):
 port=sp.get(pp.get(q.get('pcb_port_id'),{}).get('source_port_id'),{})
 key=port.get('subcircuit_connectivity_map_key')
 return nets.get(key,'UNRESOLVED:'+q['pcb_smtpad_id'])if key else 'UNRESOLVED:'+q['pcb_smtpad_id']
cu=[];holes=[];bodies=[];unknown=[];padsByOwner=collections.defaultdict(list);viaById={v['pcb_via_id']:v for v in r if v['type']=='pcb_via'}
for q in r:
 t=q['type'];ident=q.get(t+'_id');owner=q.get('pcb_component_id')
 if t=='pcb_smtpad':
  g,rad=smtpad_core_radius(q);cu.append(dict(id=ident,owner=owner,kind='pad',net=padnet(q),layer=q['layer'],core=g,radius=rad));padsByOwner[owner].append(q)
 elif t=='pcb_via':
  for layer in q['layers']:cu.append(dict(id=ident,owner=None,kind='via',net=q['net_name'],layer=layer,core=Point(q['x'],q['y']),radius=q['outer_diameter']/2))
 elif t=='pcb_trace':
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire'and u['layer']==v['layer']and(u['x'],u['y'])!=(v['x'],v['y']):cu.append(dict(id=ident,owner=None,kind='track',net=q['net_name'],layer=u['layer'],core=LineString([(u['x'],u['y']),(v['x'],v['y'])]),radius=max(u['width'],v['width'])/2))
 elif t=='pcb_copper_pour':
  z=q['brep_shape'];cu.append(dict(id=ident,owner=None,kind='pour',net=q['net_name'],layer=q['layer'],core=Polygon([(v['x'],v['y'])for v in z['outer_ring']['vertices']], [[(v['x'],v['y'])for v in ring['vertices']]for ring in z.get('inner_rings',[])]),radius=0))
 if t in ['pcb_via','pcb_hole']:holes.append((ident,Point(q['x'],q['y']),q['hole_diameter']/2))
 if t=='pcb_component':
  s=src[q['source_component_id']]
  exclusions=list(cat.get('archivedMetadataAnchors',{}).values())+cat.get('reviewedUnpopulatedComponents',[])
  if any(e['sourceComponentSha256']==H(C(s))and e['pcbComponentSha256']==H(C(q))for e in exclusions):continue
  entry=cat['byMpn'].get(s.get('manufacturer_part_number'));fallback=cat['byBaselineSource'].get(s['source_component_id'])
  if entry is None and fallback and fallback['sourceComponentSha256']==H(C(s)):entry=fallback
  if entry is None:unknown.append(dict(ref=s['name'],layer=q['layer'],center=q['center']));continue
  x,y=q['center']['x'],q['center']['y'];w,h=entry['bodyMaxMm'];bodies.append(dict(ref=s['name'],owner=owner,layer=q['layer'],dims=[w,h],core=rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),q.get('rotation',0),origin=(x,y))))
fixed={s:[q for q in cu if q['layer']==s]for s in ['top','bottom']};trees={s:STRtree([q['core'].buffer(q['radius'],quad_segs=32)if q['radius']else q['core']for q in arr])for s,arr in fixed.items()};bs={s:[q for q in bodies if q['layer']==s]for s in fixed};bt={s:STRtree([q['core']for q in arr])for s,arr in bs.items()}
edge=Polygon([(v['x'],v['y'])for v in next(q for q in r if q['type']=='pcb_board')['outline']]);mounts=[pt for ident,pt,rad in holes if ident.startswith('pcb_hole')]
ht=STRtree([q[1]for q in holes]);maxhr=max(q[2]for q in holes)
frozen=(a.module/'ddr/frozen-layout.json').read_bytes();secondary=(a.module/'frozen-inputs/protected-secondary.json').read_bytes();assert H(frozen)=='4e6483b82ac82cc4fe8e79bbf7c23d141e0e8b2be22051818dc8ae8d647a531a'and H(secondary)=='c163bd03549d01f3cade256ff759aabb896a4378f2be4d9bf9aee64dd9a50ced'
regions=[('historicalDDR',translate(box(*json.loads(frozen)['protectedBoxMm']),50.2,-17))]+[(w['net']+':'+w['layer']+':'+str(i),translate(Polygon([(v['x'],v['y'])for v in w['polygon']]),50.2,-17))for i,w in enumerate(json.loads(secondary)['windows'])]
ddr=[q for q in cu if q['kind']!='pour'and(q['net'].startswith('DDR_')or q['net'].startswith('VREF')or q['net']=='VDDS_DDR')];regions.append(('allLayerCurrentDDR+.5',unary_union([q['core'].buffer(q['radius']/math.cos(math.pi/256),quad_segs=64)if q['radius']else q['core']for q in ddr]).buffer(.5)));roi=unary_union([g for name,g in regions if name!='historicalDDR'or a.historical_box_mode=='strict']);results=[]
allowed={'R_HDMI_SCL_PU','C_PMIC_OUT3','R_GLOBAL_EN','R_PU_RUN_PG','C_CM4_3V3_IN','C_CM4_1V8_IN','C_CM4_1V8_OUT','R_CM4_1V8_FB1','C_CPU_COLD','C_HDMI_1V2_IN','C_HDMI_3V3_OUT','C_HDMI_3V3_IN'}
for ref in a.owners.split(','):
 assert ref in allowed;pc=pcs[ref];owner=pc['pcb_component_id'];source=src[pc['source_component_id']];ox,oy=pc['center']['x'],pc['center']['y'];oa=pc.get('rotation',0);oldpads=padsByOwner[owner];assert oldpads
 bodyrow=next(q for q in bodies if q['owner']==owner);w,h=bodyrow['dims'];templates=[];oldProtected=[]
 for pad in oldpads:
  core,rad=smtpad_core_radius(pad);shape=core.buffer(rad/math.cos(math.pi/256),quad_segs=64)if rad else core
  oldProtected += [dict(padId=pad['pcb_smtpad_id'],region=name,upperEnvelopeIntersectionAreaMm2=shape.intersection(g).area)for name,g in regions if shape.intersects(g)]
  local=rotate(translate(core,-ox,-oy),-oa,origin=(0,0))
  if pc['layer']=='bottom':local=scale(local,xfact=-1,origin=(0,0))
  inherited={}
  if a.outer_pad_bore_mode=='copper-spacing':
   for vid,v in viaById.items():
    if v['net_name']!=padnet(pad):continue
    pt=Point(v['x'],v['y'])
    if core.distance(pt)-rad<=v['hole_diameter']/2+1e-9:
     land=pt.buffer(v['outer_diameter']/2,quad_segs=64);area=shape.intersection(land).area
     assert area>1e-5
     inherited[vid]=dict(originalOverlapMm2=area,net=v['net_name'],land=land)
  templates.append(dict(core=local,radius=rad,pad=pad,net=padnet(pad),inheritedVias=inherited))
 count=collections.Counter();clear=[];soft=[];n=math.floor(a.radius/a.step);cx=round(ox/a.step)*a.step;cy=round(oy/a.step)*a.step
 for ix in range(-n,n+1):
  for iy in range(-n,n+1):
   x=round(cx+ix*a.step,6);y=round(cy+iy*a.step,6)
   for side in [pc['layer']]:
    for angle in [oa]:
     count['scanned']+=1;body=rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),angle,origin=(x,y))
     if not edge.buffer(-.2).covers(body)or any(body.distance(pt)<2.45-1e-9 for pt in mounts):count['edgeOrHead']+=1;continue
     if any(q['owner']!=owner and body.distance(q['core'])<.1-1e-9 for j in bt[side].query(body.buffer(.101))for q in [bs[side][int(j)]]):count['body']+=1;continue
     hard=False;cuts=[];newpads=[]
     for temp in templates:
      g=scale(temp['core'],xfact=-1,origin=(0,0))if side=='bottom'else temp['core'];g=translate(rotate(g,angle,origin=(0,0)),x,y);rad=temp['radius'];shape=g.buffer(rad,quad_segs=64)if rad else g
      inheritedWitness=[]
      for vid,v in temp['inheritedVias'].items():
       area=shape.intersection(v['land']).area;ratio=area/v['originalOverlapMm2']
       if ratio<.55-1e-9 and a.connection_mode=='preserve':count['inheritedViaConnectionLoss']+=1;hard=True;break
       inheritedWitness.append(dict(viaId=vid,originalOverlapMm2=v['originalOverlapMm2'],newOverlapMm2=area,retainedFraction=ratio,requiresExplicitConnectionRepair=ratio<.55-1e-9,net=v['net']))
      if hard:break
      if g.distance(roi)<=rad+1e-9:count['protectedHardRegion']+=1;hard=True;break
      if any(g.distance(holes[int(j)][1])-rad-holes[int(j)][2]<( .2 if a.outer_pad_bore_mode=='strict'or holes[int(j)][0].startswith('pcb_hole')else .15)-1e-9 for j in ht.query(shape.buffer(maxhr+.201))if holes[int(j)][0]not in temp['inheritedVias']):count['drill']+=1;hard=True;break
      for j in trees[side].query(shape.buffer(.156)):
       q=fixed[side][int(j)]
       if q['owner']==owner:continue
       if q['kind']=='via'and q['id']in temp['inheritedVias']:continue
       if q['net']==temp['net']and q['kind']in ['track','pour']:continue
       gap=g.distance(q['core'])-rad-q['radius'];limit=.15 if q['kind']=='pad'and q['net']!=temp['net']else .1
       if gap<limit-1e-9:
        if q['kind']=='pour':cuts.append(dict(padId=temp['pad']['pcb_smtpad_id'],id=q['id'],net=q['net'],gapMm=gap))
        else:hard=True;count['fixedMetal']+=1;break
      if hard:break
      newpads.append(dict(padId=temp['pad']['pcb_smtpad_id'],pcbPortId=temp['pad']['pcb_port_id'],net=temp['net'],centerMm=[g.centroid.x,g.centroid.y],inheritedViaInPad=inheritedWitness))
     if hard:continue
     if any(q['layer']==side and body.distance(Point(q['center']['x'],q['center']['y']))<3 for q in unknown):count['unknownNear']+=1;continue
     rec=dict(centerMm=[x,y],side=side,rotation=angle,pads=newpads,distanceFromCurrentCenterMm=math.dist((x,y),(ox,oy)),foreignPourWitnesses=cuts,historicalBoxLandAreaMm2=sum((translate(rotate(scale(t['core'],xfact=-1,origin=(0,0))if side=='bottom'else t['core'],angle,origin=(0,0)),x,y).buffer(t['radius'],quad_segs=64)if t['radius']else translate(rotate(scale(t['core'],xfact=-1,origin=(0,0))if side=='bottom'else t['core'],angle,origin=(0,0)),x,y)).intersection(regions[0][1]).area for t in templates))
     if cuts:count['pourRework']+=1;soft.append(rec)
     else:count['scopedClear']+=1;clear.append(rec)
 clear.sort(key=lambda q:q['distanceFromCurrentCenterMm']);soft.sort(key=lambda q:(len({z['id']for z in q['foreignPourWitnesses']}),q['distanceFromCurrentCenterMm']))
 results.append(dict(ref=ref,currentSourceSha256=H(C(source)),currentPcbComponentSha256=H(C(pc)),currentPadSha256={q['pcb_smtpad_id']:H(C(q))for q in oldpads},currentPadProtectedSupports=oldProtected,oldOwnedPadExclusionOnly=True,counts=dict(count),nearestClear=clear[:64],nearestPourRework=soft[:16]));print(json.dumps(dict(ref=ref,counts=dict(count),currentProtected=len(oldProtected),nearest=clear[0]['centerMm']if clear else None)),flush=True)
out=dict(scope=__doc__,producerSha256=H(Path(__file__).read_bytes()),nativeSha256=H(raw),catalogueSha256=H(cb),helperSha256=IMPLEMENTATION_SHA256,protectionSha256=[H(frozen),H(secondary)],protectedRegions=len(regions),gridStepMm=a.step,gridRadiusMm=a.radius,historicalBoxMode=a.historical_box_mode,outerPadBoreMode=a.outer_pad_bore_mode,identityFactsSha256=H(identityBytes),sameSideAndAngleOnly=True,noNewHoles=True,connectionMode=a.connection_mode,existingViaInPadMinimumOverlapFraction=.55,requiresOriginalFilledCappedViaProcess=True,unknownBodyContracts=unknown,results=results,
 limits=['No source/footprint/track/via/pour/native/guard write','Repair mode only lists placement opportunities; anylostoriginalVIPconnectionmustbeexplicitlyrepairedandall206netsverifiedbeforeadoption','ReviewedDNP/metadata bodyexclusionsusefullsource+PCBrowhashes; theirphysicalCu remainsfixed','Only moving owner SMT lands and body excluded, all other current native metal retained','Strict mode excludes all438 regions; report mode retains436 secondary+currentDDR.5 hardregions and explicitly reports historicalbox support for separate ECO review','Existing historical-box support is reported and cannot be silently relabeled as a legacy freeze pass; no native output exists','Same-net component assembly land sharing forbidden; existing via-in-pad allowed ONLYsameoriginalpad+via+net and>=55percentoriginalCuoverlap; no new via/hole; allotherannulusCu gap.1 retained','copper-spacing mode retainsNPTH.2 and all-via outerpad bore projectfloor.15 plus all-netvia-annulus gap.1; this is not a universalmanufacturer.15bore-rule claim; original conservative.2diagnostics remain separate','Unresolved legacy pad nets are conservatively treated as distinct foreign nets; no inferred electrical role','Fixed-source attachment reroutes, return/loop/SI, new bores/antipads, joint packing and complete native/export/CAM gates remain'],manufacturingHold=True)
a.output.write_text(json.dumps(out,indent=2)+'\n')
