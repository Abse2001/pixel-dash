"""Source-bound, approximate LTI-eye presentation of the frozen whole-board steps.

No new channel solves or protocol/compliance verdicts. A 601-sample full-window
kernel is linearly interpolated, with an explicit constant tail assumption after
its admitted 10/20/40 ns window. Compare reduction with 36 full 1 ps kernels.
"""
from pathlib import Path
import argparse,hashlib,json,math,collections,copy
import numpy as np

p=argparse.ArgumentParser();p.add_argument('--si',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();si=a.si;out=a.out;out.mkdir(parents=True,exist_ok=True)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bridgefile=si/'repaired-wholeboard-site-bridge.json'
bridge=json.loads(bridgefile.read_text());index=json.loads((si/'repaired-finalcase-index.json').read_text());selected=json.loads((si/'repaired-visual-kernel-index.json').read_text())['selected'];sourceById={c['id']:c for c in index['cases']};kernels={x['id']:x for x in selected};assert index['count']==len(sourceById)==528
SHA='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
planPaths={x['id']:Path(x['casePath']) for x in json.loads((si/'repair-circuit-diff.json').read_text())['rows']};assert bridge['nativeSha256']==SHA
from eye_math import reduce

# Independent analytic ideal-ramp controls at DDR, SD and slow GPIO bit periods.
controls=[]
for ui in [1250.,2500.,20000.,1000000.]:
 t=np.linspace(0,10000,601);s=np.clip((t-150)/100,0,1);m=reduce(t,s,ui,final=1);assert abs(m['height_mV']-1000)<.01 and m['width_UI']>.995
 controls.append({'UIps':ui,'height_mV':m['height_mV'],'width_UI':m['width_UI'],'idealOneVoltRampControl':True})

groups=collections.defaultdict(dict);resultRows=[];comparisons=[];allcases=[]
for c0 in bridge['cases']:
 c=copy.deepcopy(c0);cid=c['id'];source=sourceById[cid];d=Path(source['source']).resolve().parent;assert d.is_relative_to(si.resolve())
 assert H(d/'result.json')==source['sourceSha256'] and H(d/'compact-step.npz')==source['compactSha256']
 raw=json.loads((d/'result.json').read_text());assert H(planPaths[cid])==source['planSha256'];plan=json.loads(planPaths[cid].read_text());assert raw['metrics']['stepSettlingProxySatisfied'] is True
 with np.load(d/'compact-step.npz',allow_pickle=False) as z:t=z['tPs'];v=z['voltageV']
 assert len(t)==len(v)==601 and float(t[-1])==raw['metrics']['modeledTimeSupportPs'][1]
 ui=1e6/float(c['rate']);clock=('clock' in c['coverageId'].lower() or 'DQS' in c['coverageId'] or 'PCLK' in cid or cid.startswith('SD_CLK'))
 metrics,eye=reduce(t,v,ui,raw['metrics']['incrementalLateVoltageV'],True,clock);eye['sourceCompactSha256']=source['compactSha256'];eye['sourceResultSha256']=source['sourceSha256'];groups[c['coverageId']][cid]=eye
 if cid in kernels:
  k=kernels[cid];kp=Path(k['source']);assert H(kp)==k['sha256'] and k['resultSha256']==source['sourceSha256'] and k['netlistSha256']==raw['netlistSha256'],'Stale or wrong source kernel'
  with np.load(kp,allow_pickle=False) as z:full=reduce(z['tPs'],z['differentialOrSingleV'],ui,raw['metrics']['incrementalLateVoltageV'])
  comparisons.append({'id':cid,'sourceRawSha256':k['sha256'],'heightDifference_mV':metrics['height_mV']-full['height_mV'],'heightDifferencePercentFinal':abs(metrics['height_mV']-full['height_mV'])/(metrics['sourceKernelFinalV']*10),'widthDifferenceUI':metrics['width_UI']-full['width_UI'],'compactMetrics':metrics,'full1psMetrics':full})
 c['metrics'].update(metrics);c['metricSemantics']='Estimated LTI eye opening from601sample finite-windowkernel; not receiver margin or protocolpass. Full1pskernels independentlycheck interpolation sensitivity.'
 c['modelStatus']='Estimated LTI opening · assumed I/O';c['nativeSha256']=SHA;c['admissionPassed']=True;c['uiPs']=ui;c['setting']='Static RTT '+str(plan['io']['rt'])+' Ω' if c['coverageId'].startswith('DDR3L') and plan['io'].get('rt') else 'RTT off' if c['coverageId'].startswith('DDR3L') else 'Fixed modeled I/O'
 c['assumptions']=[raw['scope'],plan['io'].get('contract','')]+raw.get('limits',next(g for g in bridge['coverage'] if g['id']==c['coverageId'])['limits']);c['source']='downloads/channel-eye-reduction.json';c['sourcePointer']='/rows/'+str(len(resultRows));c.pop('sourceSha256',None)
 resultRows.append({'id':cid,'coverageId':c['coverageId'],'corner':c['corner'],'sourceResultSha256':source['sourceSha256'],'sourceCompactSha256':source['compactSha256'],'estimatedEyeMetrics':metrics,'metrics':copy.deepcopy(c['metrics']),'rateParameterMbps':c['rate'],'UIps':ui,'modelPhysicalPass':False});allcases.append(c)

assert len(comparisons)==36
maxHeight=max(x['heightDifferencePercentFinal'] for x in comparisons);maxWidth=max(abs(x['widthDifferenceUI']) for x in comparisons)
receipt={'nativeSha256':SHA,'freshChannelSolves':528,'newSolvesPerformedByReducer':0,'eyesEstimated':len(resultRows),'sourceSummarySha256':H(si/'repaired-wholeboard-summary.json'),'sourceFinalIndexSha256':H(si/'repaired-finalcase-index.json'),'sourceReducerSha256':H(Path(__file__)),'sourceEyeMathSha256':H(Path(__file__).with_name('eye_math.py')),'analyticControls':controls,'full1psComparison':{'count':36,'maximumHeightErrorPercentFinal':maxHeight,'maximumAbsoluteWidthDifferenceUI':maxWidth,'scope':'Observed36group/corner checks ofsampling/interpolation sensitivity, not a bound on allothercases or physicalmodels.'},'comparisons':comparisons,'rows':resultRows,'receiverOrPhysicalQualification':False,'limitations':['Allneweyeopenings areapproximate LTI reductions of admitted incrementalsteps.','Finitekernelconstanttail and pergroup/corner interpolation comparisons aredeclaredassumptions, not guaranteedlongtime/receiver/PVT bounds.','No standardizedreceiver mask or protocolpass claimed; no newjitter/crosstalk/IBISbehavior invented.']}
(out/'channel-eye-reduction.json').write_text(json.dumps(receipt,separators=(',',':'),allow_nan=False)+'\n');receiptSha=H(out/'channel-eye-reduction.json')
eyedir=out/'eyes';eyedir.mkdir(exist_ok=True)
for group,m in groups.items():(eyedir/(group+'.json')).write_text(json.dumps({'nativeSha256':SHA,'cases':m},separators=(',',':'),allow_nan=False)+'\n')
for c in allcases:c['sourceSha256']=receiptSha;c['eyeRef']={'url':'data/eyes/'+c['coverageId']+'.json','sha256':H(eyedir/(c['coverageId']+'.json'))}
coverage=copy.deepcopy(bridge['coverage'])
labels={'DDR3L-address-control':'DDR3L address / control','DDR3L-clock':'DDR3L clock','DDR3L-DQ':'DDR3L data · read / write','DDR3L-DM':'DDR3L data masks','DDR3L-DQS':'DDR3L strobes · read / write','MS7210-RGB565':'RGB565 video data','MS7210-PCLK-sync':'Pixel clock / sync / DE','SD-MMC0-25MHz':'SD / MMC0 · 25 MHz','USB2-HS':'USB 2.0 HS · connector segment','GPIO-header-conditional':'GPIO header · modeled directions','UART0-115200':'UART0 · 115200 baud','carrier-level-shifter-segments':'Carrier level-shifter side segments'}
for g in coverage:
 g['label']=labels.get(g['id'],g['id']);g['source']='downloads/channel-eye-reduction.json';g['sourceSha256']=receiptSha;g['metricSemantics']='Estimated LTI opening, not receiver/protocolmargin.';g['scope']='All listed source-bound channel scenarios executed; eye openings are approximate finite-kernel LTI estimates. No device/protocol/physical pass.';g['limits']+=receipt['limitations']
 candidates=[c for c in allcases if c['coverageId']==g['id']];g['worstCaseId']=min(candidates,key=lambda c:c['metrics']['height_mV'])['id'];g['netNames']=sorted({n for c in candidates for n in c['netNames']})
(out/'si-eye-bridge.json').write_text(json.dumps({'nativeSha256':SHA,'coverage':coverage,'cases':allcases},separators=(',',':'),allow_nan=False)+'\n')
print(json.dumps({'sourceCases':len(allcases),'lazyEyeGroups':len(groups),'eyes':len(resultRows),'validatedFull1ps':len(comparisons),'maxHeightErrorPercentFinal':maxHeight,'maxWidthErrorUI':maxWidth,'reductionReceiptSha256':receiptSha,'approximationWithinInitialPreferred2PercentAnd0p01UI':maxHeight<=2 and maxWidth<=.01}))
