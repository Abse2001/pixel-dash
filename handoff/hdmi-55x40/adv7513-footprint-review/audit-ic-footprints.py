#!/usr/bin/env python3
"""Independent drawing-derived ADV/AVC pad-map screen; no routing, solderability or electrical approval."""
import argparse,gzip,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('--expected-sha256',required=True);a=p.parse_args();raw=a.native.read_bytes();raw=gzip.decompress(raw) if a.native.suffix=='.gz' else raw;sha=hashlib.sha256(raw).hexdigest();assert sha==a.expected_sha256,'Wrong candidate digest';c=json.loads(raw);sources={q['source_component_id']:q for q in c if q['type']=='source_component'};ports={q['source_port_id']:q for q in c if q['type']=='source_port'};pcbports={q['pcb_port_id']:q for q in c if q['type']=='pcb_port'};nets={q['source_net_id']:q['name'] for q in c if q['type']=='source_net'};netbyport={}
for q in c:
 if q['type']=='source_trace':
  for port in q.get('connected_source_port_ids',[]):netbyport.setdefault(port,set()).update(nets[n] for n in q.get('connected_source_net_ids',[]) if n in nets)
# Independent pin-function contract transcribed from ADI RevB table3 and TI SCES552E table5-2.
adv={str(i):'GND' for i in range(1,66)}
for i in [1,11,31,51]:adv[str(i)]='ADV_DVDD_1V8'
for i in [12,13]:adv[str(i)]='ADV_PLL_1V8'
for i in [15,19,25]:adv[str(i)]='ADV_AVDD_1V8'
adv.update({'2':'ISO_LCD_VSYNC','14':'ADV_REXT','16':'HDMI0_HOTPLUG','17':'HDMI0_CLK_N','18':'HDMI0_CLK_P','20':'HDMI0_TX0_N','21':'HDMI0_TX0_P','23':'HDMI0_TX1_N','24':'HDMI0_TX1_P','26':'HDMI0_TX2_N','27':'HDMI0_TX2_P','28':'NC_ADV_INT','29':'ADV_3V3','33':'HDMI0_SCL','34':'HDMI0_SDA','35':'HDMI_I2C_SCL','36':'HDMI_I2C_SDA','53':'LCD_PCLK_DIRECT','63':'ISO_LCD_DE','64':'ISO_LCD_HSYNC'})
data_pin={**{i:62-i for i in range(9)},9:52,10:50,11:49,**{i:60-i for i in range(12,24)}}
for data_bit,cpu_bit in {**dict(zip(range(3,8),range(5))),**dict(zip(range(10,16),range(5,11))),**dict(zip(range(19,24),range(11,16)))}.items():adv[str(data_pin[data_bit])]='ISO_SYSBOOT'+str(cpu_bit)
rows=list('ABCDEFGH')+list('JKLMNP');avc={}
for i in range(1,7):avc['A'+str(i)]='GPIO_IO' if i==1 else 'ADV_VIDEO_OE_N';avc['P'+str(i)]='GPIO_IO'
signals=['SYSBOOT'+str(i) for i in range(16)]+['LCD_DE','LCD_HSYNC','LCD_VSYNC','LCD_PCLK_UPSTREAM']
for bank,(r1,r2) in enumerate([('B','C'),('D','E'),('F','G'),('H','J'),('K','L'),('M','N')]):
 for n,(row,col) in enumerate([(r1,6),(r1,5),(r2,6),(r2,5)]):avc[row+str(col)]=signals[4*bank+n] if bank<5 else 'GND'
 for n,(row,col) in enumerate([(r1,1),(r1,2),(r2,1),(r2,2)]):avc[row+str(col)]='ISO_'+signals[4*bank+n] if bank<5 else 'NC_AVC_B6_'+str(n+1)
 for row in [r1,r2]:
  avc[row+'3']='ADV_DVDD_1V8' if row in ['B','D','H','L','N'] else 'GND';avc[row+'4']='GPIO_IO' if row in ['B','D','H','L','N'] else 'GND'
avc.pop('G3');contracts={'U_HDMI_ADV':adv,'U_VIDEO_ISO':avc};failures=[];checked=[]
for ref,contract in contracts.items():
 sid=next(k for k,q in sources.items() if q['name']==ref);component=next(q for q in c if q['type']=='pcb_component' and q['source_component_id']==sid);pads=[q for q in c if q['type']=='pcb_smtpad' and q['pcb_component_id']==component['pcb_component_id']];seen=set();cx,cy=component['center']['x'],component['center']['y'];angle=math.radians(component['rotation']);layer=component['layer']
 if layer!=('top' if ref=='U_HDMI_ADV' else 'bottom') or component['rotation']!=0:failures.append({'ref':ref,'reason':'Unexpected side/rotation for reviewed candidate'})
 for pad in pads:
  physical_port=pcbports[pad['pcb_port_id']];port=ports[physical_port['source_port_id']];pin=port['name'];seen.add(pin)
  if pad['layer']!=layer or layer not in physical_port['layers'] or physical_port['pcb_component_id']!=component['pcb_component_id'] or abs(physical_port['x']-pad['x'])>1e-8 or abs(physical_port['y']-pad['y'])>1e-8:failures.append({'ref':ref,'pin':pin,'reason':'Physical port/pad side or location inconsistency'})
  if pin not in contract:failures.append({'ref':ref,'pin':pin,'reason':'Unexpected pin'});continue
  found=netbyport.get(port['source_port_id'],set());actual=next(iter(found)) if len(found)==1 else (port.get('subcircuit_connectivity_map_key','').removeprefix('adv_alternative_') if not found and contract[pin].startswith('NC_') else sorted(found))
  if actual!=contract[pin]:failures.append({'ref':ref,'pin':pin,'reason':'Source-intent net mismatch','actual':actual,'expected':contract[pin]})
  if ref=='U_HDMI_ADV':
   n=int(pin)
   if n==65:x=y=0.;w=h=5.2
   elif n<=16:x=-5.75;y=3.75-(n-1)*.5;w=1.5;h=.3
   elif n<=32:x=-3.75+(n-17)*.5;y=-5.75;w=.3;h=1.5
   elif n<=48:x=5.75;y=-3.75+(n-33)*.5;w=1.5;h=.3
   else:x=3.75-(n-49)*.5;y=5.75;w=.3;h=1.5
   geometry_ok=pad['shape']=='rect' and abs(pad['width']-w)<1e-8 and abs(pad['height']-h)<1e-8
  else:
   x=(3.5-int(pin[1:]))*.65;y=(6.5-rows.index(pin[0]))*.65;geometry_ok=pad['shape']=='circle' and abs(pad['radius']-.125)<1e-8
  if not geometry_ok or abs(pad['x']-cx-x)>1e-8 or abs(pad['y']-cy-y)>1e-8:failures.append({'ref':ref,'pin':pin,'reason':'Drawing-derived geometry/mirroring mismatch'})
 expected_mpn='ADV7513BSWZ' if ref=='U_HDMI_ADV' else 'SN74AVC24T245NMUR'
 if sources[sid].get('manufacturer_part_number')!=expected_mpn:failures.append({'ref':ref,'reason':'Exact package MPN mismatch'})
 required=(10.2,10.2) if ref=='U_HDMI_ADV' else (4.6,10.1)
 if component['width']<required[0] or component['height']<required[1]:failures.append({'ref':ref,'reason':'Declared body undercovers package maximum'})
 if seen!=set(contract) or len(pads)!=len(contract):failures.append({'ref':ref,'reason':'Pin set/count mismatch'})
 checked.append({'ref':ref,'pins':len(pads),'center':component['center'],'side':layer,'bodyMaxMm':{'width':10.2 if ref=='U_HDMI_ADV' else 4.6,'height':10.2 if ref=='U_HDMI_ADV' else 10.1},'nativeDeclaredBody':{'width':component['width'],'height':component['height']}})
report={'nativeSha256':sha,'checkerSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'checked':checked,'failures':failures,'padMapAndSourceIntentPassed':not failures,'gullwingLandGeometry':'Engineering0.3x1.5mm at5.75offset; package-derived nominal minimum toe0.4mm, heel0.15mm and side0.015mm before fabrication/placement tolerances, not a manufacturer-approved land pattern.','manufacturingApproval':False,'fullBoardDrcPassed':False,'scope':__doc__,'limitations':['Independent geometry and desired pin-net contract only; current native remains incomplete and has known opens/shorts.','Paste/mask/thermal-via pattern, lead/placement tolerance stack and factory CPL library zero-angle remain separate.','Source-intent matching does not establish that the metal is connected or that a power/logic choice is qualified.']};print(json.dumps(report,indent=2));raise SystemExit(bool(failures))
