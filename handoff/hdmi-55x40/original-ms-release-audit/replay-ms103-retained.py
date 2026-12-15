#!/usr/bin/env python3
"""Run unchanged MS103 verifier using exact retained inputs and an explicit derived map."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def pin(path, expected):
    if not path.is_file() or sha(path) != expected: raise ValueError('Input missing or digest changed: '+str(path))

p = argparse.ArgumentParser(description=__doc__)
for field in ('repo', 'ms_output', 'retained_linux', 'symbols', 'shadow', 'receipt', 'log'):
    p.add_argument('--'+field.replace('_','-'), type=Path, required=True)
a = p.parse_args()
if any(path.exists() for path in (a.shadow, a.receipt, a.log)): raise ValueError('Refusing overwrite')
board = a.repo/'software/am3354-cm4'; checker = board/'verify.py'
archived = a.repo/'handoff/hdmi-55x40/ms7210-cap-replay/bsp-validation.json'
pin(checker, '9755296e6884ec49d2ef8d35cb5bf06499e49dacc67db5695352245c1db215ae')
pin(archived, '179095edc3321e75ceb0bd5033b8741890111d57aed63059de2efbca71667e4b')
pin(a.symbols, '5f4d2eb14cfc1a8506a1f2679bdcef750d1bc9154d1a4d4c0adbb0e5c2bb39e7')
pin(a.retained_linux/'.config', '9f0d11d28e064c8e8eed196808c0f57cd76287b8a43280f65119b8ee9e32fae7')
dts = a.retained_linux/'arch/arm/boot/dts/ti/omap/am3354-cm4.dts'
pin(dts, '4df728eea3974d10d9b40f024903f0952569b516cc9d137aa814ca531e391fe5')
pin(a.ms_output/'images/zImage', '67285ecd451bff93ba10a36a441ba3733ec44208883115b8dce0ccceac4695df')
expected = json.loads(archived.read_text())
for name, digest in expected['sourceFilesSha256'].items(): pin(board/name, digest)
before = {p.name:sha(p) for p in (a.ms_output/'images').iterdir() if p.is_file()}
for name, record in expected['artifacts'].items(): pin(a.ms_output/'images'/name, record['sha256'])
kdir = a.shadow/'build/linux-6.12.117'; (kdir/'arch/arm/boot/dts/ti/omap').mkdir(parents=True)
(a.shadow/'images').mkdir()
links = {a.shadow/'host':a.ms_output/'host', a.shadow/'target':a.ms_output/'target',
         a.shadow/'build/uboot-2025.01':a.ms_output/'build/uboot-2025.01',
         kdir/'.config':a.retained_linux/'.config',
         kdir/'arch/arm/boot/dts/ti/omap/am3354-cm4.dts':dts,
         kdir/'arch/arm/boot/zImage':a.ms_output/'images/zImage', kdir/'System.map':a.symbols}
for dest, source in links.items():
    if not source.exists(): raise ValueError('Retained prerequisite missing: '+str(source))
    dest.symlink_to(source.resolve(), target_is_directory=source.is_dir())
for source in (a.ms_output/'images').iterdir():
    if source.name != 'bsp-validation.json': (a.shadow/'images'/source.name).symlink_to(source.resolve())
run = subprocess.run([sys.executable, str(checker), '--output', str(a.shadow)], capture_output=True, text=True)
a.log.write_text(run.stdout+run.stderr)
result_path = a.shadow/'images/bsp-validation.json'; result = json.loads(result_path.read_text())
after = {p.name:sha(p) for p in (a.ms_output/'images').iterdir() if p.is_file()}
if before != after: raise ValueError('Original image outputs changed')
passed = run.returncode == 0 and len(result['checks']) == 103 and result['passed']
byte_identical = result_path.read_bytes() == archived.read_bytes()
report = dict(scope='Actual unchanged103-check entry point on exact retained MS inputs; selectively staged source/config and derived actual-MS kallsyms. No build.',
              exitCode=run.returncode, checks=len(result['checks']), passed=passed,
              canonicalSourceFilesMatched=len(expected['sourceFilesSha256']),
              checkerSha256=sha(checker), freshValidationSha256=sha(result_path),
              freshValidationByteIdenticalToCompletedMS103=byte_identical,
              stagedKernelConfigSha256=sha(a.retained_linux/'.config'), stagedDtsSha256=sha(dts),
              actualMSKernelImageSha256=sha(a.ms_output/'images/zImage'),
              derivedEmbeddedKallsymsSha256=sha(a.symbols),
              originalSystemMapBytesRecovered=False,
              derivationCaveat='Only the linked-symbol property uses a validated embedded-kallsyms recovery; never represented as old linker-map byte recovery.',
              originalImageOutputsByteUnchanged=before == after,
              artifacts=result['artifacts'], buildPerformed=False, sourceCircuitOrSoftwareEdited=False,
              hardwareBootTested=False, ddrPhyCalibrated=False, manufacturingApproval=False)
a.receipt.write_text(json.dumps(report, indent=2)+'\n')
if not passed or not byte_identical: raise SystemExit(1)
print('PASS actual MS103 verifier; entire validation JSON byte-identical to retained completed report; no build/image change')
