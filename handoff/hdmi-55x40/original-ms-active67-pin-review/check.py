import json,gzip,hashlib,math,collections
from pathlib import Path
p=Path('/workspace/hdmi-ms-active-pin-review');raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';r=json.loads(raw);sources={q['name']:q for q in r if q['type']=='source_component'};ports={q['source_port_id']:q for q in r if q['type']=='source_port'};pp={q.get('source_port_id'):q for q in r if q['type']=='pcb_port'};pads={q.get('pcb_port_id'):q for q in r if q['type']=='pcb_smtpad'};st={q['source_trace_id']:q for q in r if q['type']=='source_trace'};nets=collections.defaultdict(set)
for q in r:
 if q['type']in ['pcb_trace','pcb_via']and q.get('net_name'):
  k=q.get('subcircuit_connectivity_map_key')or st.get(q.get('source_trace_id'),{}).get('subcircuit_connectivity_map_key')
  if k:nets[k].add(q['net_name'])
fn={'switch':['VIN','GND','ON','CT','QOD','VOUT'],'g07':['NC','A','GND','Y-open-drain','VCC'],'g04':['NC','A','GND','Y-inverting-push-pull','VCC'],'txu':['VCCA','A1-input','A2-input','A3-input','A4-input','NC','GND','OE-active-high','NC','B4Y-output','B3Y-output','B2Y-output','B1Y-output','VCCB'],'tca':['VCCA','SCLA','SDAA','GND','EN-active-high','SDAB','SCLB','VCCB'],'sup':['RESET-open-drain-active-low','GND','MR-active-low','CT','SENSE','VDD'],'ldo':['OUT','NC','GND','EN','NC','IN','EP-GND']}
def data(typ,mpn,ns):return{'type':typ,'exactMpn':mpn,'expectedNets':ns.split('|')}
parts={'U_LS':data('switch','TPS22918DBVR','VIN_5V|GND|GLOBAL_EN|PMIC_LSCT|PMIC_AC|PMIC_AC'),'U_RUNPG':data('g07','SN74LVC1G07DBVR','|PMIC_PGOOD|GND|RUN_PG|VDDS_RTC'),'U_CPU_COLD':data('g07','SN74LVC1G07DBVR','|RUN_PG|GND|CPU_PORZ|GPIO_IO'),'U_CPU_WARM':data('g07','SN74LVC1G07DCKR','|NEXTRST|GND|NEXTRST_MR|GPIO_IO'),'U_CARRIER_DISCHARGE':data('g04','SN74LVC1G04DCKR','|CM4_EN1V8|GND|CM4_DUMP_GATE|CM4_3V3'),'U_CARRIER_LEVEL':data('txu','TXU0104PWR','GPIO_IO|PI_NLED_ACTIVITY|PI_LED_NPWR|CAMERA_GPIO|SD_PWR_ON||GND|RUN_PG||SD_PWR_ON_OUT|CAMERA_GPIO_OUT|PI_LED_NPWR_OUT|PI_NLED_ACTIVITY_OUT|CM4_3V3'),'U_CARRIER_I2C':data('tca','TCA9517DR','GPIO_IO|SCL0|SDA0|GND|RUN_PG|SDA0_OUT|SCL0_OUT|CM4_3V3'),'U_CM4_PG3':data('sup','TPS3808G33DBVR','CM4_EN1V8|GND|VDDS_RTC||CM4_3V3|VDDS_RTC'),'U_CM4_PG1':data('sup','TPS3808G18DBVR','RUN_PG|GND|VDDS_RTC||CM4_1V8|VDDS_RTC'),'U_GPIO_1V8':data('ldo','TLV75518PDRVR','GPIO_1V8||GND|VDD_3V3||VDD_3V3|GND')};report=[]
for name,v in parts.items():
 s=sources[name];assert s['manufacturer_part_number']==v['exactMpn'];c=next(q for q in r if q['type']=='pcb_component'and q.get('source_component_id')==s['source_component_id']);ps=sorted([q for q in ports.values()if q['source_component_id']==s['source_component_id']],key=lambda q:q['pin_number']);assert len(ps)==len(fn[v['type']]);rows=[];xy=[]
 for i,q in enumerate(ps):
  assert q['pin_number']==i+1;k=q.get('subcircuit_connectivity_map_key');n=sorted(nets.get(k,set()));want=v['expectedNets'][i];assert n==([want]if want else[]),(name,i+1,n,want);a=pp[q['source_port_id']];pd=pads[a['pcb_port_id']];assert math.hypot(a['x']-pd['x'],a['y']-pd['y'])<1e-9;rows.append({'pin':i+1,'primaryFunction':fn[v['type']][i],'actualNetNames':n,'netKey':k,'sourcePortId':q['source_port_id'],'pcbPortId':a['pcb_port_id'],'padId':pd['pcb_smtpad_id'],'XYmm':[pd['x'],pd['y']]});x,y=pd['x']-c['center']['x'],pd['y']-c['center']['y'];ang=math.radians(-c['rotation']);xy.append([x*math.cos(ang)-y*math.sin(ang),x*math.sin(ang)+y*math.cos(ang)])
 non=xy[:6]if v['type']=='ldo'else xy;maxx=max(abs(q[0])for q in non);maxy=max(abs(q[1])for q in non);norm=[[x/maxx,y/maxy]for x,y in non];n=len(non)
 if n==5:ideal=[[-1,1],[-1,0],[-1,-1],[1,-1],[1,1]]
 else:
  half=n//2;ideal=[[-1,1-2*i/(half-1)]for i in range(half)]+[[1,-1+2*i/(half-1)]for i in range(half)]
 fits=[]
 for deg in [0,90,180,270]:
  a=math.radians(deg);err=max(math.hypot(x*math.cos(a)-y*math.sin(a)-u,x*math.sin(a)+y*math.cos(a)-w)for(x,y),(u,w)in zip(ideal,norm))
  if err<1e-5:fits.append(deg)
 assert len(fits)==1,(name,fits);report.append({'reference':name,'source':s,'placement':c,'pins':rows,'primaryTopReferenceToFootprintZeroOffsetDeg':fits[0],'mirroringRequired':False,'factoryLibraryZeroAngleQualified':False})
assert sum(len(q['pins'])for q in report)==67
(p/'actual67-pin-review.json').write_text(json.dumps({'nativeSha256':H(raw),'componentCount':10,'physicalPinsChecked':67,'allPinFunctionsAndAuthoredNetsMatched':True,'parts':report,'TXU0104Direction':'FOUR A-to-B, notTXU0304 3+1','nativeOrCplChanged':False,'fullElectricalOrAssemblyQualification':False},indent=2)+'\n');print([(q['reference'],q['primaryTopReferenceToFootprintZeroOffsetDeg'])for q in report])
