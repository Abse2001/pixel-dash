Radius-aware native copper and an explicit DGK coupon alternative

This checkpoint changes checker primitives, not a board. `native_pad_geometry.py` models circles, straight/rotated rectangles, capsules and `corner_radius` rounded rectangles as a convex core plus a round dilation. DFM and NPTH distances use analytic core distances minus radii. Rendered connectivity and DC use explicitly inscribed arc polygons. Rounded pads no longer borrow copper from a square bounding corner. Nonfinite, negative, excessive and ignored-alias radius inputs fail closed. Degenerate inner cores become valid lines/points instead of empty boxes.

The installed converter uses **corner_radius** for SMT copper; `rect_border_radius` belongs to its plated-hole path and is not an SMT substitute. Both installed schemas retain the actual SMT field. No converter patch is needed. The actual imported converter bundle, not just its small index module, is pinned in `toolchain.json`.

The new helper is used by the actual feasibility/rendered-connectivity loader, analytic DFM and rail-drop loader. The supplemental NPTH checker inherits it from DFM. Reports bind the helper digest. A rounded/capsule DC run rejects old-style connectivity evidence lacking the matching helper hash. The checker still requires a passing fresh native connectivity report before solving. Existing DC reports remain evidence for their own older geometry implementation; this checkpoint does not requalify them.

The tests exercise real consumers:

- A legal0.09mm trace touching only a square corner connects with radius0 but disconnects with radius0.05; a true edge contact connects. The actual stock Gerber exporter and independent Gerbonara geometry reproduce all three outcomes.
- Actual DFM distinguishes the diagonal pad gaps0.138090/0.158801mm against0.15mm. Actual NPTH distinguishes0.190136/0.210847mm against0.2mm.
- Four pre-existing annulus/plane/trace contact and10µm-gap regressions pass.
- Eight malformed-input/stale-DC controls reject; three degenerate-core cases and a rotated-area check pass.
- Fresh source-bound original957df71c replay preserves206 nets/zero disconnected/zero contacts. Current v35 replay preserves230 nets/92 disconnected/162 contacts and remains FAIL. Compact replay receipts include exact inputs/tools/full generated-report digests; duplicate84MB copper dumps are not republished.

The separate actual placed DGK coupon starts from reviewed v25 coupon57d8de42. Its source/ports/placement remain unchanged; eight Cu pads gain explicitR0.05 and eight paste apertures become68-point rounded polygons. The new coupon SHA is in `field-change.json`. Actual converter output has eight BOTTOM rounded-Cu macros, maskR0.075 at+0.025mm per edge, and eight rounded paste regions. Gerbonara independently checks areas, bounds, unique registration and complete shapes. Missing radius, wrong radius and duplicated Cu position all fail after real converter runs. Both schemas preserve all16 Cu/paste records including the radius/points fields.

This is nominal geometry, not native adoption or factory acceptance. The proposed0.125mm stencil remains an engineering/process choice; solder, multi-package stencil compatibility and mating/thermal checks remain separate. Polygon connectivity uses32 segments per quadrant and can conservatively split a grazing true contact; microscopic foreign contacts also require the analytic spacing gate. DC still has its mesh/material/load assumptions and is not transient qualification. No full board/CAM, HDMI, power, thermal or boot pass is asserted. Manufacturing HOLD remains.

Reproduce with the pinned Python/Shapely/Gerbonara/SciPy and installed JS implementations:

```sh
python test-connectivity.py /path/to/source/pipeline/module controls
python test-dfm.py /path/to/source/pipeline/module controls
python test-primitives.py /path/to/source/pipeline/module primitive-controls.json
python build-coupon.py ../tca-dgk-independent-review/actual-placed-coupon.circuit.json .
node ../adv-pg-reference-review/export-coupon.mjs after.circuit.json cam /path/to/converter/dist/index.js
python check-cam.py after.circuit.json cam cam-review.json
python test-cam-controls.py /path/to/converter/dist/index.js
python test-cam-connectivity.py /path/to/converter/dist/index.js
node validate-coupon.mjs after.circuit.json /path/to/schema/index.mjs /path/to/nested/schema/index.mjs
python replay-native.py /path/to/new/module NATIVE_RAW_JSON SOURCE_BOUND_MODULE receipt.json --expected-native-sha256 SHA
```

The source-bound module supplies its matching plan/routes/pours and frozen DDR/secondary inputs. A generic unbound module is not an electrical net map for the recovered native. Reconstruct the original from its existing118-base/delta and source-map binder; reconstruct v35 using its separately preserved combined increment. Rerun the production export entrypoint with updated, explicitly pinned tool dependencies after integration; no fabricated downstream pass should bypass current source/body failures.
