# MS7210 Samsung512 cost optimization — 21 December 2026

**Same fitted53parts,265placements, original routed55×40mmMS7210 board. No electrical, mechanical, firmware, rotation or simulation-input change.** Cost/stock audit only; published0.9.8 order ZIP remains byte-identical. No new tscircuit release is required for a price refresh.

Three concurrent reviews covered complete-BOM pricing and estimator replay, functional devices, and passives/connectors/assembly. No additional cheaper substitution was proven to preserve both engineering specifications and current sourcing readiness. This is a bounded supplier/engineering search, not a proof that no cheaper component exists worldwide.

## Achievable price refresh with unchanged design

| Assembled/bare | Previous estimate | Refreshed estimate | Reduction | Refreshed per assembled board |
|---|---:|---:|---:|---:|
|2/5|$569.07|$565.08|$3.99|$282.54|
|10/10|$1,101.24|$1,085.52|$15.72|$108.55|
|50/50|$3,416.86|$3,354.12|$62.74|$67.08|
|100/100|$5,875.62|$5,758.10|$117.52|$57.58|

These are **conditional estimates, not sourceable checkout totals**. At100, components fall from$3,254.95 to$3,173.13, saving$81.82; modeled35%duties+8.625%sales tax amplify the modeled landed saving to$117.52. Freight/fabrication/assembly fees stay identical. The earlier externalPMIC USDtier remains an unfulfilled planning assumption; directJLC PMIC is out of stock. New sourcing/reeling/handling charges could erase savings and are not silently assigned zero. Prices/stock are public snapshots, not reserved. All53lines were checked; no excluded parts. See parts-100-audit.csv for individual increases as well as reductions.

Largest positive same-device price changes at100: C19702$33.35; C45783$18.84; C386070$18.7632; C2129351$9.251. The calculation includes price increases elsewhere, notably TCA9517, rather than claiming only favorable changes. No DCbias, protection, timing, thermal or pinout compromises are involved in repricing an identical MPN.

## Larger opportunities and why they were not silently installed

| Opportunity | Additional parts saving at100 | Evidence and disposition |
|---|---:|---|
|Same-devicePMIC TPS65217DRSLR/C702315, reel carrier variant|$333.57 vs earlier externalT tier|TI confirms same device; JLC available0. Not currently obtainable; not included in achievable savings.|
|Boot/feedback resistor alternatives C473568+C852769|$1.56 vs fresh original tiers|Electrical envelopes documented, stock54,562/9,930. Exact supplierCAD/process import and body/land/neighbor checks pending. Candidate3.6k maximum body length grows0.05mm; not adopted or released.|
|Alternative XY headers/C53200820|$171.94|Cross-mating/contact/current/retention/cycles/geometry equivalence absent. Impact cannot be responsibly quantified. Not adopted.|
|Alternative small100nF capacitors|$7.04–$9.38|Effective capacitance under bias,ESR/ESL and PDN equivalence absent. No claimed performance-preserving substitution.|

No proposed performance downgrade has been accepted. Unknown impact is not treated as zero. StandardPCBA charges per loadedSKU regardless basic/extended; no fictitious feeder savings are credited. No beneficial identical-value/footprintSKU consolidation was established. Detailed primary evidence and quantified line comparisons are in functional/REVIEW.md and passives/REVIEW.md.

## Current availability constraints

JLC current codes: PMIC C544571 stock0; MOSFET C2960346 stock0; feedbackresistor C5137158 stock0; sixteen bootresistors C295785 stock33, versus38 billed even for2boards under the estimate model. CPU C128768 stock27 covers small prototypes beforeattrition, not50/100. Therefore **current all-JLC assembly stock does not pass**, despite fabrication/readback files passing.

Engineering routes found: exactMOSFET DMN2053UW-7 has54,959 atDigiKey,$0.1751@100, plus handling; exactPMIC TPS65217DRSLT has61 atMouser,EURtiers(€6.18@25), potentially enough50 before losses, not100. These are unreserved distributor quantities, notJLCaccepted consignment. No vendor contact, order, purchase or quote was started. Other candidates require the listed import/placement/process validation before modifying the checked order package.

## Verification and reproduction

- All four preceding actual CLI totals reproduced exactly through unchanged official0.0.7 estimateJlcpcbQuote API; all four then repriced through that same API. This was an engine replay, **not a newly completed CLI native conversion or factory quote**.
- Price table2026-12-20, CLI source d9d65e198cf500e75e03cf997aab2a01a4da9749. Missing1.0mm fabrication coverage supplemented with the same recorded inputs as the prior estimate. Earlier temporary70×71handling quote context is retained for comparison only; board remains55×40, no custompanel introduced.
- Full baseline/refreshed engine inputs/outputs and stock/spare counts are in estimates/. The archived entry point was rerun from this directory and reproduced all4 complete quote outputs exactly. With Bun and the pinned source dependency tree, run `bun --preload ./recorded-fabrication-executed.ts ./reprice-executed.ts`. On another host set `HDMI_QUOTE_ENGINE_ROOT` to the0.0.7 source-package directory containinglib/estimate-jlcpcb-quote.ts and install its declared dependencies. It reads archived inputs and writes replayed/ without changing them. Missing native-conversion caches are unnecessary for this feature/BOM replay.
- Actual default `python handoff/hdmi-55x40/prototype-order/verify-order.py` passed25/25 gates again. That verifies archived native/CAM/SI/BSP bindings and orderZIP/readback; no new electrical solver or hardware measurement is claimed.
- Exactnative f7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe; orderZIP37379b0242e5bfa65731e6d6d2d4dc0f3cc5318bdfc135b3fe9c328aed422b65. Both unchanged. Existing200 conditional DDR cases keep their original scope; no new or stronger HDMI/thermal/physical qualification claim.
- Public supplier observations are sanitized. ManufacturerPDF hashes/URLs remain in passive evidence; the3.8MBRoyalohmPDF is linked/hash-bound rather than duplicated in Git. Allreport files bound by MANIFEST.json.

Physical boot/DDR stress, rail/thermal and mountedPCLK/HDMI evidence remain unmeasured. This report neither withdraws file-level prototype checks nor converts them into assembly-stock or physical qualification approval.
