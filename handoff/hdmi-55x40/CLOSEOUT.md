# Original MS7210 — first-prototype order files ready

**The original 55 ×40 mm MS7210 board remains fully routed. The engineering-prototype order files are now ready under the documented published-rule process choices.** Use the [current prototype packet](prototype-order/README.md), its [passing readiness receipt](prototype-order/order-readiness.json) and [order selections](prototype-order/ORDER-SETTINGS.md). No order, payment, factory contact or upload occurred. Production electrical qualification remains open.

The final native remains **4f2e744a**, retaining all 57 original TMDS trace/via records exactly. MS108 remains the engineering image. No HDMI chip, unit copper or firmware redesign was made.

## Finished

- Original real export:206 connected nets,0 opens/shorts,19 checks including CAM passed.
- Added a **136 ×106 mm routed 2 ×2 manufacturing panel** with rails/fiducials/tooling. Each finished unit stays55 ×40. V-score was rejected against actual copper setbacks; the generated panel has open perimeter channels and solid tabs for supported final milling.
- Actual 15-member production ZIP readback: all 14 nonprofile files equal four original images plus the specified rail objects. Profile,16 channel / 16 tab probes,29,698 conductor edge checks and 1060 BOM/CPL mappings pass. Independent profile/code review agrees.
- All 53 sourcing identities audited. Four historical zero-stock pairs found; three have exact external routes. The fourth is resolved in an explicit **TPS65217DRSLR→DRSLT** assembly procurement overlay: TI proves the same TPS65217D/RSL48 device, different reel quantity. No pin/net/software change. Inventory is unreserved.
- Selected published 80 µm stencil process. Its reduced connector volume versus Hirose's 120 µm recommendation is an explicit prototype process choice, with first-build joint/SPI inspection. No invented jet process or supplier-email gate.
- **Fresh four-lane quick simulations rerun:** representative 5 µm impedance 96.0–107.5Ω, trace-only skew 0.93–7.66ps; favorable moderate-confidence PCB-only assessment. No long FDTD restart or HDMI-compliance claim.
- MS108's original build passed 110 checks. Final image compressed/raw stream hashes match;50 actual init-script dry-run transactions match the reference and reject the old byte order. No physical boot claim.

## Normal order flow and first hardware

When an order is separately authorized, match exact quantities/attrition/stock and review the ordinary placement/CAM preview against the supplied pin1/A1/profile witnesses. These are standard checkout steps; advance supplier email is not required. Keep receiving, moisture, paste/joint/X-ray, paired-header registration and controlled depaneling instructions.

On protected first hardware measure PCLK/data, actual HDMI/EDID/HPD/CEC, boot/DDR, current sharing and thermal/transient behavior. **The full 600 mA-each output guarantee remains unproven**: retained internal stress assumptions exceed the necessary 1.8 A input-contact aggregate limit even ideally; that is not measured normal consumption. Never exceed 0.300 A per contact to test it or silently waive the target. [Power/bench matrix](original-ms-preorder-decision/README.md).

The earlier [unsent review package](manufacturer-review/README.md) is preserved as history. Its proposed email acceptance requirement is superseded by the user's published-rule direction and the current prototype packet. Actual product qualification still requires first-hardware evidence; it is not a circular prerequisite for ordering the first protected prototype.
