#!/usr/bin/env python3
"""Original-MS six-package unit controls; no common native or copper writes."""
import argparse,copy,gzip,hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('native',type=Path);p.add_argument('work',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args();assert not a.work.exists();a.work.mkdir(parents=True);raw=a.native.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw;sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(raw)=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8';n=json.loads(raw);m=a.repository/'source/pipeline/module';ops=json.loads((a.repository/'handoff/hdmi-55x40/original-ms-six-identities/guarded-source-operations.json').read_bytes());results=[]
def unit(ref,corrected=True):
 s=next(q for q in n if q['type']=='source_component'and q.get('name')==ref);sid=s['source_component_id'];c=next(q for q in n if q['type']=='pcb_component'and q.get('source_component_id')==sid);cid=c['pcb_component_id'];r=copy.deepcopy([q for q in n if q.get('source_component_id')==sid or q.get('pcb_component_id')==cid])
 if corrected:
  op=next((q for q in ops['operations']if q['reference']==ref),None)
  if op:
   source=next(q for q in r if q['type']=='source_component');assert source==op['before'];source.clear();source.update(op['after'])
 return r
def run(name,rows,want,predicate):
 f=a.work/(name+'.json');o=a.work/(name+'-report.json');f.write_text(json.dumps(rows,separators=(',',':')));z=subprocess.run([sys.executable,str(m/'audit-native-all-bodies.py'),str(f),str(o),'--expected-native-sha256',sha(f.read_bytes())],capture_output=True,text=True,timeout=30);q=json.loads(o.read_bytes());assert z.returncode==(0 if want else 1)and q['passed']==want and predicate(q),(name,z.stderr);results.append({'case':name,'expectedResultVerified':True,'exitCode':z.returncode,'reportSha256':sha(o.read_bytes())});f.unlink();return q
refs=['C_LS_CT','R_CM4_3V3_FB1','R_CM4_3V3_FB2','U_CARRIER_I2C','Q_CARRIER_DISCHARGE','U_EXTRST']
for ref in refs:
 run(ref+'-reviewed',unit(ref),True,lambda q:q['knownBodyCount']==1 and not q['axisFailures']and not q['sourceIdentityFailures']and(len(q['conditionalPackageEnvelopeContracts'])==1 if ref=='U_CARRIER_I2C'else not q['conditionalPackageEnvelopeContracts']))
 r=unit(ref);next(q for q in r if q['type']=='pcb_component')['rotation']+=90;run(ref+'-wrong-axis',r,False,lambda q:bool(q['axisFailures']))
 r=unit(ref);next(q for q in r if q['type']=='source_port'and q['pin_number']==2)['pin_number']=1;run(ref+'-duplicate-pin',r,False,lambda q:bool(q['axisFailures']))
 r=unit(ref);next(q for q in r if q['type']=='source_component')['manufacturer_part_number']+='-UNREVIEWED';next(q for q in r if q['type']=='pcb_component')['width']=1e-7;run(ref+'-unknown-suffix-tiny-native-box',r,False,lambda q:len(q['unknownBodies'])==1)
for ref in refs[:3]:
 r=unit(ref);s=next(q for q in r if q['type']=='source_component');s['capacitance'if ref=='C_LS_CT'else'resistance']*=2;run(ref+'-wrong-source-value',r,False,lambda q:bool(q['sourceIdentityFailures']))
for ref in refs[-2:]:run(ref+'-legacy-TP-not-aliased',unit(ref,False),False,lambda q:len(q['unknownBodies'])==1)
r=unit('U_CARRIER_I2C');next(q for q in r if q['type']=='pcb_component')['incomingInspectionQualified']=True;q=run('native-cannot-grant-inspection',r,True,lambda q:q['conditionalPackageEnvelopeContracts'][0]['incomingInspectionQualified']is False and q['heightAndAssemblyProcessQualified']is False)
for label,mutator in [('shrink-catalogue',None),('waive-incoming',lambda c:c.update(incomingInspectionRequired=False)),('claim-universal-resin',lambda c:c.update(manufacturerUniversalBodyMaximumClaim=True)),('forge-lot-inspection',lambda c:c['inspectionAcceptance'].update(actualLotInspectionRecorded=True))]:
 stage=a.work/label;stage.mkdir();
 for name in ['audit-native-all-bodies.py','native_gate_common.py','native-body-catalog.json','native-package-envelope-contracts.json']:shutil.copy2(m/name,stage/name)
 if mutator:
  p=stage/'native-package-envelope-contracts.json';d=json.loads(p.read_bytes());mutator(next(iter(d['contracts'].values())));p.write_text(json.dumps(d));common=stage/'native_gate_common.py';common.write_text(re.sub(r"PACKAGE_ENVELOPE_CONTRACTS_SHA256='[a-f0-9]+'","PACKAGE_ENVELOPE_CONTRACTS_SHA256='"+sha(p.read_bytes())+"'",common.read_text()))
 else:
  p=stage/'native-body-catalog.json';d=json.loads(p.read_bytes());d['byMpn']['TCA9517DR']['bodyMaxMm']=[.001,.001];p.write_text(json.dumps(d))
 f=stage/'unit.json';f.write_text(json.dumps(unit('U_CARRIER_I2C')));o=stage/'must-not-exist.json';z=subprocess.run([sys.executable,str(stage/'audit-native-all-bodies.py'),str(f),str(o),'--expected-native-sha256',sha(f.read_bytes())],capture_output=True,text=True);assert z.returncode and not o.exists()and('contract'in z.stderr.lower()or'inspection'in z.stderr.lower()),label;results.append({'case':label,'expectedResultVerified':True,'exitCode':z.returncode,'scope':'Semantic-mutant common changes only the test contract digest, not validation logic'if mutator else'Actual pinned digest rejects'});f.unlink()
a.receipt.write_text(json.dumps({'basisNativeSha256':sha(raw),'catalogueSha256':sha((m/'native-body-catalog.json').read_bytes()),'checkerSha256':sha((m/'audit-native-all-bodies.py').read_bytes()),'sharedSha256':sha((m/'native_gate_common.py').read_bytes()),'packageContractSha256':sha((m/'native-package-envelope-contracts.json').read_bytes()),'cases':results,'allExpectedResultsVerified':True,'scope':'Package/body/cardinality/value/conditional process guards; corrected orders are source-only units, no common-native adoption','manufacturingApproval':False},indent=2)+'\n');print(len(results),'actual original-package cases verified')
