"""Package an exact layout for the registry's per-request upload size limit.

The build-required compressed fragments restore the validated circuit JSON
byte-for-byte. No layout operation, router, or pour solver is invoked.
"""
from pathlib import Path
import argparse,base64,gzip,hashlib,json
R=Path(__file__).resolve().parents[4]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('destination',type=Path)
p.add_argument('--version',default='0.8.1')
a=p.parse_args();dest=a.destination.resolve()
if dest.exists() and any(dest.iterdir()):raise SystemExit('Destination must be empty')
source=R/'index.circuit.json';raw=source.read_bytes();digest=hashlib.sha256(raw).hexdigest()
proof=json.loads((R/'fab/verification/publication-manifest.json').read_text())
assert proof['passed'] and proof['circuitSha256']==digest
assert json.loads((R/'fab/verification/order-readiness.json').read_text())['passed']
dest.mkdir(parents=True,exist_ok=True)
packed=base64.b64encode(gzip.compress(raw,mtime=0)).decode();files=[]
for i,start in enumerate(range(0,len(packed),2_000_000)):
 name=f'layout-{i:02}.json';(dest/name).write_text(json.dumps(packed[start:start+2_000_000]));files.append(name)
(dest/'layout-manifest.json').write_text(json.dumps({'chunks':files,'sha256':digest}))
(dest/'assemble-layout.ts').write_text('''import { createHash } from "node:crypto"
import manifest from "./layout-manifest.json"
const chunks = await Promise.all(manifest.chunks.map(name => Bun.file(import.meta.dir + "/" + name).json()))
const raw = Bun.gunzipSync(Buffer.from(chunks.join(""), "base64"))
if (createHash("sha256").update(raw).digest("hex") !== manifest.sha256) throw Error("Layout checksum mismatch")
await Bun.write(import.meta.dir + "/index.circuit.json", raw)
console.log("Restored validated layout without modifying any record")
''')
(dest/'package.json').write_text(json.dumps({'name':'@tsci/abse.am3354-ddr3-module','version':a.version,'private':True,'description':'Validated 1 mm AM3354 CM4 layout with manual 1.8/3.3 V GPIO selection; lossless build transport'},indent=2)+'\n')
(dest/'tscircuit.config.json').write_text(json.dumps({'mainEntrypoint':'index.circuit.json','alwaysUseLatestTscircuitOnCloud':False,'buildCommand':'bun assemble-layout.ts && tsci build index.circuit.json --site --preview-images --use-cdn-javascript','ignoredFiles':['index.circuit.json','dist/**','node_modules/**','bun.lock','bun.lockb','tsconfig.json']},indent=2)+'\n')
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
paths=sorted(dest.iterdir());assert len(paths)==len(files)+4
assert all(path.stat().st_size<2_100_000 for path in paths)
report=dict(passed=True,transport='lossless gzip/base64 fragments, SHA256 verified before build',sourceCircuitSha256=digest,nativeCircuitSha256=proof['nativeSha256'],packagerSha256=sha(Path(__file__)),filesSha256={path.name:sha(path) for path in paths})
dest.with_name(dest.name+'-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
print('Packaged',len(paths),'build inputs; no Gerbers, reports, dependencies or generated output')
