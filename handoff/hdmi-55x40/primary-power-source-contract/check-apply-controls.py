#!/usr/bin/env python3
"""Actual producer negatives; no positive native output is written."""
import pathlib,json,tempfile,shutil,subprocess,sys,hashlib,argparse
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('native',type=pathlib.Path);a=ap.parse_args()
with tempfile.TemporaryDirectory()as td:
 d=pathlib.Path(td)
 for name in ['apply-to-candidate.py','contract.json','source-proof.json','ownership-contract.json','source-intent.circuit.json','combined-95parts.fragment.json','eight-monitor-bindings.json']:shutil.copyfile(p/name,d/name)
 own=json.loads((d/'ownership-contract.json').read_text());own['replaceOrRetireCurrentNativeOwners'][0]['ownedRecords']=[];(d/'ownership-contract.json').write_text(json.dumps(own))
 out=d/'must-not-exist.json.gz';z=subprocess.run([sys.executable,str(d/'apply-to-candidate.py'),str(a.native),'--output',str(out)],capture_output=True,text=True);assert z.returncode!=0 and'Ownership contract hash mismatch'in z.stderr and not out.exists()
 z=subprocess.run([sys.executable,str(p/'apply-to-candidate.py'),str(a.native),'--output',str(a.native)],capture_output=True,text=True);assert z.returncode!=0 and'Refusing overwrite input'in z.stderr
cap=json.loads((p/'raw-cap-ledger.json').read_text());assert 40e-6<=cap['localFour22uSensitivityFarad']<1e-3,'Capacitance unit regression';assert cap['x7r15PercentTemperatureUpperScreenFarad']<200e-6
report=dict(producerSha256=hashlib.sha256((p/'apply-to-candidate.py').read_bytes()).hexdigest(),actualOwnershipListTamperRejectedBeforeOutput=True,actualInputOverwriteRejectedBeforeWrite=True,capacitanceFaradUnitRangeChecked=True,noNativeOutputWritten=True,manufacturingApproval=False)
(p/'apply-negative-controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
