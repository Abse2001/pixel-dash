"""Run the actual scoped DDR source/native-reference check on final MS4f.

This checks the approved DDR source and eighteen ledger records. It is not a
fresh electrical simulation, a pass for the inherited broad-box freeze, or a
physical boot/memory stress result.
"""
import argparse,gzip,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('module',type=Path);p.add_argument('output',type=Path);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();b=a.native.read_bytes();raw=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
d=a.module/'ddr';names=['check-reference-revision.py','reference-revision.json','frozen-layout.json','ddr-cpu-ram.routed.json'];pins={n:H((d/n).read_bytes())for n in names};ledger=json.loads((d/'reference-revision.json').read_bytes());assert len(ledger['nativeChanges'])==18
command=[sys.executable,str(d/'check-reference-revision.py'),'--candidate',str(a.native.resolve())];z=subprocess.run(command,capture_output=True,text=True);assert z.returncode==0,z.stdout+z.stderr;assert z.stdout.strip()=='PASS DDR revision source and native delta hashes'
assert pins=={n:H((d/n).read_bytes())for n in names}
out=dict(scope=__doc__,nativeSha256=H(raw),actualCommand=command,exitCode=z.returncode,stdout=z.stdout.strip(),inputSha256=pins,approvedNativeRecordsChecked=len(ledger['nativeChanges']),referenceCheckPassed=True,freshElectricalSimulationRun=False,legacyRenderedFreezePassed=False,hardwareBootOrDdrStressPassed=False,manufacturingApproval=False)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
