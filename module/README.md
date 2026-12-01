# AM3354 + DDR3L compute module

A 50 x 36 mm, 6-layer, 1.0 mm board that carries only what needs six layers: the AM3354BZCZD80 (U1), the
MT41K512M16VRP DDR3L (U_DDR), the DDR3 routing between them, their decoupling, the DDR reference/calibration
parts and the 24 MHz crystal. Everything else (power chip, boot straps, SD, USB, display, buttons, debug) lives on
the handheld and reaches the module through two Hirose DF40C-100DS-0.4V connectors (J1, J2, bottom side; the
handheld carries DF40C-100DP, LCSC C531031).

| Layer | Use |
|---|---|
| L1 top | DDR + handheld signals, both BGAs, crystal |
| L2 | ground |
| L3 | VDDS_DDR (west, the processor's north and south rows and its core-ball interior, with the DDR_VREF link embedded), 3V3 (the processor's middle rows and the east edge) |
| L4 | DDR signals between the two chips (stripline between the VDDS_DDR plane on L3 and the ground on L5; no plane fill beside them), DDR_VREF as a trace, VDD_CORE, VDD_MPU and part of 1V8 around that channel |
| L5 | ground |
| L6 bottom | DDR + handheld signals, decoupling, connectors |

Through vias only, no blind or buried vias: 0.1 mm holes in 0.3 mm pads, via-in-pad throughout. The 0.1 mm hole keeps every hole wall at least 0.2 mm from other copper on the outer layers and 0.225 mm on the planes (JLCPCB: 0.2 mm); it needs a board of 1 mm or less with ENIG.

## What the handheld has to provide

Rails, through the connector pins listed in `fab/pinmap.csv`:

| Rail | Pins | Notes |
|---|---|---|
| VDD_CORE 1.1 V | J2, 4 | |
| VDD_MPU 1.1-1.26 V | J2, 6 | |
| VDDS_DDR 1.35 V (1.5 V) | J1, 4 | feeds the processor's DDR I/O, the memory and the VREF divider |
| VDD_3V3 | J1, 3 | VDDSHVx and USB 3.3 V |
| VDD_1V8 | J1, 2 | VDDS, PLL, oscillator, USB and ADC 1.8 V balls (ADC unused: VREFP on 1.8 V, VREFN on ground) |
| VDDS_RTC 1.8 V | J2, 1 | RTC domain; the internal RTC regulator is enabled (RTC_KALDO_ENn grounded, 1 uF on CAP_VDD_RTC) |
| GND | 55 | |

Follow the AM335x power-up sequence on the handheld (SPRS717L section 6.1) and drive `PWRONRSTn` and
`RTC_PWRONRSTn` from it. `LCD_D0..LCD_D15` are the SYSBOOT pins: the boot-mode resistors go on the handheld.
I2C0 needs its pull-ups there too. 75 signals are wired, 50 connector pins are spare.

## Files

- `fab/module-gerbers.zip` (and `fab/gerbers/`), `fab/bom.csv`, `fab/cpl.csv`: what a fab/assembly quote needs.
- `fab/pinmap.csv`: every connector pin with its net, processor ball and position.
- `fab/views/*.png`: one picture per copper layer.
- `index.tsx` (the package entrypoint, `module/tsx/index.tsx` here): the board as a tscircuit project, built by
  tscircuit from source. Parts, the netlist as `<trace>` elements, `<via>` and `<copperpour>` elements, and the routing
  as two `<autoroutingphase>` elements carrying saved paths (`pcbTracePaths`): the plane-net pads' escapes to their
  vias, and every signal route pad to pad. tscircuit takes saved paths in place of a router's result, so nothing is
  routed and the PCB records are the ones it writes for routed copper. `board-data.json` holds that data
  (`module/tsx/gen.ts` writes it from the checked board).

Ordering notes (JLCPCB): 6 layers, 1.0 mm, ENIG, minimum hole 0.1 mm / via pad 0.3 mm, trace/space 0.1 mm,
vias epoxy-filled and capped (via-in-pad), both sides assembled. Outer prepreg (L1-L2, L5-L6) 1080 or 3313, not 7628:
that puts the 0.102 mm outer traces at 56-63 ohm (TI: 50-75); 7628 would give 89 ohm (`si/zo_results.txt`).
Bring-up: set the processor's DDR command/address/clock drive to 40 ohm or weaker (`si/README.md`).

## Rebuilding

`module/make.sh` runs the whole chain and ends with the whole-board check:

1. `plan.ts` loads the routed DDR core (`ddr/ddr-cpu-ram.routed.json`) and the 23 handheld signals routed with it
   (`ddr/handheld-routes.json`), and places every other part and via around them.
2. `route.sh` (`route-signals.ts`) routes the other 52 handheld signals to free connector pins.
3. `TOPUP=1 plan.ts` adds the bypass capacitors that had to wait for those routes.
4. `planes.ts` builds the inner-layer copper; `build.tsx` renders `dist/module.circuit.json`.
5. `check.ts` checks the rendered board: pad positions, clearances, shorts, every net one piece.
6. `export.ts` and `layers.py` write `fab/`.
7. `tsx/gen.ts` writes the tscircuit project's data and `tsx/package.sh <dir>` assembles the package.

The DDR core comes from tscircuit/bus-lanes-solver (`NegotiatedRouteSolver` on the `am3354-core` problem, built from
this module's plan by `scripts/negotiated/build-am3354-core.ts`): the 50 DDR signals on the top layer, layer 4 and
the bottom layer, together with the calibration and crystal nets and the 23 handheld signals whose balls the DDR
copper boxes in, around the plan's own plane-net vias. `ddr/import-route.py` and `ddr/import-handheld.py` take its
output into `ddr/`.

## Checks behind this build

- DDR core (bus-lanes-solver's independent validation of the route): 81/81 connections, no clearance defect, TI
  SPRS717L Tables 7-68/7-69 lengths and skews (25 mil inside every class, worst 0.13 mm; CK and DQS pairs 0), at most
  two vias per signal, equal vias on both members of a pair, TI's spacing classes (3w inside a class, 4w to other DDR
  signals and around the pairs, outside the ball fields).
- The tscircuit build of `index.tsx` (`tsci build`, core 0.0.2464) passes the same whole-board check: 582 vias identical
  to the board below, every wire of it present (plus stubs inside the pads to their centres), plane copper within
  0.1 %.
- Whole board (`check.ts`): 141/141 nets one piece, no shorts, minimum clearance 0.100 mm, drill walls >= 0.30 mm apart,
  hole wall to other copper >= 0.200 mm (outer) / 0.225 mm (planes), through vias only.
- Independent audit of the fabrication files (`audit-gerbers.py`: only the Gerbers and the drill file, parsed with
  gerbonara, and the planned pad nets): 0 shorts, 0 opens over 141 nets, every plated hole on copper on both outer
  layers, solder mask and paste on all 812 pads, every via outside a pad tented on both sides.
- Bypass counts and distances per Table 7-64/7-65 (`plan.ts`): processor 20 x 100 nF within 8.10 mm (319 mil) of
  400 mil, memory 12 within 0.57 mm (22 mil) of 150 mil, 2 x 10 uF bulk each.
- Part spacing for JLCPCB assembly (their SMD minimum-spacing table: 0.15 mm between 0201/0402 parts, 0.18 mm with
  an 0603, 1.0 mm from a chip to a BGA): pads of different parts >= 0.206 mm apart, parts >= 1.05 mm from the BGA
  bodies on the same side. tscircuit's courtyard-overlap warnings are its own rule; JLCPCB's table names none.
- Plane voltage drop (`irdrop3d.py`: all four inner layers joined at the vias, 17.5 um copper, plated 0.1 mm barrels;
  `power-results.txt`): VDD_CORE 18.1 mV at 0.4 A (1.6 % of 1.1 V: layer 4 between the chips now carries DDR signals,
  so the core copper reaches the processor around them), VDD_MPU 5.1 mV at 1 A, VDDS_DDR 2.3 mV at 0.6 A,
  VDD_1V8 13 mV at 0.2 A, VDD_3V3 12 mV at 0.25 A.
- DDR bypass connection (`hs_loop.py`): 14 of the 20 processor HS capacitors have their VDDS_DDR via in the VDDS_DDR
  fill on layer 3; plane spreading inductance 0.34-0.73 nH each, 67 pH for the fourteen in parallel including their
  vias. The other six sit under the processor on VDDS_DDR ball vias that lie outside that fill and are not counted.
- DDR layers and vias: 44 nets change layer twice, 6 not at all (CK/CKn, DQS1/DQSn1, A14, D14); both members of
  every pair take the same vias. Lengths are matched as TI's tables state them, in copper length. Layer 4 is about
  19 % slower than the outer layers, so equal lengths on different layers are not equal delays: `si/results3.txt`
  lists every net's flight time with each layer at its own velocity and the skew inside each class.
- Return path at the DDR layer changes: a VDDS_DDR-ground capacitor within 5 mm of each of the 42 changes between a
  ground-referenced layer and layer 4, at most four changes per capacitor (3 added for this).
- No VTT termination on address/control/clock: TI's Figure 7-48 topology for one memory device. Coupled-line
  simulation of the routed nets (`si/ddr_si3.py`, `si/results3.txt`): each simulated net follows its own route
  (outer microstrip and layer-4 stripline sections, the measured gap to its neighbours, its vias), judged at the
  memory ball in the bit window the clock sets. See `si/README.md` for the result. No IBIS models; measure on the
  first boards.
- D3 and D7 are swapped at the memory (within byte 0, deliberate, DQ0 untouched).
- Via-in-pad everywhere: every via the planner places inside the processor's ball field sits exactly on its ball centre
  or >= 0.45 mm from every ball centre; no via pad overlaps a pad of another net (bypass-capacitor vias keep
  >= 0.104 mm to the ball pads). Order epoxy-filled and capped vias.
- USB0 D+/D- run side by side (11 mm, equal length) but not as an impedance-controlled pair.
- 1.8 V PLL/oscillator/USB supply balls share the 1.8 V plane without ferrites.
- Connector pin numbers in `fab/pinmap.csv` follow the LCSC footprint (1-50 outer row, 51-100 inner row).
  Lay out the handheld from the X/Y positions, not from pin numbers. The land pattern follows Hirose's drawing
  is the JLCPCB/LCSC footprint of C597931 as imported (rows 3.90 mm outside, 2.50 mm inside; Hirose draws 3.78 / 2.38, the contacts land inside both).
- C_VREF_CPU (0.1 uF on the processor's DDR_VREF) sits 7.1 mm from the J4 ball (TI: "near", no number); closer
  sites are inside the DDR fan-out.
- R_VTP (49.9 ohm on the processor's DDR_VTP) sits 6.3 mm from the J3 ball on the bottom side, its net on an inner
  layer: the outer layers around the ball are taken by the DDR fan-out and the handheld signals.
- Crystal Y_OSC0: LCSC C362341 (24 MHz, 10 pF, 30 ohm, +/-10/+/-20 ppm, -40..85 C) replaced C439045 (out of stock);
  same land pattern. With the 15 pF capacitors and the short routed traces the load is about 9-10 pF, which suits a
  10 pF crystal (TI Table 6-2: ESR <= 48 ohm, +/-50 ppm total, C1/C2 12-24 pF).
- BOM part numbers and pick-and-place rotations need the usual review in the assembly preview.
  Stock at the time of writing: AM3354BZCZD80 27 pcs, MT41K512M16VRP-107 IT:P 281 pcs (about 70 USD each).
