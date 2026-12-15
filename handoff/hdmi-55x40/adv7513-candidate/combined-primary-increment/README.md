# Combined ADV candidate — incomplete, manufacturing HOLD

Actual v35 native SHA256 is `0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d`. The compact delta reconstructs against immutable original957df. Local native is `/workspace/hdmi-adv-combined-primary-v35/native-floorplan.circuit.json.gz`. No raw50MB dump is committed.

## Composition and preserved constraints

This separately named candidate combines primary-body control/PMIC foundation v26 (`8b769a29...`), reviewed TCA9517DGKR v29 package/12 carrier routes (`734c4aa3...`), and explicit U_EXTRST exact-order ECO v30 (`68d425b4...`). It is not a replacement for original MS7210 or a qualified complete ADV board.

`combine-primary-controls-tca.py` requires all four full input hashes, including original route reference v16. It first proves every package/wire object to be replaced is unchanged in the foundation relative to v16. It copies only35 package/source records,12 route records and the declared reset-supervisor source ECO. It never imports any sibling copper pour. Both exact old rail anchors must still touch actual retained same-net metal. All12 routes are checked against the actual foundation's foreign non-pour copper and drill guards before accepting their projection.

Foreign surface-plane scope is freshly evaluated at every imported route and TCA/cap land. Existing foundation clearance already meets0.1mm (minimum relevant gap0.100878341mm), so every original foundation pour is retained byte-identically. No positive-area cut is needed, no DDR plane is rebaselined, and2918 foundation fixed/via objects plus the approved18-record DDR ledger remain unchanged. This is not whole-native SI/reference/return-path qualification. Parent power/PG proposals remain unadopted.

## Empty-geometry guard regression and controls

The first strict draft rejected an empty removed-geometry distance. A diagnostic overlay branch could falsely skip NaN because `NaN < threshold` is false; it is rejected, not adopted. Another strict draft rejected that path. Existing optional0.101mm buffer overlays touched already clear antipad boundaries, producing no actual removed copper. The final producer checks actual required clearance first and preserves the exact original record when it already passes. It also preserves a truly zero-area boundary-touch record unchanged. Any genuine required cut must have positive finite removed area AND finite DDR distance≥0.5mm; empty, NaN and sub-threshold genuine-cut negative controls all reject. This is a computational guard correction, not a relaxed manufacturing clearance or a silent plane substitution. Historical diagnostic receipts, including explicitly nonstandard NaN drafts, are quarantined under rejected-cut-drafts. Rejection describes the validation at that time: pre-cut prototype bytes can equal the final native because no plane edits were ultimately required. The diagnostic9ff465 overlay variant is not the final native. Actual empty Shapely geometry and genuine rectangle-cut negative controls are separately bound to the current guard function.

## Actual results and gate versions

| Check | Result |
| --- | --- |
| Changed-record current schema | pass |
| Actual12 carrier/cap route guards | pass |
| Actual copper vs foundation v26 |92 disconnected nets/162 contacts, unchanged; no new short pairs or worse groups |
| Legacy analytic entrypoint `export-native a4bf09...` |857 DFM findings, exit1, no artwork |
| CURRENT v2 entrypoint `export-native 1e71a7...` |rejects source completeness:168 failures,56 unplaced sources, exit1, no artwork |
| Standalone frozen all-body v2 `0492a5...`/catalog `b87e72...` |235 components,187 known envelopes,38 unknowns,9641 same-side pairs,0 axis failures,5 known-body conflicts; FAIL |

The current v2 entrypoint stops before its body and analytic gates. The standalone body run is separately reported, and the old analytic run is retained only as a labelled same-gate comparison with v26. Counts from different gate versions/checkers are not interchangeable. All source/body failures remain; no caller-created exemptions or native bounding-box fallbacks are supplied.

The five known conflicts are U_RUNPG/R_PU_RUN_PG, U_CM4_1V8/C_CM4_1V8_IN, U_CM4_1V8/C_CM4_1V8_OUT, U_CPU_COLD/C_CPU_COLD and U_CARRIER_DISCHARGE/C_CARRIER_DISCHARGE. Unknown exact body contracts include MT41K512M16VRP-107 IT:P, TPS65217DRSLR, ADV/AVC, new power parts and others listed in unknown-body-contracts.csv. Unknowns are failures, not zero-size bodies. Source/MPN proof and physical placement for those parts remain open.

## Reproduction and remaining work

Restore the four frozen inputs, then invoke `combine-primary-controls-tca.py FOUNDATION_V26 WIRE_V29 ORIGINAL_V16 SOURCE_ECO_V30 OUTPUT_DIRECTORY`. It has a2GB free-disk guard and180-second CPU bound. Run changed-record schema, run-native-connectivity.py, check-carrier-routes.py and audit-native-floorplan.py on actual output bytes.

For current production behavior use `run-v2-native-export.py` with the frozen repository gate set; it verifies tool hashes before AND after staging. Frozen v2 tools, catalog, registry and checksums are preserved here. Separately call all-body checker on decompressed RAW JSON with `--expected-native-sha256 0a5db20fdaf9821f4acc230e22bb55caf72caba06767f4dcafec19f9b2293a1d`. The archived analytic-only run-actual-native-export.py hash is available at commit c888eff; the current production helper was upgraded to v2 at a2dd1ff. Use the older pinned checkout for that historical run, not the current helper. Receipts bind both gate families and every actual input hash.

The known GPIO-sourced AVC VCCA over-budget condition, new power architecture/thermal/capacitor/filter qualification, hardware PG/OE isolation and body/CPL/assembly issues are not fixed by composition.56 ADV sources remain unplaced; routing still has92 opens and162 contacts. Calibrated HDMI fixture/receiver/return-path/settling inputs and physical evidence remain unavailable. Manufacturing HOLD; no contact, order, build-ready declaration or merge.
