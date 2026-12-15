# Independent ADV / AVC footprint and manufacturing-coupon review

This packet concerns the explicitly incomplete native candidate a88455da85cf89ce6e508559c1e20568b0846301faea03e5669ee7d0079a3f17. It does not replace the recovered957layout or qualify a routed board. The candidate's known opens, short contacts and unplaced components remain in its separate native-increment packet.

## Actual drawing and pin-map checks

Rendered ADI ADV7513 RevB package/pin drawings and TI SCES552E package/board/stencil drawings were independently inspected. `audit-ic-footprints.py` checks all148actual native pads through physical PCB ports and authored source-net identities:65ADV lands on top,83AVC lands on bottom. It verifies the drawing-derived pitch/positions, missingG3ball, exactMPNs, body maxima, layer/port agreement, RGB565 expansion and isolation-channel pin-net contract. All checks pass on a884. An actual X-mirror of both AVC pads and PCB ports is rejected at all83balls. This is not a copper-connectivity or factoryCPLzero-angle approval.

The ADV0.3×1.5mm gullwing lands remain an engineering choice. Package-derived nominal minimum toe/heel/side extensions are0.4/0.15/0.015mm before fabrication and placement tolerances. The solderability tolerance stack, paste process and thermal-via/EPvoiding still require review. Neither the data sheet nor this script grants factory acceptance.

## Actual converter coupon and correction

`extract-ic-coupon.py` creates a574record footprint-only fixture from the exact candidate. The real circuit-json-to-gerber0.0.125 originally emitted148copper pads and1:1mask openings but no paste flashes. Explicit supported fields now give:

- AVC:0.25mm round copper,0.35mm round NSMD mask openings, and0.25×0.25mm rounded-square paste regions with0.05mm corners.
- ADV:0.025mm gullwing mask margin,0.05mm EP mask margin;64lead paste rectangles and four2×2mm EP windows at±1.2mm offsets (59.17% EP coverage). The EPwindow stencil is a separately identified engineering choice.

Visual inspection of TI's stencil page28 corrected an earlier circular-paste inference before integration. The manufacturer example uses rounded squares and a0.125mm stencil. Final AVC polygons use16segments per quarter arc (maximum inward approximation0.0000603mm). Both actual schema versions preserve every manufacturing field, including polygon points, across299pads/paste records.

Independent Gerbonara parsing verifies unchanged copper geometry, aperture sizes, lead paste registration, EPwindows and all83rounded-square regions. Positive coupon checks pass. Actual omitted-paste and circular-paste variants are rejected for the expected reasons. The converter package is0.0.125; its generated Gerber header still says0.0.124, which is recorded rather than mistaken for the executed package identity. This direct-library coupon is an integration test, not the full release exporter; the full new board must still run through the real export/CAM entry point after routing.

## Reproduce

Reconstruct a884 using the sibling `adv7513-candidate/native-increment/README.md`. Run these tools in order: `extract-ic-coupon.py NATIVE COUPON.json`; `add-coupon-manufacturing.py COUPON.json MANUFACTURING.json`; `export-coupon.mjs INPUT OUT CONVERTER_DIST_INDEX_JS` for both inputs; `validate-coupon.mjs MANUFACTURING.json SCHEMA_MODULE...`; `check-coupon-cam.py BEFORE AFTER REPORT.json` with the project Gerbonara/Shapely Python environment. The manufacturing helper accepts only the reviewed coupon hash and must not be applied to an entire board. Both sourceJSONfixtures and actual plotted before/afterGerbers are retained. The candidate-native raw49.7MBfile is not duplicated here.

Original source PDFs, full extracted text and rendered pages remain local review material; only derived numerical contracts, public manufacturer links and source hashes are preserved. `manufacturer-source-review.json` records exact source identity and pages. The connector-source review separately records the verified Hirose current/temperature constraints, without claiming a higher few-contact rating or vendor contact.

Full-board mask registration, stencil release, body/lead interference for every changed placement, real CAM/netlist/power/SI and physical tests remain open. All packet verdicts explicitly retain manufacturingApproval=false.
