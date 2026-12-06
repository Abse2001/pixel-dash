"""Place actual HDMI supportparts in separate localmodel; UNROUTED stage.
TI DBV0005A land: centersx+/-1.3,y+/-0.95,1.1x0.6pads. All originalCu fixed.
Genericpassive supplier selection and all electrical/mechanical gates remain.
"""
from pathlib import Path
import json,math,shutil,copy,hashlib
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
import shapely
D=Path('/workspace/cm4-hdmi-preserved');B=D/'models/hdmi-ground-stitched';M=D/'models/hdmi-support-unrouted-v2';T=Path('/tmp/cm4-hdmi-preserved-models/hdmi-support-unrouted-v2');T.mkdir(parents=True,exist_ok=True);assert not (M/'dist/module.circuit.json').exists();
if not M.exists():M.symlink_to(T,target_is_directory=True)
(M/'dist').mkdir(exist_ok=True);ns={'__file__':str(B/'check-locked-routing-feasibility.py')};exec(compile(Path(ns['__file__']).read_text().split('results=[];nets=')[0],ns['__file__'],'exec'),ns);base=json.loads((B/'dist/module.circuit.json').read_text());cj=list(base);plan=json.loads((B/'plan.json').read_text());routes=json.loads((B/'routes.json').read_text());board=next(q for q in cj if q['type']=='pcb_board');outline=Polygon([(p['x']-50.2,p['y']+17) for p in board['outline']]);roi=box(-68.3,29,-27.9,50.1);regions=unary_union([box(*ns['lock'])]+[Polygon([(p['x'],p['y']) for p in w['polygon']]) for w in ns['secondary']['windows'] if w['layer']=='top']);pcName={q['pcb_component_id']:q.get('source_component_id') for q in cj if q['type']=='pcb_component'};sc={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'};bodies=[];padsAll=[];oldPours={}
for q in cj:
 if q['type']=='pcb_component' and q.get('layer')=='top' and not sc.get(q.get('source_component_id'),'').startswith('TP_'):
  x,y=q['center']['x']-50.2,q['center']['y']+17;g=rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('rotation',0),origin=(x,y))
  if g.intersects(roi):bodies.append(g.buffer(.15))
 elif q['type']=='pcb_smtpad' and q['layer']=='top':
  x,y=q['x']-50.2,q['y']+17;g=Point(x,y).buffer(q['radius']) if q['shape']=='circle' else rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y))
  if g.intersects(roi):padsAll.append(g)
 elif q['type']=='pcb_copper_pour' and q['layer']=='top' and not q['pcb_copper_pour_id'].startswith('NEW_HDMI_FRAME_GND_'):
  b=q['brep_shape'];g=Polygon([(p['x']-50.2,p['y']+17) for p in b['outer_ring']['vertices']], [[(p['x']-50.2,p['y']+17) for p in r['vertices']] for r in b.get('inner_rings',[])]).intersection(roi)
  if not g.is_empty:oldPours.setdefault(q['net_name'],[]).append(g)
outlineCourt=outline.buffer(-.10);outlineCu=outline.buffer(-.25);bodyKeep=unary_union(bodies+[regions]);padKeep=unary_union(padsAll).buffer(.151);holeKeep=unary_union([Point(v['x'],v['y']).buffer(v['d']/2+.101) for v in ns['vias'] if roi.buffer(1).contains(Point(v['x'],v['y']))]+[Point(h['x'],h['y']).buffer(h['d']/2+.5) for h in ns['p']['holes']]);foreign={};placed=[];newPads=[]
def field(net):
 if net not in foreign:foreign[net]=unary_union([g.intersection(roi) for (l,n),g in ns['hard'].items() if l=='top' and n!=net]+[g for n,gs in oldPours.items() if n!=net for g in gs]).buffer(.101)
 return foreign[net]
def rect(x,y,w,h):return box(x-w/2,y-h/2,x+w/2,y+h/2)
def transformed(spec,cx,cy,rot):
 ps=[]
 for pin,(x,y,w,h) in spec['land'].items():
  r=math.radians(rot);px=cx+x*math.cos(r)-y*math.sin(r);py=cy+x*math.sin(r)+y*math.cos(r);g=rotate(rect(px,py,w,h),rot,origin=(px,py));ps.append(dict(pin=pin,x=px,y=py,width=w,height=h,rotation=rot,net=spec['nets'][pin],g=g))
 court=translate(rotate(rect(0,0,spec['court'][0],spec['court'][1]),rot,origin=(0,0)),cx,cy);return ps,court
small={1:(-.55,0,.5,.5),2:(.55,0,.5,.5)};large={1:(-.85,0,.9,.9),2:(.85,0,.9,.9)};regland={1:(-1.3,.95,1.1,.6),2:(-1.3,0,1.1,.6),3:(-1.3,-.95,1.1,.6),4:(1.3,-.95,1.1,.6),5:(1.3,.95,1.1,.6)}
def place(spec,target,desired=None,radius=3.4):
 global bodyKeep,padKeep
 anchor=desired or target;best=None
 for ix in range(-int(radius/.2),int(radius/.2)+1):
  for iy in range(-int(radius/.2),int(radius/.2)+1):
   cx,cy=anchor[0]+ix*.2,anchor[1]+iy*.2
   for rot in [0,90,180,270]:
    ps,court=transformed(spec,cx,cy,rot)
    if not outlineCourt.covers(court) or court.intersects(bodyKeep):continue
    if any(not outlineCu.covers(p['g']) or p['g'].intersects(padKeep) or p['g'].intersects(holeKeep) or p['g'].intersects(field(p['net'])) for p in ps):continue
    # All staged newparts remain fixed obstacles to subsequent placements.
    if any(p['g'].distance(q['g'])<.151 for p in ps for q in newPads):continue
    ap=next(p for p in ps if p['pin']==spec.get('anchorPin',1));score=math.hypot(ap['x']-target[0],ap['y']-target[1])+.08*math.hypot(cx-anchor[0],cy-anchor[1])
    if best is None or score<best[0]:best=(score,cx,cy,rot,ps,court)
 if best is None:raise RuntimeError('No clearplacement for '+spec['name'])
 _,cx,cy,rot,ps,court=best;spec=dict(spec,x=cx,y=cy,rot=rot);placed.append(spec);newPads.extend(ps);bodyKeep=unary_union([bodyKeep,court]);padKeep=unary_union([padKeep]+[p['g'].buffer(.151) for p in ps]);print('Placed',spec['name'],round(cx,3),round(cy,3),rot,flush=True);return {p['pin']:(p['x'],p['y']) for p in ps}
reg=dict(name='U_HDMI_1V2',part='TPS7A2012PDBVR',mpn='TPS7A2012PDBVR',ftype='simple_chip',nets={1:'VIN_5V',2:'GND',3:'VIN_5V',4:'NC:U_HDMI_1V2.pin4',5:'HDMI_1V2'},land=regland,court=(4.0,3.2),body=(3.7,2.9),anchorPin=5);rp=place(reg,(-52.45,45.05),desired=(-58.3,43.1),radius=1.6)
def passive(name,net,value,kind,target,big=False):
 spec=dict(name=name,part=('C' if kind=='simple_capacitor' else 'R')+value+('_0603' if big else '_0402'),ftype=kind,value=value,nets={1:net,2:'GND'},land=large if big else small,court=(2.9,1.2) if big else (1.9,.8),body=(2.6,.9) if big else (1.6,.5),anchorPin=1);
 if name=='C_HDMI_PIN56':spec.update(part='C100nF_0201_CANDIDATE',land={1:(-.325,0,.35,.35),2:(.325,0,.35,.35)},court=(1.2,.65),body=(1.0,.35))
 return place(spec,target,radius=7.0 if name in ['R_HDMI_REXT','R_HDMI_ENTEST'] else 3.4)
passive('C_HDMI_1V2_OUT','HDMI_1V2','4.7uF','simple_capacitor',rp[5],True);passive('C_HDMI_1V2_IN','VIN_5V','2.2uF','simple_capacitor',rp[1],True);passive('R_HDMI_1V2_MINLOAD','HDMI_1V2','1.1k','simple_resistor',rp[5]);fixture=json.loads((D/'hdmi-full65-footprint-candidate.json').read_text());byPin={p['pin']:p for p in fixture['pads']}
for i,net in [(35,'HDMI_1V2'),(56,'HDMI_1V2'),(8,'HDMI_1V2'),(18,'HDMI_1V2'),(23,'HDMI_1V2'),(28,'HDMI_1V2'),(1,'GPIO_IO'),(34,'GPIO_IO'),(9,'VDD_3V3'),(13,'VDD_3V3'),(19,'VDD_3V3')]:passive('C_HDMI_PIN'+str(i),net,'100nF','simple_capacitor',(byPin[i]['x'],byPin[i]['y']))
passive('R_HDMI_REXT','HDMI_REXT','5.6k','simple_resistor',(byPin[20]['x'],byPin[20]['y']));passive('R_HDMI_ENTEST','HDMI_ENTEST','10k','simple_resistor',(byPin[31]['x'],byPin[31]['y']))
# Commit only after all17placements coexist and exact originalCu obstacles hold.
netids={q['name']:q['source_net_id'] for q in cj if q['type']=='source_net'};sub='subcircuit_source_group_1'
def nid(net):
 if net not in netids:netids[net]='HDMI_SUPPORT_NET_'+net;cj.append(dict(type='source_net',source_net_id=netids[net],name=net,subcircuit_id=sub,member_source_group_ids=[],is_ground=net=='GND',is_power=net in ['VIN_5V','HDMI_1V2'],is_positive_voltage_source=net in ['VIN_5V','HDMI_1V2']))
 return netids[net]
for spec in placed:
 name=spec['name'];sid='HDMI_SUPPORT_'+name;pid=sid+'_pcb';q=dict(type='source_component',source_component_id=sid,name=name,ftype=spec['ftype'])
 if spec.get('mpn'):q['manufacturer_part_number']=spec['mpn']
 elif spec['ftype']=='simple_resistor':q['resistance']={'1.1k':1100,'5.6k':5600,'10k':10000}[spec['value']]
 else:q['capacitance']={'100nF':1e-7,'4.7uF':4.7e-6,'2.2uF':2.2e-6}[spec['value']]
 cj.append(q);cj.append(dict(type='pcb_component',source_component_id=sid,pcb_component_id=pid,center=dict(x=spec['x']+50.2,y=spec['y']-17),width=spec['body'][0],height=spec['body'][1],rotation=spec['rot'],layer='top'));plan['parts'].append(dict(name=name,part=spec['part'],x=spec['x'],y=spec['y'],rot=spec['rot'],layer='top',nets={'pin'+str(k):v for k,v in spec['nets'].items()},value=spec.get('value'),manufacturerPartNumber=spec.get('mpn'),qualification='Localunrouted; passiveMPN/derating,SI,thermal andmanufacturing pending'))
 for p in [q for q in newPads if any(abs(q['x']-p0['x'])<1e-8 and abs(q['y']-p0['y'])<1e-8 for p0 in transformed(spec,spec['x'],spec['y'],spec['rot'])[0])]:
  pin=p['pin'];spid=sid+'_pin'+str(pin);ppid=spid+'_pcb';padid=spid+'_pad';net=spec['nets'][pin];cj.extend([dict(type='source_port',source_port_id=spid,source_component_id=sid,name='pin'+str(pin),pin_number=pin,port_hints=['pin'+str(pin),str(pin)],subcircuit_id=sub),dict(type='pcb_port',pcb_port_id=ppid,source_port_id=spid,pcb_component_id=pid,x=p['x']+50.2,y=p['y']-17,layers=['top']),dict(type='pcb_smtpad',pcb_smtpad_id=padid,pcb_component_id=pid,pcb_port_id=ppid,x=p['x']+50.2,y=p['y']-17,width=p['width'],height=p['height'],ccw_rotation=p['rotation'],shape='rect',layer='top',is_covered_with_solder_mask=False)])
  if not net.startswith('NC:'):cj.append(dict(type='source_trace',source_trace_id=spid+'_logical',connected_source_port_ids=[spid],connected_source_net_ids=[nid(net)],subcircuit_id=sub,display_name=name+'.pin'+str(pin)+' to '+net))
# Clear only newly addedframeGND against nonGNDsupportpads; oldCu unchanged.
cut=unary_union([p['g'].buffer(.101,quad_segs=64) for p in newPads if p['net']!='GND']);out=[]
for q in cj:
 if q['type']!='pcb_copper_pour' or not q['pcb_copper_pour_id'].startswith('NEW_HDMI_FRAME_GND_') or q['layer']!='top':out.append(q);continue
 b=q['brep_shape'];g=Polygon([(p['x']-50.2,p['y']+17) for p in b['outer_ring']['vertices']], [[(p['x']-50.2,p['y']+17) for p in r['vertices']] for r in b.get('inner_rings',[])]).difference(cut)
 for i,a in enumerate(g.geoms if hasattr(g,'geoms') else [g]):
  if a.geom_type!='Polygon' or a.area<1e-9:continue
  ring=lambda pts:dict(vertices=[dict(x=x+50.2,y=y-17) for x,y in pts]);out.append(dict(type='pcb_copper_pour',pcb_copper_pour_id=q['pcb_copper_pour_id']+'_SUPPORT_'+str(i),layer='top',net_name='GND',brep_shape=dict(outer_ring=ring(list(a.exterior.coords)[:-1]),inner_rings=[ring(list(h.coords)[:-1]) for h in a.interiors])))
cj=out;pours=[]
for q in cj:
 if q['type']!='pcb_copper_pour':continue
 b=q['brep_shape'];pours.append(dict(layer=q['layer'],net=q['net_name'],outer=[dict(x=p['x']-50.2,y=p['y']+17) for p in b['outer_ring']['vertices']],holes=[[dict(x=p['x']-50.2,y=p['y']+17) for p in h['vertices']] for h in b.get('inner_rings',[])]))
for n in ['check-rendered-connectivity.py','check-locked-routing-feasibility.py','check-rail-drop.py','routes.json','clock-bridge-integration.json','full65-integration.json']:shutil.copy2(B/n,M/n)
for n in ['cm4','ddr','frozen-inputs']:shutil.copytree(B/n,M/n,dirs_exist_ok=True)
(M/'plan.json').write_text(json.dumps(plan));(M/'pours.json').write_text(json.dumps(pours));(M/'dist/module.circuit.json').write_text(json.dumps(cj));(M/'support-placement.json').write_text(json.dumps(dict(status='17actualsupportpartsplaced,UNROUTEDandunqualified',base=str(B),parts=[{k:v for k,v in p.items() if k!='land'} for p in placed],count=len(placed),oldCuRetained=True,regulator='TPS7A2012PDBVR,VIN5input,ENtiedVIN5; +/-40mVfullrangetolerance;1.1kminimumload',pending='Physicalroutes,actualloads/thermal,host/reset/DDC/HPD/ESD,switch,paste/BOM/3D/SI/software and fullgates'),indent=2));print('Committed17coexisting supportparts in separateunroutedmodel; alloldprotectedCu retained',flush=True)
