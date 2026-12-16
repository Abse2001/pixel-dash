# Optional customer-panel archive — not the default order files

**Superseded as the primary deliverable by the user's direction to use the normal55 ×40 mm single board and JLC's panel tool if needed.** See [current default packet](README.md). This page preserves the reviewed optional customer-panel effort; no further custom-panel work is required.

This packet targets a **first protected engineering prototype**, retaining the original fully routed55 ×40 mm MS7210 board, native SHA256 `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. It is not a claim of physical operation, a full 600 mA-each output guarantee or production qualification. No order/payment/contact/upload is authorized or performed. The user requested published-rule preparation without contacting the factory; the earlier unsent email-review proposal is superseded.

Use the machine-readable [order-readiness result](optional-panel-readiness.json) as the final file-check decision. It binds actual production output, independent readback, source evidence and firmware. Only a passing current result supports this packet's readiness claim; a stale report from a different archive/producer does not.

## Files to use together

- [Production Gerbers](generated/module-panel-routed-gerbers.zip):15 manufacturing layers/drills for a **136 ×106 mm routed 2 ×2 customer panel**, including rails, global fiducials and tooling. Four unit boards retain every source copper primitive after integer translation. No V-cuts or drilled mouse-bites.
- [Assembly BOM](generated/BOM-PANEL.csv) and [CPL](generated/CPL-PANEL.csv):1060 uniquely mapped placements,53 selected MPN/code pairs per unit, matching positive panel coordinates. Grouped BOM rows are limited to200 designators. [Reference map](generated/reference-map.json) binds panel suffixes P1–P4 to native names. Do not mix these with the single-unit CPL or panelize the artwork again.
- [Order selections and execution checklist](OPTIONAL-PANEL-SETTINGS.md), [actual panel drawing](generated/panel-drawing.svg), [geometry](generated/panel-geometry.json) and [physical CAM readback](generated/readback.json).
- The original native/BOM/CPL/Gerber archive remains preserved in the existing handoff. This packet adds a manufacturing panel and an explicit [procurement overlay](procurement-overlay.json); it does not redesign the board or replace the HDMI chip.

## Actual issues resolved

1. **Assembly size/handling:** Standard double-sided0201 assembly needs a≥70 ×70 mm board/panel and rails/fiducials. The 55 ×40 mm unit alone is too small. The new136 ×106 panel has10 mm solid rails,2 mm routing channels/gaps,6 mm solid tabs and separate fiducials/tooling. V-score was rejected because actual copper approaches the unit border closer than its 0.4 mm rule; routed-edge clearance passes the applicable0.2 mm nominal rule. All four boards are supported and require controlled final milling rather than hand snapping. An early panel proposal's full-edge bonding was caught by independent review and corrected with actual perimeter channels.
2. **Stencil:** select published 80 µm framed laser/electropolished printing with the unchanged fitted apertures. This avoids the known small-aperture120 µm transfer problem and the tight J2 step transition. It deliberately supplies two-thirds of the same connector apertures'120 µm nominal volume; Hirose's thickness is a recommendation, and first-build SPI/fillets/retention remain necessary. No invented metered-dispensing service or mandatory paste supplement is assumed. [Process rationale and sources](evidence/process/DECISION.md).
3. **All 53 parts:** the complete audit found four historical zero-stock pairs, two more than previously tracked. Three have exact positive external distributor listings. The PMIC now uses **TPS65217DRSLT/C544571** in the assembly overlay: TI explicitly identifies it as the same TPS65217D/RSL48 device as DRSLR, with reel quantity 250 instead of2500. Fresh Mouser evidence displayed 25 units. Native circuit, pins, firmware and geometry are unchanged. The original R-part code is not mislabeled as T. [Complete procurement table](evidence/parts/procurement-readiness.csv) and [manufacturer/identity controls](evidence/parts/pmic-manufacturer-proof.json). All inventory remains time-stamped and unreserved.
4. **Clean production output:** two optional legacy Fab drawing files are excluded; they contain inherited zero-width drawing commands and are not manufacturing layers. The source archive is untouched. Literal translated Gerber images avoid a discovered SR-reader bug. Absolute drill mode is placed in the Excellon header without changing any holes. Independent parsing compares every production primitive/position to the original copies and checks actual panel channels/tabs. No warning suppression hides a new production geometry defect.

## Final engineering evidence

The original real export entry point passed 19 checks, including CAM, with206 connected nets, zero opens and zero shorts. The new panel entry point has its own independent physical readback: all 14 nonprofile production files map to four original images plus precisely specified rail objects; actual profile/material/channel/tab checks and all 1060 BOM/CPL mappings are separately checked. The nominal all-layer routed-edge screen covers29698 conductor primitives.

The final **fresh quick HDMI regression** reran four lane geometry/timing screens and four small2D slices at 10/5 µm. Results reproduce the prior same-algorithm results: representative 5 µm impedance 96.0–107.5 Ω; trace-only skew 0.93–7.66 ps, maximum 0.57% of the data UI. All57 original TMDS records remain identical. This supports a favorable, moderate-confidence PCB-only prototype decision. It does not prove the real driver, receiver, cable, mounted pin51 timing, eye/BER or manufacturing corners. Prior finer-grid results remain separate; no long FDTD was restarted. [Fresh results and scope](evidence/si-final/README.md).

MS108's archived actual build passed 110 checks. Final validation streams the actual compressed image back to its 202,375,168-byte raw digest and freshly exercises all 50 actual init-script dry-run wire transactions, including rejection of the old byte order. Firmware/source is unchanged by the same-device PMIC carrier overlay. No physical boot occurred. [Image and wire receipts](evidence/software/).

## Readiness boundaries

No special supplier email is required by this plan. Exact stock/quantity/attrition matching and the supplier's normal placement/CAM preview are ordinary order-flow checks, just as for other PCB assembly orders. The supplied CPL contains raw CAD angles; it does not pretend that every machine library uses the same zero. Use the pin1/A1 drawings, especially the documented U_HDMI/U_EXTRST reference offsets, BGAs and dual headers, when accepting that normal preview. [Same-native witnesses](../manufacturer-review/evidence/placement/README.md).

First-build receiving, TCA occupied-envelope inspection, paste/joints/X-ray, PMIC moisture handling, mating and controlled depaneling remain explicit execution controls. Product qualification requires actual protected power/contact-sharing/thermal, mounted PCLK/HDMI, boot and DDR measurements after hardware exists. Keep the full 600 mA-each target unproven until measured; do not silently derate it or turn pre-existing stress assumptions into measured consumption. [Protected prototype/bench matrix](../original-ms-preorder-decision/README.md).

## Reproduce

With the exact4f native reconstructed as described in the existing recovery/paste handoff, Python/Shapely/Gerbonara installed, and the retained exact context available:

```sh
python handoff/hdmi-55x40/prototype-order/build-panel.py --native /path/to/exact4f.circuit.json.gz
python handoff/hdmi-55x40/prototype-order/check-panel.py --context /path/to/ALL.json.gz
python handoff/hdmi-55x40/prototype-order/verify-optional-panel.py
```

The real build entry point emits the actual 15-member ZIP/BOM/CPL/profile. The separate checker parses those files; the verifier rejects stale producer/archive hashes and checks the other frozen evidence. `ALL.json.gz` is reconstructible by the pinned [whole-board context extractor](../new-dut-fixture/common-whole-board/extract-common-context.py) and [bounded replay wrapper](../new-dut-fixture/post-plane-staging/replay-context-guarded.py); decompressed SHA256 must be `3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559`. It is not another whole-board EM solve. Worker SI scripts preserve their recorded path-only adaptations and environment requirements. No raw native, firmware or large context is duplicated here.
