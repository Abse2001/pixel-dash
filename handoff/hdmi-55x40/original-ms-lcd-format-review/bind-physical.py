import json,gzip,re,hashlib,collections
from pathlib import Path
p=Path('/workspace/hdmi-ms-lcd-format-review');raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());assert hashlib.sha256(raw).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';r=json.loads(raw);src={q['name']:q for q in r if q['type']=='source_component'};ports={n:{q['name']:q for q in r if q['type']=='source_port'and q['source_component_id']==src[n]['source_component_id']}for n in ['U1','U_HDMI']};cp={q.get('source_port_id'):q for q in r if q['type']=='pcb_port'};mp={int(q['pin_number']):q for q in ports['U_HDMI'].values()};cpu=json.load(open('/workspace/hdmi-baseline/source/pipeline/module/cm4/am3354-balls.json'));inv={v:k for k,v in cpu.items()};key=lambda q:q.get('subcircuit_connectivity_map_key');gnd=key(ports['U1']['A1']);graph=collections.defaultdict(list)
for n,s in src.items():
 if not n.startswith(('R_LCD','R_PCLK','R_HDMI')):continue
 ps=[q for q in r if q['type']=='source_port'and q['source_component_id']==s['source_component_id']];ks=[key(q)for q in ps]
 if len(ks)==2 and all(ks)and gnd not in ks:graph[ks[0]].append((ks[1],n));graph[ks[1]].append((ks[0],n))
def route(a,b):
 if a==b:return[]
 seen={a};todo=[(a,[])]
 for q,path in todo:
  if len(path)>=3:continue
  for v,n in graph[q]:
   if v==b:return path+[n]
   if v not in seen:seen.add(v);todo.append((v,path+[n]))
 raise AssertionError(('no allowed series path',a,b))
text=Path('/workspace/hdmi-ms-ddr-config-review/ms7210-readable.txt').read_text();dp={int(a):int(b)for a,b in re.findall(r'^D(\d+)\s+(\d+)\s',text,re.M)};out=[]
for i,d in enumerate(list(range(3,8))+list(range(10,16))+list(range(19,24))):
 ball=inv['LCD_DATA'+str(i)];a=ports['U1'][ball];b=mp[dp[d]];path=route(key(a),key(b));out.append({'cpuFunction':'LCD_DATA'+str(i),'cpuBall':ball,'msPrimaryFunction':'D'+str(d),'msPin':dp[d],'seriesResistorPath':path,'cpuNetKey':key(a),'msNetKey':key(b),'cpuPortId':cp[a['source_port_id']]['pcb_port_id'],'msPortId':cp[b['source_port_id']]['pcb_port_id']})
for d in [0,1,2,8,9,16,17,18]:assert key(mp[dp[d]])==gnd
control=[]
for f,ms in [('LCD_PCLK',51),('LCD_HSYNC',63),('LCD_VSYNC',64),('LCD_AC_BIAS_EN',62)]:
 ball=inv[f];a=ports['U1'][ball];b=mp[ms];control.append({'cpuFunction':f,'cpuBall':ball,'msPin':ms,'seriesResistorPath':route(key(a),key(b)),'cpuNetKey':key(a),'msNetKey':key(b)})
for ball,ms,role in [('V8',11,'GPIO1_5/SDA'),('V7',12,'GPIO1_1/SCL'),('V17',33,'GPIO1_27/RSTN')]:
 a=ports['U1'][ball];b=mp[ms];control.append({'cpuBall':ball,'primaryMode0Function':cpu[ball],'selectedGPIO7Function':role,'msPin':ms,'seriesResistorPath':route(key(a),key(b)),'cpuNetKey':key(a),'msNetKey':key(b)})
(p/'physical-binding.json').write_text(json.dumps({'nativeSha256':hashlib.sha256(raw).hexdigest(),'data16':out,'tiedLowMSbits':[0,1,2,8,9,16,17,18],'groundTiesAreDataNotDieVSS':True,'controls7':control,'RGB565Expansion':'B[4:0]→D[7:3];G[5:0]→D[15:10];R[4:0]→D[23:19]; eightLSBs zero','nativeChanged':False,'MSregisterSamplingMeaningVerified':False},indent=2)+'\n');print('PASS16data+8groundbits+7controlpaths')
