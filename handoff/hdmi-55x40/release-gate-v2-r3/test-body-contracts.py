#!/usr/bin/env python3
"""Actual current body checker on five retained native units and rejecting source/alias controls."""
import argparse,copy,gzip,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('native_gzip',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();assert not a.work.exists();a.work.mkdir(parents=True);b=gzip.decompress(a.native_gzip.read_bytes());assert hashlib.sha256(b).hexdigest()=='0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d';n=json.loads(b);m=a.repository/'source/pipeline/module';out=[]
def unit(name):
 s=next(q for q in n if q['type']=='source_component' and q.get('name')==name);sid=s['source_component_id'];c=next(q for q in n if q['type']=='pcb_component' and q.get('source_component_id')==sid);cid=c['pcb_component_id'];return copy.deepcopy([q for q in n if q.get('source_component_id')==sid or q.get('pcb_component_id')==cid])
def run(name,rows,expected,check):
 f=a.work/(name+'.json');report=a.work/(name+'-report.json');f.write_text(json.dumps(rows));r=subprocess.run([sys.executable,str(m/'audit-native-all-bodies.py'),str(f),str(report),'--expected-native-sha256',hashlib.sha256(f.read_bytes()).hexdigest()],capture_output=True);q=json.loads(report.read_bytes());assert r.returncode==(0 if expected else 1) and q['passed']==expected and check(q),name;out.append(dict(case=name,actualCheckerExitCode=r.returncode,expectedResultVerified=True,reportSha256=hashlib.sha256(report.read_bytes()).hexdigest()));f.unlink()
for ref in ['U_DDR','U_PMIC','R_CM4_1V8_FB1','R_CM4_1V8_FB2','R_GPIO_3V3']:run('actual-'+ref,unit(ref),True,lambda q:q['knownBodyCount']==1 and not q['axisFailures'])
r=unit('U_DDR');next(q for q in r if q['type']=='source_port' and q['pin_number']==1)['name']='T1';run('DDR-wrong-ball-name',r,False,lambda q:bool(q['axisFailures']))
r=unit('U_DDR');next(q for q in r if q['type']=='source_port' and q['pin_number']==2)['pin_number']=3;run('DDR-duplicate-ball-number',r,False,lambda q:bool(q['axisFailures']))
r=unit('U_DDR');next(q for q in r if q['type']=='pcb_component')['rotation']+=90;run('DDR-body-axes-contradict-lands',r,False,lambda q:bool(q['axisFailures']))
for ref in ['C_LS_CT','Q_CARRIER_DISCHARGE']:run('actual-unqualified-'+ref,unit(ref),False,lambda q:len(q['unknownBodies'])==1)
r=unit('U_DDR');next(q for q in r if q['type']=='source_component')['manufacturer_part_number']='MT41K512M16VRP-107 IT:P-UNREVIEWED';run('similar-unreviewed-MPN',r,False,lambda q:len(q['unknownBodies'])==1)
a.receipt.write_text(json.dumps(dict(nativeSha256=hashlib.sha256(b).hexdigest(),checkerSha256=hashlib.sha256((m/'audit-native-all-bodies.py').read_bytes()).hexdigest(),catalogueSha256=hashlib.sha256((m/'native-body-catalog.json').read_bytes()).hexdigest(),cases=out,allExpectedResultsVerified=True,scope='Body/package/source binding only, not DDR electrical or global native pass',manufacturingApproval=False),indent=2)+'\n')
