# AM3354 CM4 module — 1.0 mm Linux bring-up prototype

**HDMI branch prototype.** The active `index.circuit.json` contains the routed
55 × 40 mm MS7210 HDMI candidate. All 206 functional nets are connected, both
GPIO CAM audits passed, and the official local tscircuit build passed. HDMI
signal integrity remains unverified. Keep fabrication on hold. See the
[HDMI handoff](HANDOFF-HDMI-55x40.md) for the current evidence. The release
information and fabrication links below describe the earlier non-HDMI board.

55 × 40 mm, six layers, AM3354 + 1 GB DDR3L, powered from the official CM4
carrier's +5 V input. GPIO0–27 support a manually selected 1.8 V or 3.3 V bank
supply. Unsupported CM4 features remain unconnected. A board-specific AM335x Linux BSP is included in
[software/am3354-cm4](software/am3354-cm4/README.md). Its first hardware boot
and DDR calibration still require an assembled prototype.

The local release checks pass: 166/166 functional nets, zero shorts, all 200
carrier lands aligned, native clearances, both assembly CAM audits, both GPIO
power options, refined critical-rail DC bounds and the repository DDR validator.
DDR and protected USB/SD/oscillator routes, reference copper and original lands
remain locked. This board has not been powered or hardware-qualified.

**USB is device-only.** This revision separates AM3354 analog USB0_ID from the
carrier's 2.5 V USB mux-control signal. The carrier USB host hub is unsupported.
Do not attach a PC to J11 using the older tscircuit 0.8.3 hardware revision;
use the revised 0.8.4 layout and its matching fabrication package.

- [Prototype Linux image and recovery downloads](https://github.com/Abse2001/pixel-dash/releases/tag/am3354-cm4-linux-prototype-0.8.4)
- [Linux build, microSD flashing, UART and USB recovery](software/am3354-cm4/README.md)
- [Default 3.3 V assembly files](fab/gpio-3v3/)
- [Alternate 1.8 V assembly files](fab/gpio-1v8/)
- [Factory process, selection and prototype qualification](fab/README.md)
- [Release manifest and verification](fab/release-manifest.json)
- [Electrical, mechanical and build instructions](source/pipeline/module/README.md)
- [Compatibility review and retained copper locks](CM4-COMPATIBILITY-REVIEW.md)
- [Editable native design and local checks](source/pipeline/module/)

Fit only R_GPIO_3V3 on the module and R5 on the official carrier for 3.3 V
(default), or R_GPIO_1V8 on the module and R4 on the carrier for 1.8 V. Change
both only while unpowered. Use the specified low-resistance selector part.

Before ordering, the factory must confirm the specified six-layer 1.0 mm stack,
0.10 mm through-drill and filled/capped via-in-pad process, and dense assembly.
A thickness quote alone does not confirm these requirements or their cost.
Validate power sequencing, reset, levels, temperature, DDR and mechanical seating
on a current-limited assembled prototype before relying on carrier operation.

The production tscircuit entry is `index.circuit.json`: it preserves every native
layout record exactly and builds through the official CLI without rerouting.
Only reviewed courtyard diagnostic markers are omitted; their physical-body
review is included with the verification reports. Tscircuit [release 0.8.4](https://tscircuit.com/abse/am3354-ddr3-module) uses
13 build-required files: nine losslessly compressed layout fragments, an ordered
checksum manifest, a small assembler and two project metadata files. Its build
restores this exact entry before running the official CLI. Gerbers, fabrication
files and engineering reports remain here on GitHub.

The older root TSX/board-data exports are retained for history and are not the
active build entry. `HANDOFF-1.6mm.md` is historical; this revision targets 1.0 mm.
No order has been placed.
