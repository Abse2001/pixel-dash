# Routing feasibility with copper locks retained

Status: complete simultaneous routing has been constructed locally with all copper locks retained. The applied candidate passes native connectivity (165/165 functional nets, zero shorts), the combined preservation guard, all four full DC cases, refined critical-rail DC checks and independent Gerber audits for both GPIO assembly choices. The supported exact-layout circuit-JSON project also builds without changing any native layout record. The prototype fabrication package is released, subject to factory process confirmation and bench qualification. No order has been placed.

The primary VIN plane was restored and added low-speed controls were relocated
outside protected copper. The SD power-control crossing now uses inner2/bottom
instead of interrupting the inner3 VIN feed. At 85 °C and the modeled 1.755 A
combined input load, primary input loss is approximately 71 mV on the full
0.025 mm grid. The carrier 1.8 V rail loses approximately 2.9 mV on the refined
0.0125 mm grid at 600 mA. Earlier failed power candidates are historical;
the matching final-candidate reports determine acceptance.

The table below records the earlier read-only feasibility study. It is historical; its disconnected-net counts describe the input to the repairs, not the current applied board. Current evidence is in `dist/exact-native-connectivity.json` and the matching final-candidate fabrication audits. Diagnostic files are not an order package.

## Findings

| Test | Result | Meaning |
|---|---|---|
| Independent rendered-copper connectivity | 11 disconnected nets; the previous checker reports 12 | The original checker misses some via-annulus-to-pour contacts. Full annular pads reduce the reported groups, but several real opens remain. This is a rendered-metal result, not a completed fabrication audit. |
| Fixed foreign copper, all locks retained, no new holes | 9 of the 11 disconnected nets have individual repair corridors | The old grid router's failures do not establish physical impossibility. Existing copper and vias may carry a connection through a locked area without changing that copper. |
| Core supply at 0.10 mm repair width | All 5 existing groups can be joined in the geometric model | A narrow route is geometrically possible. Its resistance, supply-voltage margin and thermal performance have not been accepted; use wider copper where possible and verify DC drop. |
| Internal 1.8 V supply at 0.10 mm | 13 groups reduce to 3 with all other copper fixed | Two feeds need more than direct patch traces in the fixed-routing model. Strict candidate vias that avoid every foreign power plane did not resolve them. |
| Read-only test removing only added CM4_3V3 and GPIO_IO route copper | All 13 internal 1.8 V groups have repair corridors; the affected CM4_3V3 and GPIO_IO nets also each have rerouting corridors | The added routing is a concrete target for revision. Original copper is retained in this test, and the removed added copper has zero area inside the locked DDR and secondary-reference regions. |

Direct repair corridors were found for: EXT_WAKEUP, GND, GPIO_IO, PMIC_POWER_EN, VDDS_DDR, VDD_3V3, VDD_MPU, VIN_5V, VSYS.

The B9 1.8 V feed is interrupted near module coordinates (-38.5, 26.7) mm by added CM4_3V3 routing on inner2. Added GPIO_IO routing cuts the 1.8 V distribution near the R16 feed. These cuts are outside the locked DDR copper. This supports rerouting the additions and restoring the original supply paths before considering any change to the locks.

## Decision

Keep the DDR and protected USB/SD/oscillator copper locked. Revise the added CM4_3V3/GPIO_IO routing, retain or restore sufficiently wide supply paths, and then generate one complete candidate for simultaneous verification. These tests do not establish that changing locked copper is required.

The positive results are individual-net reachability results. They do **not** prove that every repair can coexist, that a manufacturable trace path has been emitted, or that the resulting power distribution meets the voltage and thermal budgets. A successful release still requires the preservation guard, physical connectivity/clearance checks, DC-drop checks and an independent fabrication audit on the same final candidate.

## Fabrication verification

The earlier Gerber contour-parser rejection was traced to zero-area self-touching contours. The parser now accepts these only when filled area is preserved and still rejects crossing contours. An export ordering defect that erased annulus copper with later pour clearances was also fixed. The applied repaired candidate passes independent reconstruction of the exported copper, all plated holes, mask, paste and via tenting. Power revisions require fresh native and fabrication checks before acceptance.

## Reproduce / inspect

Analysis: `check-locked-routing-feasibility.py`. Reports:

- `dist/locked-routing-feasibility.json`: fixed-routing analysis.
- `dist/locked-routing-feasibility-narrow.json`: 0.10 mm study of the two difficult supply nets.
- `dist/locked-routing-feasibility-reroute-added.json`: read-only added-routing-removal study, including unchanged-lock area checks.

Each report records hashes of the active plan, routes, pours and rendered circuit. Hashes were checked again after all three studies. Board files were not modified or pushed.
