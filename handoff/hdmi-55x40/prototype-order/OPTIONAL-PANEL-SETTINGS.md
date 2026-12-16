# Optional customer-panel manufacturing selections — not the default

Use [the single-board settings](ORDER-SETTINGS.md) for the user's current normal55 ×40 mm deliverable. The remainder of this page preserves the optional custom-panel configuration only.

Use `generated/module-panel-routed-gerbers.zip`, `generated/BOM-PANEL.csv` and `generated/CPL-PANEL.csv` together. These are a **customer-supplied panel**. Do not panelize them again or use an older published tscircuit revision. No email or special waiver is required by this engineering plan; no upload/order has occurred.

| Selection | Value |
|---|---|
| Service | Standard PCBA, both sides; Economic is unsuitable for this double-sided0201 board |
| Panel | 136 × 106 mm, customer-panelized, four identical unrotated55 × 40 mm units |
| Array | 2 × 2;2 mm gaps;10 mm solid rails plus2 mm perimeter routing channels |
| Separation | Routed slots and6 mm solid tabs; **no V-score and no mouse-bite drilling** |
| Final separation | Fixture/support the assembled board and mill tabs flush to the original 55 × 40 mm border. Do not hand-snap/twist a populated BGA/dual-connector board. Max1.6 mm router is compatible with the drawn rounded slot ends. |
| Material/stack | Six-layer FR4, nominal1.0 mm, retained JLC06101H-3313 construction; retain the nominal copper/dielectric stack used by the SI screen |
| Finish | ENIG; retain supplied copper and soldermask geometry |
| Via process | Nonconductive epoxy fill and copper cap both faces of **all 4108 Ø0.150 mm L1–L6 vias per panel**, within existing land envelopes; preserve mask. Tenting alone is not equivalent. |
| NPTH | Keep16 Ø2.700 mm unit mounting holes and3 Ø2 mm rail tooling holes unplated/open |
| Fiducials | Three unpasted/undrilled Ø1 mm copper marks per assembly face, Ø2 mm mask openings, on rails |
| Stencils | Separate framed80 µm laser-cut/electropolished TOP and BOTTOM; retain supplied apertures/population. **No automatic aperture resizing, broad step or assumed jet-supplement service.** |
| Paste and printing | Type5 fine powder, or a documented process-equivalent validated for the 0.175 mm aperture. Contact printing, SPI/AOI and hidden-joint X-ray under Standard service; actual paste TDS governs storage/reflow. See process decision for starting settings. |
| Assembly population | 1060 placements/panel =4 ×265. C_CM4_EN1V8 and R_GPIO_1V8 remain DNP; test-point metadata is not a placement. Do not bridge the unselected GPIO1.8 V link. |
| Procurement |53 unique selected MPN/code pairs per unit, with the explicit TPS65217D carrier-only overlay. Three other historically unavailable exact parts have external distributor routes; use published global sourcing/consignment where needed. |

The exact source Gerber ZIP contains two optional F_Fab/B_Fab drawing layers with inherited zero-width-aperture drawing commands. These are not copper, masks, paste, silk, profile or drill manufacturing layers. They are excluded from the clean **15-member production ZIP**, while all original17 files remain preserved in the canonical archive. No production copper was removed to hide a DRC result. All 14 nonprofile production files are independently parsed and compared to all four original copies.

The earlier132 ×102 panel proposal did not include extra peripheral routing channels while preserving10 mm solid rails. **136 ×106 is the actual generated panel.** The generated drawing/profile, placement coordinates and readback receipt govern. Do not use the earlier V-score or simple rail-only sketches.

## Normal order-flow checks

These are ordinary upload/checkout operations when an order is separately authorized, not a requirement to email the supplier before preparing the files:

1. Select the exact production ZIP/BOM/CPL set. Verify the online preview shows four routed55 ×40 units,136 ×106 outer dimensions, all rail marks/holes and no added scores or drilled tabs. Preserve the supplied slots; verify supported final milling is retained.
2. Match exact MPNs and code pairs, including **TPS65217DRSLT/C544571**, not the archived R part's code. Select the published global-sourcing/consignment pool for sourced parts; ordinary registration/receiving/attrition must precede assembly. Check actual quantities including assembly attrition at checkout. Distributor displays are not reserved inventory. This packet does not authorize buying anything.
3. Review the standard component-placement preview against the supplied pin1/A1 witnesses and reference map. `CPL-PANEL.csv` uses metric global TOP coordinates, positive CCW raw native angles and TOP/BOTTOM labels, with no bottom-coordinate mirror. Raw CAD angles are preview inputs, not a claim that every machine library has the same zero. Resolve U_HDMI/U_EXTRST drawing-reference offsets and check both BGAs/headers before accepting that normal preview. No automatic global90°/180° correction is allowed.
4. Keep all build-time receiving/inspection conditions: TCA9517DR all-material occupied envelope6.2 ×5.3086 ×1.75 mm, exact part marks/traceability, PMIC MSL3/dry-pack handling, paired-header registration/coplanarity, and repaired/partially captured passive-land inspection. U_EXTRST's2.7 mm pad row differs from TI's2.6 mm example; retain actual-joint inspection. These are build execution controls, not pre-existing measured passes.

## Deliberate first-prototype process choice

Uniform80 µm passes the nominal small-aperture area-ratio screen and is within published0201 stencil guidance. Connector deposits remain **two-thirds** of those same apertures at Hirose's recommended 120 µm. We adopt this as a controlled first-prototype choice, not full conformance to that recommendation or qualified connector yield. Inspect deposited volume, complete wetting, fillets and retention on the first build; control/rework deficient joints. The former numerical paste supplement was not a manufacturer minimum and is not required here. See `evidence/process/DECISION.md` for the primary-source basis and limits.

## First power and qualification

Use MS108 and the protected bring-up/measurement matrix in `../original-ms-preorder-decision/README.md` and `../original-ms-power-assumptions/README.md`. Start current-limited with external output loads disconnected. Never exceed 0.300 A per VIN or output contact; current sharing and return/contact temperatures must be checked before applying simultaneous600 mA loads. The full 600 mA-each output guarantee remains unproven; the retained internal stress model exceeds the necessary aggregate input limit even ideally. No quiet derating or full-rating claim is adopted.

Measure mounted PCLK/data levels and timing, HDMI/EDID/HPD/CEC, actual boot/DDR/memory, regulator/connector/CPU/cap temperatures and load transients on first hardware. No physical test has occurred. These measurements qualify the product after a protected prototype exists; they cannot be used as a circular demand to test hardware before ordering its first build.
