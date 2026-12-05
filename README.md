# AM3354 CM4 form-factor module — validated 1.0 mm prototype

55 × 40 mm, six layers, AM3354 + 1 GB DDR3L, powered from the official CM4
carrier's +5 V input. GPIO0–27 support a manually selected 1.8 V or 3.3 V bank
supply. Unsupported CM4 features remain unconnected. AM335x bootloader, DDR
initialization, pin mux and operating-system support are required.

The local release checks pass: 165/165 functional nets, zero shorts, all 200
carrier lands aligned, native clearances, both assembly CAM audits, both GPIO
power options, refined critical-rail DC bounds and the repository DDR validator.
DDR and protected USB/SD/oscillator routes, reference copper and original lands
remain locked. This board has not been powered or hardware-qualified.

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
review is included with the verification reports. Tscircuit [release 0.8.3](https://tscircuit.com/abse/am3354-ddr3-module) uses
13 build-required files: nine losslessly compressed layout fragments, an ordered
checksum manifest, a small assembler and two project metadata files. Its build
restores this exact entry before running the official CLI. Gerbers, fabrication
files and engineering reports remain here on GitHub.

The older root TSX/board-data exports are retained for history and are not the
active build entry. `HANDOFF-1.6mm.md` is historical; this revision targets 1.0 mm.
No order has been placed.
