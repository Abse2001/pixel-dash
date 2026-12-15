#!/usr/bin/env python3
"""Create a separately named actual-MS case adapter; stock numerical helpers remain byte-identical."""
from pathlib import Path
import argparse,hashlib,ast,json,shutil,difflib
p=argparse.ArgumentParser();p.add_argument('stock',type=Path);p.add_argument('output',type=Path);a=p.parse_args();stock=a.stock/'si/ddr_si3.py';src=stock.read_text();H=lambda b:hashlib.sha256(b).hexdigest();assert H(src.encode())=='da98d729e865eba63b7d137c24b7fdaf2f91dcef81e764c2799ecbf61c4e7772';prefix,main=src.split('if __name__ == "__main__":',1)
ron=(49.104594,49.9,50.701394);ck=tuple(v*.88 for v in ron);cfg={'scope':'Actual compiled MS boot nominal settings plus explicitly conditional resistor/capacitance static sensitivities. No firmware/native change or hardware qualification.','nativeSha256':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','addrWriteRonOhm':ron,'clockRonOhm':ck,'readDramRonOhm':[40.0],'staticWriteRttOhm':[120.0,60.0],'addrCdiePf':[1.9,4.1],'clockCdiePf':[1.9,3.5],'writeCdiePf':[2.3,3.7],'readCpuCdiePf':[2.5],'stockSourceRampsPs':{'addr':250,'clock':200,'data':150},'bitCounts':{'addr':100,'clock':80,'data':120},'patterns':'Unmodified stockselection and PRBS/aggressorpatterns; allstockvictims','packagePartition':'Existing0.5pF receiverPCBnode plus1.5nH beforeCdie; primarywholeballcap minus0.5 is a declaredapproximation, not deembedding','DQSanalogWaveformCoverage':False,'DQSscope':'Stock onlyusesDQSrouteflight as DQtimingreference. CK43.912Ohm waveform cases do not implyDQSanalogcoverage.','dynamicODTtransitionModeled':False,'temperatureScope':'Ronendpoints deriveinitial1%+100ppm/60K resistorfactor only; notIOcalibration/PVT-guaranteedRon','readCpuCapPrimaryBoundEstablished':False,'numericSlowSlewGuaranteeEstablished':False}
changes=[]
def replace(old,new,count=1):
 global main
 assert main.count(old)==count,(old,main.count(old),count);main=main.replace(old,new);changes.append({'before':old,'after':new,'count':count})
replace('(34, 40, 48, 60)','ACTUAL_ADDR_RON',4)
replace('(1.5e-12, 3.0e-12)','ACTUAL_ADDR_CD')
replace('ckc = [dict(outer=o, inner=i, Rs=rs, Cdie=1.5e-12, pat=None) for (o, i), rs in itertools.product(clock_builds, (34, 40, 48))]','ckc = [dict(outer=o, inner=i, Rs=rs, Cdie=cd, pat=None) for (o, i), rs, cd in itertools.product(clock_builds, ACTUAL_CLOCK_RON, ACTUAL_CLOCK_CD)]')
replace('drives = (34, 40, 48) if mode == "write" else (34, 40)','drives = ACTUAL_ADDR_RON if mode == "write" else (40.0,)')
replace('odts = (60, 120, None) if mode == "write" else (None,)','odts = (120.0, 60.0) if mode == "write" else (None,)\n                caps = ACTUAL_WRITE_CD if mode == "write" else (2.5e-12,)')
replace('Cdie=(1.5e-12 if mode == "write" else 2.5e-12)','Cdie=cd')
replace('for (o, i), rs, rtt, p in itertools.product(builds, drives, odts, ("against", "random"))','for (o, i), rs, rtt, cd, p in itertools.product(builds, drives, odts, caps, ("against", "random"))')
replace('{rs:3d}','{rs:.9g}',2)
replace('for rs in ACTUAL_ADDR_RON)) and ckok and dqok','for rs in ACTUAL_ADDR_RON)) and ckok and dqok',0) if False else None
old='allok = any(all(verdict[(o, i, rs)] for o, i in combos) for rs in ACTUAL_ADDR_RON) and ckok and dqok';replace(old,'allok = all(verdict.values()) and ckok and all(dq_settings.values())')
replace('    NB = int(os.environ.get("NB", 100))','    NB = int(os.environ.get("NB", 100))\n    actual_case_results = []\n    print("ACTUAL_MS_CASE_CONTRACT " + json.dumps(ACTUAL_CASE_CONTRACT, sort_keys=True), flush=True)')
addrLine='key = (c["outer"], c["inner"], c["Rs"]); verdict[key] = verdict.get(key, True) and good';replace(addrLine,'actual_case_results.append(dict(phase="addr", net=net, case=c, passed=bool(good), metrics=r))\n            '+addrLine)
replace('good = okall and ov <= 0.4 and un <= 0.4; ckok = ckok and good','good = okall and ov <= 0.4 and un <= 0.4; ckok = ckok and good\n        actual_case_results.append(dict(phase="clock", net="DDR_CK/DDR_CKn", case=c, passed=bool(good), metrics=dict(late=lat*DT*1e12, ov=ov, un=un)))')
dqLine='key = (mode, c["Rs"], c["Rtt"]); w = worst.setdefault(key, dict(late=0, hi=9, lo=-9, ov=0, un=0, ok=True)); w["ok"] = w["ok"] and good';replace(dqLine,'actual_case_results.append(dict(phase=mode, net=net, case=c, passed=bool(good), metrics=r))\n                    '+dqLine)
# Changes above affect case configuration, reporting and strict conjunction only. All numerical helpers/inline per-case thresholds stay stock.
main+='\n    print("ACTUAL_MS_CASE_RESULTS " + json.dumps(dict(allRequestedStaticCasesPass=bool(allok), hardwareTested=False, DQSanalogWaveformCoverage=False, cases=actual_case_results), default=float, sort_keys=True), flush=True)\n'
constants='\nACTUAL_ADDR_RON = '+repr(ron)+'\nACTUAL_CLOCK_RON = '+repr(ck)+'\nACTUAL_ADDR_CD = (1.9e-12, 4.1e-12)\nACTUAL_CLOCK_CD = (1.9e-12, 3.5e-12)\nACTUAL_WRITE_CD = (2.3e-12, 3.7e-12)\nACTUAL_CASE_CONTRACT = '+repr(cfg)+'\n'
adapter=prefix+constants+'\nif __name__ == "__main__":'+main;ast.parse(adapter)
functions=lambda s:{n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))};before=functions(src);after=functions(adapter);assert before==after
assert not a.output.exists();(a.output/'si').mkdir(parents=True);(a.output/'ddr').mkdir()
for p in(a.stock/'si').glob('*.py'):shutil.copyfile(p,a.output/'si'/p.name)
for p in(a.stock/'ddr').glob('*.json'):shutil.copyfile(p,a.output/'ddr'/p.name)
(a.output/'si/ddr_actual_ms.py').write_text(adapter);(a.output/'case-contract.json').write_text(json.dumps(cfg,indent=2)+'\n');(a.output/'adapter.diff').write_text(''.join(difflib.unified_diff(src.splitlines(True),adapter.splitlines(True),fromfile='stock/ddr_si3.py',tofile='actual/ddr_actual_ms.py')))
r={'stockSha256':H(src.encode()),'adapterSha256':H(adapter.encode()),'stockHelpersByteIdentical':True,'helperSourceSha256':{n:H(v.encode())for n,v in before.items()},'stockThresholdMathUnchanged':True,'summaryConjunctionStricterThanStockAnySettingElection':True,'sourceChanges':changes,'caseContractSha256':H((a.output/'case-contract.json').read_bytes()),'inputHashes':{str(p.relative_to(a.output)):H(p.read_bytes())for p in(a.output/'ddr').glob('*.json')},'solverExecuted':False};(a.output/'adapter-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k]for k in('stockSha256','adapterSha256','stockHelpersByteIdentical','caseContractSha256')}))
