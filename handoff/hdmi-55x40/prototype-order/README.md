# MS7210 — normal CM4-size single-board order packet

**Current checked 512 MB prototype — 0.9.8-hdmi-512m-prototype:** [Download the exact order ZIP from tscircuit.com](https://tscircuit.com/abse/am3354-ddr3-module/blob/dist/order/MS7210-CM4-55x40-512MB-prototype-order.zip?version=0.9.8-hdmi-512m-prototype). Use the file Download icon. All four real file downloads and the full native match checked GitHub bytes; Samsung K4B4G1646E-BYMA/C2940213 and all rotation fixes are included. [Publication/readback receipts](../ddr512-samsung-candidate/tscircuit-publication/).

The default order producer/verifier now selects Samsung512 and `single-board-samsung512`; the original1GiB packet below is preserved as an archive. The original MS7210 and every physical PCB record remain unchanged. All remotely verifiable controlled-prototype gates pass; physical qualification remains first-hardware work.

**Archived 1 GiB prototype download — 0.9.7-hdmi-order:** [Download the exact order ZIP from tscircuit.com](https://tscircuit.com/abse/am3354-ddr3-module/blob/dist/order/MS7210-CM4-55x40-prototype-order.zip?version=0.9.7-hdmi-order) using the file download icon beside its name. Actual browser download matches the checked GitHub Gerber ZIP, BOM and rotation-corrected CPL byte for byte (outer ZIP SHA256 `f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898`). Use this preserved file; the top-level regenerated Fabrication Files command has documented metadata/rounding differences. [Download audit and reproduction](../tscircuit-registry-download-audit/README.md). This is the unchanged original routed MS7210 prototype, with physical qualification still to be performed; it does not mark an assembled production order accepted. Historical release/hold statements below retain their original scope.


**Corrected engineering-prototype order files are ready; the live assembly order has not been accepted.** The [new supplier-aware rotation fix](evidence/rotation-fix/README.md) now runs in the actual production packaging entry point, with pinned `circuit-json-to-pnp-csv@0.0.23`, explicit strict mode, seven corrected TOP rotations and full265-placement readback. The board remains fully routed and unchanged. Normal assembler placement/handling preview and exact checkout stock/quantity checks remain unobserved; no new quote, upload or order was started. [Current status](live-order-status.json).

**Default deliverable: one 55 ×40 mm board, the normal CM4 outline.** No customer panel, extra board area, rails, fiducials or tooling holes have been added to this board. Assembly handling remains unverified in the live order flow; the automatic editor currently exposes V-CUT only, not a verified routed option. The original routed MS7210 and native4f2e744a remain unchanged.

The [readback result](order-readiness.json) verifies this **single-board engineering-prototype** packet, including the corrected supplier-reference CPL. Live factory acceptance remains separate. It is prepared for a protected first engineering prototype. Physical HDMI/PCLK, power/contact/thermal and boot/DDR performance—and the full 600 mA-each guarantee—still require first-hardware qualification. No order, payment or vendor email occurred. A prior approved Gerber-only upload processed successfully; BOM/CPL were not uploaded, terms were not accepted, and the quote workflow was stopped by the user.

## Order files

Download the [complete corrected prototype order package](single-board/MS7210-CM4-55x40-prototype-order.zip), then extract it and use the three enclosed files together:

- [MS7210-CM4-55x40-gerbers.zip](single-board/MS7210-CM4-55x40-gerbers.zip) — one 55 ×40 mm board;15 production members. All 13 Gerber geometry files are **byte-identical to the reviewed original real export**. Both drill files retain every original tool/coordinate; only the absolute-mode command is moved into their headers. No unit outline, copper, mask, paste or silk change.
- [BOM.csv](single-board/BOM.csv) —265 fitted references grouped into53 MPN/code pairs, using original reference names. The explicit PMIC procurement overlay selects TPS65217DRSLT/C544571: **the same TPS65217D device and RSL48 package, different reel quantity**, proven by TI. It is not an HDMI-chip or circuit change. [Overlay and proof](procurement-overlay.json).
- [CPL.csv](single-board/CPL.csv) —265 placements; original coordinates/sides retained, seven TOP angles corrected by the actual supplier-aware exporter. Explicit strict mode qualifies264 supplier references, plus one separately documented manufacturer/nonpolar ARG02 exception. Coordinates are millimeters in the native global board-TOP frame, origin at board center; no global bottom mirror. The file is no longer the old raw-native-angle export. [Exact fix and checks](evidence/rotation-fix/README.md).

[Normal order settings](ORDER-SETTINGS.md) · [Full53-part sourcing audit](evidence/parts/README.md) · [Same-native pin1/A1 witnesses](../manufacturer-review/evidence/placement/README.md)

Two optional legacy Fab drawing files are excluded from the production ZIP; they are not fabrication layers and contain inherited zero-width drawing commands. They remain in the preserved original17-file archive. All actual production geometry is retained. Four native DNP paste sites were already suppressed by the original exporter; no new paste deletion is performed.

## Checked

- Original real export:206 connected nets, zero opens/shorts;19 checks including CAM passed on the exact unchanged unit.
- The actual single-board ZIP is built and read back against all 15 expected source members; all 265 BOM/CPL references and placements match. This uses literal byte equality for all 13 Gerber geometry members, stronger than a re-render comparison.
- Fresh quick simulation: all four TMDS lane geometry/timing screens and four small 2D 10/5 µm slices executed. Representative 5 µm impedance 96.0–107.5 Ω, trace-only skew 0.93–7.66 ps. All 57 original TMDS records remain identical. Favorable moderate-confidence PCB-only assessment, not HDMI compliance. [Fresh simulation evidence](evidence/si-final/README.md).
- MS108: original actual build passed 110 checks; final compressed/raw image hashes match, and 50 freshly exercised init-script dry-run transactions match the reference and reject the old byte order. No physical boot claim. [Software receipts](evidence/software/).
- All 53 sourcing identities audited. Three historical gaps have exact external distributor routes; the PMIC's manufacturer-proven carrier-only T option closes the fourth procurement selection. Stock is time-stamped and unreserved; match quantity/attrition at normal checkout.

## Process and normal ordering

Use six layers, nominal1.0 mm, ENIG, retained JLC06101H-3313 stack and all 1027 Ø0.150 mm vias epoxy-filled/copper-capped within existing lands; keep the four Ø2.700 mm NPTH open. Select Standard double-sided assembly and the published 80 µm framed stencil process. Connector paste volume is two-thirds of the same apertures at Hirose's recommended 120 µm; this is an explicit first-prototype process choice with first-article SPI/fillet inspection, not a qualified production-yield claim. [Published-rule process decision](evidence/process/DECISION.md).

Assembly handling is still a live order check. The automatic JLC panel editor currently shows **V-CUT only**, with zero spacing disabled; a routed option was not visible. That default is unsuitable for existing close-edge copper. Keep the finished units55 ×40 mm and use a supported routed/tab handling path; independently checked optional customer-panel files already exist if needed. Do not resize or reroute the unit just to fit the automatic editor. No handling path has yet been accepted in a live assembly quote.

At the ordinary order preview, match exact parts and pin1/A1/polarity against the supplied witnesses and the corrected supplier-reference CPL; exported library agreement does not claim the factory preview was observed. Apply receiving/MSL, controlled TCA occupied-envelope, paste/joint/X-ray and paired-header mating checks during the build. Use protected bring-up and measure the full requested power/HDMI/boot/thermal envelope on first hardware. [Bench matrix](../original-ms-preorder-decision/README.md).

The previously generated customer panel is preserved only as an [optional engineering archive](OPTIONAL-PANEL.md). It is **not the default deliverable**, not required by these files, and no further custom-panel work is planned.

## Reproduce the default packet

```sh
npm ci --prefix source/pipeline/module/placement --omit=dev --ignore-scripts --legacy-peer-deps
python handoff/hdmi-55x40/prototype-order/build-single-board.py
python handoff/hdmi-55x40/prototype-order/verify-order.py
```

These are the actual single-board packaging/readback entry points. They validate the original indexed source hashes, produce/read the real ZIP/BOM/CPL and bind the fresh simulation and MS108 evidence. They do not regenerate or modify the routed board, panelize it, launch a long EM solve, contact anyone or place an order. The optional panel tools are separate.
