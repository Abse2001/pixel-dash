# AM3354 CM4 module — 1.0 mm Linux bring-up prototype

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

## tscircuit project (TSX)

The tscircuit entry is `index.tsx` (`tscircuit.config.json`). It places every part of
the released 0.9.1 board, declares the netlist (each pad joined to its named net) and
adds the released copper as saved data: traces (`<pcbtrace>`), vias and pours
(`<copperpour>`), from `board-data/` (pieces under 400 kB, generated from the release
`index.circuit.json` by `source/pipeline/module/tsx/gen-board-data.ts`). Nothing is
routed or moved. `source/pipeline/module/tsx/compare.py` checks a render against the
release: every pad, trace segment, via and the pour copper of each layer and net.

- 230 pours of the release (385 mm2, e.g. 115 mm2 of VDD_MPU on inner 3) are not reached
  by any pad, via or trace of their net (`source/pipeline/module/tsx/floating-pours.json`).
  tscircuit deletes such floating copper, so they are drawn on nets of their own,
  `FLOAT_<net>`: the copper stays as released. Connecting or removing them is a layout decision.
- Pour rings under 1e-8 mm2 (697 sub-micron holes, 40 specks; tscircuit's minimum
  copper island) are left out; they stopped tscircuit's DRC from completing.
- The nine virtual `TP_*` route anchors (no lands in the release) are not parts of the TSX board.

The schematic is drawn on eight A4 `<schematicsheet>`s (`schematic/`): processor, clock /
boot straps / reset, DDR3L, power tree, CM4 3.3 V / 1.8 V outputs, carrier interface,
CM4 connectors and decoupling. Every part has a sheet and an explicit position; nets are
shown with net labels.

`source/pipeline/module/tsx/tsci-checks.sh` runs tscircuit's checks on `index.tsx`
(`tsci build` DRC, `tsci check shorts`, `netlist`, `source`, `pin_specification`,
`placement`, `schematic-placement`) and fails on any short or DRC error; outputs go to
`checks/tsci/`. `index.circuit.json` is kept as the released reference board and is
not uploaded (`ignoredFiles`). The older pipeline TSX files under
`source/pipeline/module/tsx/` (gen.ts, index.tsx, package scripts) are kept for history.

`HANDOFF-1.6mm.md` is historical; this revision targets 1.0 mm.
No order has been placed.
