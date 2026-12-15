#!/usr/bin/env python3
"""Validate full case coverage and verdicts, independently of process exit code."""
import argparse,json,re,itertools,hashlib,collections
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('actual',type=Path);p.add_argument('stock',type=Path);a=p.parse_args();c=json.loads((a.actual/'case-contract.json').read_text());text=(a.actual/'solver.log').read_text();stock=(a.stock/'solver.log').read_text();lines=[x for x in text.splitlines()if x.startswith('ACTUAL_MS_CASE_RESULTS ')];assert len(lines)==1,'Missing/duplicate completion marker';r=json.loads(lines[0].split(' ',1)[1]);cases=r['cases'];assert cases and all(type(q['passed'])is bool for q in cases)
addr=list(dict.fromkeys(re.findall(r'^(DDR_\w+): top ',stock,re.M)));dq=list(dict.fromkeys(re.findall(r'^byte [01] (DDR_\w+): top ',stock,re.M)));assert addr and dq
key=lambda q:(q['phase'],q['net'],q['case']['outer'],q['case']['inner'],q['case']['Rs'],q['case']['Cdie'],q['case'].get('Rtt'),q['case']['pat'])
expected=[]
for n,rs,cd,pat in itertools.product(addr,c['addrWriteRonOhm'],c['addrCdiePf'],('against','with','random')):expected.append(('addr',n,'3313','JLC06101H-3313',rs,cd*1e-12,None,pat))
for rs,cd in itertools.product(c['clockRonOhm'],c['clockCdiePf']):expected.append(('clock','DDR_CK/DDR_CKn','3313','JLC06101H-3313',rs,cd*1e-12,None,None))
for n,rs,cd,rtt,pat in itertools.product(dq,c['addrWriteRonOhm'],c['writeCdiePf'],c['staticWriteRttOhm'],('against','random')):expected.append(('write',n,'3313','JLC06101H-3313',rs,cd*1e-12,rtt,pat))
for n,pat in itertools.product(dq,('against','random')):expected.append(('read',n,'3313','JLC06101H-3313',40.0,2.5e-12,None,pat))
# Unit conversion may differ below1e-27F; normalize only that representation noise.
canon=lambda k:k[:5]+(round(k[5],24),)+k[6:]
actual=collections.Counter(canon(key(q))for q in cases);wanted=collections.Counter(canon(q)for q in expected);assert actual==wanted,dict(missing=list((wanted-actual).elements()),extra=list((actual-wanted).elements()))
allpass=all(q['passed']for q in cases);verdict=re.findall(r'^RESULT: (PASS|FAIL) -',text,re.M);assert len(verdict)==1 and (verdict[0]=='PASS')==allpass==r['allRequestedStaticCasesPass'];status=json.loads((a.actual/'run-status.json').read_text());assert status['state']=='completed'and status['exitCode']==0;assert status['analyticalAllRequestedStaticCasesPass']==allpass and status['evaluatedCases']==len(cases)
nominal=[q for q in cases if(q['phase']=='addr'and q['case']['Rs']==49.9)or(q['phase']=='clock'and abs(q['case']['Rs']-43.912)<1e-12)or(q['phase']=='write'and q['case']['Rs']==49.9 and q['case']['Rtt']==120.0)or q['phase']=='read'];assert nominal
out={'completedCoverageValidated':True,'allRequestedStaticCasesPass':allpass,'nominalActiveDynamicWriteSettingsAllCapsPass':all(q['passed']for q in nominal),'phaseCounts':dict(collections.Counter(q['phase']for q in cases)),'failedCases':sum(not q['passed']for q in cases),'stockSelectedAddressVictims':addr,'stockSelectedDataVictims':dq,'caseCount':len(cases),'processExitCode':status['exitCode'],'resultText':verdict[0],'scope':'Full requested static analytical coverage only. Not all50net transients, DQSanalog, calibratedPVT/dynamicODT or physical qualification.','hardwareTested':False,'DQSanalogWaveformCoverage':False,'inputSha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in(a.actual/'solver.log',a.stock/'solver.log',a.actual/'case-contract.json')}};print(json.dumps(out,indent=2))
