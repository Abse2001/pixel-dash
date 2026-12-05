"""Read-only search for ordinary SMD jumpers over fixed surface routing.

Uses verified free-space caches, keeps all existing copper fixed, and checks
component bodies, pads, screw clearances and carrier-facing obstacles. No board
or pending-candidate files are changed.
"""
from pathlib import Path
import os,gzip
R=Path(__file__).resolve().parent
exec(compile((R/'route-geometric-repairs.py').read_text().split('order=[')[0],str(R/'route-geometric-repairs.py'),'exec'))
net='VIN_5V';width=.3;clearable={'VDD_1V8','VSYS'}
progress_sha=hashlib.sha256(progress.read_bytes()).hexdigest()
cache_key=hashlib.sha256(json.dumps(dict(inputs=inputs,progress=hashlib.sha256(progress.read_bytes()).hexdigest(),router=hashlib.sha256((R/'route-geometric-repairs.py').read_bytes()).hexdigest(),reader=hashlib.sha256((R/'check-locked-routing-feasibility.py').read_bytes()).hexdigest(),net=net,width=width,allow='VIN_5V',clear=sorted(clearable)),sort_keys=True).encode()).hexdigest()
cache=R/'dist/via-free-cache'/cache_key
regions=[];trees={};offsets={};fs_by_layer={}
for ly in ['top','bottom']:
 fs=[shapely.from_wkb(w) for w in json.loads(gzip.decompress((cache/(ly+'.json.gz')).read_bytes()))]
 fs_by_layer[ly]=fs;offsets[ly]=len(regions);regions.extend((ly,g) for g in fs);trees[ly]=STRtree(fs)
foreign={};body_trees={};pad_trees={};protected={};hs={}
for ly in ['top','bottom']:
 protected[ly]=box(*lock).union(unary_union([Polygon([(v['x'],v['y']) for v in w['polygon']]) for w in secondary['windows'] if w['layer']==ly]))
 items=[g for (l,n),g in hard.items() if l==ly and n!=net]+[g.intersection(protected[ly]) if n in clearable else g for (l,n),g in pours.items() if l==ly and n not in (net,'GND')]
 foreign[ly]=STRtree([q for g in items for q in pieces(g)])
 smds=[];bodies=[]
 for q in cj:
  if q['type']=='pcb_smtpad' and q['layer']==ly:
   x=q['x']+cx;y=q['y']+cy
   smds.append(Point(x,y).buffer(q['radius']) if q['shape']=='circle' else rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y)))
  if q['type']=='pcb_component' and q.get('layer')==ly and not str(pc.get(q['pcb_component_id'],'')).startswith('TP_'):
   x=q['center']['x']+cx;y=q['center']['y']+cy;w=q['width'];h=q['height']
   shape=box(x-w/2,y-h/2,x+w/2,y+h/2)
   bodies.append(shape.union(rotate(shape,q.get('ccw_rotation',0),origin=(x,y))).buffer(1.0 if pc.get(q['pcb_component_id']) in ('U1','U_DDR') else .1))
 if ly=='bottom':
  for q in json.loads((R/'cm4/cm4io-under-module.json').read_text())['components']:
   k=q['local_bounds'];b=(edge['x0']+3.5-k[3],edge['y1']-3.5-k[2],edge['x0']+3.5-k[1],edge['y1']-3.5-k[0]);bodies.append(box(*b).buffer(.1))
 body_trees[ly]=STRtree(bodies);pad_trees[ly]=STRtree(smds)
 hs[ly]=unary_union([g for (l,n),g in hard.items() if l==ly and n in ('USB0_DP','USB0_DM','OSC0_IN','OSC0_OUT')]).buffer(1.)
mounts=unary_union([Point(h['x'],h['y']).buffer(2.6) for h in p['holes']]);board=box(edge['x0']+.2,edge['y0']+.2,edge['x1']-.2,edge['y1']-.2)
source=next(v for v in p['vias'] if v['name']=='V_SRC_VIN_5V');header=[v for v in p['vias'] if v['name'].startswith('V_J1_pin') and v['net']==net]
contacts=[{},{}]
for ly in ['top','bottom']:
 masks=[metal.get((ly,net),Polygon()).intersection(Point(source['x'],source['y']).buffer(2)).buffer(.02),unary_union([Point(v['x'],v['y']).buffer(.17) for v in header])]
 for k,mask in enumerate(masks):
  for i in trees[ly].query(mask,predicate='intersects'):
   contact=unary_union(pieces(mask.intersection(fs_by_layer[ly][i]))).buffer(-1e-7)
   if not contact.is_empty:contacts[k][offsets[ly]+int(i)]=contact
print('Surface contacts',list(map(len,contacts)),flush=True)
templates=[('R0_0402',.432816,.565658,.54,1.,.5,.011),('R0_0603',.700024,.8,.9,1.6,.8,.009),('R0_0805',.95,1.,1.45,2.,1.25,.006),('R0_1206',1.45,1.2,1.6,3.2,1.6,.006)]
if os.environ.get('JUMPER_PART'):
 templates=[q for q in templates if q[0]==os.environ['JUMPER_PART']]
centers=[];step=float(os.environ.get('JUMPER_GRID','.15'))
for y in np.arange(edge['y0']+1,edge['y1']-.4,step):
 for x in np.arange(edge['x0']+1,edge['x1']-.4,step):
  if x<lock[2]-.0 and lock[1]-1.5<y<lock[3]+1.5:continue
  centers.append((float(x),float(y)))
best={};count=0;direct=LineString([(source['x'],source['y']),(header[0]['x'],header[0]['y'])])
for ly in ['top','bottom']:
 for typ,pitch,pw,ph,bw,bh,resistance in templates:
  for rot in (0,45,90,135):
   rejected={}
   a=math.radians(rot);dx=pitch*math.cos(a);dy=pitch*math.sin(a)
   for x,y in centers:
    u=(x-dx,y-dy);v=(x+dx,y+dy)
    ai=trees[ly].query(Point(u),predicate='intersects');bi=trees[ly].query(Point(v),predicate='intersects')
    if not len(ai) or not len(bi) or int(ai[0])==int(bi[0]):continue
    rejected['differentRegions']=rejected.get('differentRegions',0)+1
    pa=rotate(box(x-pitch-pw/2,y-ph/2,x-pitch+pw/2,y+ph/2),rot,origin=(x,y));pb=rotate(box(x+pitch-pw/2,y-ph/2,x+pitch+pw/2,y+ph/2),rot,origin=(x,y));body=rotate(box(x-bw/2,y-bh/2,x+bw/2,y+bh/2),rot,origin=(x,y));envelope=unary_union([pa,pb,body]);b=envelope.bounds
    if not board.covers(envelope) or not (b[2]<lock[0]-1 or b[0]>lock[2]+1 or b[3]<lock[1]-1 or b[1]>lock[3]+1):continue
    rejected['boardAndDdr']=rejected.get('boardAndDdr',0)+1
    if envelope.intersects(protected[ly]) or body.intersects(mounts) or body.intersects(hs[ly]):continue
    if len(body_trees[ly].query(body,predicate='intersects')):continue
    rejected['bodyClear']=rejected.get('bodyClear',0)+1
    if any(len(foreign[ly].query(pad.buffer(.111),predicate='intersects')) or len(pad_trees[ly].query(pad.buffer(.181),predicate='intersects')) or pad.intersects(mounts) for pad in (pa,pb)):continue
    i=offsets[ly]+int(ai[0]);j=offsets[ly]+int(bi[0]);key=(min(i,j),max(i,j),typ)
    score=1000+resistance*10000+direct.distance(Point(x,y))*10+(.01 if ly=='top' else .05)*(math.dist((x,y),(source['x'],source['y']))+math.dist((x,y),(header[0]['x'],header[0]['y'])))
    q=dict(part=typ,x=x,y=y,rot=rot,layer=ly,nets={'pin1':net,'pin2':net},ddrOutsideBounds=list(b),score=score,maxResistanceOhm=resistance,regions=[i,j],pads=[dict(x=u[0],y=u[1]),dict(x=v[0],y=v[1])])
    if key not in best or score<best[key]['score']:best[key]=q
    count+=1
   print('Bridge candidates',ly,typ,rot,'accepted',count,'region pairs',len(best),'gates',rejected,flush=True)
adj={}
for key,q in best.items():
 i,j=q['regions'];adj.setdefault(i,[]).append((j,q['score'],q));adj.setdefault(j,[]).append((i,q['score'],q))
# Original through vias are legal interlayer portals, requiring no new holes.
for via in (v for v in vias if v['net']==net):
 touch=[]
 for ly in ['top','bottom']:
  ids=trees[ly].query(Point(via['x'],via['y']),predicate='intersects');touch.extend(offsets[ly]+int(i) for i in ids)
 for i in touch:
  for j in touch:
   if i!=j:adj.setdefault(i,[]).append((j,0.,dict(via=via)))
heap=[(0.,i) for i in contacts[0]];heapq.heapify(heap);costs={i:0. for i in contacts[0]};prev={};end=None
while heap:
 cost,i=heapq.heappop(heap)
 if cost>costs[i]:continue
 if i in contacts[1]:end=i;break
 for j,w,q in adj.get(i,[]):
  d=cost+w
  if d<costs.get(j,float('inf')):costs[j]=d;prev[j]=(i,q);heapq.heappush(heap,(d,j))
assert hashlib.sha256(progress.read_bytes()).hexdigest()==progress_sha, 'Pending geometry changed during search; discard this result'
for kind,sha in inputs.items():
 assert hashlib.sha256((R/(kind+'.json')).read_bytes()).hexdigest()==sha, 'Base input changed during search'
result=dict(found=end is not None,inputs=inputs,progressSha256=progress_sha,freeCache=str(cache),candidates=len(best))
if end is not None:
 chain=[];i=end
 while i in prev:
  parent,q=prev[i];chain.append(dict(fromRegion=parent,toRegion=i,portal=q));i=parent
 chain.reverse();result.update(startRegion=i,endRegion=end,chain=chain)
(R/'dist/vin-jumper-feasibility.json').write_text(json.dumps(result,indent=2)+'\n')
print('JUMPER FEASIBILITY',json.dumps(result),flush=True)
