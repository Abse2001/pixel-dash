# Independent AUX power-package and manufacturing coupon review

This packet reviews the 23-part AUX source fragment after the true-inductor field correction, SHA-256 `8e887c6822b5cb4856893269c8f0c4b6d376923be6b532a71d9b3ba70b5bf6ff`. The source remains an incomplete alternative architecture; none of this adopts it into the recovered MS7210 board. No new board routing, drilling or component placement is performed here.

The independent package audit passes 73 source-pin, top-view land-envelope, bottom-mirror, exact MPN and maximum-body checks for TPS259470LRPWR, TPS2553DBVR and TPS62824ADMQR. A deliberately unmirrored bottom eFuse is rejected. The dimensions were transcribed from primary TI drawings and the rendered pages were visually inspected. The existing rectangular copper unions omit the drawings' typical R0.05 corner rounding. This is an explicit engineering deviation, not a claim that the native rectangles exactly reproduce the rounded manufacturer land pattern.

The original generic 85% rectangular paste does not reproduce these package drawings. `add-manufacturing.py` produces a separate, strict-input manufacturing candidate. All 66 original copper rectangles and all source/port/placement records remain unchanged. It changes the mask margin on the three ICs and replaces their 26 old rectangle paste records with 24 rounded polygon records:

- RPW eFuse: four rounded middle lands, four rounded L unions, and two separated windows on each IN/OUT power land. The power windows are 0.28 × 1.06 mm centered at y = ±0.63 mm, leaving a 0.20 mm paste gap. The dimensioned square-corner L envelope is 0.249375 mm²; its rounded polygon is about 0.24668 mm². The rounded geometry is an explicit approximation of the dimensioned TI example; no assembled solder-volume pass is claimed.
- DMQ buck: six 1:1 dimensioned rounded paste windows, R0.05 mm.
- DBV limiter: six 1:1 dimensioned rounded paste windows, R0.05 mm.

RPW and DMQ use explicit +0.025 mm NSMD mask expansion, within the TI alternative example's 0.05 mm maximum. Their preferred SMD alternative is not claimed. DBV uses +0.05 mm, within its preferred NSMD example's 0.07 mm maximum. Radius arcs are represented by 16 segments per quadrant; maximum inward chord error is about 0.000061 mm.

The actual installed circuit-json-to-gerber export function is exercised before and after. Independent Gerbonara parsing confirms unchanged copper, reviewed mask apertures, all 24 polygon positions, bounds and areas, and the eFuse split windows. Both installed circuit-json schemas retain all 128 pad/paste records and manufacturing fields. A real export restoring unsplit eFuse paste is rejected by the independent CAM checker. These are library-level coupon checks, not the real full-board export entrypoint or a new common-native CAM pass. The existing full-board exporter and recovered-board gates remain separate.

TI's RPW example is based on a 0.100 mm stencil, while DMQ and DBV examples use 0.125 mm. This candidate explicitly requires a step stencil or a separately qualified assembly process; no global stencil thickness is silently chosen. The previously reviewed AVC 0.125 mm and ADV exposed-pad apertures must be included in that same process decision. Remaining passive paste in this fragment stays at the producer's 85% rectangles and is outside this three-IC qualification scope. No stencil fabrication file or factory process approval is asserted.

Reproduce using Python with Shapely/Gerbonara and Node with the installed converter/schema modules, replacing paths as appropriate:

```sh
python audit-packages.py inputs/aux-fragment.json package-audit.json
python add-manufacturing.py inputs/aux-fragment.json aux-manufacturing-fragment.json
node export-coupon.mjs inputs/aux-fragment.json before /path/to/circuit-json-to-gerber/dist/index.js
node export-coupon.mjs aux-manufacturing-fragment.json after /path/to/circuit-json-to-gerber/dist/index.js
python check-cam.py before after cam-positive.json
node validate-coupon.mjs aux-manufacturing-fragment.json /path/to/circuit-json/dist/index.mjs /path/to/tscircuit/node_modules/circuit-json/dist/index.mjs
python run-negative-controls.py /path/to/circuit-json-to-gerber/dist/index.js
```

`source-review.json`, `toolchain.json` and `artifacts.json` bind primary documents, tool implementations and retained files. Manufacturer PDFs/renders and build caches are not republished. Copper connectivity/clearance, full BOM, regulator dynamics/Ceff/thermal, return paths, HDMI and hardware boot still require their own evidence. Manufacturing HOLD remains.
