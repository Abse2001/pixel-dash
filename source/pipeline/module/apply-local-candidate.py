"""Apply a locally routed candidate only after all three DDR preservation checks pass."""
from pathlib import Path
import subprocess,json,hashlib,gzip
root=Path(__file__).resolve().parent
success=json.loads((root/'local-candidate-success.json').read_text())
assert success['pendingSha256']==hashlib.sha256((root/'local-carrier-pending.json').read_bytes()).hexdigest(), 'Candidate transaction is stale'
args=['python3',str(root/'check-ddr-freeze.py')]
for kind in ['plan','routes','pours']:args.extend(['--'+kind,str(root/(kind+'.json.pending-ddr-freeze'))])
subprocess.run(args,check=True)
# Retain the last applied design before replacing inputs; generated circuits are
# deliberately excluded because a rebuild may still be pending.
backup_files=['plan.json','routes.json','pours.json','plan-items.json','active-local-lines.json']
backup={name:(root/name).read_text() for name in backup_files if (root/name).exists()}
identity=hashlib.sha256(json.dumps(backup,sort_keys=True).encode()).hexdigest()
archive=root/'dist/applied-inputs';archive.mkdir(parents=True,exist_ok=True)
path=archive/(identity+'.json.gz')
if not path.exists():path.write_bytes(gzip.compress(json.dumps(backup).encode()))
for kind in ['plan','routes','pours']:
 (root/(kind+'.json')).write_bytes((root/(kind+'.json.pending-ddr-freeze')).read_bytes())
(root/'plan-items.json').write_text(json.dumps(json.loads((root/'local-carrier-pending.json').read_text())['model']))

(root/'active-local-lines.json').write_bytes((root/'local-carrier-routing.json').read_bytes())
