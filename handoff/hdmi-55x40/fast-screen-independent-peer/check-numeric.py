"""Targeted primitive/numeric peer; no capacitance/EM solver or board gate replay."""
from pathlib import Path
import gzip,json,hashlib,math,collections,argparse
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();base=Path('/workspace/hdmi-ms-fast-screen');raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());assert hashlib.sha256(raw).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';native=json.loads(raw);g=json.loads((base/'geometry-initial.json').read_bytes());z=json.loads((base/'cross-sections.json').read_bytes());assert z['sourceSha256']==hashlib.sha256((base/'cross-section.py').read_bytes()).hexdigest();C=299792458.;psmm=math.sqrt(4.7)/C*1e9;ui=1e12/742500000.;checks=[]
for ln,row in g['lanes'].items():
 for leg in ['P','N']:
  net='HDMI0_'+ln+'_'+leg;length=0;vias=0
  for r in native:
   if r.get('net_name')!=net:continue
   if r['type']=='pcb_via':vias+=1
   if r['type']=='pcb_trace':
    for x,y in zip(r['route'],r['route'][1:]):
     if x['route_type']==y['route_type']=='wire' and x['layer']==y['layer']:length+=math.sqrt((x['x']-y['x'])**2+(x['y']-y['y'])**2)
  assert abs(length-row[leg]['traceCenterlineLengthMm'])<1e-12 and vias==len(row[leg]['vias'])==2
 delta=abs(row['P']['traceCenterlineLengthMm']-row['N']['traceCenterlineLengthMm']);assert delta==row['absoluteTraceLengthMismatchMm'];checks.append({'lane':ln,'PTraceLengthMm':row['P']['traceCenterlineLengthMm'],'NTraceLengthMm':row['N']['traceCenterlineLengthMm'],'traceMismatchMm':delta,'conditionalHomogeneousEr4_7MismatchPs':delta*psmm,'fractionOf720p60DataUI':delta*psmm/ui,'notPackageCableOrLaunchTiming':True})
caps=[]
for row in z['rows']:
 src=next(r for r in native if r.get('pcb_trace_id')==row['nativeLongestPTraceId']);assert any(abs(q.get('width',0)-(row['pIntervalMm'][1]-row['pIntervalMm'][0]))<1e-12 and q.get('layer')==row['signalLayer'] for q in src['route'])
 zz=[]
 for r in row['solves']:
  cap=r['CdiffPfPerM']*1e-12;vac=r['CvacPfPerM']*1e-12;calc=1/(C*math.sqrt(cap*vac));delay=math.sqrt(cap/vac)/C*1e9;assert abs(calc-r['ZdiffOhm'])<1e-10 and abs(delay-r['delayPsPerMm'])<1e-12;zz.append(calc)
 caps.append({'lane':row['lane'],'nativeSliceTraceId':row['nativeLongestPTraceId'],'tenMicronOhm':zz[0],'fiveMicronOhm':zz[1],'absoluteRasterChangeOhm':abs(zz[0]-zz[1]),'noBoundedConvergenceClaim':True})
out={'scope':'Independent targeted native TMDS trace/via sums, units and stored-C formula check; no new solver, no allboard gate replay, noRF/compliance qualification. Full slice GND geometry was statically reviewed, not independently re-solved.','nativeSha256':g['nativeSha256'],'inputsSha256':{n:hashlib.sha256((base/n).read_bytes()).hexdigest() for n in ['screen.py','geometry-initial.json','cross-section.py','cross-sections.json','return-via-screen.json']},'nativeTargetedEightTraceLengthsAndTwoViasEachMatch':True,'delayPsPerMmAtConditionalEr4_7':psmm,'uiPsAt742_5Mbps':ui,'traceChecks':checks,'storedCapacitanceFormulaChecks':caps,'capacitanceSolverRerun':False,'likelyNominalPlausibilitySupportedNotGuaranteed':True,'qualified':False};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'targetedTraceChecks':checks,'capFormulaChecks':caps},indent=2))
