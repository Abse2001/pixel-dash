# SI binding after exact layout transfer

The 18-part transfer at `9a0770dafd6e6566cef6ca981601199b2ca7990f` restored the previously missing exact native layout. `bind-exact-si.py` independently verifies the actual 50,290,609 native bytes against SHA-256 `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8` and counts 13,387 records. The transferred TX2 pilot receipt is structurally identical to the receipt in the already preserved sealed pilot archive. Its plan declares this exact native identity; all 12 raw capture hashes verify. This closes the missing native-byte identity check. It does not reproduce the absent deck extraction or native solver run.

Reproduce from this repository with NumPy-independent standard Python:

```sh
git show 9a0770dafd6e6566cef6ca981601199b2ca7990f:handoff/hdmi-55x40/tx2-pilot-receipt.json > /tmp/transferred-tx2-pilot-receipt.json
python3 handoff/hdmi-55x40/continuation/bind-exact-si.py /workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json --transfer-receipt /tmp/transferred-tx2-pilot-receipt.json
```

`exact-si-binding.json` records canonical hashes of the final authored TMDS trace records, all changed trace IDs and all 124 changed pour records relative to the archived 118-site geometry. Those pour changes prevent inferring unchanged return paths from unchanged signal centerlines. TX0 trace records match the 118-site layout; TX1, TX2 and CLK contain changed trace records. No earlier arbitrary-geometry calibration is inherited.

| Pair | P same-layer centerline sum (mm) | N same-layer centerline sum (mm) |
| --- | ---: | ---: |
| TX0 | 16.264811 | 16.136831 |
| TX1 | 15.903889 | 15.469052 |
| TX2 | 18.323562 | 18.032763 |
| CLK | 15.171704 | 14.112248 |

These sums count consecutive same-layer wire-node distances in authored records, excluding via barrels, pads and fixture tabs. They are geometric inventories, not electrical delays or differential skew measurements. Their purpose is to bind future extractions to the actual restored revision.

The new transfer supplies delta parts and the pilot receipt, not new native decks, calibration standards, matched-line reference inputs or solver tools. The exact native can now support fresh extraction, but the original extraction/deck producer dependency chain remains missing. Solver, full-path reflection/transmission, actual return paths, receiver settling and physical qualification remain open. Manufacturing hold remains.
