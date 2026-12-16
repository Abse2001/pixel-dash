#!/usr/bin/env python3
"""Read-only pin/function/numbered-land peer; no geometry or firmware writes."""
import argparse,pathlib,json,gzip,hashlib,collections,math,copy
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();D=pathlib.Path(__file__).parent;contract=json.loads((D/'primary-contract.json').read_text());H=lambda b:hashlib.sha256(b).hexdigest();C=lambda v:json.dumps(v,sort_keys=True,separators=(',',':')).encode();raw=gzip.decompress(a.native.read_bytes());assert H(raw)==contract['nativeSha256'];native=json.loads(raw)
def audit(n):
 ss={q['source_component_id']:q for q in n if q['type']=='source_component'};sp={q['source_port_id']:q for q in n if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in n if q['type']=='pcb_port'};coh=collections.defaultdict(list);labels=collections.defaultdict(set)
 for v in sp.values():
  if v.get('subcircuit_connectivity_map_key'):coh[v['subcircuit_connectivity_map_key']].append((ss[v['source_component_id']]['name'],v['pin_number']))
 for q in n:
  if q.get('net_name') and q.get('subcircuit_connectivity_map_key'):labels[q['subcircuit_connectivity_map_key']].add(q['net_name'])
 def ports(ref):return {v['pin_number']:v for v in sp.values() if ss[v['source_component_id']]['name']==ref}
 def key(ref,pin):return ports(ref)[pin].get('subcircuit_connectivity_map_key')
 def net(ref,pin,want):assert labels[key(ref,pin)]=={want},(ref,pin,want)
 def same(ref,pin,other,op):assert key(ref,pin) and key(ref,pin)==key(other,op),(ref,pin,other,op)
 def nc(ref,pin):assert key(ref,pin) is None,(ref,pin,'NC')
 rows=[]
 for ref,ct in contract['parts'].items():
  src=next(v for v in ss.values() if v['name']==ref);assert src['manufacturer_part_number']==ct['mpn'];pc=next(q for q in n if q['type']=='pcb_component' and q['source_component_id']==src['source_component_id']);assert pc['layer']=='top' and pc['rotation']==ct['rawNativeRotationDegrees'];lands=[q for q in n if q['type']=='pcb_smtpad' and q.get('pcb_component_id')==pc['pcb_component_id']];pts=ports(ref);assert set(pts)==set(range(1,len(ct['functions'])+1));assert len(lands)==len(pts)
  theta=math.radians(-ct['topReferenceDegrees']);cs,sn=math.cos(theta),math.sin(theta);seen=set();pins=[]
  for land in lands:
   port=pp[land['pcb_port_id']];s=sp[port['source_port_id']];i=s['pin_number'];assert i not in seen and s['source_component_id']==src['source_component_id'];seen.add(i);assert 'pin'+str(i) in land['port_hints'];assert port['pcb_component_id']==pc['pcb_component_id'] and math.hypot(port['x']-land['x'],port['y']-land['y'])<1e-6;fn=ct['functions'][i-1]
   if ref.startswith('U_HDMI_'):assert s['name'] in ({'EP'} if fn=='EP_GND' else {'NC','NC1','NC2'}) if fn in ['EP_GND','NC'] else s['name']==fn
   dx,dy=land['x']-pc['center']['x'],land['y']-pc['center']['y'];x,y=cs*dx-sn*dy,sn*dx+cs*dy
   if ct['package']=='RSL48+EP':
    if i<=12:assert -3.2<x<-2.5 and abs(y-(2.2-(i-1)*.4))<.001
    elif i<=24:assert -3.2<y<-2.5 and abs(x-(-2.2+(i-13)*.4))<.001
    elif i<=36:assert 2.5<x<3.2 and abs(y-(-2.2+(i-25)*.4))<.001
    elif i<=48:assert 2.5<y<3.2 and abs(x-(2.2-(i-37)*.4))<.001
    else:assert math.hypot(x,y)<.001
   else:
    expected={1:(-1,.95),2:(-1,0),3:(-1,-.95),4:(1,-.95),5:(1,.95)} if ct['package']=='DBV5' else {1:(-1,.65),2:(-1,0),3:(-1,-.65),4:(1,-.65),5:(1,0),6:(1,.65),7:(0,0)};side,tangent=expected[i]
    if side==0:assert math.hypot(x,y)<.001
    else:assert x*side>0 and .8<abs(x)<1.5 and abs(y-tangent)<.001
   pins.append({'pin':i,'manufacturerFunction':fn,'authoredSourceName':s['name'],'sourcePortId':s['source_port_id'],'sourcePortSha256':H(C(s)),'pcbPortId':port['pcb_port_id'],'pcbPortSha256':H(C(port)),'padId':land['pcb_smtpad_id'],'padSha256':H(C(land)),'worldXYmm':[land['x'],land['y']],'manufacturerTopReferenceXYmm':[x,y],'namedNets':sorted(labels[s.get('subcircuit_connectivity_map_key')]),'authoredCohort':s.get('subcircuit_connectivity_map_key'),'sameCohortEndpoints':coh[s.get('subcircuit_connectivity_map_key')]})
  rows.append({'ref':ref,'mpn':ct['mpn'],'sourceSha256':H(C(src)),'pcbSha256':H(C(pc)),'nativeRotationDegrees':pc['rotation'],'manufacturerTopReferenceDegrees':ct['topReferenceDegrees'],'pin1WorldXYmm':next(v['worldXYmm'] for v in pins if v['pin']==1),'pin1VectorMm':[next(v['worldXYmm'] for v in pins if v['pin']==1)[k]-pc['center'][key] for k,key in enumerate(['x','y'])],'pins':sorted(pins,key=lambda v:v['pin'])})
 # Independently reviewed functional role/endpoint checks, not generic pin-name inference.
 for pin,nm in {1:'PMIC_LDO2',2:'VSYS',3:'VDDS_RTC',7:'VSYS',8:'VSYS',9:'PMIC_POWER_EN',13:'EXT_WAKEUP',18:'VDDS_RTC',19:'VDDS_DDR',21:'VSYS',22:'VSYS',24:'VDD_MPU',27:'ID_SD',28:'ID_SC',29:'VDD_CORE',30:'GND',32:'VSYS',39:'VSYS',40:'VDD_1V8',41:'GND',42:'VSYS',43:'VDD_3V3',45:'NMI_N',46:'RTC_PWRONRST_N',49:'GND'}.items():net('U_PMIC',pin,nm)
 for x,y in [(4,5),(4,6),(10,12)]:same('U_PMIC',x,'U_PMIC',y)
 for pin in [11,14,15,16,17,25,33,34,35,36,37,38,44]:nc('U_PMIC',pin)
 for pin,l in [(20,'L_PMIC1'),(23,'L_PMIC2'),(31,'L_PMIC3')]:same('U_PMIC',pin,l,1)
 for pin,l in [(19,'L_PMIC1'),(24,'L_PMIC2'),(29,'L_PMIC3')]:same('U_PMIC',pin,l,2)
 same('U_PMIC',26,'U_RUNPG',2);same('U_PMIC',47,'C_PMIC_BYP',1);same('U_PMIC',48,'C_PMIC_INT',1)
 for ref,rail,en in [('U_CM4_3V3','CM4_3V3','GPIO_IO'),('U_CM4_1V8','CM4_1V8','CM4_EN1V8')]:
  net(ref,1,en);net(ref,2,'GND');net(ref,4,'VIN_5V');same(ref,3,'L_'+rail,1);same(ref,5,'R_'+rail+'_FB1',2);same(ref,5,'R_'+rail+'_FB2',1);net('R_'+rail+'_FB2',2,'GND')
 for pin,nm in {1:'HDMI_3V3',2:'GND',3:'HDMI_3V3',5:'HDMI_1V2'}.items():net('U_HDMI_1V2',pin,nm)
 nc('U_HDMI_1V2',4)
 for pin,nm in {1:'HDMI_3V3',3:'GND',4:'GPIO_IO',6:'VIN_5V',7:'GND'}.items():net('U_HDMI_3V3',pin,nm)
 nc('U_HDMI_3V3',2);nc('U_HDMI_3V3',5)
 return rows
rows=audit(native);controls=[]
for name in ['swap-numbered-pad-binding','mirror-buck-pads','ground-EP-disconnect','swap-LDO-functions']:
 n=copy.deepcopy(native);ss={q['source_component_id']:q for q in n if q['type']=='source_component'};ref='U_CM4_3V3' if name in ['swap-numbered-pad-binding','mirror-buck-pads'] else 'U_HDMI_3V3';src=next(v for v in ss.values() if v['name']==ref);pc=next(q for q in n if q['type']=='pcb_component' and q['source_component_id']==src['source_component_id']);pads=[q for q in n if q['type']=='pcb_smtpad' and q.get('pcb_component_id')==pc['pcb_component_id']]
 if name=='swap-numbered-pad-binding':pads[0]['pcb_port_id'],pads[1]['pcb_port_id']=pads[1]['pcb_port_id'],pads[0]['pcb_port_id']
 elif name=='mirror-buck-pads':
  for q in pads:q['x']=2*pc['center']['x']-q['x']
 elif name=='ground-EP-disconnect':next(q for q in n if q['type']=='source_port' and q['source_component_id']==src['source_component_id'] and q['pin_number']==7)['subcircuit_connectivity_map_key']='WRONG_EP'
 else:next(q for q in n if q['type']=='source_port' and q['source_component_id']==src['source_component_id'] and q['pin_number']==6)['name']='OUT'
 try:audit(n)
 except AssertionError:controls.append({'control':name,'rejected':True})
 else:raise AssertionError('control accepted '+name)
report={'passed':True,'nativeSha256':H(raw),'reviewerSha256':H(pathlib.Path(__file__).read_bytes()),'contractSha256':H((D/'primary-contract.json').read_bytes()),'parts':rows,'physicalNumberedLands':sum(len(v['pins']) for v in rows),'mutationControls':controls,'scope':'Primary number/function/land topology and authored cohort endpoint checks only; not full application power/thermal/sequence, solder joint/process or factory CPL-zero qualification.','factoryLibraryZeroVerified':False,'nativeSoftwareImageChanged':False};a.output.write_text(json.dumps(report,indent=2)+'\n');print('PASS five power ICs /71 numbered lands; four real-record mutation controls rejected')
