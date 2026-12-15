# Bounded PMIC relocation proposal on exact ADV v11

This packet performs read-only placement searches on native SHA-256 `8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3`. It changes no native, source, plane or via. `selected-poses.json` is an explicit proposed transform, not an accepted layout or fabrication input.

The cohort contains U_PMIC plus every C_PMIC_/L_PMIC member:21 components,89 lands, including all three switch inductors and three bottom capacitors. Each search evaluates504 rigid transforms against1,251 fixed pads, board edge, mounting bores, same-side native component envelopes and5,335 actual DDR signal segment/via primitives. Acceptance distances use core geometry minus radii. The0.5mm all-layer DDR screen is a placement guard, not a return-plane or PDN qualification. Existing non-DDR traces/pours/vias require separately checked rerouting.

`locked-rigid-result.json` finds no complete hard-constraint opportunity when processor/memory/connector, current ADV/AVC, oscillator and core-bulk references remain fixed. The best rigid point requires moving a core bulk capacitor out of the top layer. The first search is retained as a bounded rejection; it does not prove that every non-rigid layout is impossible.

The separately named sideflip proposal moves C_BULK_CORE1 from top to bottom at the same center(16.2,9.5), with a relative180° component rotation. **All global pad/port XY coordinates and source pin/net identities remain unchanged.** This is intentionally different from an X-mirror-only sideflip, which would reverse CORE/GND and intersect four opposite-net vias despite apparently symmetric geometry.

With that explicit additional move, the preferred rigid transform is180° about the original PMIC center(21.6,1), followed by translation(-1.4,+5.5). U_PMIC lands at(20.2,6.5). The screen finds zero board-edge, bore, projected-DDR or named hard-reference conflicts. All three SW paths can be transformed coherently by the native layout worker; preserving their geometry does not by itself qualify new power/return paths.

Eleven other retained references still conflict: C_BULK_MPU, C_LS_CT, C_LS_IN, R_GLOBAL_EN, R_PU_GPIO2, R_PU_GPIO3, R_PU_ID_SC, R_PU_SDA0, R_PU_WAKE, U_CM4_PG3 and U_LS. There are39 pad contacts and13 native-envelope body findings at this preferred point. It is **not an all-component placement pass**. The C_BULK_MPU conflict comes only from moving C_PMIC_LDO2; preserving MPU bulk and bending that small decoupler within the moved cohort is preferable to assuming the CPU bulk can move without review.

`check-sideflip.py` independently brute-forces the proposed C_BULK_CORE1 against fixed neighbors and DDR. Its two pads and body pass that limited screen. Four contacted retained vias have the correct net identities:908→GND520/521 and909→VDD_CORE518/519. This does not prove clearance against outer pours/traces. The core capacitor body screen expands its narrow native envelope to at least1.8×1.0mm; other component envelopes remain native bounds, not a new complete manufacturer-body survey. Underside height, mounted temperature, assembly access and full copper/PDN verification remain open.

The bore/body guard used here is0.5mm beyond the1.35mm bore radius. It does not establish screw/standoff clearance. A proposed additional4.5mm-head+0.2mm assembly target would reject C_PMIC_OUT2 around(26.1,14.5); the layout worker was asked to check a local capacitor move instead of moving a mounting hole. That extra target is a project design screen, not an asserted supplier requirement or a completed mechanical gate.

Three negative controls pass: a wrong native digest is rejected before output; corrupting a layer/index association is rejected before search; and an X-mirror-only capacitor proposal fails retained-via net compatibility on all four contacts while the narrower geometric opportunity still appears clear. The controls help prevent a visually plausible but electrically reversed sideflip.

Reproduce using Python with Shapely and single-thread environment settings:

```sh
python locked-rigid-search.py /path/to/v11-native.json.gz locked-rigid-result.json
python search.py /path/to/v11-native.json.gz sideflip-result.json
python check-sideflip.py /path/to/v11-native.json.gz sideflip-neighbor-audit.json
python emit-selected-poses.py /path/to/v11-native.json.gz selected-poses.json
python test-controls.py /path/to/v11-native.json.gz negative-controls.json
```

The raw49MB native is not duplicated. Reconstruct the exact v11 from its separately preserved source/delta. All scripts enforce its hash. The native worker owns actual transforms, trace retirement/rerouting and complete entrypoint checks. Manufacturing HOLD remains.
