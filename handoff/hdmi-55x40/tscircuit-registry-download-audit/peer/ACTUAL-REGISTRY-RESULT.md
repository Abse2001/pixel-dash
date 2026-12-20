# Actual official-registry downloads: two distinct results

## Checked order ZIP from registry file page — PASS

The actual browser download `25304729-4606-41a5-90a5-2eb3405ff9ec` is6,635,872bytes, SHA256 `f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898`.

All three production members are independently byte-identical to the checked GitHub order files: `BOM.csv`, `CPL.csv`, `MS7210-CM4-55x40-gerbers.zip`. This proves exact geometry/commands/apertures/pours/cutouts/drills, all265 identities and positions/sides/supplier rotations including seven fixes, and the PMIC T-carrier overlay without a tolerance waiver. `README.txt` and `ORDER-FILES-SHA256.json` are explicitly additional instructions/integrity metadata. Receipt: `registry-checked-order-zip-parity.json`.

## Ordinary Download → Fabrication Files for0.9.7 — NOT exact

The independently reviewed actual browser-generated ZIP is30,918,204bytes. Its15 production member names map directly, with two additional optionalFab drawing layers. No ZIP copy or extraction was made.

- All265 reference sets, MPNs and LCSC codes match, including TPS65217DRSLT/C544571. However, all265 `Footprint` labels are supplier codes instead of the checked package labels, e.g C155745 instead of0201.
- All265 sides and supplier rotations match, including seven fixes.61 reference centers differ solely from rounding to3decimalmm; maximum absolute axis difference0.0005mm. No precision waiver was applied; this is not exact parity.
- Eight production layers/drills are physically proved equivalent through ordered primitives or all-dark order-independent unions: both silk layers, both masks, bottom paste, outline, both drill files.
- All six copper layers have identical expanded primitive multisets, including polarity, but drawing order changed. This bounded review does not claim ordered dark/clear equivalence from a multiset alone. No actual copper defect was demonstrated.
- Top paste uses a changed primitive decomposition. A representative old rectangle+two circles is a new obround/round-stroke line at the same center/envelope; different primitive counts alone do NOT prove changed paste geometry. Full shape-union equivalence was not pursued after the byte-exact checked ZIP was independently established.

`registry-0.9.7-parity.json` preserves the strict initial comparison; `physical-arbitration.json` separates command/decomposition/order differences from proved physical equivalence. The two ordinary-generated and checked-preserved downloads must not be conflated. The exact registry-file ZIP is verified; the ordinary generated button has not achieved exact checked-file parity.

Verifier parser handling was corrected to avoid unnecessary same-MM aperture conversion and to recognize the actual `JLCPCB Part #` header; no geometric difference was waived. The self-control allows harmless header changes and rejects wrong rotations, wrong PMIC code and missing copper. All input/output hashes are retained. No native, canonical repository, publication or order was changed by this reviewer.
