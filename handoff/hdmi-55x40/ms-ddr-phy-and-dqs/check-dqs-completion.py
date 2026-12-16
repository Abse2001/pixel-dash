#!/usr/bin/env python3
import gzip,hashlib,json,itertools,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('packet',type=Path);a=p.parse_args();d=a.packet
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(d/'source/dqs_actual_ms.py')=='bc4a6e4c223cec65ce668f77f56a48ebb1752c36b8073c03d0df713c35678416'
assert H(d/'case-contract.json')=='039b1366508540cac9110f92d32ab1467fd9d6c68bed55e210fd371329e9c00a'
text=gzip.decompress((d/'solver.log.gz').read_bytes()).decode();header=[x for x in text.splitlines()if x.startswith('DQS_CASE_CONTRACT ')];tail=[x for x in text.splitlines()if x.startswith('DQS_CASE_RESULTS ')];assert len(header)==len(tail)==1
c=json.loads(header[0].split(' ',1)[1]);stored=json.loads((d/'case-contract.json').read_text());assert c==stored and c['legs']==['DDR_DQS0','DDR_DQSn0','DDR_DQS1','DDR_DQSn1']and c['periodicBits']==80 and c['evaluatedHalfPeriods']==[20,78]and c['writeRonOhm']==[43.21204272,43.912,44.61722672]and c['readRonOhm']==40.0 and c['writeCdiePf']==[2.3,3.7]and c['readCpuCdiePf']==2.5 and c['writeStaticRttOhm']==[120.0,60.0]and c['sourceRampsPs']=={'write':200,'read':150}and c['differentialThresholdV']==.32
r=json.loads(tail[0].split(' ',1)[1]);rows=r['cases'];assert len(rows)==52 and all(type(q['passed'])is bool for q in rows)
key=lambda q:(q['templateLeg'],q['mode'],q['case']['Rs'],q['case']['Cdie'],q['case']['Rtt']);want=[]
for n in('DDR_DQS0','DDR_DQSn0','DDR_DQS1','DDR_DQSn1'):
 want += [(n,'write',rs,cd,rtt)for rs,cd,rtt in itertools.product((43.21204272,43.912,44.61722672),(2.3e-12,3.7e-12),(120.0,60.0))];want.append((n,'read',40.0,2.5e-12,None))
assert len(set(key(q)for q in rows))==52 and set(key(q)for q in rows)==set(want)
s=json.loads((d/'run-status.json').read_text());assert s['logSha256']==hashlib.sha256(text.encode()).hexdigest();assert s['state']=='completed'and s['exitCode']==0 and s['coverageValidated']and s['threads']==1 and s['scriptSha256']==H(d/'source/dqs_actual_ms.py')and s['caseCount']==52
assert r['allRequestedPeriodicCasesPass']==s['analyticalAllRequestedPeriodicCasesPass']==all(q['passed']for q in rows)
assert not r['pairedSetupHoldQualified']and not r['hardwareTested']and not r['sourcePhaseBound'];print(json.dumps({'completedCoverageValidated':True,'cases':52,'allRequestedPeriodicCasesPass':r['allRequestedPeriodicCasesPass'],'pairedSetupHoldQualified':False,'hardwareTested':False}))
