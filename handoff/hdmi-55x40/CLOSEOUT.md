# MS7210 — engineering files checked; assembly order not cleared

**Readiness correction:** actual JLC Gerber processing, parts availability/matching and final placement preview are still unverified. The engineering-file pass does not clear a complete assembled order for payment. [Live status](prototype-order/live-order-status.json). No upload or order occurred; upload approval is pending.

**The default board is the normal 55 × 40 mm CM4 outline, fully routed with the original MS7210.** No rails, panel, extra fiducials or tooling holes were added to the unit board. Use the [single-board order packet](prototype-order/README.md), [passing readiness result](prototype-order/order-readiness.json) and [normal order settings](prototype-order/ORDER-SETTINGS.md). The live automatic editor currently shows V-CUT-only; a compliant routed assembly handling path is not yet accepted in a live quote. Custom panel work remains optional and parked.

The native remains **4f2e744a**. All 13 production Gerber geometry files, including the exact outline, are **byte-identical to the reviewed original export**. Both drill files retain all 1,027 via and four mounting-hole tool/coordinate commands; only absolute-mode header placement was normalized. The clean ZIP excludes two optional legacy drawing files. The single-board BOM/CPL contains 265 original references and 53 selected MPN/code pairs, with no panel suffixes or coordinate offsets.

## Checks completed

- Original actual export: 206 connected nets, zero opens/shorts, 19 checks including CAM passed.
- Actual single-board packaging/readback and independent peer pass: 15 production members, unchanged geometry/drills, all 265 BOM/CPL placements matched.
- Full 53-part sourcing audit completed. Three historical gaps have exact external distributor routes; the fourth uses a documented **TPS65217DRSLR → DRSLT** procurement overlay. TI proves the same TPS65217D/RSL48 device, different reel quantity. No circuit, HDMI chip, pin or firmware change; stock is unreserved.
- Published filled/capped via and 80 µm stencil choices documented. Lower connector paste volume versus Hirose's 120 µm recommendation is an explicit prototype process choice, with first-build SPI/fillet inspection; no supplier-email gate.
- Fresh four-lane quick simulations rerun: representative 5 µm impedance 96.0–107.5 Ω; trace-only skew 0.93–7.66 ps. All 57 original TMDS records unchanged; favorable moderate-confidence PCB-only assessment.
- MS108 original build passed 110 checks. Final image compressed/raw stream hashes match; 50 fresh actual init-script dry-run transactions match the reference and reject the old byte order. No physical boot claim.

## Normal order flow and first hardware

Match actual quantities/attrition/stock and inspect the normal placement/CAM preview against the supplied pin1/A1/outline witnesses when an order is separately authorized. The automatic editor's visible V-CUT-only mode is unsuitable for the close-edge copper; a routed handling path still needs to be selected in the actual order, keeping each unit55 ×40 mm. No advance supplier email or additional custom-panel design is required.

Protected first hardware must establish actual HDMI/PCLK, boot/DDR, power/contact sharing and thermal/transient behavior. **The full 600 mA-each output guarantee remains unproven.** The retained internal stress assumptions exceed the necessary 1.8 A aggregate input-contact limit even ideally; they are not measured normal consumption. Do not exceed 0.300 A per contact or silently waive the target. [Power/bench matrix](original-ms-preorder-decision/README.md).

These are ready inputs for a first protected engineering prototype, not production electrical qualification. No order, payment, vendor contact or design upload occurred. Earlier review-email and custom-panel proposals remain preserved as history and are superseded by the current single-board instructions.
