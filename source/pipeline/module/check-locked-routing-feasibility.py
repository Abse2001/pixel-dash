"""Read-only geometric reachability test for the rejected local candidate.

Does not route, modify locks, apply candidates, or release fabrication files.
Positive reachability is an individual-net opportunity, not proof that all repair
routes can coexist or that their DC impedance is acceptable. Negative reachability
under fixed foreign copper is not proof that changing locked copper is necessary.

dist/local-carrier-status.json came from the retired local-carrier candidate flow; when it
is absent (current and HDMI boards) nativeRecordedDisconnectedNets is reported as null.
"""
import json,hashlib,math,time,os
from pathlib import Path
from collections import defaultdict
import numpy as np
import shapely
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import rotate
from shapely.ops import unary_union
from shapely import STRtree

R=Path(__file__).resolve().parent
p=json.loads((R/'plan.json').read_text());routes=json.loads((R/'routes.json').read_text())
cj=json.loads(Path(os.environ.get('FEASIBILITY_CIRCUIT',str(R/'dist/module.circuit.json'))).read_text())
layers=['top','inner1','inner2','inner3','inner4','bottom']
edge=p['edge'];cx=(edge['x0']+edge['x1'])/2;cy=(edge['y0']+edge['y1'])/2
lock=json.loads((R/'ddr/frozen-layout.json').read_text())['protectedBoxMm']
secondary=json.loads((R/'frozen-inputs/protected-secondary.json').read_text())
power={'VIN_5V','VSYS','VDD_3V3','VDD_1V8','VDD_CORE','VDD_MPU','VDDS_DDR','CM4_3V3','CM4_1V8','GPIO_IO','GPIO_1V8','PMIC_LDO2','VDDS_RTC'}
padnet=dict(p['ballNet'])
for q in p['parts']:
 for pin,net in q['nets'].items():padnet[q['name']+'.'+pin]=net
for q in p['pins']:
 if q['role']!='SIG':padnet[q['conn']+'.'+q['pin']]=q['role']
for net,q in routes['nets'].items():padnet[q['conn']+'.'+q['pin']]=net
sc={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'}
pc={q['pcb_component_id']:sc.get(q.get('source_component_id')) for q in cj if q['type']=='pcb_component'}
sp={q['source_port_id']:q for q in cj if q['type']=='source_port'}
pp={q['pcb_port_id']:sp[q['source_port_id']] for q in cj if q['type']=='pcb_port'}
hard=defaultdict(list);pours=defaultdict(list);pads=[];vias=[]
def add(pool,ly,net,g):
 if not g.is_valid:raise ValueError('Invalid rendered copper: '+ly+' '+net)
 if not g.is_empty:pool[(ly,net)].append(g)
for q in cj:
 t=q['type']
 if t=='pcb_smtpad':
  ref=pc[q['pcb_component_id']]
  if ref.startswith('TP_'):continue
  port=pp.get(q.get('pcb_port_id'),{});hints=[port.get('name','')]+port.get('port_hints',[])
  key=next((ref+'.'+h for h in hints if ref+'.'+h in padnet),ref+'.'+port.get('name',''))
  net=padnet.get(key,'NC:'+key);x=q['x']+cx;y=q['y']+cy
  g=Point(x,y).buffer(q['radius'],quad_segs=32) if q['shape']=='circle' else rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y))
  add(hard,q['layer'],net,g);pads.append(dict(ref=key,net=net,layer=q['layer'],x=x,y=y))
 elif t=='pcb_trace':
  net=q.get('net_name')
  if not net:raise ValueError('Trace without explicit net: '+q['pcb_trace_id'])
  for a,b in zip(q['route'],q['route'][1:]):
   if a['route_type']==b['route_type']=='wire' and a['layer']==b['layer'] and (a['x'],a['y'])!=(b['x'],b['y']):
    add(hard,a['layer'],net,LineString([(a['x']+cx,a['y']+cy),(b['x']+cx,b['y']+cy)]).buffer(a['width']/2,quad_segs=32))
 elif t=='pcb_copper_pour':
  b=q['brep_shape'];add(pours,q['layer'],q['net_name'],Polygon([(v['x']+cx,v['y']+cy) for v in b['outer_ring']['vertices']], [[(v['x']+cx,v['y']+cy) for v in h['vertices']] for h in b.get('inner_rings',[])]))
 elif t=='pcb_via':
  v=dict(x=q['x']+cx,y=q['y']+cy,d=q['outer_diameter'],hole=q['hole_diameter'],net=q['net_name'],layers=q['layers'])
  vias.append(v)
  for ly in v['layers']:add(hard,ly,v['net'],Point(v['x'],v['y']).buffer(v['d']/2,quad_segs=32))
hard={k:unary_union(gs) for k,gs in hard.items()};pours={k:unary_union(gs) for k,gs in pours.items()}
# Diagnostic only: remove selected added route copper while retaining original copper.
# This evaluates rerouting additions; it never edits the active board or lock files.
movable=set(filter(None,os.environ.get('MOVE_ADDED_NETS','').split(',')));counterfactual=[]
if movable:
 import gzip,importlib.util
 baseline=json.loads(gzip.decompress((R/'frozen-inputs/baseline-model.json.gz').read_bytes()));original=defaultdict(list)
 for q in baseline['pours']:original[(q['layer'],q['net'])].append(Polygon([(v['x'],v['y']) for v in q['outer']], [[(v['x'],v['y']) for v in h] for h in q['holes']]))
 original={k:unary_union(gs) for k,gs in original.items()}
 spec=importlib.util.spec_from_file_location('gpio_planes',R/'gpio-power-planes.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 original=module.partition(original,json.loads((R/'local-carrier-pending.json').read_text()))
 added=defaultdict(list)
 for q in json.loads((R/'active-local-lines.json').read_text()):
  if q['net'] in movable:added[(q['layer'],q['net'])].append(LineString([(v['x'],v['y']) for v in q['pts']]).buffer(q.get('width',.15)/2+.000001,quad_segs=32))
 for (ly,net),gs in added.items():
  key=(ly,net);before=pours.get(key,Polygon());after=before.difference(unary_union(gs).difference(original.get(key,Polygon())))
  removed=before.difference(after)
  protected=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
  if removed.intersection(protected).area>1e-8:raise ValueError('Counterfactual would remove locked copper: '+net+' '+ly)
  pours[key]=after;counterfactual.append(dict(layer=ly,net=net,removedAddedCopperMm2=removed.area,lockedCopperRemovedMm2=removed.intersection(protected).area))
 print('Read-only counterfactual: reroute added nets',sorted(movable),flush=True)
metal={k:unary_union([hard.get(k,Polygon()),pours.get(k,Polygon())]) for k in hard.keys()|pours.keys()}
class DSU:
 def __init__(self,n):self.p=list(range(n))
 def find(self,a):
  while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def union(self,a,b):self.p[self.find(a)]=self.find(b)
def pieces(g):return [v for v in (list(g.geoms) if hasattr(g,'geoms') else [g]) if v.geom_type=='Polygon' and not v.is_empty and v.area>1e-12]
def groups_for(net):
 polys=[];trees={};ids={}
 for ly in layers:
  gs=pieces(metal.get((ly,net),Polygon()));ids[ly]=list(range(len(polys),len(polys)+len(gs)));polys.extend((ly,g) for g in gs);trees[ly]=STRtree(gs)
 d=DSU(len(polys));terminals=[]
 for v in (v for v in vias if v['net']==net):
  found=[];pt=Point(v['x'],v['y'])
  for ly in v['layers']:
   found.extend(ids[ly][i] for i in trees[ly].query(pt,predicate='intersects'))
  for i in found[1:]:d.union(found[0],i)
  if found:terminals.append((found[0],dict(kind='via',x=v['x'],y=v['y'])))
 for pad in (q for q in pads if q['net']==net):
  hit=trees[pad['layer']].query(Point(pad['x'],pad['y']),predicate='intersects')
  if not len(hit):raise ValueError('Pad missing from own copper: '+pad['ref'])
  terminals.append((ids[pad['layer']][hit[0]],dict(kind='pad',ref=pad['ref'])))
 # Include physical trace fragments even if no pad or drill terminates on them.
 for ly in layers:
  for region in pieces(hard.get((ly,net),Polygon())):
   hit=trees[ly].query(region.representative_point(),predicate='intersects')
   if len(hit):terminals.append((ids[ly][hit[0]],dict(kind='hardCopper',layer=ly)))
 roots=sorted({d.find(i) for i,_ in terminals});lookup={root:k for k,root in enumerate(roots)}
 result=[dict(metal=defaultdict(list),terminals=[]) for _ in roots]
 for i,(ly,g) in enumerate(polys):
  root=d.find(i)
  if root in lookup:result[lookup[root]]['metal'][ly].append(g)
 for i,tag in terminals:result[lookup[d.find(i)]]['terminals'].append(tag)
 for group in result:group['metal']={ly:unary_union(gs) for ly,gs in group['metal'].items()}
 return result

results=[];nets=sorted({q['net'] for q in pads if not q['net'].startswith('NC:')})
independent={net:groups_for(net) for net in nets}
print('Independent rendered-metal groups:',{n:len(gs) for n,gs in independent.items() if len(gs)>1},flush=True)
for net,groups in independent.items():
 if len(groups)<2 or os.environ.get('FEASIBILITY_NETS') and net not in os.environ['FEASIBILITY_NETS'].split(','):continue
 print('checking geometric corridors',net,len(groups),'groups',flush=True)
 width=float(os.environ.get('FEASIBILITY_WIDTH','.15' if net in power else '.1'));clearance=.11+width/2
 graph=DSU(len(groups));opportunities=[];contacts=[0]*len(groups);corridors=[];all_free={};all_touches={}
 for ly in layers:
  allowed=box(edge['x0']+.35,edge['y0']+.35,edge['x1']-.35,edge['y1']-.35)
  allowed=allowed.difference(box(*lock).buffer(width/2+.125,join_style=2))
  for h in p['holes']:allowed=allowed.difference(Point(h['x'],h['y']).buffer(h['d']/2+.5+width/2,quad_segs=32))
  shields=unary_union([Polygon([(q['x'],q['y']) for q in w['polygon']]) for w in secondary['windows'] if w['layer']==ly])
  allowed=allowed.difference(shields.buffer(width/2+.125))
  foreign=unary_union([g for (l,n),g in hard.items() if l==ly and n!=net]+[g for (l,n),g in pours.items() if l==ly and n not in (net,'GND')])
  free=allowed.difference(foreign.buffer(clearance,quad_segs=16)).buffer(-.001)
  freepolys=pieces(free);tree=STRtree(freepolys);touch=defaultdict(list);points={}
  for i,group in enumerate(groups):
   own=group['metal'].get(ly,Polygon()).buffer(width/2-.01,quad_segs=16)
   for j in tree.query(own,predicate='intersects'):
    contact=own.intersection(freepolys[j])
    if contact.area<1e-9:continue
    touch[int(j)].append(i);points[(int(j),i)]=list(contact.representative_point().coords)[0];contacts[i]+=1
  all_free[ly]=freepolys;all_touches[ly]=touch
  for j,hit in touch.items():
   for i in hit[1:]:
    if graph.find(hit[0])!=graph.find(i):
     graph.union(hit[0],i);opportunities.append(dict(layer=ly,groups=[hit[0],i],contacts=[points[(j,hit[0])],points[(j,i)]],corridorBounds=freepolys[j].bounds))
  corridors.append(dict(layer=ly,freeComponents=len(freepolys),groupContacts={str(i):sum(i in hit for hit in touch.values()) for i in range(len(groups))}))
  if len({graph.find(i) for i in range(len(groups))})==1:break
 remaining=len({graph.find(i) for i in range(len(groups))})
 via_remaining=remaining;via_sites=[];legal_site_count=0
 if remaining>1:
  # Sufficient, conservative via model: no cuts into any foreign non-ground pour.
  va=box(edge['x0']+.5,edge['y0']+.5,edge['x1']-.5,edge['y1']-.5).difference(box(*lock).buffer(.3,join_style=2))
  va=va.difference(unary_union([Polygon([(q['x'],q['y']) for q in w['polygon']]) for w in secondary['windows']]).buffer(.275))
  va=va.difference(unary_union([Point(h['x'],h['y']).buffer(h['d']/2+.65) for h in p['holes']]))
  va=va.difference(unary_union([Point(v['x'],v['y']).buffer((v['hole']+.1)/2+.3) for v in vias]))
  foreign_all=unary_union([g for (l,n),g in hard.items() if n!=net]+[g for (l,n),g in pours.items() if n not in (net,'GND')])
  va=va.difference(foreign_all.buffer(.26)).buffer(-.001)
  xx,yy=np.meshgrid(np.arange(edge['x0']+.5,edge['x1']-.5,.05),np.arange(edge['y0']+.5,edge['y1']-.5,.05));hit=shapely.contains_xy(va,xx,yy)
  coords=np.column_stack((xx[hit],yy[hit]));legal_site_count=len(coords)
  offsets={};n=len(groups)
  for ly,fs in all_free.items():offsets[ly]=n;n+=len(fs)
  d=DSU(n)
  for ly,touch in all_touches.items():
   for j,ids in touch.items():
    for i in ids:d.union(i,offsets[ly]+j)
  if len(coords):
   pts=shapely.points(coords);site_nodes=[[] for _ in coords]
   for ly,fs in all_free.items():
    query=STRtree(fs).query(pts,predicate='within')
    for k,j in zip(*query):site_nodes[k].append(offsets[ly]+int(j))
   for k,nodes in enumerate(site_nodes):
    changed=False
    for node in nodes[1:]:
     if d.find(nodes[0])!=d.find(node):d.union(nodes[0],node);changed=True
    if changed:via_sites.append(dict(x=float(coords[k,0]),y=float(coords[k,1])))
  via_remaining=len({d.find(i) for i in range(len(groups))})
 result=dict(net=net,widthMm=width,physicalGroups=len(groups),reachableGroupsAfterSameLayerRepairs=remaining,individualSameLayerRepairOpportunity=remaining==1,reachableGroupsWithCandidateVias=via_remaining,strictLegalViaSiteCount=legal_site_count,candidateViaGraphEdges=via_sites,opportunities=opportunities,contactCounts=contacts,corridors=corridors,groups=[dict(index=i,terminals=g['terminals']) for i,g in enumerate(groups)])
 results.append(result);print('RESULT',net,'groups',len(groups),'->',remaining,'repair opportunities',len(opportunities),'after candidate vias',via_remaining,flush=True)
report=dict(counterfactual=counterfactual,kind='read-only individual-net geometric reachability',inputsSha256={k:hashlib.sha256((R/(k+'.json')).read_bytes()).hexdigest() for k in ['plan','routes','pours']},circuitSha256=hashlib.sha256((R/'dist/module.circuit.json').read_bytes()).hexdigest(),assumptions=['All DDR and secondary reference copper locks retained.','Existing foreign pads, traces, vias and non-ground pours fixed.','Ground pours may be cleared only outside locked areas.','No new holes, no component moves, no added layer changes.','0.11 mm nominal foreign-copper clearance plus 0.001 mm geometry margin.','Widths stated per net in results; default 0.15 mm supply and 0.10 mm control/ground.','Existing via annuli and retained copper can carry connectivity through locked areas without changing them.'],limitations=['Positive individual-net reachability does not prove all repairs can coexist.','Positive reachability is not a routed/DRC-checked candidate or a DC-drop result.','Negative result does not prove locked copper must change; new-layer changes or relocation/rerouting of added circuitry remain alternatives.'],nativeRecordedDisconnectedNets=(json.loads((R/'dist/local-carrier-status.json').read_text())['activeDisconnectedNets'] if (R/'dist/local-carrier-status.json').exists() else None),independentDisconnectedNets={n:len(gs) for n,gs in independent.items() if len(gs)>1},results=results,manufacturingRelease=False)
(R/'dist'/os.environ.get('FEASIBILITY_REPORT','locked-routing-feasibility.json')).write_text(json.dumps(report,indent=2)+'\n')
print('Wrote dist/locked-routing-feasibility.json; board data and copper locks were not changed.',flush=True)
