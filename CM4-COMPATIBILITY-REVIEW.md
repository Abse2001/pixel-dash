# CM4 carrier compatibility: published 1.0 mm board

Status: the validated 1.0 mm prototype release passes native connectivity/clearances, all four complete DC cases, refined critical-rail DC checks, both final CAM audits and the exact-layout tscircuit CLI build. The production entry is `index.circuit.json`; it retains every native layout record and avoids the generic pour solver's frozen-copper changes. Factory stackup/process/assembly confirmation and physical prototype qualification remain required. No order has been placed.

Baseline: GitHub branch `am3354-cm4-drop-in`, commit `dbfda3aaafb15c3a81eec5155486564b805d5aa0`, checked against the remote on 2026-12-04. Published project: https://tscircuit.com/abse/am3354-ddr3-module . Its downloaded circuit has 55 × 40 mm dimensions, six layers and 1.0 mm thickness.

## Preserve the existing DDR timing design

Keep DDR routes, widths, spacing, matched lengths, via positions/counts, stackup, processor/memory positions, DDR bypass/reference/calibration components and timing-sensitive adjacent copper unchanged. Do not reroute DDR to obtain carrier compatibility or GPIO voltage selection. The saved DDR layout has also been revalidated with the repository solver; this does not constitute a new picosecond timing simulation.

The active DDR routing JSON is byte-for-byte identical to the baseline. `source/pipeline/module/check-ddr-freeze.py` also compares the support parts, nearby routes/vias, reference and adjacent inner copper, packaged board geometry, SI files, stackup settings and chip positions against `ddr/frozen-layout.json`. The copper protection covers the DDR route bounding rectangle plus 2 mm; component placement checking adds a conservative body margin.

The planner, connector router and plane generator check pending output before replacing active geometry. The normal route script reuses the published connector routes. Build and fabrication export check the same lock. A failed preservation check is a blocker; do not update the timing baseline to make it pass.

## Additional protected routes

USB0 D+/D−, SD_CLK, SD_CMD, SD_DAT0–3 and OSC0_IN/OUT retain their saved paths. Their adjacent reference-layer copper is protected in trace-following corridors extending at least 1 mm from each trace edge. Added through drills are excluded from those corridors on every layer. The DDR protection remains the full route bounding rectangle plus 2 mm, with an additional placement margin for new components.

The rendered pad lock covers 838 original lands on 105 components, including the processor, memory and both CM4 connectors. Geometry rejection tests confirm that moving a DDR support part or SD trace by 1 µm, or adding a drill beside USB, fails the guard. Passing these preservation checks is necessary but does not replace final connectivity, clearance, power-distribution and fabrication-file checks.

## Required carrier work

| Area | Published baseline / required action |
|---|---|
| Mechanics | Outline, four mounting-hole positions and the two bottom-side DF40 headers match the CM4 form factor in the checked geometry. Retain these. The official CM4 PCB is 1.2 mm ±10%; 1.0 mm changes the top surface height, while bottom connector mating height is unchanged. Confirm seating, support/standoff height, screw engagement and underside clearance on the actual official carrier. |
| Manufacturing | Retain six layers, 1.0 mm, the specified DDR dielectrics and ENIG for the existing 0.10 mm drills. Preserve filled/capped via-in-pad and the checked hole-wall/copper clearances. Do not substitute a different layer stack merely because overall thickness remains 1.0 mm. |
| Carrier power outputs | Precision dividers replace the baseline 1% parts: 1150 Ω / 255 Ω for 3.3 V, 2000 Ω / 1000 Ω for 1.8 V, each 0.1%, 10 ppm/°C. Restored/widened unlocked supply copper passes modeled DC corners; transient/ripple and contact losses require bench qualification. |
| Reset | A separate TPS3808 carrier nEXTRST supervisor uses a 1 µF CT capacitor (approximately 5.7 s nominal delay). Processor cold/warm reset and carrier reset use their appropriate voltage domains. Verify the ≥1 s relationship to RUN_PG on the assembled board. |
| Power transitions | Verify deterministic 3.3 V → 1.8 V → RUN_PG startup and the CM4 requirement that 3.3 V stays above 1.8 V. Check GLOBAL_EN, software shutdown, rapid restart and sudden input removal under actual carrier loads. The current RC enable is not a substitute for demonstrating these conditions. |
| Selectable GPIO | One manual 1.8/3.3 V setting supplies the mapped GPIO banks, pull-ups and boot straps. A separate 1.8 V LDO supports the low-voltage option; fixed carrier I²C/control interfaces use translators. Implemented outside the frozen DDR layout. |
| Unsupported functions | Leave unsupported carrier interfaces safely unconnected and document them. Full Raspberry Pi peripheral equivalence is not required. SD data/clock must retain a valid 3.3 V interface; SD power must be on during ROM boot. |
| Validation | Recheck rendered copper connectivity, shorts, hole-wall clearance, BOM/CPL population and final Gerbers, while the DDR preservation check remains passing. Measure power, reset timing and PMIC temperature on a first board before claiming reliable hardware operation. |

### Baseline regulator tolerance gap (corrected locally)

Using TLV62569 feedback limits of 0.588–0.612 V and independent 1% resistor limits, before distribution loss:

| Rail | Existing divider | Calculated extremes | CM4 permitted range |
|---|---|---|---|
| 3.3 V | 100 kΩ / 22 kΩ | 3.2078–3.4500 V | 3.2175–3.3825 V |
| 1.8 V | 20 kΩ / 10 kΩ | 1.7407–1.8607 V | 1.7550–1.8450 V |

These historical corners explain the precision-divider change. Current reports include temperature, divider tolerances, bias current and PCB distribution loss; they exclude connector contact loss and transient ripple. They are not measurements of an assembled board.

## Current verification result

The applied local candidate passes the DDR/USB/SD/oscillator preservation guard, all 838 original-land locks, and the native board check: 166/166 functional nets connected, zero shorts, 1,131 physical pads and 871 through vias satisfy the physical checks, and all 200 carrier lands align. The disconnected traces can therefore be routed without changing protected copper. Fresh independent Gerber audits of both GPIO assembly options pass on this candidate.

Restoring VIN copper and relocating added low-speed controls reduced primary input loss from approximately 512 mV to 71 mV at a combined 1.755 A modeled load. The SD power-control crossing now uses inner2/bottom instead of cutting the inner3 VIN feed. The widened carrier 1.8 V output has approximately 2.8 mV loss at 600 mA on the 0.025 mm grid. All four full DC cases, refined critical-rail checks, both independent final CAM audits and the exact-layout project build pass. The released prototype package is in `fab/`, with matching hashes and verification. Reports must match the final circuit and checker hashes; earlier intermediate reports are not acceptance evidence.

The saved SD-power carrier tail beneath SD_DAT3 is retained geometrically and assigned to `SD_PWR_ON_OUT` through the translator. Its reference-copper check treats that explicit output-side name as the original carrier function; it does not permit changes to the SD data trace or copper shape.

## Approved GPIO assembly selection

The released assembly choices are:

| GPIO voltage | Module fitted | Module empty | Official CM4 IO Board fitted | Carrier empty |
|---|---|---|---|---|
| 3.3 V, default | R_GPIO_3V3 | R_GPIO_1V8 | R5 | R4 |
| 1.8 V | R_GPIO_1V8 | R_GPIO_3V3 | R4 | R5 |

Module selector BOM: YAGEO PT0402-R-070RL, LCSC C2129351, maximum 10 mΩ, on the retained 0402 lands. Generic 50 mΩ zero-ohm jumpers are not equivalent for the worst-case GPIO voltage budget. The DC model uses 11 mΩ, including an additional allowance; see `cm4/selector-spec.json` in the module source.

Fit exactly one selector on each board, while unpowered. Attached peripherals must use the same signal voltage. Selection is manual; GPIO_VREF pin 78 does not automatically select the internal bank supply.

## Local work and checks

The earlier electrical/routing prototype is preserved at `/workspace/cm4-local-draft/` for engineering reference. It is not manufacturing data. Its whole-board routing and DDR-adjacent copper were not accepted under the subsequently confirmed DDR freeze. The rejected global draft was restored to the baseline before starting the current incremental editor. Active native module data is the checked prototype revision. The root production entry is its exact circuit-JSON layout. Legacy root TSX/board-data exports remain inactive; the generic source pour solver was rejected because it changes some protected copper. No source replayer output is used for the released fabrication data.

Run the preservation check from the repository root:

```sh
python3 source/pipeline/module/check-ddr-freeze.py
```

The bundled solvers were restored locally at `/workspace/cm4-local-solver` and `/workspace/cm4-repair-solver`. The original DDR routing validator reported 50/50 connections, zero DRC issues, 3/3 bus groups and 3/3 pairs matched. That verdict does not independently check the physical return planes or certify CM4 carrier operation. Larger-via/thicker-board experiments remain outside the active repository and are not part of this 1.0 mm target.

Sources: [Raspberry Pi CM4 datasheet](https://datasheets.raspberrypi.org/cm4/cm4-datasheet.pdf), [official CM4 IO Board design](https://datasheets.raspberrypi.org/cm4io/CM4IO-KiCAD.zip), [TLV62569 datasheet](https://www.ti.com/lit/ds/symlink/tlv62569.pdf), [AM335x datasheet](https://www.ti.com/lit/ds/symlink/am3354.pdf).


## Linux bring-up revision, 0.8.4

The USB0_ID control route is split by a 0.40 mm copper gap. AM3354 P16 is open
for device boot; connector pin101 retains only its carrier-side stub. CM4IO
R8/R11 present about 2.5 V to that pin with J11 attached, while AM335x analog ID
must never see an external voltage source. Old release0.8.3 therefore must not
be connected to J11. The revised board supports USB0 peripheral operation;
the carrier USB host hub is unsupported. All original drills, physical pads,
locked DDR/USB-data/SD/oscillator traces and reference copper remain unchanged.

The board-specific Linux BSP is in `software/am3354-cm4/`. Cross-build/static
verification is distinct from hardware qualification: no board has booted, and
DDR PHY ratios, power/reset transients and USB enumeration require bench tests.
I2C0 pins35/36 follow GPIO_IO and share PMIC address0x24; the fixed-voltage
TCA9517 is on I2C2 pins80/82.
