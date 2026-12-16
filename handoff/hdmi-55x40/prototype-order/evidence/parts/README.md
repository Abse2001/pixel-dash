# All53 populated-MPN procurement audit

**All53 exact MPN/code pairs and265 populated references match the retained catalogue identities. Four selected LCSC pairs have zero-stock snapshots, not just the previously investigated two. Three now have timestamped positive exact-MPN Mouser displays; the fourth selected MPN, TPS65217DRSLR, remains unconfirmed for positive exact supply. A manufacturer-proven carrier-only PMIC candidate has a fresh25-piece display and awaits root review.** No substitutions or canonical changes were made.

The full per-MPN table is [procurement-readiness.csv](procurement-readiness.csv); machine-readable evidence and source URLs are in [procurement-readiness.json](procurement-readiness.json). Every row includes quantity per board, references, exact brand/package/MPN/code, source/evidence hash, original observation time, stock and lifecycle limits, external route where obtained, and assembler action. These files bind canonicalBOM SHA256 `fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33`, native4f and basis commit `feec68d97031df5ff20a2a9c5dcbc2403a4ba181`.

| Selected MPN | Per board | Retained LCSC observation | New exact external evidence |
|---|---:|---|---|
| DMN2053UW-7 / C2960346 |1|0 at2026-12-15 23:07UTC|Mouser621-DMN2053UW-7:43,594 at2026-12-16 08:26:52UTC|
| TPS3808G01DBVR / C19653 |1|0 at2026-12-15 23:07UTC|Mouser595-TPS3808G01DBVR:11,426 at2026-12-16 08:26:54UTC|
| RC0201FR-071K8L / C295785 |16|0 at2026-12-16 01:51:59UTC|[Mouser603-RC0201FR-071K8L](https://www.mouser.com/ProductDetail/YAGEO/RC0201FR-071K8L?qs=H0f9D%252BN4ztK47QQKWoCwgw%3D%3D):76,397 at2026-12-16 13:55:03UTC|
| TPS65217DRSLR / C702315 |1|0 at2026-12-16 01:52:00UTC|[Mouser595-TPS65217DRSLR](https://www.mouser.co.il/ProductDetail/Texas-Instruments/TPS65217DRSLR?qs=%252BrH4t%252BeVZ2OtZzOWrhnIbQ%3D%3D):0 at2026-12-16 13:55:03UTC; exact positive route unresolved|

Both new direct responses were ordinary anonymousHTTP200, with Date headers and no-cache/no-store and absentAge. Product/Offer records bind the exact MPN and distributorSKU. They are source-time inventory displays, not allocations, destination eligibility, price/delivery guarantees or assembler acceptance. Prior two receipts are preserved in the repository's `manufacturer-review/evidence/procurement/primary-product-receipts.json`.

49 remaining LCSC pairs displayed positive stock in retained2026-12-16 01:51–01:52UTC records. No missing identity or missing stock field was found. Especially review low unallocated snapshots: ARG02BTC3601/C5137158=20, AM3354BZCZD80/C128768=27, MT41K512M16VRP-107 IT:P/C2831669=119 and TLV75518PDRVR/C2868686=256. Each is1/board. These are quantity-dependent risks before attrition, not newly proven shortages. No board build quantity has been imposed.

No obsolete notice was found in the retained Product schemas. Those schemas are not comprehensive manufacturer lifecycle declarations, so this audit does not call every part active. [TI's selected PMIC page](https://www.ti.com/product/TPS65217/part-details/TPS65217DRSLR) explicitly identifies it as active despite publicout-of-stock/login-gated inventory. Exact-MPN/package matching is not authenticity, incoming inspection or lot traceability approval.

## PMIC carrier-only proposal

[pmic-carrier-candidate.json](pmic-carrier-candidate.json) records TPS65217DRSLT, not A/B/C/0, as a **manufacturer-proven same-device carrier-only engineering candidate awaiting root adoption review**. [TI reciprocal carrier options](https://www.ti.com/product/TPS65217/part-details/TPS65217DRSLT) and [datasheet](https://www.ti.com/lit/ds/symlink/tps65217.pdf), orderingp86, identify the same TPS65217D, RSL48 pinout/6×6mm body, NiPdAu, MSL3, −40…105°C and marking; DRSLT is250/reel versus DRSLR2500. No pin/net/programming/geometry/HDMI-chip change follows from this carrier-only proposal. Factory-library/tape/lot handling still requires job review.

An ordinaryHTTP200 from [Mouser595-TPS65217DRSLT](https://www.mouser.com/en/ProductDetail/Texas-Instruments/TPS65217DRSLT?qs=%252BrH4t%252BeVZ2Oiau1D1HzNog%3D%3D) returned an exact Product/Offer with **25pieces, InStock, Date2026-12-16 13:57:05UTC**, no-cache/no-store. This does not repair the canonicalDRSLR row until a reviewed assembly sourcing overlay adopts the carrier alternative. No BOM swap or order happened.

Bounded extra exact routes are recorded in [pmic-bounded-routes.json](pmic-bounded-routes.json): Arrow503; Avnet200 search shell without exact results; Farnell200 says no exact catalogue match and suggestsDRSLT; RS403; TME403; TI200 publicOutOfStock. Denied/unreadable routes were stopped. Dated DigiKey/LCSC search figures conflict; neither was promoted to fresh stock. No broker inventory or unrelated TPS65217 variant was accepted.

## Concrete remaining assembler actions

1. Root review the manufacturer-proven DRSLT carrier proposal, preserving canonical engineering inputs and an explicit assembly-only overlay if adopted. Otherwise secure independently verified exactDRSLR supply; do not mask its open status.
2. For the actual prototype quantity, obtain source-time availability and taped quantity including assembler attrition, prioritizing the low-stock CPU and ARG02 resistor; accept no automatic MPN/variant changes.
3. Confirm the assembler accepts the exact sourced lots, registered parts and global-sourcing/consignment pool; bind these to the job'sBOM/CPL. LCSC catalogue identity alone is not an allocatedJLCPCB part.
4. Preserve traceability, package/finish, moisture/reflow and reel/feeder details. TI PMIC isMSL3; catalogue stock does not prove dry-pack condition or placement acceptance.

[JLCPCB published consignment terms](https://jlcpcb.com/help/article/consignment-part-terms-conditions) and [own-parts instructions](https://jlcpcb.com/help/article/how-to-use-my-own-parts-for-pcb-assembly-order) provide the route. No vendor contact, account login, design upload, quote, order, reservation or payment was attempted. Factory sourcing acceptance and manufacturing approval remainfalse.

Reproduce offline with `python /workspace/hdmi-order-readiness/parts/audit-procurement.py`. [verification.json](verification.json) confirms53 exact pairs/265refs, all schema hashes, stock-state consistency,4retained zeros/3exact external positives. Input hashes and output manifest accompany the packet. Optional network recheck script is bounded and should not be run repeatedly. Root remains sole canonical writer.

## Candidate binding correction and primary hashes

The source HTTP collector's `positiveExactQuantityEstablished` evaluated the canonical **R** MPN; it was false for the **T** response. The original `pmic-bounded-routes.json` remains byte-identical (SHA256 `d78bcc9d75a2fa69115ae134c1488140540400c82ea93a4f037207d868b6d46c`). The derived candidate now explicitly validates **TPS65217DRSLT**, SKU **595-TPS65217DRSLT**, TI brand, HTTP200 and its matching InStock25 Offer URL. [Candidate validation](pmic-candidate-validation.json) rejects R-for-T mutations of MPN, SKU and Offer URL. Reproduce with `python verify-pmic-candidate.py`.

The actual fetched TI PDF is bound by SHA256 `2de40c068b123c9dd77bee69d41164725df89c13e2b3c15719412d98f531d5e3`; [manufacturer proof](pmic-manufacturer-proof.json) records its fetched receipt, text hash, two exact ordering-row hashes/page numbers and reciprocal carrier-page hashes. The public TI PDF and both carrier pages returnedHTTP200 on2026-12-16 13:59:57UTC. No supplier document is republished in full.

[The distinct LCSC identity for TPS65217DRSLT is **C544571**](https://www.lcsc.com/product-detail/C544571.html), TI, VQFN-48-EP(6x6), verified on the public primary identity table. Direct anonymousHTTP returned403; no LCSC stock quantity is claimed. **C702315 belongs to DRSLR and must not be reused for DRSLT.** Registration and assembly acceptance remain separate from this public catalogue identity. No candidate adoption or canonical writes occurred.
