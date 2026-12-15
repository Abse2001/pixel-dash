# IC manufacturing fields on incomplete native candidate

Candidate `27b3a465` adds reviewed mask margins to 148 new IC pads and 151 explicit paste records. Copper, placement and all other original records are asserted unchanged from `a88455da`. Its 299 IC manufacturing records exactly equal the independently exported and reviewed coupon. The current native schema passes all 971 newly generated records.

AVC copper remains a 0.25 mm circle with a 0.35 mm NSMD mask opening. Paste uses a 0.25 mm rounded square, radius 0.05 mm, represented by a 68-point global polygon. The TI drawing references a 0.125 mm stencil. ADV leads use 0.025 mm mask expansion and matching paste; the exposed pad uses 0.05 mm mask expansion and four 2 × 2 mm engineering windows (59.17% coverage). Factory stencil and full-board mask, CAM and body checks remain open.

Reproduce with `add-native-manufacturing.py`, then `verify-native-manufacturing.py` and `check-new-native-records.mjs`. The compact delta restores directly against immutable original `957df71c` using the existing compact-circuit-delta tool.

This increment retains A88455da's 66 disconnected metal nets, 97 short contacts, 352 spacing findings and 56 unplaced parts. It does not include the separate surface-pour trial. Manufacturing HOLD remains.

Integration independently restored the delta, repeated the strictly IC-scoped manufacturing-only comparison, and reran the current schema and actual global copper entrypoint on27b3a465. See integration-connectivity.json:971new records pass schema, but the checker itself exits1 with66disconnected nets and97short contacts. Full actual witnesses are retained and match earlier A884 after net/pair order normalization and12-decimal numerical comparison (not a DRC tolerance).
