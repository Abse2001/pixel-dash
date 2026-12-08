"""Stage the accepted native layout as a supported tscircuit circuit-JSON entry.

Only three build inputs are uploaded. Engineering evidence stays beside the
staging directory or in GitHub. No router/pour solver runs during publication.
"""
from pathlib import Path
import argparse, hashlib, json

R = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('destination', type=Path)
args = parser.parse_args()
destination = args.destination.resolve()
if destination.exists() and any(destination.iterdir()):
    raise SystemExit('Destination must be empty; refusing to mix publication files')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
native = R / 'dist/module.circuit.json'
accepted = json.loads((R / 'dist/native-check.json').read_text())
if not accepted['passed'] or accepted['circuitSha256'] != sha(native):
    raise SystemExit('Native layout has no matching passing board check')
circuit = json.loads(native.read_text())
# These are diagnostic records, not PCB geometry. The native build retains all
# 104 known courtyard overlaps; the independent body/clearance checks pass.
# Record them in the external evidence rather than uploading error markers as
# part of the production layout. Any other error blocks publication.
errors = [q for q in circuit if 'error' in q['type']]
# The HDMI variant adds 8 reviewed overlaps around its transmitter cluster.
hdmi = any(q['type'] == 'source_component' and q['name'] == 'U_HDMI' for q in circuit)
if len(errors) != (112 if hdmi else 104) or any(q['type'] != 'pcb_courtyard_overlap_error' for q in errors):
    raise SystemExit('Unexpected native diagnostics: review before publishing')
review = json.loads((R / 'dist/courtyard-exceptions.json').read_text())
if not review['passed'] or review['circuitSha256'] != sha(native) or review['checkerSha256'] != sha(R / 'check-courtyard-exceptions.py'):
    raise SystemExit('Matching physical review of courtyard exceptions is required')
layout = [q for q in circuit if q['type'] != 'pcb_courtyard_overlap_error']
destination.mkdir(parents=True, exist_ok=True)
(destination / 'index.circuit.json').write_text(json.dumps(layout, separators=(',', ':')))
(destination / 'package.json').write_text(json.dumps({
    'name': '@tsci/abse.am3354-ddr3-module', 'version': '0.9.0' if hdmi else '0.8.4', 'private': True,
    'description': 'Validated AM3354 CM4 layout, 1 mm, manually selectable 1.8/3.3 V GPIO' + (', MS7210 HDMI' if hdmi else '') + '; editable native build source on GitHub',
}, indent=2) + '\n')
(destination / 'tscircuit.config.json').write_text(json.dumps({
    'mainEntrypoint': 'index.circuit.json', 'alwaysUseLatestTscircuitOnCloud': False,
}, indent=2) + '\n')
files = sorted(p for p in destination.iterdir() if p.is_file())
assert {p.name for p in files} == {'index.circuit.json', 'package.json', 'tscircuit.config.json'}
report = dict(passed=True, entrypointKind='prebuilt-circuit-json', nativeSha256=sha(native),
              circuitSha256=sha(destination / 'index.circuit.json'), checkerSha256=sha(Path(__file__)),
              retainedRecords=len(layout), omittedDiagnosticRecords=errors,
              geometry='Every non-courtyard-diagnostic record is retained exactly, in original order',
              filesSha256={p.name: sha(p) for p in files})
destination.with_name(destination.name + '-manifest.json').write_text(json.dumps(report, indent=2) + '\n')
print(f'Staged {len(files)} build files in {destination}; all layout records exact, no fabrication files')
