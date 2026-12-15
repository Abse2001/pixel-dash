#!/usr/bin/env python3
"""Read-only per-via relocation opportunities on actual TOP AVC projection; no route or plane edits."""
import pathlib,gzip,json,hashlib,argparse,math,sys,collections
from shapely.geometry import Point,LineString,Polygon,box
from shapely import STRtree
p=argparse.ArgumentParser();p.add_argument('v45');p.add_argument('v46');p.add_argument('helper');p.add_argument('out');a=p.parse_args()
def read(path,sha):
 raw=gzip.decompress(pathlib.Path(path).read_bytes());assert hashlib.sha256(raw).hexdigest()==sha;return json.loads(raw)
base=read(a.v45,'9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7');r=read(a.v46,'2313b69d38fb1d6b4c27abb1f7e63547a96b0afcb4192247eb0d480312783788')
def identity(q):return q[q['type']+'_id']
def dig(q):return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest()
bm={identity(q):q for q in base};rm={identity(q):q for q in r};assert bm.keys()==rm.keys();cid='pcb_component_adv_U_VIDEO_ISO';changed=[]
for key,q in rm.items():
 if q!=bm[key]:assert q.get('pcb_component_id')==cid or q.get('type')=='cad_component' and q.get('source_component_id')==bm[cid]['source_component_id'];changed.append(key)
assert all(q==bm[identity(q)] for q in r if q['type'] in ['source_component','source_port','source_trace','source_net','pcb_trace','pcb_via','pcb_copper_pour']);assert rm[cid]['layer']=='top' and rm[cid]['center']==dict(x=-16,y=-15.5)
# VirtualTOP0opportunity uses exactold83padidentities; no nativefileiswritten.
for z in r:
 if z['type']=='pcb_smtpad' and z.get('pcb_component_id')==cid:
  original=bm[identity(z)];z['x']=-17.2-(original['x']+17.6);z['y']=-13.2+(original['y']+13.5);z['layer']='top'
sys.path.insert(0,a.helper);from native_pad_geometry import smtpad_core_radius,IMPLEMENTATION_SHA256
assert IMPLEMENTATION_SHA256=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
sp={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in r if q['type']=='pcb_port'};nn={q['subcircuit_connectivity_map_key']:q['name'] for q in r if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key')};src={q['source_component_id']:q for q in r if q['type']=='source_component'};pcb={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'}
def padnet(q):
 port=sp.get(pp.get(q.get('pcb_port_id'),{}).get('source_port_id'),{});k=port.get('subcircuit_connectivity_map_key');return nn.get(k,'UNRESOLVED:'+str(k))
def protected(net):return net.startswith('DDR_') or net.startswith('VREF') or net=='VDDS_DDR'
cu=[];holes=[];vias={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'};targets=['m_via_818','m_via_923'];maxrad=0
# Single world-coordinate layer inventory; through-via candidates span all six layers.
def add(q,kind,net,layer,core,rad=0,segment=None):
 global maxrad
 assert core.is_valid;maxrad=max(maxrad,rad);cu.append(dict(id=identity(q),kind=kind,net=net,layer=layer,core=core,radius=rad,segment=segment))
for q in r:
 t=q['type']
 if t=='pcb_smtpad':g,rr=smtpad_core_radius(q);add(q,'pad',padnet(q),q['layer'],g,rr)
 elif t=='pcb_trace':
  for i,(u,v) in enumerate(zip(q['route'],q['route'][1:])):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):add(q,'track',q['net_name'],u['layer'],LineString([(u['x'],u['y']),(v['x'],v['y'])]),max(u['width'],v['width'])/2,i)
 elif t=='pcb_copper_pour':
  b=q['brep_shape'];g=Polygon([(v['x'],v['y']) for v in b['outer_ring']['vertices']],[[(v['x'],v['y']) for v in h['vertices']] for h in b.get('inner_rings',[])]);add(q,'pour',q['net_name'],q['layer'],g)
 elif t=='pcb_via':
  for layer in q['layers']:add(q,'via',q['net_name'],layer,Point(q['x'],q['y']),q['outer_diameter']/2)
 if t in ['pcb_via','pcb_hole']:holes.append(dict(id=identity(q),x=q['x'],y=q['y'],radius=q['hole_diameter']/2,kind=t))
board=next(q for q in r if q['type']=='pcb_board');edge=Polygon([(q['x'],q['y']) for q in board['outline']]);broad=[q['core'].buffer(q['radius'],quad_segs=32) if q['radius'] else q['core'] for q in cu];tree=STRtree(broad);ddr=[q for q in cu if protected(q['net']) and q['kind']!='pour'];dt=STRtree([q['core'].buffer(q['radius'],quad_segs=32) if q['radius'] else q['core'] for q in ddr]);output={}
def witness(q,gap):return {k:q[k] for k in ['id','kind','net','layer','segment']}|dict(gapMm=gap)
def attached(x,y,net,outer):
 pt=Point(x,y);out=[]
 for j in tree.query(pt.buffer(outer+.002)):
  q=cu[int(j)];gap=pt.distance(q['core'])-q['radius']-outer
  if q['net']==net and q['kind']!='via' and gap<=1e-7:out.append(witness(q,gap))
 return out
for ident in targets:
 v=vias[ident];x0,y0=v['x'],v['y'];hr=v['hole_diameter']/2;cr=v['outer_diameter']/2;net=v['net_name'];counter=collections.Counter();good=[];soft=[];blocked=[]
 poses=[(round(x0+ix*.025,7),round(y0+iy*.025,7)) for ix in range(-32,33) for iy in range(-32,33)];poses.sort(key=lambda z:math.dist(z,(x0,y0)))
 for x,y in poses:
  counter['scanned']+=1;pt=Point(x,y);bad=[];cuts=[];dd=[]
  if not edge.covers(pt) or pt.distance(edge.boundary)-cr<.2-1e-9:counter['edgeRejected']+=1;continue
  hd=[]
  for h in holes:
   if h['id']==ident:continue
   gap=math.hypot(x-h['x'],y-h['y'])-hr-h['radius']
   if gap<.2-1e-9:hd.append(dict(id=h['id'],gapMm=gap))
  if hd:counter['holeWallRejected']+=1;continue
  for j in dt.query(pt.buffer(.5+cr+.005)):
   q=ddr[int(j)];gap=pt.distance(q['core'])-q['radius']-cr
   if gap<.5-1e-9:dd.append(witness(q,gap))
  if dd:counter['ddrRejected']+=1;continue
  for j in tree.query(pt.buffer(max(hr+.2,cr+.1)+.005)):
   q=cu[int(j)]
   if q['id']==ident:continue
   d=pt.distance(q['core'])-q['radius']
   if q['kind']=='pad' and d-hr<.2-1e-9:bad.append(witness(q,d-hr)|dict(rule='AllSMTpadToHole0.2conservative'))
   elif q['net']!=net and (d-hr<.2-1e-9 or d-cr<.1-1e-9):
    item=witness(q,d-hr)|dict(rule='ForeignCuHole0.2AndLand0.1',protectedPowerOrDdrPour=protected(q['net']))
    (cuts if q['kind']=='pour' else bad).append(item)
  if bad:counter['fixedMetalRejected']+=1;blocked.append(dict(centerMm=[x,y],distanceMm=math.dist((x,y),(x0,y0)),hardWitnesses=bad[:8]));continue
  cutids={q['id'] for q in cuts};item=dict(centerMm=[x,y],distanceMm=math.dist((x,y),(x0,y0)),foreignPourObjects=len(cutids),foreignPourWitnesses=cuts,sameNetAttachmentWitnesses=attached(x,y,net,cr),allFixedMetalAndDdrAndHoleWallsClear=True,requiresNewAntipads=bool(cuts),routeAndReturnPathQualified=False)
  if cuts:counter['foreignPourReworkRequired']+=1;soft.append(item)
  else:counter['allScopedMetalClear']+=1;good.append(item)
 soft.sort(key=lambda q:(q['foreignPourObjects'],q['distanceMm']));blocked.sort(key=lambda q:q['distanceMm']);oldattach=attached(x0,y0,net,cr);output[ident]=dict(beforeVia=v,beforeViaSha256=dig(v),oldSameNetTraceAndPourContacts=oldattach,counters=dict(counter),nearestClear=good[:8],nearestRequiringOnlyPourRework=soft[:8],nearestHardBlocked=blocked[:2],sourceReturnRoleEstablished=False,traceEndpointsAndAllLayerConnectionsMustBeRerouted=True,individuallySearchedNotJointSolution=True)
out=dict(scope=__doc__,baseV45Sha256='9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7',projectionV46Sha256='2313b69d38fb1d6b4c27abb1f7e63547a96b0afcb4192247eb0d480312783788',scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),padHelperSha256=IMPLEMENTATION_SHA256,projectionOnlyAvcOwnedRecordsChanged=len(changed),sourceTraceViaPourRowsIdenticalV45=True,physicalPrimitives=len(cu),virtualAvc=dict(layer='top',rotation=0,centerMm=[-17.2,-13.2],method='TOP0=unmirrorXoldBOTTOM;padsonlyvirtualforclearance'),stepMm=.025,windowRadiusAxisMm=.8,drillToAllPadsConservativeMinimumMm=.2,drillToForeignMetalMinimumMm=.2,landToForeignMetalMinimumMm=.1,ddrPadTrackViaProjectedGuardMm=.5,ddrPowerPourCutsNeverPresumedAuthorized=True,results=output,limits=['Nativeanalysis only, no source/native/drill/plane edit','Per-via finite searches are not a jointly routed or qualified layout','Same-netcontacts are intersectionwitnesses only; no extraction or return-path proof','Foreignpourrework opportunities are not legal until explicitantipads/copperconnectivity/protectedDDRchecks pass','All currentotherdrills retained, including allfour other targets','No via may be deleted or calledorphan fromthisresult','Actualmask/tenting/process/physicalplacement andsourcepower-return calibration remainopen'],wholeBoardPassed=False,manufacturingHold=True)
pathlib.Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:dict(counters=v['counters'],clear=[q['centerMm'] for q in v['nearestClear'][:2]],rework=[dict(x=q['centerMm'],pours=q['foreignPourObjects']) for q in v['nearestRequiringOnlyPourRework'][:2]]) for k,v in output.items()}))
