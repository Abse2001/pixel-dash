#!/usr/bin/env python3
"""Actual strict body units for new exact orders and existing controls; no native edits."""
import argparse,copy,gzip,hashlib,json,subprocess,sys,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('native_gzip',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();assert not a.work.exists();a.work.mkdir(parents=True);raw=gzip.decompress(a.native_gzip.read_bytes());assert hashlib.sha256(raw).hexdigest()=='e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce';n=json.loads(raw);m=a.repo/'source/pipeline/module';cases=[]
def unit_mpn(mpn):
 s=next(q for q in n if q['type']=='source_component'and q.get('manufacturer_part_number')==mpn);sid=s['source_component_id'];c=next(q for q in n if q['type']=='pcb_component'and q.get('source_component_id')==sid);cid=c['pcb_component_id'];return copy.deepcopy([q for q in n if q.get('source_component_id')==sid or q.get('pcb_component_id')==cid])
def run(name,rows,want,predicate):
 f=a.work/(name+'.json');o=a.work/(name+'-report.json');f.write_text(json.dumps(rows,separators=(',',':')));z=subprocess.run([sys.executable,str(m/'audit-native-all-bodies.py'),str(f),str(o),'--expected-native-sha256',hashlib.sha256(f.read_bytes()).hexdigest()],capture_output=True,text=True);q=json.loads(o.read_bytes());assert z.returncode==(0 if want else 1)and q['passed']==want and predicate(q),(name,z.stderr);cases.append(dict(case=name,exitCode=z.returncode,expectedResultVerified=True,reportSha256=hashlib.sha256(o.read_bytes()).hexdigest()));f.unlink()
mpns=['CL05B103KB5NNNC','TPS62913RPUR','TFM201610ALM-2R2MTAA','TNPW040231K2BEED','SN74AUP1G07DCKR','TNPU060318K5HWEA00','TNPW04021K50BEED','LT3045IDD#TRPBF','CL05C102JB5NNNC','SN74LVC1G17DBVR','TNPW0402887RBEED']
for i,mpn in enumerate(mpns):
 r=unit_mpn(mpn);run(f'{i}-actual',r,True,lambda q:q['knownBodyCount']==1 and not q['axisFailures'])
 r=unit_mpn(mpn);next(q for q in r if q['type']=='pcb_component')['rotation']+=90;run(f'{i}-wrong-axis',r,False,lambda q:bool(q['axisFailures']))
 r=unit_mpn(mpn);next(q for q in r if q['type']=='source_port'and q['pin_number']==2)['pin_number']=1;run(f'{i}-duplicate-source-pin',r,False,lambda q:bool(q['axisFailures']))
 r=unit_mpn(mpn);next(q for q in r if q['type']=='source_component')['manufacturer_part_number']=mpn+'-UNREVIEWED';run(f'{i}-unknown-suffix',r,False,lambda q:len(q['unknownBodies'])==1)
r=unit_mpn('CUSTOM_2X20AWG_HAND_SOLDER_TERMINATION');next(q for q in r if q['type']=='pcb_component')['width']=.00001;run('custom-wire-no-native-box-fallback',r,False,lambda q:len(q['unknownBodies'])==1)
for mpn in ['TNPW0402402KBETP','TNPW0402105KBETP','0402B102K500NT']:
 r=unit_mpn('TNPW040231K2BEED');next(q for q in r if q['type']=='source_component')['manufacturer_part_number']=mpn;run('old-invalid-'+mpn,r,False,lambda q:len(q['unknownBodies'])==1)
# Actual shared digest pin rejects altered manufacturer dimensions before any body result.
s=a.work/'tampered';s.mkdir()
for name in ['audit-native-all-bodies.py','native_gate_common.py','native-body-catalog.json']:shutil.copyfile(m/name,s/name)
c=json.loads((s/'native-body-catalog.json').read_bytes());c['byMpn']['TNPU060318K5HWEA00']['bodyMaxMm'][0]=.001;(s/'native-body-catalog.json').write_text(json.dumps(c));f=s/'unit.json';f.write_text(json.dumps(unit_mpn('TNPU060318K5HWEA00')));o=s/'must-not-exist.json';z=subprocess.run([sys.executable,str(s/'audit-native-all-bodies.py'),str(f),str(o),'--expected-native-sha256',hashlib.sha256(f.read_bytes()).hexdigest()],capture_output=True,text=True);assert z.returncode!=0 and'Reviewed contract digest mismatch'in z.stderr and not o.exists();cases.append(dict(case='altered-catalogue-digest',exitCode=z.returncode,expectedResultVerified=True));f.unlink()
a.receipt.write_text(json.dumps(dict(nativeSha256=hashlib.sha256(raw).hexdigest(),catalogueSha256=hashlib.sha256((m/'native-body-catalog.json').read_bytes()).hexdigest(),checkerSha256=hashlib.sha256((m/'audit-native-all-bodies.py').read_bytes()).hexdigest(),cases=cases,allExpectedResultsVerified=True,scope='Body/cardinality/unsigned axes only; no CPL/electrical/global native qualification',manufacturingApproval=False),indent=2)+'\n');print(len(cases),'strict actual cases verified')
