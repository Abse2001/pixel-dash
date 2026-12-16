# Original4f underside height: exact-part closure

This source-only review closes all12previously missing BOTTOM MPN height facts.69populated passive/ESD records now have exact-part or explicitly mapped manufacturer-family height bounds. Four other records are hash-bound virtual route anchors, not components to populate. Actual4f, the17canonical software inputs and42kit inputs are unchanged. No catalogue/native ECO was applied.

| Retained exact MPN | Maximum package height mm | Primary binding |
|---|---:|---|
| TMK063ABJ104KP-F |0.35|Manufacturer page explicitly identifies this previous PN; T0.30±0.05|
| RC0201FR-071K8L |0.26|Yageo RC_L exact ordering system, RC0201 H0.23±0.03|
| RC0201FR-0733RL |0.26|Same published RC0201 drawing/order structure|
| RC0201FR-07240RL |0.26|Same published RC0201 drawing/order structure|
| CL05A105KA5NQNC |0.60|Exact Samsung specification T0.50±0.10, not a generic0.55|
| CL05A225MQ5NSNC |0.57|Exact Samsung specification T0.50±0.07|
| PESD5V0S1UL,315 |0.50|Nexperia exact315/package mapping; SOD882 overall Amax including plating, not0.48nominal|
| 0402CG150F500NT |0.55|Fenghua ordering+15pF/C0G/50V CA cell→T0.50±0.05|
| 0402CG220J500NT |0.55|Fenghua ordering+22pF/C0G/50V CA cell→T0.50±0.05|
| GRM0335C1H200JA01D |0.33|Exact Murata GRM0335C1H200JA01-01A reference sheet; D packaging explicitly listed|
| CC0402JRNPO9BN270 |0.55|Yageo ordering→0402/27pF/50V; exact thickness-table cell0.50±0.05|
| MPZ1005S900HT000 |0.55|Exact TDK part row tied to MPZ1005-H drawing H0.50±0.05|

The two Samsung PDFs were retrieved directly through the manufacturer public download route after observing their exact product-page master keys. Yageo and TDK PDFs are current manufacturer-hosted documents. The Murata exact reference sheet is manufacturer-authored on a public distributor mirror, dated2017Nov20; its reference/approval-sheet and lifecycle limits are preserved. Taiyo's current page explicitly maps the previous PN; no new PN was substituted into source. Nexperia's cached manufacturer PDF v5/2025Dec1 p8 supplied the A dimension; local full-binary retrieval returned403, so its unavailable PDF hash is explicitly null rather than fabricated. Exact URLs, pages, hashes where obtained and caveats are in `height-facts.json`; retained local primary files remain available for independent review. PDFs are not republished wholesale here.

## Actual board binding and nominal interface budget

`actual4f-height-binding.json` accounts for all152BOTTOM records:148physical records have height facts;4are verified nonphysical metadata anchors. Twelve new MPN facts cover69of the148physical records;79already had exact-MPN catalogue heights. There are no bottom IC references. The largest nonconnector package remains0.90mm; J1/J2 themselves are interlocking DF40 plugs with their separately reviewed1.29mm standalone maximum. As already proven, TCA9517DR is TOP and its1.75mm height must not be used as an underside collision.

For the exact1.5mm mated receptacle option,1.5−0.9=0.60mm is the **nominal remaining budget** before opposing carrier components, joint seating/lift, connector and support tolerances, board warp and assembly allowance. For the3mm receptacle it is2.10mm. These are not guaranteed clearances. Published T/H/A dimensions describe the complete component package/termination envelope, not ceramic-only thickness; extra solder-induced seating height is not measured or guaranteed by this review. Actual carrier occupied regions and its minimum tolerance stack still determine mating. A cutout or3mm receptacle is not silently assumed or adopted. No height-only guaranteed collision was found.

## Four TP entries are not physical probe contacts

Actual4f has ZERO manufactured SMT lands and ZERO paste apertures owned by TP_WARM_RESET, TP_RAW_PI_LED_NPWR, TP_RAW_CAMERA_GPIO or TP_RAW_SCL0. `build.tsx` explicitly removes lands/stencil from these virtual routing anchors. Export excludes TESTPOINT from BOM/CPL; actual final4f BOM and orientation-review CPL also contain none of these names. R6 admits their exact source/PCB records through hash-bound archivedMetadataAnchors and the corresponding landless PCB-port exemptions. This is a specific reviewed metadata allowance, not a blanket caller-created virtual-component exemption.

Therefore these four names must **not** be counted as exposed test pads or physical test coverage. Their netlist/route endpoints may coincide with ordinary covered trace copper; no standalone probe pad exists merely because the reference starts TP_. `virtual-anchor-access-review.json` lists actual same-net component lands as possible measurement locations, with source/PCB port IDs, XY/side and access explicitly unqualified. BGA lands are listed for net ownership only and must not be treated as accessible bench contacts.

Concrete non-BGA candidates are R_WARM_RAW.pin1 for the NEXTRST anchor, U_CARRIER_LEVEL.pin3 for RAW_PI_LED_NPWR, U_CARRIER_LEVEL.pin4 for RAW_CAMERA_GPIO, and U_CARRIER_I2C.pin2 or R_PU_SCL0.pin1 for RAW_SCL0. These are electrical attachments, not guarantees of safe probe attachment, mask opening, lead access or tolerable probe capacitance. Before a production measurement, select and physically qualify the specific exposed land/lead/via/contact and its load/calibration. If none is usable, record **missing physical access**; do not claim the virtual TP supplies it. This correction supplements the existing MS107 bench matrix without asserting any measurement or requiring an ECO now.

No board fabrication, physical mating, incoming inspection, solder process or hardware boot approval follows from this packet.
