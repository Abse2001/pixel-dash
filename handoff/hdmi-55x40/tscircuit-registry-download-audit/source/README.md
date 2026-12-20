# Original routed MS7210 · 55 × 40 mm prototype

## Download the checked order files

[Open the checked order ZIP on tscircuit.com](https://tscircuit.com/abse/am3354-ddr3-module/blob/dist/order/MS7210-CM4-55x40-prototype-order.zip?version=0.9.7-hdmi-order), then click the file's **Download MS7210-CM4-55x40-prototype-order.zip** icon beside its name. This is the official registry file in **Files → dist → order**, version **0.9.7-hdmi-order**.

The actual browser-downloaded ZIP is **6,635,872 bytes**, SHA-256 **f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898**. It matches the [checked GitHub order package](https://github.com/Abse2001/pixel-dash/tree/handoff/hdmi-55x40-cloud-recovery-20261215/handoff/hdmi-55x40/prototype-order/single-board) byte for byte, including the Gerber ZIP, BOM.csv and rotation-corrected CPL.csv inside. Extract the outer ZIP before using those three files for fabrication/assembly.

Use that preserved ZIP for this revision. The top-level **Download → Fabrication Files** command regenerates files with the site's current converters. Its tested output retains all 265 reference identities, supplier codes, sides and rotations, but rounds 61 placement centers and changes BOM footprint labels; it is not the byte-identical checked order package. The [publication audit](https://github.com/Abse2001/pixel-dash/tree/handoff/hdmi-55x40-cloud-recovery-20261215/handoff/hdmi-55x40/tscircuit-registry-download-audit) records this distinction and actual download checks.

## Published board

This release publishes the complete original routed AM3354 / DDR3L / MS7210 board with the qualified supplier-reference placement metadata and seven corrected TOP rotations. Copper, pads, vias, connectivity and component positions are unchanged. This is one normal **55 × 40 mm** board.

The actual registry **Download → Circuit JSON** output was compared record for record: all **13,390 records** match the publication input. The complete native array is also stored at `dist/index/circuit.json`. `bun restore-full.ts` verifies and restores the native project and checked package from lossless source fragments, without rerouting or regenerating CAM.

The visible 135 diagnostics are inherited courtyard-envelope warnings, retained for transparency. Their placement review and body-clearance evidence are linked from the publication audit; publication does not convert them into a new copper failure or claim that physical assembly has been tested.

These are engineering prototype files. Normal part/placement/process acceptance and protected first-board bring-up still apply. Physical HDMI, DDR/boot, regulator/current-sharing and thermal qualification remain open. No order or payment is performed by publication.
