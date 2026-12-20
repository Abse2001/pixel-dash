"""Fitted-board control RC/load budgets and physical SYSBOOT bias analysis.

Analytical sensitivities, not a transmission-line solve or protocol qualification.
Uses exact checked BOM population and independent 206-net endpoint inventory.
"""
from pathlib import Path
import json,math,hashlib,gzip
import numpy as np
from scipy.integrate import solve_ivp

HERE=Path(__file__).resolve().parent;popfile=HERE/'population.json';invfile=Path('/workspace/hdmi-wholeboard-si/net-endpoints.json')
pop=json.loads(popfile.read_text());inv=json.loads(invfile.read_text());parts={x['ref']:x for x in pop['components']};nets=inv['nets'];byref={}
for net,pins in nets.items():
 for pin in pins:byref.setdefault(pin['ref'],set()).add(net)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert pop['nativeSha256']==inv['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
assert pop['populationCount']==265 and parts['R_GPIO_3V3']['fitted'] and not parts['R_GPIO_1V8']['fitted']
K=math.log(.7/.3)

# Independent numerical ODE check of the analytic 30%-70% crossing formula.
R=4700.;C=100e-12;V=3.3;tau=R*C;t=np.linspace(0,4*tau,40001)
sol=solve_ivp(lambda t,v:((V-v)/(R*C)),[0,4*tau],[0.],t_eval=t,rtol=1e-10,atol=1e-12)
rise=np.interp(.7*V,sol.y[0],sol.t)-np.interp(.3*V,sol.y[0],sol.t);expected=K*tau
assert abs(rise/expected-1)<1e-5
controls={'analyticVsIndependentODE':True,'Rohm':R,'Cfarad':C,'supplyV':V,'analyticRiseSeconds':expected,'numericalRiseSeconds':float(rise),'relativeError':abs(rise/expected-1),'scope':'Integrator validates RC formula/units only, not actual pin or PCB capacitance.'}

resistors=[r for r in parts if r.startswith(('R_PU_ID_','R_PU_GPIO','R_PU_SDA','R_PU_SCL','R_SDA0','R_SCL0','R_HDMI_I2C','R_HDMI_SCL','R_HDMI_SDA','R_HDMI_CEC'))]
corners=[('light',.99,20e-12),('nominal',1.,100e-12),('heavy',1.01,400e-12)];nodes=[];rc_cases=[]
for ref in sorted(resistors):
 part=parts[ref];assert part['fitted'];res=float(part['native']['resistance']);ends=byref[ref]
 supply=next((s for s in ['GPIO_IO','CM4_3V3','VIN_5V','HDMI_CEC_BIAS'] if s in ends),None);assert supply
 line=next(n for n in ends if n!=supply);is_i2c=line in ['ID_SD','ID_SC','SDA0','SCL0','SDA0_OUT','SCL0_OUT','HDMI_I2C_SDA','HDMI_I2C_SCL','HDMI0_SDA','HDMI0_SCL']
 Vnom=5. if supply=='VIN_5V' else 3.3 if supply in ['GPIO_IO','CM4_3V3'] else None
 enabled=line in ['ID_SD','ID_SC','HDMI_I2C_SDA','HDMI_I2C_SCL']
 row={'ref':ref,'net':line,'supplyNet':supply,'nominalPullupOhm':res,'actualEndpoints':nets[line],'firmwareConfigured100k':enabled,'comparison':'I2C Standard 1000ns and Fast 300ns rise limits' if is_i2c else 'RC load sensitivity only; no protocol limit assigned','CbudgetStandardPf':1000e-9/(K*res*1.01)*1e12 if is_i2c else None,'CbudgetFastPf':300e-9/(K*res*1.01)*1e12 if is_i2c else None,'maxSinkCurrentAt0p4VmA':((Vnom*1.05-.4)/(res*.99)*1000) if Vnom else None}
 nodes.append(row)
 for label,rf,cap in corners:
  tr=K*res*rf*cap
  rc_cases.append({'id':'control-'+ref+'-'+label,'net':line,'ref':ref,'loadCase':label,'Rohm':res*rf,'totalAssumedBusCapPf':cap*1e12,'rise30to70ns':tr*1e9,'withinStandardRiseOnly':bool(tr<=1000e-9) if is_i2c else None,'withinFastRiseOnly':bool(tr<=300e-9) if is_i2c else None,'scope':'Unknown total bus capacitance is swept at20/100/400pF, resistance±1%; not a fitted-device PVT or protocol pass.'})

# DC bias reaches across fitted series resistors, but never across ICs, ground,
# supply rails, capacitors or unpopulated links. One pull defines each SYSBOOT bit.
series={r for r,v in parts.items() if v['fitted'] and v['native']['ftype']=='simple_resistor' and float(v['native']['resistance'])<=240 and not r.startswith('R_SYSBOOT')}
adj={}
for r in series:
 ends=list(byref.get(r,[]))
 if len(ends)==2:
  a,b=ends;adj.setdefault(a,[]).append((b,r));adj.setdefault(b,[]).append((a,r))
strap_rows=[];strap_cases=[];word=0
for bit in range(16):
 pull='R_SYSBOOT'+str(bit);assert parts[pull]['fitted'];supply=next(n for n in byref[pull] if n in ['GND','GPIO_IO']);origin=next(n for n in byref[pull] if n!=supply)
 known=set([origin]);queue=[origin];used=set()
 while queue:
  n=queue.pop()
  for other,r in adj.get(n,[]):
   if other not in ['GND','GPIO_IO','VIN_5V'] and (other.startswith('SYSBOOT') or other.endswith('_RC')):
    used.add(r)
    if other not in known:known.add(other);queue.append(other)
 assert 'SYSBOOT'+str(bit) in known
 caps=[r for r,q in parts.items() if q['fitted'] and q['native']['ftype']=='simple_capacitor' and len(byref.get(r,set())&known)>0 and 'GND' in byref[r]]
 knownC=sum(float(parts[r]['native']['capacitance']) for r in caps)
 # Conservative lumped path: all connected small series R plus the pull. This is
 # a stated envelope, not a reduced exact multi-pole circuit.
 Rbound=float(parts[pull]['native']['resistance'])+sum(float(parts[r]['native']['resistance']) for r in used)
 high=supply=='GPIO_IO';word|=int(high)<<bit
 row={'bit':bit,'pullRef':pull,'bias':'high' if high else 'low','supplyNet':supply,'logicalPhysicalNets':sorted(known),'pullOhm':float(parts[pull]['native']['resistance']),'seriesResistors':sorted(used),'lumpedRboundOhm':Rbound,'knownShuntCapPf':knownC*1e12,'knownCapRefs':caps}
 strap_rows.append(row)
 for label,rf,unknownCap in [('light',.99,5e-12),('nominal',1.,20e-12),('heavy',1.01,50e-12)]:
  cap=knownC+unknownCap;tt=-math.log(.3)*Rbound*rf*cap
  strap_cases.append({'id':f'bootstrap-{bit}-{label}','bit':bit,'bias':row['bias'],'case':label,'knownPlusAssumedCapPf':cap*1e12,'lumpedRboundOhm':Rbound*rf,'timeTo70PercentBiasNs':tt*1e9,'assumedLeakageMicroamp':5,'leakageDisplacementBoundmV':5e-6*Rbound*rf*1000,'scope':'Declared5/20/50pF unknown pin/copper load and±5uA leakage. No guaranteed reset-sampling, receiver threshold or oscillator-startup claim.'})
assert word==0x4017
result={'nativeSha256':pop['nativeSha256'],'populationSha256':H(popfile),'inventorySha256':H(invfile),'sourceFilesSha256':{'control-checks.py':H(Path(__file__))},'controls':controls,'sourceFacts':{'sourceURL':'https://www.nxp.com/docs/en/user-guide/UM10204.pdf','revision':'7.0,2021-10-01','table':'11, pdfp49','equation':'7.1, pdfp50','riseFactor':K,'standardMaximumRiseNs':1000,'fastMaximumRiseNs':300,'sourcePdfSha256':H(HERE/'primary/UM10204.pdf')},'i2cNodes':nodes,'rcCases':rc_cases,'bootstrapWordHex':hex(word),'bootstrapRows':strap_rows,'bootstrapCases':strap_cases,'totals':{'pullupNodes':len(nodes),'pullupSensitivityCases':len(rc_cases),'strapBits':16,'strapSensitivityCases':len(strap_cases),'analyticalCasesExecuted':len(rc_cases)+len(strap_cases)},'limits':['Total physical bus capacitance is not measured;20/100/400pF are sensitivities, not guaranteed fitted bounds.','Receiver sink current, thresholds, clamp tolerance, level-shifter nonlinear behavior, cable and packet timing are not qualified by the RC formula.','Standard/Fast rise flags compare only rise time; they are not I2C protocol or HDMI DDC/CEC qualification.','SYSBOOT0x4017 is physical fitted bias and declared RC envelope; hardware boot remains unmeasured.','3.3VGPIO default is fixed by actual order population; optional1.8V link is DNP.'],'physicalPass':False,'freshChannelSolves':False}
(HERE/'control-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
sha=H(HERE/'control-results.json');groups=[{'id':'control-pullups','label':'I²C, DDC and control pull-ups','kind':'static-control','status':'partial','scope':'13 actual fitted pull-up nodes;39 analytic load scenarios. Rise budgets established; physical bus/pin behavior remains conditional.','source':'downloads/control-results.json','sourceSha256':sha,'linkCount':len(nodes),'caseCount':len(rc_cases),'caseIds':[],'netNames':sorted(n['net'] for n in nodes),'directions':[],'rates':['100kHz configured controlI2C;400kHz sensitivity only'],'corners':['20pF','100pF','400pF'],'limits':result['limits'][:3]},{'id':'sysboot-bias','label':'Boot straps and bias settling','kind':'static-control','status':'partial','scope':'All16physical fitted strap bits form0x4017;48declared RC/leakage cases, not hardware reset/boot proof.','source':'downloads/control-results.json','sourceSha256':sha,'linkCount':16,'caseCount':len(strap_cases),'caseIds':[],'netNames':sorted(set(n for row in strap_rows for n in row['logicalPhysicalNets'])),'directions':[],'rates':[],'corners':['light','nominal','heavy'],'limits':result['limits'][3:]}]
(HERE/'control-bridge.json').write_text(json.dumps({'nativeSha256':pop['nativeSha256'],'coverage':groups,'cases':[]},indent=2)+'\n')
print(json.dumps({'controlsPassed':controls['analyticVsIndependentODE'],'relativeODEError':controls['relativeError'],'totalAnalyticalCases':result['totals']['analyticalCasesExecuted'],'physicalSysboot':hex(word),'allProtocolPassClaimed':False,'resultSha256':sha}))
