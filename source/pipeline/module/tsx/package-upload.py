"""Package an exact layout for the registry's per-request upload size limit.

The build-required compressed fragments restore the validated circuit JSON
byte-for-byte. No layout operation, router, or pour solver is invoked.
"""
from pathlib import Path
import argparse,base64,gzip,hashlib,json
R=Path(__file__).resolve().parents[4]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('destination',type=Path)
p.add_argument('--version',default='0.8.4')
p.add_argument('--hdmi',action='store_true',help='HDMI board: use the fab-hdmi release evidence')
a=p.parse_args();dest=a.destination.resolve()
if dest.exists() and any(dest.iterdir()):raise SystemExit('Destination must be empty')
source=R/'index.circuit.json';raw=source.read_bytes();digest=hashlib.sha256(raw).hexdigest()
FAB=R/('fab-hdmi' if a.hdmi else 'fab')
proof=json.loads((FAB/'verification/publication-manifest.json').read_text())
assert proof['passed'] and proof['circuitSha256']==digest
assert json.loads((FAB/'verification'/('order-readiness-hdmi.json' if a.hdmi else 'order-readiness.json')).read_text())['passed']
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
const output = process.argv.includes("--compact-output") ? "/dist/index/circuit.json" : "/index.circuit.json"
await Bun.write(import.meta.dir + output, raw)
console.log("Restored validated layout without modifying any record")
''')
runtime=dest/'assemble-layout.ts'
runtime.write_text(runtime.read_text()+'\nif (process.argv.includes("--compact-output")) await Bun.write(import.meta.dir + "/dist/index.html", '+'"<html>\\n    <head>\\n      <link rel=\\"icon\\" type=\\"image/png\\" href=\\"https://github.com/tscircuit.png\\">\\n      <meta charset=\\"UTF-8\\" />\\n      <title>@tsci/abse.am3354-ddr3-module</title>\\n      <meta name=\\"viewport\\" content=\\"width=device-width, initial-scale=1.0\\">\\n    </head>\\n    <body>\\n      <script>\\n        window.TSCIRCUIT_USE_RUNFRAME_FOR_CLI = false;\\n        window.TSCIRCUIT_RUNFRAME_STATIC_FILE_LIST = [{\\"filePath\\":\\"index.circuit.json\\",\\"fileStaticAssetUrl\\":\\"./index/circuit.json\\"}];\\n        window.TSCIRCUIT_PACKAGE_NAME = \\"@tsci/abse.am3354-ddr3-module\\";\\n      </script>\\n      <script src=\\"https://cdn.tailwindcss.com\\"></script>\\n      <div id=\\"root\\">\\n  <div id=\\"loader\\" class=\\"loading-overlay\\">\\n    <div class=\\"loading-container\\">\\n      <div class=\\"loading\\">\\n        <div class=\\"loading-bar\\"></div>\\n      </div>\\n    </div>\\n  </div>\\n  \\n  <style>\\n    .loading-overlay {\\n      position: fixed;\\n      top: 0;\\n      left: 0;\\n      width: 100%;\\n      height: 100%;\\n      background: #fff;\\n      display: flex;\\n      justify-content: center;\\n      align-items: center;\\n    }\\n  \\n    .loading-container {\\n      display: flex;\\n      flex-direction: column;\\n      align-items: center;\\n      gap: 1em;\\n    }\\n  \\n    .loading {\\n      background-color: lightgrey;\\n      height: 2px;\\n      overflow: hidden;\\n      position: relative;\\n      width: 12em;\\n      border-radius: 2px;\\n    }\\n  \\n    .loading-bar {\\n      animation: side2side 2s ease-in-out infinite;\\n      background-color: dodgerblue;\\n      height: 100%;\\n      position: absolute;\\n      width: 45%;\\n    }\\n  \\n    @keyframes side2side {\\n      0%,\\n      100% {\\n        transform: translateX(-50%);\\n      }\\n      50% {\\n        transform: translateX(150%);\\n      }\\n    }\\n  </style>\\n</div>\\n      <script>\\n      globalThis.process = { env: { NODE_ENV: \\"production\\" } }\\n      </script>\\n      <script type=\\"module\\" src=\\"https://cdn.jsdelivr.net/npm/tscircuit@0.0.3313/dist/browser.min.js\\"></script>\\n    </body>\\n  </html>"'+')\n')
exports = {"dist/index.js": 'import circuitJson from "./index/circuit.json" with { type: "json" }; export default circuitJson;\n', "dist/index.cjs": 'module.exports = require("./index/circuit.json");\n'}
runtime.write_text(runtime.read_text()+'\nif (process.argv.includes("--compact-output")) for (const [path, content] of Object.entries('+json.dumps(exports)+')) await Bun.write(import.meta.dir + "/" + path, content)\n')
runtime.write_text(runtime.read_text()+'\n// This is a display SVG in pixel coordinates, never fabrication or circuit data.\n// Four decimal places limit the preview-only rounding to 0.00005 pixel.\nif (process.argv.includes("--compact-output")) {\n const preview = Bun.file(import.meta.dir + "/dist/index/pcb.svg")\n if (!await preview.exists()) throw Error("PCB preview was not generated")\n const svg = await preview.text()\n const compact = svg.replace(/\\b(d|points|transform|x|y|x1|y1|x2|y2|cx|cy|r|rx|ry|width|height|stroke-width)="([^"]*)"/g,\n  (_, name, value) => name + \'="\' + value.replace(/-?\\d+\\.\\d{5,}(?:[eE][+-]?\\d+)?/g, n => Number(n).toFixed(4).replace(/\\.?0+$/, "")) + \'"\')\n await Bun.write(preview, compact)\n}\n')
(dest/'package.json').write_text(json.dumps({'name':'@tsci/abse.am3354-ddr3-module','version':a.version,'private':True,'description':'Validated 1 mm AM3354 CM4 layout with manual 1.8/3.3 V GPIO selection and isolated device-only USB'+('; MS7210 HDMI output' if a.hdmi else '')+'; lossless build transport'},indent=2)+'\n')
(dest/'tscircuit.config.json').write_text(json.dumps({'mainEntrypoint':'index.circuit.json','alwaysUseLatestTscircuitOnCloud':False,'buildCommand':'bun assemble-layout.ts && tsci build index.circuit.json --pcb-only && bun assemble-layout.ts --compact-output','ignoredFiles':['index.circuit.json','dist/**','node_modules/**','bun.lock','bun.lockb','tsconfig.json']},indent=2)+'\n')
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
paths=sorted(dest.iterdir());assert len(paths)==len(files)+4
assert all(path.stat().st_size<2_100_000 for path in paths)
report=dict(passed=True,transport='lossless gzip/base64 fragments, SHA256 verified before build',sourceCircuitSha256=digest,nativeCircuitSha256=proof['nativeSha256'],packagerSha256=sha(Path(__file__)),filesSha256={path.name:sha(path) for path in paths})
dest.with_name(dest.name+'-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
print('Packaged',len(paths),'build inputs; no Gerbers, reports, dependencies or generated output')
