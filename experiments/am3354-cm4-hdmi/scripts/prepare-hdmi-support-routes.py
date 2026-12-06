"""Local top-layer support route trials using unchanged repo grid solver.
Only newly added HDMI frame ground may be cleared; original Cu immutable.
Generated routes are candidates, never release/fabrication approval.
"""
from pathlib import Path
import os,json,gzip,math
import numpy as np,shapely
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
D=Path('/workspace/cm4-hdmi-preserved');M=Path(os.environ.get('HDMI_SUPPORT_MODEL',str(D/'models/hdmi-support-unrouted-v2')));O=Path(os.environ.get('HDMI_SUPPORT_OUTPUT',str(D/'hdmi-support-routes-v2')));O.mkdir(exist_ok=True)
ns={'__file__':str(M/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns)
cj=ns['cj'];board=next(q for q in cj if q['type']=='pcb_board');outline=Polygon([(p['x']-50.2,p['y']+17) for p in board['outline']]);old=[]
for q in cj:
 if q['type']!='pcb_copper_pour' or q['layer']!='top' or q['pcb_copper_pour_id'].startswith('NEW_HDMI_FRAME_GND_'):continue
 b=q['brep_shape'];old.append((q['net_name'],Polygon([(p['x']-50.2,p['y']+17) for p in b['outer_ring']['vertices']], [[(p['x']-50.2,p['y']+17) for p in h['vertices']] for h in b.get('inner_rings',[])])))
protected=unary_union([box(*ns['lock'])]+[Polygon([(p['x'],p['y']) for p in w['polygon']]) for w in ns['secondary']['windows'] if w['layer']=='top']);w=.15;roi=box(-67.9,30,-28.4,49.8);allowed=outline.buffer(-(.25+w/2)).intersection(roi).difference(protected.buffer(.1+w/2))
for h in ns['p']['holes']:allowed=allowed.difference(Point(h['x'],h['y']).buffer(h['d']/2+.5+w/2))
reports=[]
for net in os.environ.get('HDMI_SUPPORT_NETS','HDMI_REXT,HDMI_ENTEST,HDMI_1V2,GPIO_IO,VDD_3V3,VIN_5V').split(','):
 groups=ns['groups_for'](net);own=[g['metal'].get('top',Polygon()) for g in groups];foreign=unary_union([g.intersection(roi.buffer(.5)) for (l,n),g in ns['hard'].items() if l=='top' and n!=net]+[g.intersection(roi.buffer(.5)) for n,g in old if n!=net]);holes=unary_union([Point(v['x'],v['y']).buffer(v['hole']/2+.2001+w/2) for v in ns['vias'] if v['net']!=net and roi.buffer(.5).contains(Point(v['x'],v['y']))]);free=allowed.difference(foreign.buffer(.1001+w/2,quad_segs=24)).difference(holes)
 # A spanning forest per reachable free corridor; final native connectivity required.
 parent=list(range(len(own)))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 for k,poly in enumerate(ns['pieces'](free)):
  intersections=[poly.intersection(g.buffer(-.015)) for g in own];active=[i for i,a in enumerate(intersections) if not a.is_empty]
  pairs=sorted((own[i].distance(own[j]),i,j) for i in active for j in active if j>i)
  for _,i,j in pairs:
   if root(i)==root(j):continue
   x0,y0,x1,y1=poly.bounds;step=.05;nx=math.ceil((x1-x0)/step)+1;ny=math.ceil((y1-y0)/step)+1;X,Y=np.meshgrid(x0+np.arange(nx)*step,y0+np.arange(ny)*step);mask=shapely.contains_xy(poly,X,Y).ravel()
   a=shapely.contains_xy(intersections[i],X,Y).ravel()&mask;b=shapely.contains_xy(intersections[j],X,Y).ravel()&mask
   if not a.any() or not b.any():continue
   def points(m):
    ids=np.flatnonzero(m);return [dict(x=float(X.ravel()[z]),y=float(Y.ravel()[z]),layer='top') for z in ids[::max(1,len(ids)//128)]]
   sp,tp=points(a),points(b);boundary=[]
   for region in ns['pieces'](foreign):
    for ring in [region.exterior,*region.interiors]:boundary.append(dict(type='pcb_trace',pcb_trace_id='IMMUTABLE_'+str(len(boundary)),connection_name='FOREIGN',source_trace_id='FOREIGN',route=[dict(x=x,y=y,layer='top',route_type='wire',width=0) for x,y in ring.coords]))
   name=f'{net}_top_{i}_{j}';data=dict(layerCount=6,minTraceWidth=w,minTraceToPadEdgeClearance=.1001,defaultObstacleMargin=.1001,minBoardEdgeClearance=.25,bounds=dict(minX=x0,minY=y0,maxX=x1,maxY=y1),outline=[dict(x=x,y=y) for x,y in outline.exterior.coords],connections=[dict(name=name,source_trace_id=net,pointsToConnect=[sp[0],tp[0]])],obstacles=[],traces=boundary,sameLayer='top',widthMm=w,gridStep=step,gridNx=nx,gridNy=ny,freeCells=np.flatnonzero(mask).tolist(),starts=sp,ends=tp)
   (O/(name+'-input.json.gz')).write_bytes(gzip.compress(json.dumps(data).encode(),compresslevel=1));parent[root(j)]=root(i);print('Prepared',name,flush=True)
 reports.append(dict(net=net,initialGroups=len(groups),topReachableGroups=len({root(i) for i in range(len(own))})))
(O/'preparation-report.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports),flush=True)
