# Exact4f fabrication and procurement sheet

**Current first-prototype production files:** [prototype-order/README.md](../prototype-order/README.md). The later packet supplies the normal55 ×40 mm single-board files, published80 µm process selection, full53-MPN audit and explicit same-device PMIC carrier-only overlay. This earlier single-unit sheet is retained as source/history; its former supplier-email prerequisite is superseded. Use the later single-board BOM/CPL/ZIP together. The custom panel is optional and parked; JLC handling can be selected in the normal order tool.

This is the existing routed MS7210 board, native4f2e744a, with MS108. It selects no new chip, part, geometry or CPL angle. [File index with exact hashes](file-index.json) points to the existing Gerber ZIP, corrected-identity engineering BOM, native-angle CPL and manufacturer-TOP proposal. Nothing was re-exported or ordered. [Independent route-identity receipt](original-route-identity-peer.json) confirms all57 selected TMDS trace/via records remain exactly equal to the recovered routed original.

## Concrete fabrication data

| Item | Existing data |
|---|---|
| Board | 55×40mm, six layers, native nominal1.0mm, ENIG. Confirm actual finished stack against the retained JLC06101H-3313 nominal stack. |
| Plated via tools | All1027 areØ0.150mm:1015 landsØ0.250mm,12 landsØ0.300mm. The old0.10mm rule floor is not an actual tool. |
| Mounting holes | FourØ2.700mm NPTH. |
| CPU BGA copper | AM3354BZCZD80:324 circular landsØ0.3599942mm,0.8mm pitch. |
| RAM BGA copper | MT41K512M16VRP-107 IT:P:96 circular landsØ0.3940048mm,0.8mm pitch. |

BGA figures are actual copper-pad dimensions from the coordinator's exact4f measurement and existing420-ball review. They are not soldermask openings, paste sizes or drill diameters. [Actual drill/ZIP identity](../ms-current-review-kit/current-drill-identity.json).

## Published process route identified

The [official JLC manufacturing table](https://jlcpcb.com/capabilities/Capabilities?type=1) lists multilayer0.15/0.25mm hole/land minimum and filled/capped VIP from0.15–0.55mm, default on6+layers. This gives a nominal process route for the existing geometry; it is not approval of this particular job. A [JLC blog](https://jlcpcb.com/blog/via-in-pad-design-deep-dive) instead states0.20mm POFV minimum. Retain that precise discrepancy for process confirmation; neither silently enlarge holes nor claim a waiver. The simulation's699/328 cap/open partition is a declared model scenario, not factory acceptance.

The [official stencil page](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing) offers80µm,120µm and framed step stencils. Existing connector paste is200 apertures at.224×.590mm/80.09697% area. Uniform120µm small-aperture transfer remains unqualified; uniform80µm would reduce connector deposit volume. Choose a reviewed step/printing plan, retaining supplied aperture geometry unless an explicit revision is reviewed. Published capability does not prove the tight step transitions or print yield. [Actual stencil/process handoff](../ms-final-assembly-review/README.md).

## Exact parts: routes, not reserved inventory

**Later observation, 2026-12-16:** the [manufacturer-review sourcing receipts](../manufacturer-review/evidence/procurement/README.md) supersede the current-stock uncertainty below: ordinary anonymous exact-MPN Mouser responses list43,594 DMN2053UW-7 and11,426 TPS3808G01DBVR at08:26:52/54UTC. The table below preserves the earlier search/crawl evidence. Neither observation reserves stock or establishes accepted factory sourcing.

| Ref / selected MPN | Existing LCSC code | Additional exact-MPN route and status |
|---|---|---|
| Q_CARRIER_DISCHARGE / DMN2053UW-7 | C2960346 | [DigiKey31-DMN2053UW-7CT-ND](https://www.digikey.com/en/products/detail/diodes-incorporated/DMN2053UW-7/10706892); distributor search snapshots report stock, but direct live confirmation was unavailable. |
| U_EXTRST / TPS3808G01DBVR | C19653 | [DigiKey296-17188-1-ND](https://www.digikey.com/en/products/detail/texas-instruments/TPS3808G01DBVR/666712), [Mouser](https://www.mouser.com/en/ProductDetail/Texas-Instruments/TPS3808G01DBVR). Public stock extracts conflict. [TI](https://www.ti.com/product/TPS3808/part-details/TPS3808G01DBVR) confirms the active DBV6 identity but shows out-of-stock/login inventory. Fulfillment is not confirmed. |

The retained LCSC zero-stock observations are preserved. External exact-part routes avoid a speculative substitution, but stock must be confirmed and the assembler must accept the sourcing route. Distributor electrical/package attribute conflicts do not replace the manufacturer-bound package/pin evidence. No stock, price, delivery or factory-acceptance guarantee is made. [Derived observations and source URLs](facts.json); no raw supplier pages are republished.

## Exact remaining decisions

1. Select/confirm the filled-and-capped process for these holes and actual stack; preserve the provided drill/copper geometry.
2. Finalize stencil/printing transitions, CPL library-zero conventions and selected carrier mating reference using the supplied reviews.
3. Confirm exact-part inventory and accepted procurement/consignment route. Catalogue identities are already resolved.

These are prototype order-packet decisions. Formal full-EM/compliance is not a universal prerequisite for the requested nominal feasibility assessment. No contact, design upload, quote request or order was performed; manufacturing approval remains false.

[New reviewed factory package](../manufacturer-review/README.md) includes a concrete all-via fill/cap proposal, measured printing tradeoffs, all265 placement witnesses and an unsent technical review request. No geometry, part selection or native CPL angle changed.
