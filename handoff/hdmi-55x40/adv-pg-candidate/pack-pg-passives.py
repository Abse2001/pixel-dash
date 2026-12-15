#!/usr/bin/env python3
"""Bounded deterministic resistor packing; no copper rerouting or board approval."""
import json,pathlib,gzip,hashlib,math,sys,argparse
from shapely.geometry import box,Point
from shapely.ops import unary_union
from shapely import STRtree
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('native_directory',type=pathlib.Path);ap.add_argument('--expected-sha256',required=True);ap.add_argument('--moving',nargs='+');ap.add_argument('--output-prefix',default='pg-passive');ap.add_argument('--top-only',action='store_true');ap.add_argument('--whole-board',action='store_true');ap.add_argument('--fragment',type=pathlib.Path);ap.add_argument('--contract',type=pathlib.Path);ap.add_argument('--retire-names',type=pathlib.Path);a=ap.parse_args()
b=gzip.decompress((a.native_directory/'native-floorplan.circuit.json.gz').read_bytes());sha=hashlib.sha256(b).hexdigest();assert sha==a.expected_sha256
saved=sys.argv;sys.argv=['extract',str(a.native_directory)];ns={'__name__':'extract'};exec(compile((p/'native-geometry-extractor.py').read_text(),'native-extractor','exec'),ns);sys.argv=saved
r=ns['r'];geoms=ns['geom'];meta=ns['meta'];tree=STRtree(geoms)
raw=(a.fragment or p/'pg-application.fragment.json').read_bytes();n=json.loads(raw);cfg=json.loads((a.contract or p/'pg-application.contract.json').read_text());moving=set(a.moving or cfg['resistorPlacement'])
sc={q['source_component_id']:q for q in n if q['type']=='source_component'};ports={q['source_port_id']:q for q in n if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in n if q['type']=='pcb_port'};names={q['subcircuit_connectivity_map_key']:q['name'] for q in n if q['type']=='source_net'}
pc={sc[q['source_component_id']]['name']:q for q in n if q['type']=='pcb_component'}
padlist={name:[q for q in n if q['type']=='pcb_smtpad' and q['pcb_component_id']==c['pcb_component_id']] for name,c in pc.items()}
net=lambda q:names.get(ports[pp[q['pcb_port_id']]['source_port_id']].get('subcircuit_connectivity_map_key'),'NC:'+pp[q['pcb_port_id']]['source_port_id'])
rect=lambda x,y,w,h:box(x-w/2,y-h/2,x+w/2,y+h/2)
retired=set(json.loads(a.retire_names.read_text()) if a.retire_names else json.loads((p/'adv-ldo.fragment-contract.json').read_text())['retireOldOwnedNames'])
native_sc={q['source_component_id']:q for q in r if q['type']=='source_component'}
oldids={q['pcb_component_id'] for q in r if q['type']=='pcb_component' and native_sc[q['source_component_id']]['name'] in retired}
oldpads={q['pcb_smtpad_id'] for q in r if q['type']=='pcb_smtpad' and q['pcb_component_id'] in oldids}
fact=json.loads((p.parent/'package-body-facts/reviewed-package-facts.json').read_text())
native_bodies=[];fallback=[]
for q in r:
 if q['type']!='pcb_component' or q['pcb_component_id'] in oldids or q.get('do_not_place'):continue
 c=native_sc[q['source_component_id']];mpn=c.get('manufacturer_part_number');w,h=q['width'],q['height'];basis='nativeenvelope_unqualified'
 if mpn in fact['exactManufacturerPartMappings']:
  w,h=fact['families'][fact['exactManufacturerPartMappings'][mpn]['family']]['conservativeBodyXYIncludingFlashMaxMm'];t=math.radians(q.get('rotation',0));w,h=abs(math.cos(t))*w+abs(math.sin(t))*h,abs(math.sin(t))*w+abs(math.cos(t))*h;basis='reviewedTIflashinclusive'
 elif mpn=='AM3354BZCZD80':w=h=15.1;basis='parentprimaryZCZ32415.1mm'
 elif c['name']=='C_PMIC_LDOIN' and mpn=='CL10A106KP8NNNC':w,h=(1.,1.8) if q.get('rotation',0)%180==90 else (1.8,1.);basis='explicitconservativecapcontract'
 else:fallback.append(c['name'])
 native_bodies.append((q['layer'],rect(q['center']['x'],q['center']['y'],w,h),c['name'],basis))
native_body_by_side={side:[q[1] for q in native_bodies if q[0]==side] for side in ['top','bottom']}
native_body_trees={side:STRtree(gs) for side,gs in native_body_by_side.items()}
ddr=unary_union([g for g,m in zip(geoms,meta) if m['type']!='pcb_copper_pour' and (m['net'].startswith('DDR_') or 'VREF' in m['net'] or m['net']=='VDDS_DDR')]).buffer(.5)
holes=[Point(q['x'],q['y']).buffer(q['hole_diameter']/2) for q in r if q['type']=='pcb_hole' and 'x'in q and 'hole_diameter'in q]
vias={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'}
fixed=[q for name,q in pc.items() if name not in moving];newbodies=[(q['layer'],rect(q['center']['x'],q['center']['y'],q['width'],q['height'])) for q in fixed]
newpads=[(q['layer'],rect(q['x'],q['y'],q['width'],q['height']),net(q)) for name in pc if name not in moving for q in padlist[name]]
chosen={};unplaced=[];scores={}
for name in sorted(moving,key=lambda k:(not k.startswith('U_'),'0603' not in sc[pc[k]['source_component_id']]['manufacturer_part_number'],k)):
 placed_body_by_side={side:[q[1] for q in newbodies if q[0]==side] for side in ['top','bottom']}
 placed_body_trees={side:STRtree(gs) for side,gs in placed_body_by_side.items()}
 placed_pad_by_side={side:[q for q in newpads if q[0]==side] for side in ['top','bottom']}
 placed_pad_trees={side:STRtree([q[1] for q in gs]) for side,gs in placed_pad_by_side.items()}
 c=pc[name];base_angle=c.get('rotation',0);base_side=c['layer'];w,h=c['width'],c['height']
 if base_angle%180==90:w,h=h,w
 templates=[]
 phi=math.radians(base_angle if base_side=='bottom' else -base_angle)
 for q in padlist[name]:
  dx,dy=q['x']-c['center']['x'],q['y']-c['center']['y'];dx,dy=math.cos(phi)*dx-math.sin(phi)*dy,math.sin(phi)*dx+math.cos(phi)*dy
  if base_side=='bottom':dx=-dx
  pw,ph=q['width'],q['height']
  if base_angle%180==90:pw,ph=ph,pw
  templates.append((dx,dy,pw,ph,net(q)))
 target=tuple(cfg['icLayout']['U_VIDEO_PG_A']['center']) if ('GPIO' in name or 'RAW' in name or '_D_' in name or '_A_' in name) else tuple(cfg['icLayout']['U_VIDEO_PG_B']['center'])
 if 'SW_DISABLE' in name or name in ['U_VIDEO_SW','C_VIDEO_SW']:target=tuple(cfg['icLayout']['U_VIDEO_SW']['center'])
 if name in ['R_VIDEO_PG_UP','R_VIDEO_PG_PD']:target=(26,13.2)
 candidates=[]
 for side in (['top'] if a.top_only else ['bottom','top']):
  for xx in (range(-104,105,4) if a.whole_board else range(54,105,2)):
   for yy in (range(-72,73,4) if a.whole_board else range(-4,57,2)):
    x,y=xx*.25,yy*.25
    for angle in [0,90]:
     bw,bh=(w,h) if angle==0 else (h,w);body=rect(x,y,bw,bh)
     if body.bounds[0]<-27.3 or body.bounds[2]>27.3 or body.bounds[1]<-19.8 or body.bounds[3]>19.8:continue
     if any(body.distance(q)<.5 for q in holes):continue
     if any(body.distance(native_body_by_side[side][j])<.15-1e-9 for j in native_body_trees[side].query(body.buffer(.15))):continue
     if any(body.distance(placed_body_by_side[side][j])<.15-1e-9 for j in placed_body_trees[side].query(body.buffer(.15))):continue
     pads=[];bad=False;trace_hits=0;phi=math.radians(-angle if side=='bottom' else angle)
     for dx,dy,pw,ph,pnet in templates:
      if side=='bottom':dx=-dx
      px,py=x+math.cos(phi)*dx-math.sin(phi)*dy,y+math.sin(phi)*dx+math.cos(phi)*dy
      if angle==90:pw,ph=ph,pw
      g=rect(px,py,pw,ph)
      if min(g.bounds[0]+27.3,27.3-g.bounds[2],g.bounds[1]+19.8,19.8-g.bounds[3])<0 or g.intersects(ddr):bad=True;break
      if any(placed_pad_by_side[side][j][2]!=pnet and g.distance(placed_pad_by_side[side][j][1])<.15-1e-9 for j in placed_pad_trees[side].query(g.buffer(.15))):bad=True;break
      for j in tree.query(g.buffer(.35)):
       m=meta[j]
       if m['ref'] in oldpads or m['type']=='pcb_copper_pour':continue
       if m['type']=='pcb_via':
        v=vias[m['ref']]
        if g.distance(Point(v['x'],v['y']).buffer(v['hole_diameter']/2))<.2-1e-9:bad=True;break
       if m['layer']!=side or m['net']==pnet:continue
       gap=g.distance(geoms[j])
       if m['type']=='pcb_smtpad' and gap<.15-1e-9:bad=True;break
       if gap<.1:trace_hits+=1
      if bad:break
      pads.append((side,g,pnet))
     if bad:continue
     score=math.hypot(x-target[0],y-target[1])+.2*trace_hits+(0 if side=='bottom' else .2)
     candidates.append((score,x,y,side,angle,body,pads))
 if not candidates:unplaced.append(name);continue
 score,x,y,side,angle,body,pads=min(candidates,key=lambda q:q[:5]);chosen[name]=dict(x=x,y=y,side=side,rotation=angle);scores[name]=score
 newbodies.append((side,body));newpads.extend(pads)
out=dict(kind='PASSIVE_PACKING_FEASIBILITY_NOT_NATIVE_ROUTING_PASS',nativeSha256=sha,inputFragmentSha256=hashlib.sha256(raw).hexdigest(),
 placed=len(chosen),unplaced=unplaced,selected=chosen,scores=scores,
 sourceFactSha256=hashlib.sha256((p.parent/'package-body-facts/reviewed-package-facts.json').read_bytes()).hexdigest(),
 nativeBodiesUsingUnqualifiedEnvelope=sorted(fallback),allNativeBodyFactsQualified=False,
 protectedDdrGuardMm=.5,bodyGapMm=.15,padGapMm=.15,padToViaDrillGapMm=.2,
 unchangedNativeNonDdrTraceConflictsRequireRouting=True,physicalPass=False,manufacturingReady=False)
(p/(a.output_prefix+'-packing-receipt.json')).write_text(json.dumps(out,indent=2)+'\n')
if not unplaced:(p/(a.output_prefix+'-placement.json')).write_text(json.dumps(chosen,indent=2)+'\n')
print('placed',len(chosen),'unplaced',unplaced)
