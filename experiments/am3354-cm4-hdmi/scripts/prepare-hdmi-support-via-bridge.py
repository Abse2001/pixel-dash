"""New supply bridges with legal through-via sites outside protected regions.
Immutable original hard Cu + protected planes; no original timing baseline edits.
Only unprotected GND may receive trace clearance slots. New via antipads may clear
unprotected power/GND pours. Native all-net and protected-plane gates are mandatory.
"""
import json,gzip,math,sys
from pathlib import Path
import numpy as np,shapely
from shapely.geometry import Polygon,Point,box
from shapely.affinity import rotate
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');M=D/'models/hdmi-support-ground-repaired-v2';O=D/'hdmi-support-via-bridges-v2';O.mkdir(exist_ok=True);net=sys.argv[1];step=.05;w=.1 if net in ['HDMI_REXT','HDMI_ENTEST'] else .15
ns={'__file__':str(M/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns);board=next(q for q in ns['cj'] if q['type']=='pcb_board');base=dict(outline=[dict(x=p['x']-50.2,y=p['y']+17) for p in board['outline']]);outline=Polygon([(v['x'],v['y']) for v in base['outline']]);bounds=dict(minX=-68.1,minY=33.5,maxX=-28.2,maxY=49.8);L=ns['layers'];groups=sorted(ns['groups_for'](net),key=lambda g:-sum(p.area for p in g['metal'].values()));assert len(groups)>=2;groups=groups[:2];protectedRegions={l:unary_union([box(*ns['lock'])]+[Polygon([(v['x'],v['y']) for v in a['polygon']]) for a in ns['secondary']['windows'] if a['layer']==l]) for l in L};protected={tuple(k.split(':',1)):shapely.from_wkb(v) for k,v in json.loads((D/'protected-plane-geometry.json').read_text()).items()};nx=math.ceil((bounds['maxX']-bounds['minX'])/step)+1;ny=math.ceil((bounds['maxY']-bounds['minY'])/step)+1;X,Y=np.meshgrid(bounds['minX']+np.arange(nx)*step,bounds['minY']+np.arange(ny)*step);cells={0:{},1:{}};contacts={0:{},1:{}};traces=[];free={};viablocked=~shapely.contains_xy(outline.buffer(-.401),X,Y).ravel();pads=[]
# No extra drill inside existing SMT pads, even own-net pads (no new via-in-pad process).
for q in ns['cj']:
 if q['type']!='pcb_smtpad':continue
 x,y=q['x']+ns['cx'],q['y']+ns['cy'];g=Point(x,y).buffer(q['radius'],quad_segs=24) if q['shape']=='circle' else rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y));pads.append(g.buffer(.1001))
viablocked |= shapely.contains_xy(unary_union(pads),X,Y).ravel()
for v in ns['vias']:viablocked |= ((X.ravel()-v['x'])**2+(Y.ravel()-v['y'])**2 < ((v['hole']+.1)/2+.3001)**2)
for l in L:
 hard=unary_union([g for (ly,n),g in ns['hard'].items() if ly==l and n!=net]);oldPours=[]
 for q in ns['cj']:
  if q['type']!='pcb_copper_pour' or q['layer']!=l or q['net_name']==net or q['pcb_copper_pour_id'].startswith('NEW_HDMI_FRAME_GND_'):continue
  b=q['brep_shape'];oldPours.append(Polygon([(p['x']-50.2,p['y']+17) for p in b['outer_ring']['vertices']], [[(p['x']-50.2,p['y']+17) for p in h['vertices']] for h in b.get('inner_rings',[])]))
 hard=unary_union([hard,*oldPours]);locked=unary_union([g for (ly,n),g in protected.items() if ly==l and n!=net]);foreign=unary_union([hard,locked]+[g for (ly,n),g in ns['pours'].items() if ly==l and n not in [net,'GND']]);allowed=outline.buffer(-(.25+w/2)).difference(protectedRegions[l].buffer(.1+w/2))
 for h in ns['p']['holes']:
  keep=Point(h['x'],h['y']).buffer(h['d']/2+.5+w/2,quad_segs=24);allowed=allowed.difference(keep);viablocked |= shapely.contains_xy(keep,X,Y).ravel()
 blocked=unary_union([foreign.buffer(.1001+w/2,quad_segs=24)]);shapely.prepare(blocked);shapely.prepare(allowed);free[l]=shapely.contains_xy(allowed,X,Y).ravel()&~shapely.contains_xy(blocked,X,Y).ravel();viaForeign=unary_union([hard,locked,protectedRegions[l]]).buffer(.2501,quad_segs=24);shapely.prepare(viaForeign);viablocked |= shapely.contains_xy(viaForeign,X,Y).ravel()
 for i,g in enumerate(groups):
  own=g['metal'].get(l,Polygon()).buffer(-.025);shapely.prepare(own);ids=np.flatnonzero(shapely.contains_xy(own,X,Y).ravel()&free[l]);cells[i][l]=ids.tolist();contacts[i][l]=[dict(x=float(X.ravel()[a]),y=float(Y.ravel()[a]),layer=l) for a in ids[::max(1,len(ids)//128)]][:256]
 # Vector boundaries complement filled cell masks; neither alone is acceptance.
 for p in ns['pieces'](unary_union([foreign,protectedRegions[l]])):
  for ring in [p.exterior,*p.interiors]:traces.append(dict(type='pcb_trace',pcb_trace_id='IMMUTABLE_FOREIGN_'+str(len(traces)),connection_name='IMMUTABLE_FOREIGN',source_trace_id='IMMUTABLE_FOREIGN',route=[dict(x=x,y=y,layer=l,route_type='wire',width=0) for x,y in ring.coords]))
 print(net,l,'contacts',[len(cells[i][l]) for i in [0,1]],flush=True)
a=next((a for l in L for a in contacts[0][l]),None);b=next((a for l in L for a in contacts[1][l]),None);bs=[g.bounds for g in groups[1]['metal'].values() if not g.is_empty];data=dict(layerCount=6,minTraceWidth=w,minViaPadDiameter=.3,minViaHoleDiameter=.1,minTraceToPadEdgeClearance=.1001,defaultObstacleMargin=.1001,minBoardEdgeClearance=.25,bounds=bounds,outline=base['outline'],connections=[dict(name=net,source_trace_id=net,pointsToConnect=[a,b] if a and b else [])],obstacles=[],traces=traces,sourceCellsByLayer=cells[0],targetCellsByLayer=cells[1],startsByLayer=contacts[0],endsByLayer=contacts[1],denseTargetBounds=dict(minX=min(a[0] for a in bs),minY=min(a[1] for a in bs),maxX=max(a[2] for a in bs),maxY=max(a[3] for a in bs)),gridStep=step,gridNx=nx,gridNy=ny,traceAllowedCellsByLayer={l:np.flatnonzero(v).tolist() for l,v in free.items()},viaAllowedCells=np.flatnonzero(~viablocked).tolist(),groups=[0,1],scope='Incomplete HDMI support bridge experiment, only new frame GND mutable. No original hard Cu or protected plane changes permitted. New slots only in unprotected GND, via antipads only unprotected pours. Full native/clearance/current/PDN/SI gates required.');(O/(net+'_1-input.json.gz')).write_bytes(gzip.compress(json.dumps(data).encode(),compresslevel=1));print('READY',net,'via sites',len(data['viaAllowedCells']),flush=True)
