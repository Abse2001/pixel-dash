"""Electrical population and carrier checks; complements actual copper DRC, not hardware qualification."""
import json
import math
import os
from pathlib import Path
R=Path(__file__).resolve().parent
p=json.loads(Path(os.environ.get('CARRIER_PLAN',str(R/'plan.json'))).read_text());m=json.loads((R/'cm4/cm4-map.json').read_text());d=json.loads((R/'cm4/io-domains.json').read_text())
parts={q['name']:q for q in p['parts']};fail=[]
def check(ok,message):
 print(('PASS ' if ok else 'FAIL ')+message)
 if not ok:fail.append(message)
# Independently associate carrier GPIO balls with their TI I/O supply bank.
gpios=[s for s in m['signals'] if s['name'].startswith('GPIO') or s['name'] in ('ID_SC','ID_SD')]
check(len(gpios)==28,'all GPIO0–27 including GPIO0/1 ID lines have a CPU mapping')
for s in gpios:
 bank=d['signals'][s['ball']];balls=[b for b,n in d['supplies'].items() if n==bank]
 check(bool(balls) and all(p['ballNet'].get('U1.'+b)=='GPIO_IO' for b in balls),s['name']+' '+s['ball']+' '+bank+' follows selected voltage')
for bank,net in [('VDDSHV2','PMIC_LDO2'),('VDDSHV4','VDD_3V3')]:
 check(all(p['ballNet'].get('U1.'+b)==net for b,n in d['supplies'].items() if n==bank),bank+' retains fixed 3.3 V')
check(p['ballNet']['U1.N15']=='VDD_3V3' and p['ballNet']['U1.R15']=='VDD_3V3','USB analog supplies retain fixed 3.3 V')
check(m['pins']['78']['net'] is None,'CM4 GPIO_VREF pin 78 remains isolated; matched selectors required')
check(parts['R_GPIO_3V3']['nets']=={'pin1':'VDD_3V3','pin2':'GPIO_IO'} and parts['R_GPIO_1V8']['nets']=={'pin1':'GPIO_1V8','pin2':'GPIO_IO'},'selector rails are independent and share only their selected output')
check(not parts['R_GPIO_3V3'].get('dnp') and parts['R_GPIO_1V8'].get('dnp'),'default population selects 3.3 V only')
for opt in ('3.3','1.8'):
 path=R/'fab'/('gpio-'+opt+'v')/'assembly-option.json'
 if path.exists():
  a=json.loads(path.read_text());check(a['populate']!=a['omit'] and a['gpioVolts']==opt,'assembly export '+opt+' V selects exactly one link')
check(all(parts[n]['nets']['pin3']=='VDDS_RTC' and parts[n]['nets']['pin6']=='VDDS_RTC' for n in ('U_CM4_PG1','U_CM4_PG3')),'carrier supervisors use the early 1.8 V RTC rail and assert reset before carrier outputs start')
check(parts['U_CM4_PG3']['nets']['pin5']=='CM4_3V3' and parts['U_CM4_PG1']['nets']['pin5']=='CM4_1V8','supervisors sense the carrier rails independently of their own early supply')
check(parts['U_CPU_COLD']['nets']['pin5']=='GPIO_IO' and parts['R_CPU_PORZ']['nets']['pin2']=='GPIO_IO','CPU reset input is pulled to its selected I/O voltage')
check(parts['U_CPU_WARM']['nets']['pin5']=='GPIO_IO' and parts['R_WARM_RAW']['nets']['pin2']=='GPIO_IO','warm-reset raw side follows its I/O supply')
check(parts['U_CARRIER_I2C']['nets']['pin1']=='GPIO_IO' and parts['U_CARRIER_I2C']['nets']['pin8']=='CM4_3V3','I2C translator bridges selected CPU and fixed carrier domains')
check(parts['U_CARRIER_LEVEL']['nets']['pin1']=='GPIO_IO' and parts['U_CARRIER_LEVEL']['nets']['pin14']=='CM4_3V3','control translator bridges selected CPU and fixed carrier domains')
pullups = {0, 1, 2, 4, 14}
series_resistances = {'R33_0201': 33, 'R240_0201': 240}
for bit in range(16):
 net = f'SYSBOOT{bit}'
 strap = parts.get(f'R_{net}', {})
 strap_nets = strap.get('nets', {})
 pull_net = strap_nets.get('pin1')
 up = bit in pullups
 rail = 'GPIO_IO' if up else 'GND'
 term_values = [
  series_resistances[part['part']]
  for part in p['parts']
  if part.get('part') in series_resistances and not part.get('dnp')
  and set(part['nets'].values()) == {net, pull_net}
 ]
 direct = pull_net == net
 through_series = pull_net == f'{net}_HDMI' and len(term_values) == 1
 strap_ok = (strap.get('part') == 'R1K8_0201' and not strap.get('dnp')
             and strap_nets.get('pin2') == rail
             and (direct or through_series))
 check(strap_ok, f'{net} has the correct populated boot strap to {rail}')
 # TI internal-pull currents plus 1% resistor tolerance at the 1.8 V rail floor.
 series = term_values[0] if through_series else 0 if direct else math.inf
 resistance = (1800 + series) * 1.01
 current = 210e-6 if up else 243e-6
 check(current * resistance < .35 * 1.71, f'{net} has margin to the TI input threshold')
check(not any(q['layer']=='bottom' and q['name'].startswith(('U_CPU_','U_CARRIER_','U_GPIO_','Q_CARRIER_')) for q in p['parts']),'new active devices stay off carrier-facing underside')
# Conservative body bounds using rendered package sizes, not copper pad envelopes.
cj=json.loads((R/'dist/module.circuit.json').read_text())
names={q['source_component_id']:q['name'] for q in cj if q['type']=='source_component'}
cx=(p['edge']['x0']+p['edge']['x1'])/2;cy=(p['edge']['y0']+p['edge']['y1'])/2
carrier=json.loads((R/'cm4/cm4io-under-module.json').read_text())['components']
collisions=[]
for q in cj:
 if q['type']!='pcb_component' or q.get('layer')!='bottom':continue
 name=names.get(q.get('source_component_id'),'')
 if name.startswith(('TP_','J')):continue
 x=q['center']['x']+cx;y=q['center']['y']+cy;w=q['width'];h=q['height']
 a=(x-w/2-.1,y-h/2-.1,x+w/2+.1,y+h/2+.1)
 for c in carrier:
  k=c['local_bounds'];b=(p['edge']['x0']+3.5-k[3],p['edge']['y1']-3.5-k[2],p['edge']['x0']+3.5-k[1],p['edge']['y1']-3.5-k[0])
  if a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]:collisions.append(name+' / '+c['reference'])
check(not collisions,'no underside body overlap with official carrier U13/R4/R5: '+str(collisions))
height={'C100N_0402':.7,'C100N_0201':.4,'C10U_0603':.9,'C1U_0402':.7,'C2U2_0402':.7,'R1K8_0201':.26,'R33_0201':.30,'R240_0201':.26,'R49R9_0402':.4,'R1K_0402':.4,
        # HDMI variant underside parts (maximum package heights): MS7210 QFN-56 0.9 mm, TLV75512PDRVR WSON-6 0.8 mm, 0402 passives
        'MS7210':.9,'TLV75512PDRVR':.8,'C2U2_0402':.7,'R1K8_0402':.4,'R4K7_0402':.4,'R10K_0402':.4,'R100K_0402':.4,'R27K_0402':.4,'R5K6_0402':.4,
        # C285151's library model uses a 0.25 mm Z offset. Use 1.10 mm as
        # a conservative height envelope for this 1.0 x 0.5 mm C0G package.
        'C15P_0402':1.1,
        # Yageo CC0402JRNPO9BN270 thickness is 0.50 ± 0.05 mm.
        'C27P_0402':.6,
        'C20P_0201':.5,'C22P_0402':.7,
        'FB90_0402':.80,'PESD5V0S1UL':.50}  # TDK MPZ1005 package and Nexperia SOD882 height bounds
unknown=[q['name'] for q in p['parts'] if q['layer']=='bottom' and q['part'] not in ('DF40_100','TESTPOINT') and (q['part'] not in height or height[q['part']]+.1>=1.5)]
check(not unknown,'underside passive height plus 0.1 mm allowance fits 1.5 mm mating gap: '+str(unknown))
# Plug and receptacle land rows differ by 0.37 mm; mating centers and along-row pitch must match.
# DF40C-100DP module rows: 2.71 mm. Official carrier DS rows: 3.08 mm.
receptacle=json.loads((R/'cm4/cm4io-receptacle.json').read_text())
components={q['pcb_component_id']:names.get(q.get('source_component_id')) for q in cj if q['type']=='pcb_component'}
sp={q['source_port_id']:q for q in cj if q['type']=='source_port'};pp={q['pcb_port_id']:q for q in cj if q['type']=='pcb_port'}
errors=[];seen=set()
for q in cj:
 if q['type']!='pcb_smtpad' or components.get(q['pcb_component_id']) not in ('J1','J2') or not q.get('pcb_port_id'):continue
 port=sp[pp[q['pcb_port_id']]['source_port_id']];ref=components[q['pcb_component_id']]
 label=next(h for h in [port['name']]+port.get('port_hints',[]) if h.startswith('pin') and h[3:].isdigit())
 n=int(label[3:]);pin=n+(100 if ref=='J2' else 0);seen.add(pin);kx,ky=receptacle['pads'][str(pin)]
 x=p['edge']['x0']+3.5-ky;y=p['edge']['y1']-3.5-kx+(-.185 if n%2 else .185)
 if q['layer']!='bottom' or abs(q['x']+cx-x)>.001 or abs(q['y']+cy-y)>.001:errors.append(pin)
check(len(seen)==200 and not errors,'all 200 rendered module plug lands align with the official carrier receptacle pin numbers: '+str(errors[:12]))
hole_errors=[]
for kx,ky in receptacle['holes']:
 x=p['edge']['x0']+3.5-ky;y=p['edge']['y1']-3.5-kx
 if not any(abs(h['x']-x)<.001 and abs(h['y']-y)<.001 and h['d']==receptacle['drill'] for h in p['holes']):hole_errors.append((x,y))
check(not hole_errors,'four 2.7 mm mounting holes match official carrier coordinates')
roles={str(int(q['pin'][3:])+(100 if q['conn']=='J2' else 0)):q['role'] for q in p['pins']}
wrong=[]
for pin,net in receptacle['carrierNets'].items():
 if net=='GND' and roles[pin]!='GND' or net.lower() in ('/+5v','+5v') and roles[pin]!='VIN_5V':wrong.append(pin)
check(not wrong,'official carrier GND and 5 V pins have the correct module roles: '+str(wrong))
# Raspberry Pi CM4 form factor: the module is exactly 55 x 40 mm. Nothing may extend past it
# (a protruding tab would sit over carrier parts). Outline, copper and part centres must lie inside.
board=[q for q in cj if q['type']=='pcb_board'][0]
outline=board.get('outline') or []
xs=[v['x'] for v in outline] or [board['center']['x']-board['width']/2,board['center']['x']+board['width']/2]
ys=[v['y'] for v in outline] or [board['center']['y']-board['height']/2,board['center']['y']+board['height']/2]
check(abs(board['width']-55)<1e-6 and abs(board['height']-40)<1e-6 and abs(min(xs)+27.5)<1e-6 and abs(max(xs)-27.5)<1e-6 and abs(min(ys)+20)<1e-6 and abs(max(ys)-20)<1e-6,
 f'board outline is the 55 x 40 mm CM4 shape (found {max(xs)-min(xs):.3f} x {max(ys)-min(ys):.3f} mm)')
pts=[]
copper_edge=[]
def edge_gap(x,y,half_width=0.,half_height=0.):
 return min(x-min(xs)-half_width,max(xs)-x-half_width,y-min(ys)-half_height,max(ys)-y-half_height)
for q in cj:
 if q['type'] in ('pcb_smtpad','pcb_via','pcb_plated_hole','pcb_hole','pcb_component'):pts.append((q.get('x',q.get('center',{}).get('x')),q.get('y',q.get('center',{}).get('y')),q['type']))
 if q['type']=='pcb_smtpad':
  w=q.get('width',2*q.get('radius',0))/2;h=q.get('height',2*q.get('radius',0))/2
  theta=math.radians(q.get('ccw_rotation',0));c,s=abs(math.cos(theta)),abs(math.sin(theta))
  copper_edge.append((edge_gap(q['x'],q['y'],c*w+s*h,s*w+c*h),q['type']))
 elif q['type']=='pcb_via':
  radius=q['outer_diameter']/2
  copper_edge.append((edge_gap(q['x'],q['y'],radius,radius),q['type']))
 elif q['type']=='pcb_trace':
  for r in q['route']:
   radius=r.get('width',0)/2
   pts.extend((r['x']+dx,r['y']+dy,'pcb_trace') for dx,dy in ((-radius,0),(radius,0),(0,-radius),(0,radius)))
   if r.get('route_type')=='wire':copper_edge.append((edge_gap(r['x'],r['y'],radius,radius),q['type']))
 elif q['type']=='pcb_copper_pour':
  verts=q['brep_shape']['outer_ring']['vertices']
  pts.extend((v['x'],v['y'],'pcb_copper_pour') for v in verts)
  copper_edge.extend((edge_gap(v['x'],v['y']),q['type']) for v in verts)
outside=[(round(x,3),round(y,3),t) for x,y,t in pts if x is not None and (abs(x)>27.5+1e-6 or abs(y)>20+1e-6)]
check(not outside,f'every pad, via, hole, trace, pour and part lies inside the CM4 outline: {len(outside)} outside'+(f', e.g. {outside[:3]}' if outside else ''))
minimum,kind=min(copper_edge)
check(minimum>=.2-1e-6,f'copper clearance to routed board edge is at least 0.20 mm: {minimum:.4f} mm at {kind}')
print('Hardware startup, shutdown, thermal and signal-integrity qualification still require an assembled prototype.')
raise SystemExit(bool(fail))
