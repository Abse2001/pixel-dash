#!/usr/bin/env python3
"""Negative controls run in an isolated copy; never alter the actual evidence."""
import json,pathlib,shutil,subprocess,sys,tempfile
here=pathlib.Path(__file__).resolve().parent;root=here.parents[2];manifest=json.loads((here/'current-evidence.json').read_text());contract=json.loads((here/'reviewed-contract.json').read_text());tests=[]
with tempfile.TemporaryDirectory(prefix='hdmi-evidence-controls-') as td:
 copyroot=pathlib.Path(td);dest=copyroot/here.relative_to(root);dest.mkdir(parents=True)
 for n in ['check-current-evidence.py','reviewed-contract.json']:shutil.copyfile(here/n,dest/n)
 for row in contract['artifacts'].values():p=copyroot/row['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/row['path'],p)
 bsp=json.loads((root/contract['artifacts']['bsp']['path']).read_text())
 for name in bsp['sourceFilesSha256']:
  source=root/'software/am3354-cm4'/name;target=copyroot/'software/am3354-cm4'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
 def run(name,data,expected_error):
  p=dest/'control-manifest.json';p.write_text(json.dumps(data));r=subprocess.run([sys.executable,str(dest/'check-current-evidence.py'),str(p)],capture_output=True,text=True);d=json.loads(r.stdout);assert r.returncode==1 and d['manufacturingApproval'] is False
  assert bool(d['artifactErrors'])==expected_error
  tests.append({'test':name,'exitCode':r.returncode,'artifactErrorsPresent':bool(d['artifactErrors']),'missingEvidenceClasses':len(d['missingRequiredEvidenceClasses']),'manufacturingApproval':False})
 run('Pinned artifacts remain blocked on nine missing external classes',manifest,False)
 stripped=json.loads(json.dumps(manifest));stripped['artifacts'].pop(next(iter(stripped['artifacts'])));run('Stripped artifact ID rejected',stripped,True)
 target=copyroot/contract['artifacts']['restoration']['path'];original=target.read_bytes();target.write_bytes(original+b'\n');run('Actual artifact byte tampering rejected',manifest,True);target.write_bytes(original)
 stripped=json.loads(json.dumps(manifest));stripped['requiredExternalEvidence']=[];run('Supplied empty requirements cannot erase hardcoded external classes',stripped,False)
 fake=dest/'fake-physical.json';fake.write_text('{}');bad=json.loads(json.dumps(manifest));bad['externalRecords']={'mounted-pclk-1.8':str(fake.relative_to(copyroot))};run('Arbitrary file existence cannot satisfy physical record schema',bad,True)
(here/'negative-controls.json').write_text(json.dumps({'allPassed':True,'tests':tests,'actualEvidenceModified':False},indent=2)+'\n');print(json.dumps(tests,indent=2))
