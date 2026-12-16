"""Summarize all completed-window comparisons without claiming low-frequency convergence."""
import argparse,json,pathlib,hashlib,math
p=argparse.ArgumentParser();p.add_argument('run',type=pathlib.Path);a=p.parse_args();q=a.run/'common-forward-reduction.json';r=json.loads(q.read_bytes());lo,hi=r['commonCapturedWindowSeconds'];out=[]
for row in r['rows']:
 f=row['frequencyHz'];w=row['windows'];comparisons=[]
 for left,right in [(0,1),(1,2),(0,2)]:
  values=[]
  for port,modes in w[right]['ports'].items():
   for mode in modes:
    x=complex(*modes[mode]['outgoingOverDrivenA_realImag']);y=complex(*w[left]['ports'][port][mode]['outgoingOverDrivenA_realImag']);values.append({'port':port,'mode':mode,'absoluteComplexDifference':abs(x-y),'relativeIfResponseAbove1eMinus6':abs(x-y)/abs(x) if abs(x)>1e-6 else None})
  comparisons.append({'fromFraction':w[left]['fraction'],'toFraction':w[right]['fraction'],'responses':values,'maxAbsoluteDifference':max(v['absoluteComplexDifference'] for v in values)})
 out.append({'frequencyHz':f,'observedCyclesInFullCommonWindow':f*(hi-lo),'inverseCommonWindowHz':1/(hi-lo),'fewerThanOneObservedCycle':bool(f>0 and f*(hi-lo)<1),'finiteDCIntegralNotStatic':f==0,'comparisons':comparisons})
result={'inputReductionSha256':hashlib.sha256(q.read_bytes()).hexdigest(),'commonSupportSeconds':[lo,hi],'scope':'All 80/90/100 percent finite-window outgoing-wave comparisons. Cycle counts and inverse-window values are descriptive only, with no minimum-cycle acceptance gate. A bounded, settled broadband impulse and adequate input Fourier amplitude can establish low-frequency transfer without capturing a full sinusoidal cycle; actual source/response tails and window differences determine accuracy. Direct evaluation does not imply independent tone resolution. Window differences are numerical diagnostics, not compliance limits. No AIR errorbox applied.','rows':out,'qualified':False};(a.run/'window-support-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'commonDurationSeconds':hi-lo,'inverseCommonWindowHz':1/(hi-lo),'frequencyRows':len(out),'maximumAbsoluteWindowChange':max(c['maxAbsoluteDifference'] for r in out for c in r['comparisons'])},indent=2))
