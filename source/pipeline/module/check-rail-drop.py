"""DC estimate from rendered copper, including both outer layers and through vias.
Run only after native connectivity passes. This is a DC distribution estimate, not transient or thermal qualification.
"""
import gzip
import json,os,math,hashlib
from pathlib import Path
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
import shapely
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely.affinity import rotate
R=Path(__file__).resolve().parent
circuit_path = R / 'dist/module.circuit.json'
if not circuit_path.exists():
    circuit_path = circuit_path.with_suffix('.json.gz')

def circuit_bytes():
    if circuit_path.suffix == '.gz':
        with gzip.open(circuit_path, 'rb') as stream:
            return stream.read()
    return circuit_path.read_bytes()

p=json.loads((R/'plan.json').read_text())
raw_circuit = circuit_bytes()
cj = json.loads(raw_circuit)
_native=json.loads((R/'dist/exact-native-connectivity.json').read_text())
_solver_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
_circuit_sha=hashlib.sha256(raw_circuit).hexdigest()
del raw_circuit
assert _native.get('pass_') and _native['circuitSha256']==_circuit_sha, 'DC analysis requires a passing exact connectivity check on this circuit'
for _kind,_sha in _native['inputsSha256'].items():
 assert hashlib.sha256((R/(_kind+'.json')).read_bytes()).hexdigest()==_sha, 'Native check inputs are stale: '+_kind

mode=os.environ.get('GPIO_OPTION','3.3');assert mode in ('3.3','1.8')
_selector_name = 'R_GPIO_3V3' if mode == '3.3' else 'R_GPIO_1V8'
_selector=next(q for q in cj if q['type']=='source_component' and q['name']==_selector_name)
assert _selector.get('manufacturer_part_number')=='PT0402-R-070RL', 'Rebuild with the specified low-resistance selector before DC acceptance'
layers=['top','inner1','inner2','inner3','inner4','bottom']
hdmi = any(q['type']=='source_component' and q['name']=='U_HDMI' for q in cj)
if hdmi:
 # JLC06101H-3313 copper centre depths and nominal inner copper thickness.
 depth=[0,.1245,.3897,.6077,.8729,.9974]
 inner_copper_um=15.2
else:
 depth=[0,.1,.4,.6,.9,1.0]
 inner_copper_um=17.5
VIA_BARREL_MODEL=os.environ.get('VIA_BARREL_MODEL','native-finished-hole')
assert VIA_BARREL_MODEL in ('native-finished-hole','legacy-0.118mm-stress')
VIA_PLATING_UM=float(os.environ.get('VIA_PLATING_UM','18'))
assert 0 < VIA_PLATING_UM <= 100
if VIA_BARREL_MODEL=='legacy-0.118mm-stress': assert VIA_PLATING_UM==18
TEMP=float(os.environ.get('COPPER_TEMP','85'));RHO=1.72e-8*(1+.00393*(TEMP-20))
P=float(os.environ.get('IR_PITCH','.05'));e=p['edge'];cx=(e['x0']+e['x1'])/2;cy=(e['y0']+e['y1'])/2
_diagnostic=os.environ.get('RAIL_DIAGNOSTIC_PROGRESS')=='1'
_progress_sha=None
if _diagnostic:
 assert os.environ.get('RAILS'), 'Pending geometry is diagnostic only and requires an explicit rail subset'
 _progress_path=Path(os.environ.get('RAIL_PROGRESS_PATH',str(R/'dist/geometric-repair-progress.json')))
 _progress_sha=hashlib.sha256(_progress_path.read_bytes()).hexdigest()
 _pending=json.loads(_progress_path.read_text())
 assert _pending['inputs']==_native['inputsSha256'], 'Pending geometry has stale base inputs'
 cj=[q for q in cj if q['type']!='pcb_copper_pour']
 for q in _pending['pours']:
  g=shapely.from_wkb(q['wkb'])
  for poly in (g.geoms if hasattr(g,'geoms') else [g]):
   if poly.geom_type!='Polygon':continue
   ring=lambda coords:{'vertices':[{'x':x-cx,'y':y-cy} for x,y in list(coords)[:-1]]}
   cj.append(dict(type='pcb_copper_pour',layer=q['layer'],net_name=q['net'],brep_shape=dict(outer_ring=ring(poly.exterior.coords),inner_rings=[ring(h.coords) for h in poly.interiors])))
 for q in _pending['paths']:
  cj.append(dict(type='pcb_trace',net_name=q['net'],route=[dict(route_type='wire',layer=q['layer'],width=q['w'],x=v['x']-cx,y=v['y']-cy) for v in q['pts']]))
 p['vias'].extend(_pending.get('addedVias',[]))
 print('DIAGNOSTIC PENDING GEOMETRY ONLY: does not establish board readiness',flush=True)
nx=round((e['x1']-e['x0'])/P);ny=round((e['y1']-e['y0'])/P)
xs=e['x0']-cx+(np.arange(nx)+.5)*P;ys=e['y0']-cy+(np.arange(ny)+.5)*P;X,Y=np.meshgrid(xs,ys)
loads={'VDD_CORE':{'U1':.4},'VDD_MPU':{'U1':1.0},'VDDS_DDR':{'U1':.25,'U_DDR':.35},'VDD_1V8':{'U1':.175},'PMIC_LDO2':{'U1':.05},'VDD_3V3':{'U1':.13},'GPIO_IO':{'U1':.25},'GPIO_1V8':{},'CM4_3V3':{'V_J1_pin84':.3,'V_J1_pin86':.3},'CM4_1V8':{'V_J1_pin88':.3,'V_J1_pin90':.3}}
loads['VDDS_RTC']={'U1':.005,'V_PMIC_VIO':.001,'V_U_CM4_PG3_pin6':.00001,'U_CM4_PG1.pin6':.00001}
sources={'VDDS_RTC':'U_PMIC.pin3','GPIO_IO':('R_GPIO_3V3.pin2' if mode=='3.3' else 'R_GPIO_1V8.pin2'),'GPIO_1V8':'U_GPIO_1V8.pin1','PMIC_LDO2':'U_PMIC.pin1','VDD_3V3':'U_PMIC.pin43','VDD_1V8':'U_PMIC.pin40','VIN_5V':['J1.pin'+str(i) for i in (77,79,81,83,85,87)],'PMIC_AC':'U_LS.pin6','VSYS':['U_PMIC.pin7','U_PMIC.pin8']}
# Exercise 600 mA on either carrier output, respecting the CM4 combined limit.
carrier_load=os.environ.get('CARRIER_LOAD','3.3');assert carrier_load in ('3.3','1.8')
loads['CM4_3V3']={'J1.pin84':.3 if carrier_load=='3.3' else 0.,'J1.pin86':.3 if carrier_load=='3.3' else 0.,'U_CARRIER_LEVEL.pin14':.005,'U_CARRIER_I2C.pin8':.005,'U_CARRIER_DISCHARGE.pin5':.001,'R_SDA0_OUT.pin2':.00184,'R_SCL0_OUT.pin2':.00184,'R_WARM_MR.pin2':.00033,'R_SD_PWR_OUT.pin2':.00033,'R_CM4_3V3_FB1.pin1':3.3/(1150+255)}
loads['CM4_1V8']={'J1.pin88':.3 if carrier_load=='1.8' else 0.,'J1.pin90':.3 if carrier_load=='1.8' else 0.,'U_CM4_PG1.pin5':.00001,'R_CM4_1V8_FB1.pin1':.0006}
loads['VIN_5V']={'U_LS.pin1':1.25,'C_CM4_3V3_IN.pin1':sum(loads['CM4_3V3'].values())*3.3/(4.75*.85),'C_CM4_1V8_IN.pin1':sum(loads['CM4_1V8'].values())*1.8/(4.75*.85)}
loads['PMIC_AC']={'U_PMIC.pin10':.625,'U_PMIC.pin12':.625}
loads['VSYS']={'U_PMIC.pin39':.175,'U_PMIC.pin42':.38,'U_PMIC.pin21':.275,'U_PMIC.pin22':.275,'U_PMIC.pin32':.12,'U_PMIC.pin2':.056}

analog_beads={}
if hdmi:
 # MS7210 B/0, table 9.2, maximum domain currents at 1080p60.
 # The table gives domain totals, apportioned here across the pins on each domain.
 loads['HDMI_1V2']={f'U_HDMI.pin{pin}':.02086/3 for pin in (8,18,35)}
 loads['HDMI_1V2'].update({f'U_HDMI.pin{pin}':.04362/2 for pin in (23,28)})
 regulator=next(part['part'] for part in p['parts'] if part['name']=='U_HDMI_1V2')
 input_pin,output_pin={
  'TLV75512PDRVR':('pin6','pin1'),
  'TLV75512PDBVR':('pin1','pin5'),
 }[regulator]
 sources['HDMI_1V2']=f'U_HDMI_1V2.{output_pin}'
 cec_supply_pin='D_HDMI_CEC_BIAS.pin2' if any(part['name']=='D_HDMI_CEC_BIAS' for part in p['parts']) else 'R_HDMI_CEC_PU.pin2'
 loads['VDD_3V3'].update({
  'U_HDMI.pin13':.00010, 'U_HDMI.pin19':.00775,
  # TLV755P ground-current allowance uses the full-load scale of figure 5-17.
  f'U_HDMI_1V2.{input_pin}':sum(loads['HDMI_1V2'].values())+.001,
  cec_supply_pin:3.465/(27000*.99),
 })
 loads['VIN_5V'].update({f'R_HDMI_{signal}_PU.pin2':5.25/(1800*.99) for signal in ('SCL','SDA')})
 io_current,io_high=(.00248,3.465) if mode=='3.3' else (.00062,1.89)
 loads['GPIO_IO'].update({f'U_HDMI.pin{pin}':io_current/2 for pin in (1,34)})
 loads['GPIO_IO'].update({f'R_HDMI_I2C_{signal}_PU.pin2':io_high/(4700*.99) for signal in ('SCL','SDA')})
 parts_by_name={part['name']:part for part in p['parts']}
 hdmi_3v3_parent='VDD_3V3'
 if 'U_HDMI_3V3' in parts_by_name:
  ldo=parts_by_name['U_HDMI_3V3']
  assert ldo['part']=='TLV75533PDRVR'
  assert ldo['nets']=={'pin1':'HDMI_3V3','pin3':'GND','pin4':'GPIO_IO','pin6':'VIN_5V','pin7':'GND'}
  hdmi_3v3_parent='HDMI_3V3'
  loads[hdmi_3v3_parent]={tag:loads['VDD_3V3'].pop(tag) for tag in ('U_HDMI.pin13','U_HDMI.pin19',f'U_HDMI_1V2.{input_pin}')}
  sources[hdmi_3v3_parent]='U_HDMI_3V3.pin1'
  loads['VIN_5V']['U_HDMI_3V3.pin6']=sum(loads[hdmi_3v3_parent].values())+.001
  loads['GPIO_IO']['U_HDMI_3V3.pin4']=.000001
 for name,upstream,filtered,pins,limits in (
  ('FB_HDMI_AVDD33',hdmi_3v3_parent,'HDMI_AVDD33',(19,),(2.97,3.63)),
  ('FB_HDMI_AVDD12','HDMI_1V2','HDMI_AVDD12',(23,28),(1.08,1.32)),
 ):
  if name not in parts_by_name:continue
  part=parts_by_name[name]
  assert part['part']=='FB90_0402' and part['nets']=={'pin1':upstream,'pin2':filtered}, name
  loads[filtered]={f'U_HDMI.pin{pin}':loads[upstream].pop(f'U_HDMI.pin{pin}') for pin in pins}
  tap=f'{name}.pin1'
  loads[upstream][tap]=sum(loads[filtered].values())
  sources[filtered]=f'{name}.pin2'
  analog_beads[filtered]=upstream,tap,limits

# Split the CPU load by bank while retaining every other GPIO_IO load.
loads['GPIO_IO'].pop('U1')
loads['GPIO_IO'].update({'U1@'+bank:amps for bank,amps in [('VDDSHV1',.05),('VDDSHV3',.05),('VDDSHV5',.05),('VDDSHV6',.1)]})
upper = next((row for row in cj if row['type'] == 'source_component'
              and row['name'] == 'R_PCLK_TERM_UP'), None)
if upper is not None:
    # Bound the pull-up at a grounded receiver and budget a separate 6 mA driver load.
    io_high = 3.465 if mode == '3.3' else 1.89
    loads['GPIO_IO']['R_PCLK_TERM_UP.pin2'] = io_high / (upper['resistance'] * .995)
    loads['GPIO_IO']['U1@VDDSHV6'] += .006
adv_hypothesis = os.environ.get('ADV_LOAD_HYPOTHESIS')=='1'
if adv_hypothesis:
 assert mode=='3.3' and _circuit_sha=='5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e', 'Hypothesis is restricted to reviewed old fitted3.3 geometry'
 # Retire only explicit old MS/PCLK allocations. Keep the250mA bank stress and
 # old host pullup/CEC allocations conservatively pending the final retirement table.
 for tag in ['U_HDMI.pin1','U_HDMI.pin34','R_PCLK_TERM_UP.pin2']:loads['GPIO_IO'].pop(tag,None)
 loads['GPIO_IO']['U1@VDDSHV6'] -= .006
 for rail in ['HDMI_1V2','HDMI_AVDD12','HDMI_AVDD33']:loads[rail]={}
 loads['HDMI_3V3']={'C_HDMI_3V3_OUT.pin1':.005}
 loads['VIN_5V']['U_HDMI_3V3.pin6']=.006
 raw_ldo_input=.270+1.89/(35800*(1-.0045))+.001
 loads['CM4_3V3']['C_CM4_3V3_OUT.pin1']=raw_ldo_input
 loads['VIN_5V']['C_CM4_3V3_IN.pin1']=sum(loads['CM4_3V3'].values())*3.3/(4.75*.85)
 loads['PMIC_LDO2']['C_PMIC_LDO2.pin1']=.040
 loads['VSYS']['U_PMIC.pin2'] += .040
 loads['PMIC_AC']['U_PMIC.pin10'] += .020
 loads['PMIC_AC']['U_PMIC.pin12'] += .020
 loads['VIN_5V']['U_LS.pin1'] += .040

gpio_total=sum(loads['GPIO_IO'].values())
loads['VDD_3V3']['V_R_GPIO_3V3_pin1' if mode=='3.3' else 'V_U_GPIO_1V8_pin6']=gpio_total + (.001 if mode=='1.8' else 0.)
# Match the existing thermal screen's 1 mA TLV75518 ground-current allowance
# at its input. This is an engineering allowance, not a guaranteed loaded-corner limit.
if mode=='1.8':loads['GPIO_1V8']['V_R_GPIO_1V8_pin1']=gpio_total

if adv_hypothesis:
 # Retain at least the old LDO4 input stress; ensure it does not understate
 # the now-explicit output current. Couple any positive increment upstream.
 ldo4_input=max(.38,sum(loads['VDD_3V3'].values()))
 increment=ldo4_input-.38
 loads['VSYS']['U_PMIC.pin42']=ldo4_input
 loads['PMIC_AC']['U_PMIC.pin10']+=increment/2
 loads['PMIC_AC']['U_PMIC.pin12']+=increment/2
 loads['VIN_5V']['U_LS.pin1']+=increment

feedback={'VDD_CORE':'U_PMIC.pin29','VDD_MPU':'U_PMIC.pin24','VDDS_DDR':'U_PMIC.pin19','CM4_3V3':'R_CM4_3V3_FB1.pin1','CM4_1V8':'R_CM4_1V8_FB1.pin1'}
comp={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'}
ports={q['source_port_id']:q for q in cj if q['type']=='source_port'}
pcbports={q['pcb_port_id']:q for q in cj if q['type']=='pcb_port'}
padnet=dict(p['ballNet'])
if upper is not None:
    padnet['R_PCLK_TERM_UP.pin2'] = 'GPIO_IO'
    padnet['C_PCLK_TERM_BYP.pin1'] = 'GPIO_IO'
for q in p['parts']:
 for pin,net in q['nets'].items():padnet[q['name']+'.'+pin]=net
for q in p['pins']:
 if q['role']!='SIG':padnet[q['conn']+'.'+q['pin']]=q['role']
shapes={};padpoints={}
def add(ly,net,g):
 if net in loads:shapes.setdefault((ly,net),[]).append(g)
retained_path = R / 'dist/retained-land-flashes.json'
retained_digest = None
if retained_path.exists():
    retained_bytes = retained_path.read_bytes()
    retained_digest = hashlib.sha256(retained_bytes).hexdigest()
    retained = json.loads(retained_bytes)
    if retained['nativeReplaySha256'] != _circuit_sha:
        raise ValueError('Retained copper flashes do not match the rendered circuit')
    for flash in retained['originalFlashCentersAndExactAperture']:
        for layer in flash['layers']:
            add(layer, flash['net'], Point(*flash['formerCenterMm']).buffer(flash['diameterMm'] / 2, quad_segs=128))
for q in cj:
 if q['type']=='pcb_copper_pour':
  b=q['brep_shape'];add(q['layer'],q.get('net_name'),Polygon([(v['x'],v['y']) for v in b['outer_ring']['vertices']], [[(v['x'],v['y']) for v in h['vertices']] for h in b.get('inner_rings',[])]))
 elif q['type']=='pcb_trace':
  for a,b in zip(q['route'],q['route'][1:]):
   if a['route_type']==b['route_type']=='wire' and a['layer']==b['layer'] and (a['x'],a['y'])!=(b['x'],b['y']):add(a['layer'],q.get('net_name'),LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2))
 elif q['type']=='pcb_smtpad' and q.get('pcb_port_id'):
  port=ports[pcbports[q['pcb_port_id']]['source_port_id']];ref=comp[port['source_component_id']]
  key=next((ref+'.'+h for h in [port['name']]+port.get('port_hints',[]) if ref+'.'+h in padnet),None);net=padnet.get(key)
  if key:padpoints.setdefault(key,[]).append(dict(x=q['x']+cx,y=q['y']+cy,layer=q['layer'],net=net))
  x,y=q['x'],q['y'];g=Point(x,y).buffer(q['radius']) if q['shape']=='circle' else rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y))
  add(q['layer'],net,g)
domains=json.loads((R/'cm4/io-domains.json').read_text())['supplies']
rendered_by_net = {}
rendered_vias = []
pending_keys = {(v['net'], round(v['x'], 7), round(v['y'], 7)) for v in p['vias']} if _diagnostic else set()
for record in cj:
    if record['type'] != 'pcb_via':
        continue
    via = dict(net=record['net_name'], name=record['pcb_via_id'],
               x=record['x'] + cx, y=record['y'] + cy,
               d=record['outer_diameter'], hole=record['hole_diameter'])
    rendered_by_net.setdefault(via['net'], []).append(via)
    rendered_vias.append(via)
    key = via['net'], round(via['x'], 7), round(via['y'], 7)
    if key not in pending_keys:
        for layer in record['layers']:
            add(layer, via['net'], Point(record['x'], record['y']).buffer(via['d'] / 2))

if _diagnostic:
    # Pending vias intentionally have no rendered counterparts yet.
    for via in p['vias']:
        for layer in layers:
            add(layer, via['net'], Point(via['x'] - cx, via['y'] - cy).buffer(via['d'] / 2))
    p['vias'].extend(via for via in rendered_vias
                     if (via['net'], round(via['x'], 7), round(via['y'], 7)) not in pending_keys)
else:
    # Use plan vias only to label rendered load and source points.
    labeled = set()
    for plan_via in p['vias']:
        nearby = sorted(
            (math.hypot(via['x'] - plan_via['x'], via['y'] - plan_via['y']), i, via)
            for i, via in enumerate(rendered_by_net.get(plan_via['net'], [])))
        if not nearby:
            raise ValueError(f"No rendered via on the net of {plan_via['name']}")
        distance, index, via = nearby[0]
        identity = plan_via['net'], index
        if (distance > .06 or identity in labeled
                or (len(nearby) > 1 and nearby[1][0] - distance <= .05)):
            raise ValueError(f"Cannot uniquely bind planned via {plan_via['name']} to rendered copper")
        labeled.add(identity)
        via['name'] = plan_via['name']
        if 'ball' in plan_via:
            via['ball'] = plan_via['ball']
    p['vias'] = rendered_vias
    print(f"Mapped {len(labeled)} plan labels to {len(rendered_vias)} unique rendered vias", flush=True)
res={};fails=[]
def points_for(tag,net):
 if tag.startswith('U1@'):
  bank=tag.split('@')[1]
  return [v for v in p['vias'] if v['net']==net and domains.get(str(v.get('ball','')).removeprefix('U1.'))==bank]
 if '.' in tag:return [q for q in padpoints.get(tag,[]) if q['net']==net]
 if tag.startswith('V_'):return [v for v in p['vias'] if v['net']==net and v.get('name')==tag]
 return [v for v in p['vias'] if v['net']==net and str(v.get('ball','')).startswith(tag+'.')]

for net,ls in loads.items():
 if not ls or os.environ.get('RAILS') and net not in os.environ['RAILS'].split(','):continue
 own=np.stack([shapely.contains_xy(unary_union(shapes.get((ly,net),[])),X,Y) for ly in layers]);n=int(own.sum());ix=np.full(own.shape,-1,dtype=np.int64);ix[own]=np.arange(n)
 rows=[];cols=[];vals=[]
 def link(a,b,g):
  a=np.asarray(a).ravel();b=np.asarray(b).ravel();gg=np.broadcast_to(g,a.shape)
  rows.extend([a,b,a,b]);cols.extend([a,b,b,a]);vals.extend([gg,gg,-gg,-gg])
 for l in range(6):
  G=(35e-6 if l in (0,5) else inner_copper_um*1e-6)/RHO
  for ax in (0,1):
   a=ix[l];b=np.roll(a,-1,axis=ax);mask=(a>=0)&(b>=0)
   if ax==0:mask[-1,:]=False
   else:mask[:,-1]=False
   link(a[mask],b[mask],G)
 mine=[v for v in p['vias'] if v['net']==net]
 def cell(v):return (min(ny-1,max(0,int((v['y']-e['y0'])/P))),min(nx-1,max(0,int((v['x']-e['x0'])/P))))
 def nodes(v):
  j,i=cell(v);return [ix[l,j,i] for l in range(6) if ix[l,j,i]>=0 and ('layer' not in v or layers[l]==v['layer'])]
 for v in mine:
  j,i=cell(v);on=[l for l in range(6) if ix[l,j,i]>=0]
  for a,b in zip(on,on[1:]):
   area = math.pi*.118e-3*18e-6 if VIA_BARREL_MODEL=='legacy-0.118mm-stress' else math.pi*(v['hole']*1e-3+VIA_PLATING_UM*1e-6)*VIA_PLATING_UM*1e-6
   rv=RHO*(depth[b]-depth[a])*1e-3/area
   link(ix[a,j,i],ix[b,j,i],1/rv)
 A=sp.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n));cur=np.zeros(n);sinks=[];tag_nodes={};node_names={}
 for tag,amps in ls.items():
  vs=points_for(tag,net)
  if not vs:raise ValueError(net+': no load '+tag)
  for v in vs:
   ns=nodes(v)
   if not ns:raise ValueError(net+': load without raster copper '+str(v))
   cur[ns[0]]-=amps/len(vs);sinks.append(ns[0]);tag_nodes.setdefault(tag,[]).append(ns[0]);node_names[ns[0]]=v.get('name',tag)
 src=sources.get(net,'V_SRC_'+net);sv=[point for tag in (src if isinstance(src,list) else [src]) for point in points_for(tag,net)]
 if not sv:raise ValueError(net+': source missing '+str(src))
 fixed=np.zeros(n,bool)
 if net in feedback:
  supply_nodes=[nodes(v)[0] for v in sv if nodes(v)]
  if not supply_nodes:raise ValueError(net+': source has no copper')
  injected=-cur.sum()/len(supply_nodes)
  for node in supply_nodes:cur[node]+=injected
  refs=points_for(feedback[net],net)
  if not refs:raise ValueError(net+': feedback point missing')
  for point in refs:
   ns=nodes(point)
   if ns:fixed[ns[0]]=True
 else:
  for point in sv:
   ns=nodes(point)
   if ns:fixed[ns[0]]=True
 if not fixed.any():raise ValueError(net+': source/reference has no copper')
 _,labels=sp.csgraph.connected_components(A,directed=False);live=np.isin(labels,np.unique(labels[fixed]));lost=int((cur[~live]!=0).sum())
 if lost:
  res[net]={'rasterDisconnectedLoadCells':lost,'pitchMm':P,'disconnectedLoadPoints':[{'tag':tag,'node':node_names.get(node),'x':float(X[np.where(ix==node)[1][0],np.where(ix==node)[2][0]])+cx,'y':float(Y[np.where(ix==node)[1][0],np.where(ix==node)[2][0]])+cy} for tag,ns in tag_nodes.items() for node in ns if not live[node]]};fails.append(net+': raster connectivity');print(net,':',lost,'disconnected raster load cells',res[net]['disconnectedLoadPoints'],flush=True);continue
 free=np.flatnonzero(live&~fixed);v=np.zeros(n);v[free]=spsolve(A[free][:,free].tocsc(),cur[free])
 if not np.isfinite(v).all():raise RuntimeError(net+': nonfinite DC solution')
 flow=A@v
 residual=float(np.max(np.abs((flow-cur)[free]))) if len(free) else 0.
 if residual>1e-6:raise RuntimeError(net+': DC KCL residual exceeds 1 uA')
 drop=float(-min(v[sinks])*1000)
 res[net]={'copperLossMw':float(v@flow)*1000,'kclResidualA':residual,'currentA':sum(ls.values()),'worstDcDropMv':drop,'maxSinkDeltaMv':float(max(v[sinks])*1000),'source':src,'feedbackReference':feedback.get(net),'pitchMm':P,'loadPointDeltaMv':{tag:float(min(v[ns])*1000) for tag,ns in tag_nodes.items()},'worstLoadPoints':sorted([{'name':node_names[node],'deltaMv':float(v[node]*1000)} for node in sinks],key=lambda q:q['deltaMv'])[:12]}
 if net=='VIN_5V':
  source_currents={}
  for tag in (src if isinstance(src,list) else [src]):
   pad_nodes=set(nodes(point)[0] for point in points_for(tag,net) if nodes(point))
   source_currents[tag]=float(sum(flow[node]-cur[node] for node in pad_nodes))
  res[net]['sourcePadCurrentA']=source_currents
  res[net]['sourcePadBoundary']='Equal ideal source voltages at native pads; excludes contact resistance, cable impedance and contact tolerance. These currents are copper-model sharing only.'
 print(net+': '+str(round(drop,3))+' mV at '+str(sum(ls.values()))+' A',flush=True)
 if net in ('VIN_5V','VSYS','PMIC_AC'):
  # Distribution-loss budget for the high-current input/system feeds. A
  # connected sense trace is not an acceptable substitute for a power feed.
  res[net]['maximumDistributionDropMv']=100.
  if drop>100.:fails.append(net+': power-feed distribution loss')
 if net.startswith('CM4_'):
  # 0.1 % parts; tempco over 65 K: CM4_3V3 top 10 ppm/K (PTFR0402B16K2N9), bottom 25 ppm/K (ARG02BTC3601)
  top,bottom=(16200,3600) if net=='CM4_3V3' else (2000,1000)
  tol_t=.001+65*.00001;tol_b=.001+65*(.000025 if net=='CM4_3V3' else .00001)
  low=.588*(1+top*(1-tol_t)/(bottom*(1+tol_b)))-top*100e-9;high=.612*(1+top*(1+tol_t)/(bottom*(1-tol_b)))+top*100e-9
  nominal=3.3 if net=='CM4_3V3' else 1.8;connector=[res[net]['loadPointDeltaMv'][tag] for tag in ls if tag.startswith('J1.')];lo_delta=min(connector);hi_delta=max(0.,max(connector))
  res[net].update(lowDcAtConnector=low+lo_delta/1000,highDcAtConnector=high+hi_delta/1000,highNoLoad=high,remainingLowBudgetMv=(low-nominal*.975)*1000+lo_delta,remainingHighBudgetMv=(nominal*1.025-high)*1000-hi_delta)
  if low+lo_delta/1000<nominal*.975 or high+hi_delta/1000>nominal*1.025:fails.append(net)
 elif net in ('HDMI_1V2','HDMI_3V3'):
  # TLV755P section 5.5: combine accuracy and load regulation in a 2% DC estimate.
  nominal,limits=(1.2,(1.08,1.32)) if net=='HDMI_1V2' else (3.3,(2.97,3.63))
  low=nominal*.98-drop/1000;high=nominal*1.02+max(0.,res[net]['maxSinkDeltaMv'])/1000
  res[net].update(lowDc=low,highDc=high,allowed=limits)
  if low<limits[0] or high>limits[1]:fails.append(net)
 elif net in ('VDD_CORE','VDD_MPU','VDDS_DDR','VDD_1V8','VDD_3V3','PMIC_LDO2','VDDS_RTC','GPIO_1V8'):
  nominal={'VDD_CORE':1.1,'VDD_MPU':1.1,'VDDS_DDR':1.35,'VDD_1V8':1.8,'VDD_3V3':3.3,'PMIC_LDO2':3.3,'VDDS_RTC':1.8,'GPIO_1V8':1.8}[net]
  low=nominal*(.98 if net in feedback or net=='GPIO_1V8' else .96);high=nominal*(1.03 if net in feedback else 1.02 if net=='GPIO_1V8' else 1.04)
  limits=(1.056,1.144) if net in ('VDD_CORE','VDD_MPU') else (1.283,1.418) if net=='VDDS_DDR' else (1.71,1.89) if nominal==1.8 else (3.135,3.465)
  res[net].update(lowDc=low-drop/1000,highDc=high+max(0.,res[net]['maxSinkDeltaMv'])/1000,
                  lowAtReference=low,highNoLoad=high,allowed=limits)
  if low-drop/1000<limits[0] or high+max(0.,res[net]['maxSinkDeltaMv'])/1000>limits[1]:fails.append(net)

# Couple the selected GPIO rail through the specified PT0402 link.
# 10 mOhm catalog maximum plus 1 mOhm allowance for temperature/life.
if 'GPIO_IO' in res and 'rasterDisconnectedLoadCells' not in res['GPIO_IO']:
 upstream='VDD_3V3' if mode=='3.3' else 'GPIO_1V8';tag='V_R_GPIO_3V3_pin1' if mode=='3.3' else 'V_R_GPIO_1V8_pin1'
 if upstream in res and 'lowDc' in res[upstream]:
  rail=res[upstream]
  tap_low=rail['lowAtReference']+rail['loadPointDeltaMv'][tag]/1000
  low=tap_low-sum(loads['GPIO_IO'].values())*.011-res['GPIO_IO']['worstDcDropMv']/1000
  high=rail['highNoLoad']+max(0.,res['GPIO_IO']['maxSinkDeltaMv'])/1000
  limits=(3.135,3.465) if mode=='3.3' else (1.71,1.89);res['GPIO_IO'].update(lowDc=low,highDc=high,allowed=limits,selectorMaxResistanceOhm=.011,upstreamTap=tag,upstreamTapLowDc=tap_low)
  if low<limits[0] or high>limits[1]:fails.append('GPIO_IO')
if 'HDMI_3V3' in res:
 assert 'VIN_5V' in res and 'GPIO_IO' in res and 'lowDc' in res['GPIO_IO'], 'Include VIN_5V, GPIO_IO and the selected IO upstream rail'
 source=res['VIN_5V']['loadPointDeltaMv']['U_HDMI_3V3.pin6']
 vin=4.75+source/1000
 enable=res['GPIO_IO']['lowDc']
 res['HDMI_3V3'].update(minimumInputDc=vin,minimumEnableDc=enable)
 # Max 358 mV dropout at 500 mA over temperature plus headroom.
 if vin<3.75 or enable<1.1:fails.append('HDMI_3V3: input or enable headroom')

# Bound AVDD through the catalog bead at a conservative hot DCR.
# Upstream lowDc already uses the worst loadpoint, including the bead input.
for filtered,(upstream,tap,limits) in analog_beads.items():
 if filtered not in res:continue
 assert upstream in res and 'lowDc' in res[upstream], f'Include {upstream} in the scope for {filtered}'
 branch=res[filtered]
 if 'worstDcDropMv' not in branch:continue
 bead_dcr=.05
 bead_drop=sum(loads[filtered].values())*bead_dcr
 low=res[upstream]['lowDc']-bead_drop-branch['worstDcDropMv']/1000
 high=res[upstream]['highDc']+max(0.,branch['maxSinkDeltaMv'])/1000
 branch.update(lowDc=low,highDc=high,allowed=limits,beadMaximumHotDcrOhm=bead_dcr,upstreamTap=tap)
 if low<limits[0] or high>limits[1]:fails.append(filtered)

scope=os.environ.get('RAILS')
suffix=('-subset-'+hashlib.sha256(scope.encode()).hexdigest()[:10]) if scope else ''
out=R/'dist'/('rail-drop-'+mode+'v-carrier-'+carrier_load+'v'+suffix+'.json')
if _diagnostic:
 out=R/'dist/diagnostics'/(_progress_sha[:12]+'-pitch-'+str(P)+'-'+out.name);out.parent.mkdir(exist_ok=True)
 assert hashlib.sha256(_progress_path.read_bytes()).hexdigest()==_progress_sha, 'Pending geometry changed during diagnostic'
assert hashlib.sha256(circuit_bytes()).hexdigest()==_circuit_sha, 'Circuit changed during DC analysis'
for _kind,_sha in _native['inputsSha256'].items():
 assert hashlib.sha256((R/(_kind+'.json')).read_bytes()).hexdigest()==_sha, 'Inputs changed during DC analysis'
assumptions=f'{TEMP} C copper, nominal {inner_copper_um:g} um inner/35 um outer, {VIA_PLATING_UM:g} um radial via plating ({VIA_BARREL_MODEL}); DC only; 1.25 A PMIC input stress; 600 mA on one carrier output; approximate layer depths. Regulator feedback references included. Main LDO corners conservatively combine 2% accuracy, 1% line, 1% load; GPIO LDO uses 2%. Excludes connector contact resistance and transient ripple.'
if 'HDMI_1V2' in loads and not adv_hypothesis:
 assumptions+=' HDMI uses the JLC06101H-3313 copper stackup and includes MS7210 table 9.2 1080p60 maximum domain currents apportioned across the corresponding pins, both DDC and host I2C pull-ups low, and a 1 mA TLV755P ground-current allowance. HDMI 1.2 V regulator accuracy and load regulation use a combined 2% DC estimate.'
 if mode=='1.8': assumptions+=' GPIO 1.8 V TLV75518 input includes the thermal screen\'s separate 1 mA ground-current engineering allowance; this is not a guaranteed loaded-corner specification.'
if adv_hypothesis: assumptions+=' HYPOTHETICAL ADV load graph on OLD MS native only: 270 mA dedicated 1.8 V output plus divider and 1 mA LDO input allowance at CM4 buck output capacitor; 40 mA AVC VCCA reserve on PMIC LDO2; 5 mA provisional HDMI 3.3 V domain budget. These are engineering allocations, not guaranteed maxima. Connector current and temperature ratings are excluded from copper voltage pass; 85 C is copper resistivity stress, not an established ambient rating.'
report = {'advLoadHypothesis':adv_hypothesis,'actualAdvNativeQualified':False if adv_hypothesis else None,'viaBarrelModel':VIA_BARREL_MODEL,'viaPlatingUm':VIA_PLATING_UM,'viaHoleFieldInterpretation':'Native hole_diameter treated as finished bore; mean copper diameter = finished bore + radial plating thickness. This is a nominal assumption, not manufacturing cross-section evidence.','viaPlatingQualification':'18 um is a published average, not a guaranteed minimum; lower plating cases are sensitivity assumptions.','mode':mode,'carrierLoadRail':carrier_load,'scope':scope or 'all','pitchMm':P,'copperTemperatureC':TEMP,'selectorMpn':'PT0402-R-070RL','selectorMaxResistanceOhm':.011,'solverSha256':_solver_sha,'circuitSha256':_circuit_sha,'planSha256':_native['inputsSha256']['plan'],'assumptions':assumptions,'rails':res,'dcFailures':fails}
if retained_digest is not None:
    if hashlib.sha256(retained_path.read_bytes()).hexdigest() != retained_digest:
        raise ValueError('Retained copper changed during DC analysis')
    report['retainedLandFlashesSha256'] = retained_digest
out.write_text(json.dumps(report,indent=2)+'\n')
print('DC failures:',fails,flush=True)
if _diagnostic:
 _report=json.loads(out.read_text());_report.update(diagnosticOnly=True,pendingProgressSha256=_progress_sha)
 out.write_text(json.dumps(_report,indent=2)+'\n')
if fails:raise SystemExit(1)
print(('PASS OLD-GEOMETRY ADV LOAD HYPOTHESIS ONLY' if adv_hypothesis else 'PASS subset diagnostic only' if scope else 'PASS modeled DC bounds')+'; transient/thermal qualification remains required.')
