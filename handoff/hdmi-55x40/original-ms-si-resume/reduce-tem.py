import pathlib,json,hashlib,io
import numpy as np
p=pathlib.Path(__file__).parent;c0=299792458.
def load(name):
 d=p/name;r=json.loads((d/'run.json').read_bytes());assert r['exit']==0 and r['stopCause'] is None
 for n,q in r['files'].items():assert hashlib.sha256((d/n).read_bytes()).hexdigest()==q['sha256']
 m=json.loads((d/'input.json').read_bytes())
 return m,lambda n:np.loadtxt(d/n,comments='%')
def ft(a,f,col=1):return np.trapezoid(a[:,col]*np.exp(-2j*np.pi*f*a[:,0]),a[:,0])
def rho(name,f):
 m,get=load(name);y=np.array(m['probeYmm'][:2])*1e-3;k=2*np.pi*f/c0
 A,B=np.linalg.solve(np.stack([np.exp(-1j*k*y),np.exp(1j*k*y)],axis=1),np.array([ft(get('voltage_1'),f),ft(get('voltage_2'),f)]))
 return B/A*np.exp(2j*k*(m['lengthMm']-m['targetStepMm'])*1e-3)
freqs=[.7425e9,1.485e9,2.97e9,4e9,5e9,8e9,10e9];rows=[]
for f in freqs:
 ms=np.array([rho('fine25',f),rho('fine100',f),rho('fine400',f)]);g=np.array([-.6,0,.6])
 # measured = (a+b*true)/(1+c*true); three standards, independent 200Ω holdout.
 a,b,c=np.linalg.solve(np.stack([np.ones(3),g,-ms*g],axis=1),ms)
 measured=rho('fine200',f);corrected=(a-measured)/(measured*c-b)
 rows.append({'frequencyHz':f,'rawMatchedReflectionAbs':float(abs(ms[1])),'rawHoldout200ReflectionRealImag':[float(measured.real),float(measured.imag)],'calibratedHoldout200ReflectionRealImag':[float(corrected.real),float(corrected.imag)],'holdoutAbsoluteReflectionError':float(abs(corrected-1/3))})
prop=[]
for name in ['matched-inset100','fine100','finer100','length60']:
 m,get=load(name);v1=get('voltage_1');v2=get('voltage_2');f=1.485e9;L=(m['probeYmm'][1]-m['probeYmm'][0])*1e-3;H=ft(v2,f)/ft(v1,f);phase=np.angle(H);speed=2*np.pi*f*L/(-phase)
 z3=ft(get('voltage_3'),f);kd=np.arccos((ft(v1,f)+z3)/(2*ft(v2,f)));threeSpeed=2*np.pi*f*L/kd.real
 prop.append({'threeStationPhaseVelocityRelativeErrorAt1p485GHz':float(threeSpeed/c0-1),'name':name,'stepMm':m['targetStepMm'],'lengthMm':m['lengthMm'],'phaseVelocityRelativeErrorAt1p485GHz':float(speed/c0-1),'voltageRatioMagnitudeAt1p485GHz':float(abs(H)),'lastSampleOverPeakAtMidline':float(abs(v2[-1,1])/max(abs(v2[:,1]))),'endTimeSeconds':float(v2[-1,0]),'wallSeconds':json.loads((p/name/'run.json').read_bytes())['wallSeconds']})
m,get=load('field100');E=get('field_E');H=get('field_H');field=[]
# Header H grid origin19.875mm; Hx lies at +dy/2=19.9375mm on the Yee face. E_y=20mm.
# Separate forward/backward waves using two independent voltage stations, then correct stagger.
for f in freqs:
 k=2*np.pi*f/c0;y=np.array([.01,.02]);A,B=np.linalg.solve(np.stack([np.exp(-1j*k*y),np.exp(1j*k*y)],axis=1),[ft(get('voltage_1'),f),ft(get('voltage_2'),f)])
 correction=(A*np.exp(-1j*k*.0199375)-B*np.exp(1j*k*.0199375))/(A*np.exp(-1j*k*.02)+B*np.exp(1j*k*.02))
 ratio=ft(E,f,3)/ft(H,f,1)*.001/(m['widthMm']*.001)*correction
 field.append({'frequencyHz':f,'rawSignedFieldImpedanceRealImag':[float(ratio.real),float(ratio.imag)],'absoluteImpedanceOhm':float(abs(ratio))})
print(json.dumps({'scope':'NEW independent ideal-TEM numerical fixture only; no original/postfix-board solve or historical954455 regeneration.','propagationAndMesh':prop,'threeLoadCalibrationAndIndependent200OhmHoldout':rows,'yeeAlignedLocalFieldImpedance':field,'caveats':['Known loads/calibration live in this new ideal PMC/PEC fixture, not a PCB return network.','E/H probes differ in native Yee position/time; timestamps honored and explicit spatial phase correction used.','Single-frequency phase velocity remains sensitive to residual mismatch; broadband board calibration not established.'],'boardQualified':False},indent=2))
