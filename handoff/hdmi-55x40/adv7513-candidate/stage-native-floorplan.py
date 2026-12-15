#!/usr/bin/env python3
"""Stage real IC footprints in a separately digest-bound native board. Unrouted engineering increment."""
import argparse,collections,copy,gzip,hashlib,importlib.util,json,math,pathlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;raw=a.native.read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(raw)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';old=json.loads(raw);r=copy.deepcopy(old);design=json.loads((here/'adv7513-isolated-vga.json').read_bytes());byref={c['ref']:c for c in design['components']}
retire={x['source_component_id'] for x in r if x['type']=='source_component' and (x.get('name','').startswith(('U_HDMI','C_HDMI','R_HDMI','FB_HDMI','R_LCD','C_LCD')) or ('SYSBOOT' in x.get('name','') and x.get('name','').endswith('_DAMP')) or x.get('name') in ['D_HDMI_CEC_BIAS','U_GPIO_1V8','C_GPIO_LDO_IN','C_GPIO_LDO_OUT','R_GPIO_1V8'])}
retired_names=[x['name'] for x in r if x['type']=='source_component' and x['source_component_id'] in retire]
oldpcs={x['pcb_component_id'] for x in r if x['type']=='pcb_component' and x.get('source_component_id') in retire};oldsp={x['source_port_id'] for x in r if x['type']=='source_port' and x.get('source_component_id') in retire};oldpp={x['pcb_port_id'] for x in r if x['type']=='pcb_port' and x.get('pcb_component_id') in oldpcs}
# Rename only the two reused upstream control identities, not protected DDR nets.
alias={'LCD_PCLK':'LCD_PCLK_UPSTREAM','HDMI_RST_N':'ADV_VIDEO_OE_N'}
for x in r:
 if x.get('net_name') in alias:x['net_name']=alias[x['net_name']]
 if x['type']=='source_net' and x.get('name') in alias:x['name']=alias[x['name']]

# Remove native runs directly assigned to transmitter endpoints; no arbitrary entire SYSBOOT net deletion.
removed_traces={x['pcb_trace_id'] for x in r if x['type']=='pcb_trace' and (oldpp.intersection(x.get('connectsTo',[])) or any(z.get('start_pcb_port_id') in oldpp or z.get('end_pcb_port_id') in oldpp for z in x['route']))}
removed=[];keep=[]
for x in r:
 kill=x['type'].endswith(('_warning','_error')) or (x['type']=='source_component' and x.get('source_component_id') in retire) or (x['type']=='source_port' and x.get('source_port_id') in oldsp) or (x.get('pcb_component_id') in oldpcs) or (x['type']=='pcb_trace' and x['pcb_trace_id'] in removed_traces) or (x['type']=='pcb_via' and x.get('pcb_trace_id') in removed_traces)
 if kill:removed.append(dict(type=x['type'],id=x.get(x['type']+'_id')))
 else:
  if x['type']=='source_trace':x['connected_source_port_ids']=[s for s in x.get('connected_source_port_ids',[]) if s not in oldsp]
  keep.append(x)
r=keep
# Reuse authored net identity for existing logical nets; new names get separate identities.
netkeys={x['name']:x.get('subcircuit_connectivity_map_key') for x in r if x['type']=='source_net'}
for x in r:
 if x['type']=='pcb_trace' and x.get('net_name') and x.get('subcircuit_connectivity_map_key'):netkeys.setdefault(x['net_name'],x['subcircuit_connectivity_map_key'])
newports=collections.defaultdict(list);sids={};pids={};sub='subcircuit_source_group_1'
for c in design['components']:
 ref=c['ref'];sid='source_component_adv_'+ref;sids[ref]=sid
 q=dict(type='source_component',source_component_id=sid,name=ref,source_group_id='source_group_0',ftype='simple_chip')
 if ref.startswith('U_'):q['manufacturer_part_number']=c['value']
 elif ref.startswith('R_'):
  import re
  z=re.match(r'([0-9.]+)([kM]?)ohm',c['value']);assert z,c;q.update(ftype='simple_resistor',resistance=float(z[1])*{'':1,'k':1000,'M':1e6}[z[2]])
 elif ref.startswith('C_'):q.update(ftype='simple_capacitor',capacitance=10e-6 if c['value'].startswith('10uF') else 100e-9)
 elif ref.startswith('L_'):q.update(ftype='simple_inductor',inductance=10e-6)
 r.append(q)
 for pin,net in c['pins'].items():
  key=netkeys.setdefault(net,'adv_alternative_'+net);sp='source_port_adv_'+ref+'_'+pin;pids[ref,pin]=sp;r.append(dict(type='source_port',source_port_id=sp,name=pin,pin_number=int(pin) if pin.isdigit() else list(c['pins']).index(pin)+1,port_hints=[pin,'pin'+pin],source_component_id=sid,subcircuit_id=sub,subcircuit_connectivity_map_key=key));newports[net].append(sp)
for net,ports in newports.items():
 if net.startswith('NC_'):continue
 key=netkeys[net];nid=next((x['source_net_id'] for x in r if x['type']=='source_net' and x.get('name')==net),None)
 if nid is None:
  nid='source_net_adv_'+net;r.append(dict(type='source_net',source_net_id=nid,name=net,member_source_group_ids=[],is_ground=net=='GND',is_power=False,is_positive_voltage_source=False,subcircuit_id=sub,subcircuit_connectivity_map_key=key))
 oldports=[x['source_port_id'] for x in r if x['type']=='source_port' and x.get('subcircuit_connectivity_map_key')==key and x['source_port_id'] not in ports];r.append(dict(type='source_trace',source_trace_id='source_trace_adv_'+net,connected_source_port_ids=oldports+ports,connected_source_net_ids=[nid],subcircuit_id=sub,subcircuit_connectivity_map_key=key))
footprints=[]
def install(ref,center,layer,pads,width,height):
 pcb='pcb_component_adv_'+ref;cx,cy=center;r.append(dict(type='pcb_component',pcb_component_id=pcb,source_component_id=sids[ref],center=dict(x=cx,y=cy),footprint_origin=dict(x=cx,y=cy),width=width,height=height,layer=layer,rotation=0,subcircuit_id=sub,do_not_place=False,obstructs_within_bounds=True,is_allowed_to_be_off_board=False))
 for pin,x,y,w,h,shape in pads:
  net=byref[ref]['pins'][pin];pp='pcb_port_adv_'+ref+'_'+pin;r.append(dict(type='pcb_port',pcb_port_id=pp,pcb_component_id=pcb,layers=[layer],x=cx+x,y=cy+y,source_port_id=pids[ref,pin],subcircuit_id=sub));q=dict(type='pcb_smtpad',pcb_smtpad_id='pcb_smtpad_adv_'+ref+'_'+pin,pcb_component_id=pcb,pcb_port_id=pp,layer=layer,shape=shape,x=cx+x,y=cy+y,port_hints=['pin'+pin,pin],subcircuit_id=sub)
  if shape=='circle':q['radius']=w/2
  else:q.update(width=w,height=h)
  r.append(q);footprints.append(dict(ref=ref,pin=pin,net=net,layer=layer,x=cx+x,y=cy+y,width=w,height=h,shape=shape))
# ADI SW64-2 actual package pitch/EP; lead land choice explicitly engineering IPC-style, not vendor-approved land pattern.
pads=[]
for pin in range(1,65):
 side=(pin-1)//16;i=(pin-1)%16;t=3.75-.5*i
 x,y,w,h=[(-5.75,t,1.5,.3),(-t,-5.75,.3,1.5),(5.75,-t,1.5,.3),(t,5.75,.3,1.5)][side];pads.append((str(pin),x,y,w,h,'rect'))
pads.append(('65',0,0,5.2,5.2,'rect'));install('U_HDMI_ADV',(20.,-8.),'top',pads,10.2,10.2)
# TI NMU0083A board layout: .65 pitch,83*.25mm circular lands,G3 absent. Bottom view mirrored in X.
rows=['A','B','C','D','E','F','G','H','J','K','L','M','N','P'];pads=[]
for ri,row in enumerate(rows):
 for col in range(1,7):
  pin=f'{row}{col}'
  if pin=='G3':continue
  pads.append((pin,(2.5-(col-1))*.65,(6.5-ri)*.65,.25,.25,'circle'))
install('U_VIDEO_ISO',(-17.6,-13.5),'bottom',pads,4.6,10.1)
# Mechanical/DDR records are immovable in this increment.
protected=[x for x in old if (x['type'] in ['pcb_trace','pcb_via'] and x.get('net_name','').startswith('DDR_')) or x['type'] in ['pcb_board','pcb_hole']];lookup={(x['type'],x.get(x['type']+'_id')):x for x in r}
assert all(lookup.get((x['type'],x.get(x['type']+'_id')))==x for x in protected)
a.output.mkdir(parents=True,exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(a.output/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);patch=d.create(raw,b);assert d.restore(raw,patch)==b;(a.output/'native-floorplan.delta.json.gz').write_bytes(gzip.compress(d.encode(patch),mtime=0));(a.output/'placed-pads.json').write_text(json.dumps(footprints,indent=2)+'\n')
report=dict(scope='Actual native footprint/floorplan engineering increment, UNROUTED and not DRC-clean; do not export/order',baseSha256=sha(raw),candidateSha256=sha(b),nativeRecords=len(r),retiredOldMsComponents=retired_names,reusedNetAliases=alias,retainedInterfaceContract='All16 original R_SYSBOOT strap networks remain; all R_LCD/C_LCD, SYSBOOT_DAMP and MS power/filter cohorts retired. Original R_GPIO_3V3 feed retained pending powerworker CM4_3V3 source review; no dynamic headroom or sequencing assumed. New Ainput load requires final extraction',retainedOriginalComponents=[dict(name=x['name'],part=x.get('manufacturer_part_number'),sourceId=x['source_component_id']) for x in old if x['type']=='source_component' and x['source_component_id'] not in retire],removed=removed,placedComponents=['U_HDMI_ADV','U_VIDEO_ISO'],sourceOnlyUnplacedComponents=[c['ref'] for c in design['components'] if c['ref'] not in ['U_HDMI_ADV','U_VIDEO_ISO']],newPhysicalPadCount=len(footprints),protectedDdrMechanicalRecordsUnchanged=len(protected),routingComplete=False,connectivityPassed=False,drcPassed=False,componentDimensionsSources=['ADI ADV7513 RevB SW64-2','TI AVC24 SCES552E NMU0083A example board layout'],leadLandChoice='ADI gullwing .3x1.5mm at5.75mmcenter is explicit engineering land choice requiring toe/heel/stencil review; not assumed vendor footprint',manufacturingHold=True)
(a.output/'floorplan-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['removed','sourceOnlyUnplacedComponents']},indent=2))
