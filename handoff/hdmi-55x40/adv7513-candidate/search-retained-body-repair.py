#!/usr/bin/env python3
"""Bounded actual-native seven-part repair search; unknown bodies stay explicit conservative exclusions."""
import argparse,gzip,hashlib,json,sys,math,resource
resource.setrlimit(resource.RLIMIT_CPU,(180,180))
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate,translate,scale
from shapely.ops import unary_union
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('output',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent;raw=gzip.decompress((a.directory/'native-floorplan.circuit.json.gz').read_bytes());assert hashlib.sha256(raw).hexdigest()=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';rows=json.loads(raw);sources={q['source_component_id']:q for q in rows if q['type']=='source_component'};pc={q['pcb_component_id']:q for q in rows if q['type']=='pcb_component'};names={k:sources[q['source_component_id']]['name'] for k,q in pc.items()};byname={v:k for k,v in names.items()};targets=[('U_RUNPG',[-15.9,-17.0],[0,180,90,270],1.,'top'),('C_RUNPG',[-18.15,-18.45],[0,180,90,270],.6,'top'),('R_PU_RUN_PG',[-18.9,-16.1],[0,180,90,270],.6,'top'),('C_CM4_1V8_IN',[-19.3,19.1],[0,180],.5,'top'),('C_CM4_1V8_OUT',[-17.1,17.6],[0,180,90,270],1.,'bottom'),('C_CPU_COLD',[0.,-14.65],[180,0,90,270],.8,'bottom')];moving={x[0] for x in targets};moving_pc={byname[n] for n in moving};pads=[q for q in rows if q['type']=='pcb_smtpad'];pp={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'};sp={q['source_port_id']:q for q in rows if q['type']=='source_port'}
# Exact frozen body gate supplies the reviewed current envelopes and explicit unknowns.
bodyfile=Path('/workspace/hdmi-baseline/source/pipeline/module/audit-native-all-bodies.py');assert hashlib.sha256(bodyfile.read_bytes()).hexdigest()=='c5ccba604d81f0132a8ef9f626e3e19d38c6c3298cdd1aa1672b474faf0380fb';bodyroot=bodyfile.parent;sys.path.insert(0,str(bodyroot));source=bodyfile.read_text().split('minimum=None;pairs=0')[0];argv=sys.argv;sys.argv=['body',str(a.directory/'native-floorplan.circuit.json'),'/tmp/not-emitted-body.json','--expected-native-sha256',hashlib.sha256(raw).hexdigest()];ns={'__name__':'body_extract','__file__':str(bodyfile)};exec(compile(source,str(bodyfile),'exec'),ns);sys.argv=argv;known={ref:(side,g,details) for side,ref,g,details in ns['known']};assert moving<=set(known);bodies=[(side,ref,g) for ref,(side,g,d) in known.items() if ref not in moving];unknown=[]
for q in pc.values():
 ref=names[q['pcb_component_id']]
 if ref in known or ref.startswith('TP_') or ref in moving:continue
 x,y=q['center']['x'],q['center']['y'];g=box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2).buffer(1.)
 if ref=='U_HDMI_ADV':g=box(x-5.1,y-5.1,x+5.1,y+5.1)
 if ref=='U_VIDEO_ISO':g=box(x-2.3,y-5.05,x+2.3,y+5.05)
 bodies.append((q['layer'],ref,g));unknown.append(ref)
# Reuse actual conductor extraction; ignore pours only at placement stage, then check/regenerate explicitly.
source=(here/'audit-native-floorplan.py').read_text().split('tree=STRtree')[0];argv=sys.argv;sys.argv=['extract',str(a.directory)];geo={'__name__':'extract'};exec(compile(source,'audit-native-floorplan.py','exec'),geo);sys.argv=argv;geoms,meta=geo['geom'],geo['meta'];tree=STRtree(geoms);moving_pad_ids={q['pcb_smtpad_id'] for q in pads if q['pcb_component_id'] in moving_pc};ddr=unary_union([g for g,m in zip(geoms,meta) if m['net'].startswith('DDR_') and m['type'] in ['pcb_trace','pcb_via']]).buffer(.5);drills=[(q['type'],q.get(q['type']+'_id'),Point(q['x'],q['y']),q['hole_diameter']/2) for q in rows if q['type'] in ['pcb_via','pcb_hole']];holes=[(ident,p,r) for typ,ident,p,r in drills if typ=='pcb_hole'];placedpads=[];selected=[];stats={};edge=box(-27.3,-19.8,27.3,19.8)
def transform(g,c,x,y,rot,side):
 z=rotate(g,rot-c['rotation'],origin=(c['center']['x'],c['center']['y']))
 if side!=c['layer']:z=scale(z,xfact=-1,yfact=1,origin=(c['center']['x'],c['center']['y']))
 return translate(z,x-c['center']['x'],y-c['center']['y'])
for ref,target,rots,radius,sideWanted in targets:
 c=pc[byname[ref]];ownpads=[q for q in pads if q['pcb_component_id']==c['pcb_component_id']];basepads=[]
 for q in ownpads:
  po=sp[pp[q['pcb_port_id']]['source_port_id']];net=next(iter(geo['labels'].get(po.get('subcircuit_connectivity_map_key'),{'NC:'+ref+'.'+str(po['pin_number'])})));g=next(g for g,m in zip(geoms,meta) if m['type']=='pcb_smtpad' and m['ref']==q['pcb_smtpad_id']);basepads.append((q,net,g))
 candidates=[];reject={};n=int(radius/.05);grid=sorted([(target[0]+dx*.05,target[1]+dy*.05) for dx in range(-n,n+1) for dy in range(-n,n+1)],key=lambda z:math.dist(z,target))
 for x,y in grid:
  for rot in rots:
   body=transform(known[ref][1],c,x,y,rot,sideWanted);reason=None
   if not edge.covers(body) or body.intersects(ddr):reason='edge-or-body-projected-DDR'
   if not reason and any(body.distance(g)<.1-1e-8 for side,name,g in bodies if side==sideWanted):reason='body'
   if not reason and any(body.distance(h)<max(2.45,r+.5)-1e-8 for ident,h,r in holes):reason='screw-head'
   positions=[]
   if not reason:
    for pad,net,g in basepads:
     h=transform(g,c,x,y,rot,sideWanted);positions.append((pad,net,h))
     if not edge.covers(h) or h.intersects(ddr):reason='pad-edge-or-DDR';break
     if any(h.distance(p)-r<.2-1e-8 for typ,ident,p,r in drills):reason='all-drill';break
     if any(h.distance(z)<.15-1e-8 for side,z in placedpads if side==sideWanted):reason='new-pad';break
     for j in tree.query(h.buffer(.16)):
      m=meta[j]
      if m['layer']!=sideWanted or m['ref'] in moving_pad_ids or m['type']=='pcb_copper_pour' or m['net']==net:continue
      if h.distance(geoms[j])<(.15 if m['type']=='pcb_smtpad' else .1)-1e-8:reason='retained-nonpour';break
     if reason:break
   if reason:reject[reason]=reject.get(reason,0)+1;continue
   candidates.append((math.dist((x,y),target)+(0 if rot==rots[0] else .001),x,y,rot,body,positions));break
  if candidates and candidates[-1][0] <.05:break
 if not candidates:stats[ref]={'rejected':reject,'placed':False};continue
 _,x,y,rot,body,positions=min(candidates,key=lambda z:z[0]);bodies.append((sideWanted,ref,body));placedpads.extend((sideWanted,h) for p,n,h in positions);selected.append(dict(ref=ref,centerMm=[round(x,6),round(y,6)],rotationDeg=rot,side=sideWanted,bodyContract=known[ref][2],retainedFootprintUnchanged=True));stats[ref]=dict(rejected=reject,placed=True,candidates=len(candidates))
result=dict(nativeSha256=hashlib.sha256(raw).hexdigest(),bodyCheckerSha256=hashlib.sha256(bodyfile.read_bytes()).hexdigest(),bodyCatalogSha256=hashlib.sha256((bodyfile.parent/'native-body-catalog.json').read_bytes()).hexdigest(),bodyFactRevision='release-gate-v2-r2',selected=selected,allRequestedPlaced=len(selected)==len(targets),movingRefs=sorted(moving),placementStatistics=stats,unknownBodiesRemainUnqualified=sorted(unknown),unknownExclusionOnly='Native occupied envelope plus1mm is a search exclusion, never primary body qualification; ADV/AVC use separately reviewed actual maxima',foreignPoursNotYetCleared=True,connectivityNotYetRepaired=True,manufacturingHold=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(allRequestedPlaced=result['allRequestedPlaced'],selected=[{k:v for k,v in x.items() if k not in ['bodyContract']} for x in selected],unplaced=[x for x in moving if x not in {q['ref'] for q in selected}]),indent=2))
