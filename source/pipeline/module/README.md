# AM3354 module for the official CM4 IO Board

> **HDMI branch.** The first HDMI attempt (`hdmi/`) placed the MS7210 on a tab outside
> the CM4 outline. It is **rejected and withdrawn**: the module must stay inside
> 55 x 40 mm. The repository root, `fab/` and the Linux image are the CM4-shaped
> release below, without HDMI. `check-carrier.py` now fails any board that is not
> exactly 55 x 40 mm or has copper or parts outside it.

Local 1.0 mm, six-layer revision of `Abse2001/pixel-dash`, branch
`am3354-cm4-drop-in`. The compatibility baseline is commit
`dbfda3aaafb15c3a81eec5155486564b805d5aa0`.

**The validated prototype fabrication package is released.** Native connectivity,
mechanical/clearance checks, all four complete DC cases, refined critical-rail
checks, both independent CAM audits, the immutable copper locks and the official
tscircuit CLI build pass on matching artifacts. No board has been powered or
ordered. Factory confirmation of the specified stackup, fine-drill/via-in-pad
process and dense assembly remains required; this is not hardware qualification.

The production entry point is the exact native `index.circuit.json`, supported
by the tscircuit CLI. Its geometry is preserved without rerunning the source pour
solver. The only omitted records are 104 reviewed courtyard diagnostic markers:
conservative body envelopes do not overlap and have a minimum 0.146 mm gap.
Their full review is included in the fabrication verification folder.

This is an AM3354 computer using the CM4 mechanical interface and selected carrier
signals. It requires AM335x bootloader, DDR configuration, pin mux and Linux board
support. Raspberry Pi firmware and device trees do not run it. Unsupported CM4
functions are left unconnected; full Raspberry Pi peripheral equivalence is not
claimed. The authoritative assignment is `cm4/cm4-map.json` and the generated
`pinmap.csv`, not a Broadcom GPIO register map.

## Linux boot and USB device-only revision

The board-specific SPL/U-Boot, Linux device tree, kernel configuration and
Buildroot image are in [`software/am3354-cm4`](../../../software/am3354-cm4/README.md).
The port selects the actual single-rank 1 GiB TwinDie geometry, TPS65217D 1.35 V
DDR rail, 600 MHz CPU at 1.1 V, UART0 and carrier microSD. GPIO voltage selection
remains manual. No physical board has booted; DDR PHY calibration is pending.

A 0.40 mm copper gap isolates AM3354 P16 USB0_ID from CM4 pin101. The official
carrier drives pin101 near 2.5 V through R8/R11 with J11 attached; TI explicitly
forbids applying an external voltage to its analog USB-ID input. P16 now remains
open, selecting USB device mode. The carrier independently switches its data
path to J11. USB host hub operation is unsupported. The original control-route
stubs and drill remain; no timing routes or reference planes were changed.
`check-usb-device-isolation.py` checks the exact cut and independently
reconstructed metal. **Do not connect J11 to the old 0.8.3 module revision.**

I2C0 on ID_SC/ID_SD (CM4 pins35/36) is shared directly with the PMIC and follows
GPIO_IO. TCA9517 translates I2C2 on SCL0/SDA0 (pins80/82) to fixed carrier 3.3 V.

## Preserved timing layout

DDR routes, widths, vias, matched lengths, chip positions, support components,
stackup and copper within the frozen DDR region remain unchanged. Saved USB0 D±,
SD_CLK/CMD/DAT0–3 and oscillator routes also remain unchanged, with their nearby
reference copper and drill exclusions protected. The guard additionally checks
838 original physical lands, including both CM4 connectors.

The existing repository DDR solver validation passes 50/50 connections, zero
DRC issues, 3/3 bus groups and 3/3 matched pairs. This is preservation and
validation of the existing design, not a new picosecond timing certification.
Never update `ddr/frozen-layout.json` or `frozen-inputs/` to accept a changed route.

Compatibility additions and repairs use unlocked supply copper and added
low-speed control routes. The primary VIN plane was restored; the SD power-control
crossing now uses inner2/bottom so it does not interrupt that feed. Two new through
vias remain outside all protected timing/reference regions. No existing DDR via
was moved or resized.

## Manual GPIO voltage selection

GPIO0–27 use a common manually selected 1.8 V or 3.3 V supply. The selected
AM335x banks, pull-ups, SYSBOOT straps and reset interfaces are handled together.
Fixed carrier I²C and control interfaces use translators. The separate GPIO 1.8 V
LDO avoids loading the processor's main 1.8 V supply with those banks.

| GPIO voltage | Module fitted | Module empty | Official CM4 IO Board fitted | Carrier empty |
|---|---|---|---|---|
| 3.3 V, default | R_GPIO_3V3 | R_GPIO_1V8 | R5 | R4 |
| 1.8 V | R_GPIO_1V8 | R_GPIO_3V3 | R4 | R5 |

Change both selections only while unpowered. Fit exactly one selector on each
board; attached peripherals must use the same GPIO voltage. GPIO_VREF, CM4 pin 78,
is unconnected on this module and does not perform automatic selection.

The module selectors require **YAGEO PT0402-R-070RL, LCSC C2129351**, maximum
10 mΩ. Generic 50 mΩ zero-ohm parts do not meet the same worst-case voltage budget.
The DC model allows 11 mΩ including an additional allowance. See
`cm4/selector-spec.json` and `cm4/io-domains.json`.

## Carrier power and reset

The carrier supplies +5 V on CM4 pins 77, 79, 81, 83, 85 and 87. The TPS65217D
provides the processor and DDR rails; separate TLV62569 regulators provide
carrier 3.3 V and 1.8 V. The external load limit is **600 mA total across those
carrier outputs**, not 600 mA on both simultaneously.

| Output | CM4 pins | Feedback divider |
|---|---|---|
| Carrier 3.3 V | 84, 86 | 1150 Ω / 255 Ω, 0.1%, 10 ppm/°C |
| Carrier 1.8 V | 88, 90 | 2000 Ω / 1000 Ω, 0.1%, 10 ppm/°C |

Supply supervisors qualify carrier power. Open-drain buffers keep processor
cold/warm reset in the selected GPIO domain. Carrier nEXTRST has its own TPS3808
supervisor; its 1 µF CT capacitor gives approximately 5.7 s nominal delay. The
carrier 1.8 V discharge circuit and 3.3 V hold-up capacitor support orderly power
removal. Startup, shutdown, rapid restart, the 3.3 V ≥ 1.8 V relationship and
nEXTRST timing still require measurements on an assembled board.

The main 3.3 V PMIC LDO is rated 400 mA. The DC stress model uses 380 mA, including
250 mA for the selected GPIO supply path. Do not assume unlimited GPIO drive
current: check each AM335x bank's limits and the real application power budget.
VDD_MPU boots at 1.1 V for OPP100; software must select the required PMIC voltage
before requesting a higher processor operating point such as 800 MHz.

## Mechanics and fabrication process

The board is 55 × 40 mm, six layers, **1.0 mm** thick, with four Ø2.7 mm mounting
holes inset 3.5 mm and two bottom-side Hirose DF40C-100DP-0.4V(51) headers.
All 200 lands match the official CM4 IO Board receptacle coordinates. The official
CM4 PCB is 1.2 mm ±10%; this board's top surface is 0.2 mm lower, while bottom
connector mating height is retained. Confirm screw engagement, supports, full
connector seating and underside clearance on the physical carrier.

Factory requirements:

- Retain 1.0 mm and the checked six-layer dielectric arrangement. Do not substitute
  a different stack merely because the total thickness is the same.
- Use ENIG and the 0.10 mm through-drill process, with epoxy-filled, copper-capped
  via-in-pad. There are no blind/buried vias.
- Outer-to-reference prepreg must be 1080 or 3313; 2116 is acceptable under the
  documented SI cases. **Do not use 7628.** Obtain the actual layer table before
  fabrication; JLCPCB does not publish an impedance-controlled 1.0 mm six-layer
  stack for this design.
- Keep the checked copper/hole clearances. Do not resize the locked DDR vias or
  reroute the frozen block during factory CAM processing.
- Follow the selected assembly option's BOM, CPL, paste and pad-orientation file.
  Both voltage variants use the same copper and drills, with one selector fitted.

JLCPCB lists the 0.10 mm drill option for boards ≤1.0 mm with ENIG/OSP; that option
can add process cost independently of the thickness quotation. See
https://jlcpcb.com/capabilities/Capab and the preserved `si/README.md`.

## Verification and first-board qualification

The active native check reports 166/166 functional nets connected, zero shorts,
1,131 physical pads and 871 through vias, including official carrier alignment,
mounting clearances and underside component checks. Independent Gerber audits
reconstruct the exported metal and drills and check all physical pads, mask,
paste, selector population and via tenting.

`check-rail-drop.py` evaluates both GPIO choices and 600 mA on either carrier rail,
with 85 °C copper, regulator/divider corners, feedback locations, the specified
selector resistance and plated-via resistance. All four full 0.025 mm-grid cases
pass. The refined critical-rail cases at 0.0125 mm and both independent CAM
audits also pass on the same final circuit hash. Pending-geometry/subset diagnostics are not whole-board acceptance.

DC analysis excludes connector contact resistance and transient ripple. No board
has been powered. First-board qualification must measure loaded output voltages,
GPIO levels in both selections, startup/shutdown/reset timing, PMIC/inductor
thermals and DDR operation. Use a current-limited supply and retain the AM335x
DDR address/command drive setting of 40 Ω or weaker from the existing SI analysis.
See `si/README.md`; do not claim tested carrier reliability from layout checks.

## Reproduce locally

From the repository root, with Bun/Node dependencies installed and Python
packages in `source/pipeline/module/requirements-verification.txt`:

```sh
export PCB_PYTHON=/path/to/python-with-verification-dependencies
"$PCB_PYTHON" source/pipeline/module/check-ddr-freeze.py
bun source/pipeline/module/build.tsx
bun source/pipeline/module/check.ts
GPIO_OPTION=3.3 CARRIER_LOAD=3.3 IR_PITCH=.025 "$PCB_PYTHON" source/pipeline/module/check-rail-drop.py
# Repeat both GPIO_OPTION choices with both CARRIER_LOAD choices.
FAB_OUT=/tmp/cm4-fab GPIO_OPTION=3.3 bun source/pipeline/module/export.ts
FAB_OUT=/tmp/cm4-fab GPIO_OPTION=3.3 "$PCB_PYTHON" source/pipeline/module/audit-gerbers.py
```

The export example is a diagnostic build. Final acceptance must refer to the
same circuit/checker/artifact hashes. `check-order-readiness.py` verifies all
release evidence; `package-prototype.py` collects both audited assembly options.
Use the repository root's `fab/README.md` for the released files and process.
Historical 1.6 mm handoff instructions do not apply to this 1.0 mm revision.

For a canonical build-only snapshot, `tsx/package-build-only.py /empty/path`
stages `index.circuit.json`, `package.json` and `tscircuit.config.json`. The
registry rejects the full 53 MB entry and its archive with HTTP 413. Use
`tsx/package-upload.py /empty/upload/path` for publication: it produces 13
build-required files, each below 2.1 MB. Push that clean directory with
`tsci push --no-compress`. No Gerbers, manufacturing files, reports, dependencies
or generated output are uploaded.

The transport consists of nine gzip/base64 fragments, their ordered checksum
manifest, `assemble-layout.ts` and the two project metadata files. The supported
CI build command decompresses and verifies the complete entry's SHA256, then
runs the official CLI to build the unchanged circuit JSON and previews. This
changes only upload encoding: no coordinate, route, pour, pad or component is
modified. Release 0.8.4 source files were downloaded and hash-verified, and their
reassembled layout matches the accepted snapshot exactly. Earlier incomplete/failed cloud builds are not the released project.
The native circuit output is kept compact and byte-identical to the accepted
snapshot. The PCB display SVG is separately compacted to four decimal places in
pixel coordinates (at most 0.00005 pixel rounding), reducing the oversized preview
from about 83 MB to 43 MB. XML structure and non-coordinate attributes are checked.
This is only preview encoding; circuit and fabrication geometry are unchanged.
Publish only from a clean staging directory containing the manifest-listed files;
never push from a validation directory with generated output. The cloud build completed without errors, and its downloaded circuit file
matches the accepted snapshot byte-for-byte. See
`fab/verification/upload-transport.json`.

The editable native design lives in this pipeline (`plan.json`, `routes.json`,
`pours.json`, component footprints, `build.tsx` and the guards). The older root
`index.tsx`/`board-data.json` and `tsx/` replay helpers are legacy authoring
exports, not the production entry point. The generic source pour solver can
reshape/remove frozen reference copper and is unsuitable for this release.
Do not run the old `tsx/package.sh` over the production root; rebuild through
`build.tsx`, pass the preservation/electrical/CAM gates, and regenerate the
validated circuit-JSON entry instead. This limitation is why publication uses
the supported exact-layout entry path.
