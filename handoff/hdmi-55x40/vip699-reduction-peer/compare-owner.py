#!/usr/bin/env python3
"""Compare independent completed32 output with SI reduction; no acceptance threshold."""
from pathlib import Path
import argparse,json,hashlib
p=argparse.ArgumentParser();p.add_argument('independent',type=Path);p.add_argument('owner',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();own=json.loads(a.independent.read_text());si=json.loads(a.owner.read_text());assert own['nativeSha256']==si['nativeSha256']and own['drive']==si['drive']and own['commonSupportSeconds']==si['commonCapturedWindowSeconds']
assert len(own['rows'])==len(si['rows'])==10
errors=[];source=[]
for x,y in zip(own['rows'],si['rows']):
 assert x['frequencyHz']==y['frequencyHz']and len(x['windows'])==len(y['windows'])==3
 for xx,yy in zip(x['windows'],y['windows']):
  assert xx['fraction']==yy['fraction']and xx['endSeconds']==yy['endSeconds']
  source.append(dict(frequencyHz=x['frequencyHz'],fraction=xx['fraction'],absoluteIntegralMagnitudeDifference=abs(xx['drivenAAbs']-yy['drivenAAbsolute'])))
  assert set(xx['ports'])==set(yy['ports'])
  for port in xx['ports']:
   for mode in ['d','c']:
    for ours,theirs in [('incoming','incomingOverDrivenA_realImag'),('outgoing','outgoingOverDrivenA_realImag')]:
     v=complex(*xx['ports'][port][mode][ours]);w=complex(*yy['ports'][port][mode][theirs]);errors.append(dict(frequencyHz=x['frequencyHz'],fraction=xx['fraction'],port=port,mode=mode,wave=ours,absoluteComplexDifference=abs(v-w),responseMagnitude=abs(w),relativeDifference=abs(v-w)/abs(w)if abs(w)else None))
out=dict(independentSha256=hashlib.sha256(a.independent.read_bytes()).hexdigest(),ownerSha256=hashlib.sha256(a.owner.read_bytes()).hexdigest(),complexResponsesCompared=len(errors),sourceAmplitudeCasesCompared=len(source),largestAbsoluteComplexDifference=max(e['absoluteComplexDifference']for e in errors),largestSourceIntegralMagnitudeDifference=max(e['absoluteIntegralMagnitudeDifference']for e in source),largestDifferences=sorted(errors,key=lambda e:e['absoluteComplexDifference'],reverse=True)[:20],sourceIntegralDifferences=source,scope='Independent quadrature/normalization arithmetic comparison of same completed raw capture only. No numerical discrepancy threshold is a physical convergence, source-floor or HDMI acceptance gate.',qualified=False)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k]for k in ['complexResponsesCompared','largestAbsoluteComplexDifference','largestSourceIntegralMagnitudeDifference']}))
