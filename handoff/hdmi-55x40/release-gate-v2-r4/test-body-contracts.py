#!/usr/bin/env python3
"""Actual body checker on three exact held source units and source/axis/alias mutations."""
import argparse,copy,gzip,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('native_gzip',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();assert not a.work.exists();a.work.mkdir(parents=True);b=gzip.decompress(a.native_gzip.read_bytes());assert hashlib.sha256(b).hexdigest()=='159e3e53524a98406107c306c79804f008a31b5db4138a5ced94250ebb0528d7';n=json.loads(b);m=a.repository/'source/pipeline/module';out=[]
def unit(name):
 s=next(q for q in n if q['type']=='source_component' and q.get('name')==name);sid=s['source_component_id'];c=next(q for q in n if q['type']=='pcb_component' and q.get('source_component_id')==sid);cid=c['pcb_component_id'];return copy.deepcopy([q for q in n if q.get('source_component_id')==sid or q.get('pcb_component_id')==cid])
def run(name,rows,expected,check):
 f=a.work/(name+'.json');report=a.work/(name+'-report.json');f.write_text(json.dumps(rows));r=subprocess.run([sys.executable,str(m/'audit-native-all-bodies.py'),str(f),str(report),'--expected-native-sha256',hashlib.sha256(f.read_bytes()).hexdigest()],capture_output=True);q=json.loads(report.read_bytes());assert r.returncode==(0 if expected else 1) and q['passed']==expected and check(q),(name,r.stderr);out.append(dict(case=name,actualCheckerExitCode=r.returncode,expectedResultVerified=True,reportSha256=hashlib.sha256(report.read_bytes()).hexdigest()));f.unlink()
for ref in ['R_ADV_REXT','C_LS_CT','U_CPU_COLD']:
 run('actual-'+ref,unit(ref),True,lambda q:q['knownBodyCount']==1 and not q['axisFailures'])
 r=unit(ref);next(q for q in r if q['type']=='pcb_component')['rotation']+=90;run('wrong-axis-'+ref,r,False,lambda q:bool(q['axisFailures']))
 r=unit(ref);next(q for q in r if q['type']=='source_port' and q['pin_number']==2)['pin_number']=1;run('duplicate-pin-'+ref,r,False,lambda q:bool(q['axisFailures']))
for ref,mpn in [('C_LS_CT','0402B102K500NT'),('R_ADV_REXT','TNPW0402887RBEED-UNREVIEWED'),('U_CPU_COLD','SN74LVC1G17DBVR-UNREVIEWED')]:
 r=unit(ref);next(q for q in r if q['type']=='source_component')['manufacturer_part_number']=mpn;run('unsupported-order-'+ref,r,False,lambda q:len(q['unknownBodies'])==1)
a.receipt.write_text(json.dumps(dict(nativeSha256=hashlib.sha256(b).hexdigest(),checkerSha256=hashlib.sha256((m/'audit-native-all-bodies.py').read_bytes()).hexdigest(),catalogueSha256=hashlib.sha256((m/'native-body-catalog.json').read_bytes()).hexdigest(),cases=out,allExpectedResultsVerified=True,scope='Exact body/source-axis units only; not functional, CPL, electrical or global native pass',manufacturingApproval=False),indent=2)+'\n')
