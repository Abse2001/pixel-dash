#!/usr/bin/env python3
from pathlib import Path
import json,hashlib
h=Path(__file__).resolve().parent;ours=h/'actual-interrupted32.json';theirs=Path('/workspace/hdmi-ms-dut-fixture/interrupted-forward-diagnostic.json');a=json.loads(ours.read_text());b=json.loads(theirs.read_text());assert a['manifestSha256']==b['interruptionReceiptSha256'] and a['commonPartialSupportSeconds']==b['actualCommonSupportSeconds'] and a['drive']==b['drive']and a['nativeSha256']==b['nativeSha256']and a['modelDeckSha256']==b['modelDeckSha256']
assert len(a['rows'])==len(b['spectral'])==10
errors=[];sources=[]
for r,s in zip(a['rows'],b['spectral']):
 assert r['frequencyHz']==s['frequencyHz']
 for x,y in zip(r['windows'],s['windows']):
  assert x['fraction']==y['fraction']and x['endSeconds']==y['endSeconds']
  aa=complex(*x['drivenA']);bb=complex(*y['sourceIncomingRealImag']);sources.append(dict(frequencyHz=r['frequencyHz'],fraction=x['fraction'],sourceIncidentAbsoluteComplexDifference=abs(aa-bb)))
  for port,modes in x['ports'].items():
   for mode,values in modes.items():
    for field,other in [('incoming','incomingRealImag'),('outgoing','outgoingRealImag')]:
     v=complex(*values[field]);w=complex(*y['ports'][port][mode][other]);errors.append(dict(frequencyHz=r['frequencyHz'],fraction=x['fraction'],port=port,mode=mode,wave=field,absoluteComplexDifference=abs(v-w)))
out=dict(captureStatus='INTERRUPTED',normalCompletionVerified=False,ownerSha256=hashlib.sha256(theirs.read_bytes()).hexdigest(),independentSha256=hashlib.sha256(ours.read_bytes()).hexdigest(),complexWaveComparisons=len(errors),sourceIncidentComparisons=len(sources),largestAbsoluteComplexDifference=max(e['absoluteComplexDifference']for e in errors),largestSourceIncidentAbsoluteComplexDifference=max(e['sourceIncidentAbsoluteComplexDifference']for e in sources),largestDifferences=sorted(errors,key=lambda e:e['absoluteComplexDifference'],reverse=True)[:12],scope='Independent quadrature/arithmetic agreement for the same interruptedprefix only, not physical convergence ornormalcompletion.',qualified=False)
(h/'interrupted-owner-comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
