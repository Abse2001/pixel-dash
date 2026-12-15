"""Collect the passing prototype fabrication variants and matching release evidence."""
from pathlib import Path
import argparse,hashlib,json,shutil,re
from zipfile import ZipFile
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('destination',type=Path)
p.add_argument('--assembly-3v3',type=Path,required=True)
p.add_argument('--assembly-1v8',type=Path,required=True)
p.add_argument('--project-manifest',type=Path,required=True)
p.add_argument('--hdmi',action='store_true',help='HDMI board: use check-order-readiness-hdmi.py evidence')
a=p.parse_args();target=a.destination.resolve()
if target.exists() and any(target.iterdir()):raise SystemExit('Destination must be empty')
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
circuit=sha(R/'dist/module.circuit.json');GATE='order-readiness-hdmi.json' if a.hdmi else 'order-readiness.json';gate=json.loads((R/'dist'/GATE).read_text())
if not gate['passed']:raise SystemExit('Readiness gate has not passed')
# Every artifact used by the gate must still be identical.
for path,digest in gate['artifactsSha256'].items():
 if sha(Path(path))!=digest:raise SystemExit('Acceptance evidence changed: '+path)
target.mkdir(parents=True,exist_ok=True)
for mode,source in [('3v3',a.assembly_3v3),('1v8',a.assembly_1v8)]:
 audit=json.loads((source/'audit.json').read_text())
 if not audit['passed'] or audit['circuitSha256']!=circuit or audit['archiveSha256']!=sha(source/'module-gerbers.zip'):raise SystemExit('CAM audit mismatch')
 dest=target/('gpio-'+mode);dest.mkdir()
 for name in ['module-gerbers.zip','bom.csv','cpl.csv','pinmap.csv','assembly-option.json','assembly-pads.csv','audit.json']:
  shutil.copy2(source/name,dest/name)
 shutil.copytree(source/'gerbers',dest/'gerbers')
proof=target/'verification';proof.mkdir()
for name in ([GATE,'native-check.json','ddr-validation.json','jlc06101h-3313-ddr-release.log','courtyard-exceptions.json','usb-device-isolation.json','linux-bsp-build.json','hdmi-copper-delta.json'] if a.hdmi else ['order-readiness.json','native-check.json','ddr-validation.json','courtyard-exceptions.json','freeze-negative-tests.json','usb-device-isolation.json','linux-bsp-build.json','linux-copper-delta.json']):
 shutil.copy2(R/'dist'/name,proof/name)
for gpio in ('3.3','1.8'):
 for carrier in ('3.3','1.8'):
  name=f'rail-drop-{gpio}v-carrier-{carrier}v.json';shutil.copy2(R/'dist'/name,proof/name)
for carrier,scope in [('3.3','VIN_5V,VDD_3V3,GPIO_IO,CM4_3V3'),('1.8','CM4_1V8')]:
 suffix=hashlib.sha256(scope.encode()).hexdigest()[:10]
 name=f'rail-drop-3.3v-carrier-{carrier}v-subset-{suffix}.json';shutil.copy2(R/'dist'/name,proof/name)
exact=json.loads((R/'dist/exact-native-connectivity.json').read_text())
summary={k:v for k,v in exact.items() if k!='components'}
summary['fullReportSha256']=sha(R/'dist/exact-native-connectivity.json')
(proof/'exact-connectivity-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
shutil.copy2(a.project_manifest,proof/'publication-manifest.json')
shutil.copy2(R/'power-results.txt',proof/'power-results.txt')
shutil.copytree(R/'fab/views',target/'views')
(target/'README.md').write_text('''# Validated 1.0 mm prototype fabrication package

The local release gate passes. No assembled board has been powered or qualified.
Use one complete assembly folder; never mix its BOM/CPL/paste with the other option.

This revision isolates AM3354 analog USB0_ID from carrier pin101 with a 0.40 mm
copper gap. USB0 is device-only; J11 may connect to a PC after assembled-board
checks. The carrier USB host hub is unsupported. Older tscircuit 0.8.3 lacks
this fix and must not be used for J11 boot. Linux BSP and first-board procedures
are in `software/am3354-cm4/` on GitHub; they are not tscircuit build inputs.
DDR calibration and hardware Linux boot remain unverified.

| Assembly | Module fitted | Module empty | Official CM4 IO Board fitted | Carrier empty |
|---|---|---|---|---|
| gpio-3v3 (default) | R_GPIO_3V3 | R_GPIO_1V8 | R5 | R4 |
| gpio-1v8 | R_GPIO_1V8 | R_GPIO_3V3 | R4 | R5 |

Change both selectors only while unpowered. Use YAGEO PT0402-R-070RL,
LCSC C2129351, maximum 10 milliohms; generic 50 milliohm jumpers are not equivalent.
GPIO_VREF pin 78 is isolated. External peripherals must match the selected voltage.

## Required factory process

55 x 40 mm, six layers, 1.0 mm, ENIG, see ACTUAL-DRILLS.json for the actual plated drill inventory,
epoxy-filled/copper-capped via-in-pad. Preserve the checked stackup and all locked
copper. Do not enlarge DDR vias, change layer spacing, or repair locked copper.
Outer prepreg: 1080 or 3313 (2116 only under the existing SI cases); no 7628.
Ask the factory to confirm this actual six-layer stackup and fine-drill/via-in-pad
process before submitting the order. A 1 mm thickness quote alone does not confirm
these processes or their cost. See the repository module README and si/README.md.

The 104 conservative courtyard overlaps were reviewed against maximum body
envelopes: no physical body overlap, minimum calculated gap about 0.146 mm.
The full review is in verification/courtyard-exceptions.json. The assembly factory
must accept this dense placement/process; do not move locked support components.

## Qualification and limitations

Carrier output load: 600 mA total across 3.3 V and 1.8 V. DC reports cover both
GPIO options, temperature/tolerance corners and PCB distribution; connector contact
loss, ripple and transients require measurements. GPIO load limits also apply.

Before relying on carrier operation, measure startup/shutdown, rapid restart,
reset delay, output/GPIO levels, thermal performance and DDR operation on a
current-limited prototype. Confirm connector seating, standoffs and screw engagement:
this board is 1.0 mm; the official CM4 PCB is 1.2 mm. AM335x bootloader, DDR setup,
pin mux and operating-system support are required. Raspberry Pi firmware does not
run this module, and unsupported CM4 peripherals remain unconnected.

Both assembly folders use identical copper/drills/mask/outline; only selector
population and top paste differ. Each contains the audited fabrication ZIP, BOM,
CPL, pin map, placement-pad orientation data and independent CAM audit.
The release manifest hashes every supplied artifact. No actual order was placed.
''')
if a.hdmi:
 readme=target/'README.md'
 review=json.loads((proof/'courtyard-exceptions.json').read_text())
 text=readme.read_text().replace(
  'The 104 conservative courtyard overlaps were reviewed against maximum body\n'
  'envelopes: no physical body overlap, minimum calculated gap about 0.146 mm.',
  f"The physical-body review covers {len(review['checks'])} courtyard markers. "
  f"The minimum calculated body gap is {review['minimumObservedBodyGapMm']:.3f} mm.")
 text=text.replace(
  'Outer prepreg: 1080 or 3313 (2116 only under the existing SI cases); no 7628.',
  'Use the JLCPCB JLC06101H-3313 stackup. The supplier preset specifies 1.03 mm\n'
  'finished thickness (±10%), 35 µm outer copper and 15.2 µm inner copper.\n'
  'The DDR verification log is in verification/jlc06101h-3313-ddr-release.log.')
 text=text.replace('# Validated 1.0 mm prototype fabrication package','# Validated 1.0 mm prototype fabrication package (HDMI board)')
 text+='''
## HDMI variant

This package is the HDMI board: MS7210 HDMI transmitter inside the CM4 outline, driven from the
AM3354 16-bit RGB565 LCD bus, with its own TLV75512 1.2 V regulator, DDC/CEC/HPD level
handling and ESD (source/pipeline/module/hdmi/README.md). The release gate is
check-order-readiness-hdmi.py: 187 connected nets, the measured DDR rule
(check-ddr-measured.py) and the documented HDMI copper delta against the pre-HDMI
board (check-hdmi-copper-delta.py). TMDS, LCD-bus and DDR SI are simulated only;
an HDMI monitor test on assembled hardware is still required, and the Linux device
image enables the LCD controller at 1280x720p60 and programs the MS7210 at boot
with ms7210-init. Its register table comes from a public MS7210 design with the
same input, not from MacroSilicon documentation, so the first monitor test is the
proof (software/am3354-cm4/README.md).
'''
 readme.write_text(text)
files={str(path.relative_to(target)):sha(path) for path in sorted(target.rglob('*')) if path.is_file()}
(target/'release-manifest.json').write_text(json.dumps(dict(status='validated prototype package; factory process confirmation and bench qualification required',nativeCircuitSha256=circuit,filesSha256=files),indent=2)+'\n')
print('Packaged two validated prototype assembly options:',target)

# Fabrication notes must describe the accepted archive, not historical drill defaults.
if a.hdmi:
 tools=[]
 for directory in (a.assembly_1v8,a.assembly_3v3):
  text=ZipFile(directory/"module-gerbers.zip").read("drill-L1-L6.drl").decode()
  if "METRIC" not in text:raise SystemExit("Unknown drill units")
  tools.extend(float(v) for v in re.findall(r"^T\d+C([\d.]+)",text,re.M))
 if not tools:raise SystemExit("No plated drill inventory")
 (target/"ACTUAL-DRILLS.json").write_text(json.dumps({"minimumMm":min(tools),"toolsMm":sorted(set(tools)),"source":"accepted assembly Gerber archives"},indent=2)+"\n")
