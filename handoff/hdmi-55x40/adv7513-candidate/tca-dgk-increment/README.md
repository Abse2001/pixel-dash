# Routed same-device TCA9517 VSSOP candidate — INCOMPLETE board, manufacturing HOLD

Final native v29 SHA256 is `734c4aa3f21031611d355817072e93c581fa23136a2d31c2a01cc57daba302d0`. Its compact delta reconstructs against immutable recovered original `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`. The final native is locally `/workspace/hdmi-adv-tca-dgk-cap-route-v29/native-floorplan.circuit.json.gz`; raw50MB dumps are excluded from Git.

This is a component/routing increment from v16 (`3c7a1e27...`), before the separately preserved PMIC/control trials. It does NOT contain the PMIC NE moves, LT3041/LT3045 power proposals or qualified hardware OE interlock. Those sibling variants must not be described as a single combined completed board.

## Concrete change and primary evidence

The prior bottom SOIC TCA9517DR has max height1.75mm, exceeding the nominal underside1.5mm target. The same TI TCA9517 is offered as active-production `TCA9517DGKR`, VSSOP DGK8, -40..85C, max height1.1mm. Stock availability and actual mated minimum clearance/standoff/warpage remain unverified. Changing package also changes TI's reference thetaJA133.6→187.6C/W; this is not a board thermal measurement.

`manufacturer-contract.json` binds the downloaded TI SCPS242D PDF hash and DGK0008A4214862/A04/2023 drawing. Bare-body max3.1×3.1mm becomes conservative3.6X×3.4Y after asymmetric note allowances: interlead flash≤.25mm perXside, mold flash≤.15mm perYside. Earlier stage receipts used the superseded symmetric flash interpretation; they are retained as historical receipts, not the final physical contract.

`repackage-carrier-tca.py` intentionally changes only the device's MPN/supplier metadata and physical package children, preserving all eight source-port identities and nets. The old SOIC catalog mapping is removed. At bottom center(19,-16.5), the eight copper lands are1.4×.45mm,0.65mm pitch,4.4mm row-center separation. Top-view pin1 left/top is X-mirrored on bottom to right/top. PCB ports and eight paste records align with copper. The mask margin is.025mm. Rectangular land/paste corners omit TI's recommendedR.05 rounding; this process deviation, stencil qualification and full-board CAM remain on hold.

Root independent review commit `84acc0c` checked primary eight-pin semantics/geometry, all source-port full rows, actual converter Cu/mask/paste and both schemas on v25. `independent-review-binding.json` proves all35 TCA source/port/component/pad/paste/CAD records remain identical in v29. That projection does not inherit routing approval.

## Actual failures and repairs

| Candidate | Contacts | New short pairs vs v16 | Worse net groups vs v16 | Production DFM |
| --- | ---: | ---: | ---: | ---: |
| baseline v16 | 99 | — | — | 581 |
| v22 center18.5 | 103 | 4 | GPIO/limited3.3 | 585 |
| v25 shifted center19 | 99 | 0 | GPIO/limited3.3 | 581 |
| v27 local-cap target exclusion | 99 | 0 | GPIO/limited3.3 | 581 |
| v28 exact prior rail anchors | 99 | 0 | limited3.3 only | 581 |
| **v29 capacitor branch repair** | **99** | **0** | **none** | **581** |

All variants have72 disconnected nets. The initial four new pad/via shorts are retained. Moving the smaller package0.5mm right clears its pads, but a nearest-own-copper router initially joined isolated local islands. Merely excluding local bypass metal did not fix the true groups. The v28 repair reuses only the exact old v16 route endpoint anchors—GPIO(20,-11.5) and limited3.3(21.4,-7.1)—with the old native SHA and trace hashes bound and an assertion that each still touches actual same-net metal. Finally v29 adds a1.051105mm reconnect for C_I2C_B power, formerly attached to the retired old TCA route. Its exact group counts now match or improve v16. No new drills are used.

All12 current TCA/cap routes pass independent foreign-copper≥.1mm and foreign-drill≥.2mm checks. Corrected flash-inclusive package placement passes every drill-to-pad≥.2mm (minimum.325mm), foreign pads≥.15mm, projected DDR≥.5mm, board edge and proposed2.45mm screw-head radius. Other component bodies use retained native envelopes, so this is not an all-manufacturer body approval. The independent eight-land/source/port/paste checker passes, and three semantic/geometry negatives are rejected. Current-schema parsing passes all changed records.

The real production exporter still fails on581 global DFM findings, exit1, no artwork archives. These existing failures are not waived. `comparison.json`, source/protected invariants, actual checker summaries, compressed DFM/logs, deltas and every rejected trial are preserved. All original vias, source objects except the declared TCA MPN/supplier change, and fixed CPU/DDR/connector/board/hole objects remain byte-identical to v16; the approved DDR ledger passes. No calibrated EM solve, reference/return-path qualification, receiver measurement, new thermal qualification or hardware test is claimed.

## Replay

Restore the frozen v16 and original957df inputs. Run the repackage producer with `--center 19 -16.5`, then route all eight pins with `--existing-placement --refill-all-surface-pours`. Historical v27 excludes local capacitor goals; v28 adds `--route-pins 1 8 --goal-exclude-refs C_I2C_A C_I2C_B --goal-reference-native V16.json.gz --goal-reference-sha 3c7a1e27915f8de8891da74e3b1491ff0861decf653d9a263b6d44ecff2fd00b`. v29 uses `--reference C_I2C_B --existing-placement --route-pins 1`.

Run the changed-record schema checker against original957df, real connectivity helper, check-tca-dgk.py, check-tca-placement.py, check-carrier-routes.py, audit-native-floorplan.py and pinned actual export helper. Tool hashes and production locks are recorded. Check from actual native bytes, not the older routing plan or package geometry alone. The route guard requires≥2GB free and bounded grids; no solver is launched.

The top-level `integrate-lt3041-power.py` is a preserved historical, UNEXECUTED draft: compile-only, no native adoption or route result. Its older source/placement manifest must be reviewed against the changing power contracts before use. It did not generate any candidate in this packet.

## Remaining board blockers

The56 generic ADV passives are still unplaced. Full PMIC/global rail routing, the recorded GPIO-sourced AVC VCCA over-budget condition, regulator/filter/capacitor qualification and the hardware PG/OE isolation gate remain open. The RAW VCCA alternative is not implemented here. Actual mated underside clearance and eventual CPL metadata need verification. The separately preserved power/PMIC trials are not combined into this native. Calibrated HDMI fixture/decks and physical mounted-receiver/settling evidence remain unavailable; this change does not qualify HDMI or manufacturing.
