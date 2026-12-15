# LT3041 independent reference footprint and actual manufacturing coupon

This is a library reference for the conditional carrier-LDO alternative. It places two isolated IC copies on a synthetic coupon, one on each side, to check pin orientation and actual converter behavior. It does not add a regulator or its external network to the board. It contains no active netlist, routed copper, drills, board outline or production assembly option.

The primary source is ADI LT3041 RevA, SHA-256 `35dda1deb2ffc9e20545ebe2aefd2fbd690cf9b04e8772290fd4991a4b8ef584`, https://www.analog.com/media/en/technical-documentation/data-sheets/lt3041.pdf. The rendered pages7 and36 were visually inspected. Figure3 is a TOP view with the long axis vertical. Figure98's package outline is a BOTTOM view with the long axis horizontal. For the horizontal top footprint used here, pin1 is bottom-left, pins1–7 run left-to-right along the bottom, and pins8–14 run right-to-left along the top. Bottom artwork mirrors X. Copying the package bottom view directly into top artwork swaps pin identities despite an apparently symmetric copper drawing.

The recommended land dimensions are 0.25 × 0.70 mm on a 0.50 mm pitch, with row centers at y=±1.45 mm. The GND exposed land is 3.30 × 1.70 mm. Maximum package body is 4.10 × 3.10 mm and maximum height 0.80 mm. The exact primary ordering-table part is LT3041ADE#TRPBF; sourcing and stock are not asserted. All 15 pin functions, including separate OUTS and GND exposed pad, are bound by the independent reference checker.

`build-coupon.py` first emits the reference copper without explicit manufacturing fields. It then produces a separate mask/paste candidate. Every original copper, port, source and placement field remains unchanged. Explicit +0.025 mm mask openings are an engineering choice. The 14 lead paste openings per side are 1:1 rectangles. The EP uses four 1.35 × 0.65 mm windows at offsets (±0.8,±0.45), giving 62.57% area coverage. This is an engineering windowing proposal, not an ADI stencil pattern or factory process approval. A nominal 0.125 mm stencil gives a rectangular lead aperture area ratio about0.737; release requires actual stencil/process review. The separately reviewed RPW eFuse's 0.100 mm example still needs a step stencil or qualified process; this coupon does not erase that requirement.

The actual installed circuit-json-to-gerber function produced the retained before/after artwork. Gerbonara independently parses all six Cu/mask/paste layers: 15 copper and mask objects per side, 18 paste objects per side, unchanged copper, correct lead registration and four EP windows. Both installed circuit-json schemas retain all 66 pad/paste records and their fields. The package checker passes193 pin/function/geometry checks. A wrong bottom pin map is rejected even though symmetric copper can look correct. A real export replacing the four top EP windows with solid paste is rejected by the CAM checker.

These checks establish a reusable reference; a new full-board fragment must still be compared against it, including any declared rotation or bottom-side placement. Factory CPL zero-angle, stencil release, solder quality, EP thermal vias, complete support components, hot capacitance/ESR/ESL, high-impedance SET guard/Kelvin layout, startup/reverse behavior and full native/CAM gates remain separate. Manufacturing HOLD remains.

```sh
python build-coupon.py .
python audit-coupon.py after.circuit.json package-audit.json
node export-coupon.mjs before.circuit.json before /path/to/circuit-json-to-gerber/dist/index.js
node export-coupon.mjs after.circuit.json after /path/to/circuit-json-to-gerber/dist/index.js
python check-cam.py before after cam-positive.json
node validate-coupon.mjs after.circuit.json /path/to/circuit-json/dist/index.mjs /path/to/tscircuit/node_modules/circuit-json/dist/index.mjs
python run-negative-controls.py /path/to/circuit-json-to-gerber/dist/index.js
```

Python artwork checks require Gerbonara. `toolchain.json` records implementations; `artifacts.json` records the retained files. No manufacturer PDF or rendered page is republished.
