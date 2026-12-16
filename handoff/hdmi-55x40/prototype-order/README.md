# MS7210 — normal CM4-size single-board order packet

**Default deliverable: one 55 ×40 mm board, the normal CM4 outline.** No customer panel, extra board area, rails, fiducials or tooling holes have been added to this board. Use JLC's normal panel/rail tool during ordering if needed for their assembly handling. The original routed MS7210 and native4f2e744a remain unchanged.

The [passing readiness/readback result](order-readiness.json) verifies this **single-board** packet. It is prepared for a protected first engineering prototype. Physical HDMI/PCLK, power/contact/thermal and boot/DDR performance—and the full 600 mA-each guarantee—still require first-hardware qualification. No order, payment, factory contact or upload occurred.

## Order files

Use these three files together:

- [MS7210-CM4-55x40-gerbers.zip](single-board/MS7210-CM4-55x40-gerbers.zip) — one 55 ×40 mm board;15 production members. All 13 Gerber geometry files are **byte-identical to the reviewed original real export**. Both drill files retain every original tool/coordinate; only the absolute-mode command is moved into their headers. No unit outline, copper, mask, paste or silk change.
- [BOM.csv](single-board/BOM.csv) —265 fitted references grouped into53 MPN/code pairs, using original reference names. The explicit PMIC procurement overlay selects TPS65217DRSLT/C544571: **the same TPS65217D device and RSL48 package, different reel quantity**, proven by TI. It is not an HDMI-chip or circuit change. [Overlay and proof](procurement-overlay.json).
- [CPL.csv](single-board/CPL.csv) —265 original placements; centers, sides and raw angles match native data. Coordinates are millimeters in the native global board-TOP frame, origin at the board center. No bottom mirror or guessed library-zero rotation.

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

For assembly, use **JLC's panel/rail tool if needed** to meet handling dimensions while retaining 55 ×40 mm finished units. Use routed/tab handling, not a default V-score through the unit borders: the existing copper meets the 0.2 mm routed-edge rule but some pours are closer than the 0.4 mm V-score requirement. Do not resize the unit board to solve a handling issue. This is a normal order-tool setting, not a reason for a separate factory email or more custom-panel design.

At the ordinary order preview, match exact parts and pin1/A1/polarity against the supplied witnesses; raw CAD angles do not assert every factory library has the same zero. Apply receiving/MSL, controlled TCA occupied-envelope, paste/joint/X-ray and paired-header mating checks during the build. Use protected bring-up and measure the full requested power/HDMI/boot/thermal envelope on first hardware. [Bench matrix](../original-ms-preorder-decision/README.md).

The previously generated customer panel is preserved only as an [optional engineering archive](OPTIONAL-PANEL.md). It is **not the default deliverable**, not required by these files, and no further custom-panel work is planned.

## Reproduce the default packet

```sh
python handoff/hdmi-55x40/prototype-order/build-single-board.py
python handoff/hdmi-55x40/prototype-order/verify-order.py
```

These are the actual single-board packaging/readback entry points. They validate the original indexed source hashes, produce/read the real ZIP/BOM/CPL and bind the fresh simulation and MS108 evidence. They do not regenerate or modify the routed board, panelize it, launch a long EM solve, contact anyone or place an order. The optional panel tools are separate.
