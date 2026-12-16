# Exact-part procurement review

Both historical sourcing gaps now have **fresh positive public Mouser inventory displays for the exact selected MPNs**. One part of each MPN is fitted per board. Build quantity was not supplied, so no total purchase quantity or attrition allowance is invented.

| Reference | Exact selected part / manufacturer package | Exact Mouser SKU | Public displayed stock | Server Date (UTC) |
|---|---|---|---:|---|
| Q_CARRIER_DISCHARGE | DMN2053UW-7 / SOT-323 | 621-DMN2053UW-7 | 43,594 | 2026-12-16 08:26:52 |
| U_EXTRST | TPS3808G01DBVR / DBV6 SOT-23 | 595-TPS3808G01DBVR | 11,426 | 2026-12-16 08:26:54 |

These are ordinary anonymous HTTP GET200 responses from the exact [Mouser DMN2053UW-7 page](https://www.mouser.com/en/ProductDetail/Diodes-Incorporated/DMN2053UW-7?qs=bZr6mbWTK5kcXj%252BYR7cMRg%3D%3D) and [Mouser TPS3808G01DBVR page](https://www.mouser.com/en/ProductDetail/Texas-Instruments/TPS3808G01DBVR?qs=zwk82MlA57ZFbh4v6Meb8A%3D%3D). Each retained Product record binds brand, MPN, distributor SKU, exact URL and inventory. Both responses sent `Cache-Control: max-age=0, no-cache, no-store`; no Age header was supplied. This establishes the distributor's public listing at response time. It does not establish allocation, destination eligibility, delivery, reservation or factory acceptance. No authentication, cookies or challenge bypass was used.

The exact identities remain LCSC C2960346 and C19653. Their retained 2026-12-15 zero-stock observations remain historical evidence. Current LCSC page opens reproduce identity but expose no inventory; direct HTTP gives403. DigiKey exact listings are candidate routes only: direct HTTP gives403 and search figures are dated. TME DBVR shows zero on its cached page and gives403 by direct HTTP. Older Mouser search/page figures differ from the fresh response and are preserved separately, never used as current stock.

The [Diodes manufacturer datasheet](https://www.diodes.com/datasheet/download/DMN2053UW.pdf), ordering table p1, specifies DMN2053UW-7 as SOT323,3000/reel. Mouser's attribute table conflicts with manufacturer package/current data; do not use it to change the design or approve receiving. [TI's exact selected-part page](https://www.ti.com/product/TPS3808/part-details/TPS3808G01DBVR) confirms active DBV6,3000/reel. Public TI inventory is out-of-stock/login-gated. Mouser lists cut tape/reel options; actual taped quantity, reel format, lot/finish and assembly attrition require job-level confirmation.

## Unadopted engineering candidate

TPS3808G01DBVT is an **APPROVED engineering candidate for a carrier-quantity-only alternative**, based on [TI's reciprocal same-device carrier options](https://www.ti.com/product/TPS3808/part-details/TPS3808G01DBVT) and [manufacturer datasheet RevN](https://www.ti.com/lit/ds/symlink/tps3808.pdf), pp4,19,24. It shares G01 adjustable0.405V behavior, DBV6 package, pin mapping1=RESET,2=GND,3=MR,4=CT,5=SENSE,6=VDD, AVW marking and −40…125°C range. DBVT uses250/reel versus DBVR3000/reel; actual lead finish can differ. It is not canonically adopted, substituted in the BOM or purchased. No fresh positive DBVT inventory was obtained, and the exact DBVR now has a positive fresh listing, so no swap is needed for this packet.

## Published assembly sourcing route

[JLCPCB's own-parts instructions](https://jlcpcb.com/help/article/how-to-use-my-own-parts-for-pcb-assembly-order) describe consignment/global sourcing and job-specific BOM/CPL matching from My Parts Lib. [Consignment terms](https://jlcpcb.com/help/article/consignment-part-terms-conditions), updated2026-12-02, require extra parts for assembly attrition and separate the public/pre-order stock pool from the consignment/global pool. [Consignment guidance](https://jlcpcb.com/help/article/important-note-before-you-consign-the-part-to-jlcpcb) requires a registered/approved part and notes overseas customs. This is a published route, not acceptance of these components or this job. No contact, login, upload, quote, shipment, order, payment or reservation occurred.

## Evidence and verification

- `sourcing.json` / `sourcing.csv`: exact selected identities, per-board counts, primary URLs, fresh and historical observations, unadopted candidate and residual actions.
- `primary-product-receipts.json`: minimal exact-identity/inventory records, Date/cache headers, response hashes and timestamps; no full supplier pages republished.
- `fresh-http-receipt.json`: bounded directHTTP results, including403 failures; `direct-fetch-receipt.json` preserves initial attempts.
- `verification.json`: BOM SHA and both exact rows checked; no reserved or guaranteed quantity claimed.
- `build-sourcing.py`: regenerates the local review from retained observations and receipts. `fetch-public.py` and `capture-mouser-product.py` are optional explicit recheck entry points; results will change with inventory. Do not run repeatedly.

Basis: source commit `b4b5aab7eb431c9e430b500a57384881aac453b2`, native SHA256 `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`, BOM SHA256 `fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33`. Canonical board, BOM, CPL, software and Git remain untouched. Manufacturing approval remains false. Remaining procurement work is transaction-time stock/lot/packaging and accepted assembler route, sized to an actual build quantity.
