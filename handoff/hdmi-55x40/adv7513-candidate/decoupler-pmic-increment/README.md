# INCOMPLETE decoupler and PMIC increments — manufacturing HOLD

This packet preserves actual native edits and failed production checks. It does not replace the recovered MS7210 original `957df71c...fbd8`, or qualify the ADV architecture. Compact deltas reconstruct against that exact original with the preserved `compact-circuit-delta.py`; raw 50 MB native files are intentionally excluded.

| Increment | Opens | Actual copper contacts | Actual production DFM findings | Artwork |
| --- | ---: | ---: | ---: | --- |
| prior v11 `8e7deae0...` | 72 | 102 | 591 | none |
| decouplers v16 `3c7a1e27...` | 72 | 99 | 581 | none |
| PMIC v17 `3affd4be...` | 86 | 143 | 755 | none |
| PMIC repair trial v18 `c4c22f28...` | 86 | 144 | 759 | none |

Counts across different checkers are not interchangeable. All production exports exited 1 at the real analytic DFM gate; no Gerbers/archive were generated. Current-schema parsing passes all changed records, including original records modified by relocation. This is syntax evidence, not electrical or fabrication approval.

## Decoupler increment

`move-carrier-decouplers.py` mirrors only the two existing fitted CL05B104KO5NNNC 100 nF 0402 capacitors and their children to bottom: C_I2C_A (20,-12.9), C_I2C_B (15.7,-13.3). Both source MPNs/values and all unrelated input records remain unchanged at the placement step. The earlier v12 poses were rejected by real copper/via findings. `find-decoupler-placement.py` screens actual non-pour copper, every drill-to-pad gap, package bodies and projected DDR guard.

`route-carrier-i2c.py` then routes both capacitor pins to actual same-net copper with no new drills. A power/ground lengths are 0.564574/1.562983 mm; B power/ground lengths are 0.020116/0.538633 mm. The 0.020116 mm connection joins already adjacent correct-net metal. The independent route checker passes all 12 TCA/cap traces with foreign copper/drill guards. Production DFM still has 581 findings.

Important newly identified mechanical hold: retained bottom TCA9517DR SOIC max height is 1.75 mm, exceeding the nominal 1.5 mm underside target. The TI SCPS242D order table includes the same TCA9517DGKR in DGK VSSOP8, max height 1.1 mm, -40..85 C. That is a future intentional footprint/routing change, not implemented in this packet. Neither package drawing nor nominal allowance proves actual mated assembly clearance/warpage.

## PMIC trial

`move-pmic-cohort.py` rotates the 21-part/89-land PMIC+all three inductor cohort 180 degrees about the old (21.6,1) pivot, then translates (-1.4,+5.5), giving U_PMIC (20.2,6.5). Seven exclusive top local traces move rigidly; all three switch trace lengths, widths and layers are conserved. C_BULK_CORE1 moves top-to-bottom with relative 180-degree orientation while keeping its global pad/port XY and source identities, retaining the four existing same-net CORE/GND via positions. All source objects, existing vias and copper pours stay identical. Approved 18-record DDR ledger and 1,402 original fixed CPU/DDR/connector/mechanical objects pass the producer invariants. Global interlayer VSYS and rail reconnection remain open.

v17's LDO2 (18.4,3.2) overlaps fixed C_BULK_MPU, explicitly rejected. v18 moves it to (18.4,2.2), eliminating that body overlap but the independent postcheck finds only 0.0625 mm from its pad 735 to drill m_via_381, below 0.2 mm. v18 moves OUT2 to (23.5,12.8) away from the proposed 2.45 mm screw-head radius, but its body overlaps still-unmoved U_CM4_PG3. Both failures are retained. Independent `check-pmic-move.py` also asserts unchanged sources/vias/pours, CORE pad/port XY and all three switch lengths against the actual input bytes.

The PMIC variants regress full connectivity/clearance and are NOT promoted over v16/v11. Further control-cohort placement and real rail rerouting are required. Existing old global copper is not hidden merely to improve counts.

## Actual entry points

Use the pinned virtualenv Python for Shapely 2 and run:

```
python run-native-connectivity.py CANDIDATE.json.gz CHECKER_OUTPUT
node check-new-native-records.mjs CANDIDATE.json.gz CIRCUIT_JSON_MODULE EXACT_ORIGINAL.json
python audit-native-floorplan.py CANDIDATE_DIRECTORY
python run-actual-native-export.py PINNED_PRODUCTION_REPOSITORY CANDIDATE_DIRECTORY CHECKER_OUTPUT NODE_MODULES EXPORT_OUTPUT
python check-pmic-move.py V16.json.gz PMIC_VARIANT.json.gz RECEIPT.json
```

Actual export helper rejects changed production tool hashes, binds source pad identities from the native candidate and requires the expected observed DFM failure. Receipts preserve full hashes. Production source SHA locks and converter sources are in actual-export receipts; these trials used `/workspace/hdmi-aux-footprint` as the pinned production repository, not an older exporter from the candidate worktree. No calibrated HDMI solve, thermal/PG qualification or physical hardware evidence is claimed.
