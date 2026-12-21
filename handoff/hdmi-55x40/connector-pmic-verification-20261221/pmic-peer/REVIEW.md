# Exact TI PMIC stock peer review — 2026-12-21

**A current >=100-unit source for the same fitted PMIC was found.** The exact manufacturer MPN remains TPS65217DRSLT; no alternative PMIC silicon, default voltage, firmware, copper, footprint or rotation change is needed.

## Live source with >=100 units

Normal public GET of https://www.arrow.com/en/products/tps65217drslt/texas-instruments.html at 06:22:12UTC returned a product page whose public server-rendered buying option identifies:

- Texas Instruments TPS65217DRSLT, active.
- 250 units in stock, Europe inventory, shipping Netherlands, displayed dispatch2days.
- Minimum250, increment250, maximum250. This is **not an offer to buy100**.
- Public USD price$5.122 each at250 → **$1,280.50 parts subtotal**, with150 excess units for100boards. Freight, tax, duty, JLC sourcing/consignment and assembly attrition handling are additional.
- Public date code2326. Packaging/moisture condition must follow normal MSL3 assembly handling; no assertion that a public quantity proves moisture handling or factory acceptance.
- ArrowReel false/customReelable false. Although the public JSON has a generic$7 reel charge field, this was not automatically added to a full-reel cost or claimed waived; final applicability requires supplier checkout.

Evidence: `arrow-exact-pmic-stock.json`, raw product pageSHA `02c4f78a088e0716b6fee0ba7e62d879b0cf6418af38a5e34cf17d5489352747`. Only normalized public buying-option fields are intended as publication evidence, not the entire HTML.

TI's current authorized distributor page explicitly includes Arrow Electronics in all regions exceptJapan. Normal live primary source receipt `ti-authorized-distributors.json`, captured06:23:17UTC, SHA `4dbec576305aebc70ee854d0749d91b41c100b8eb2b113a0d403960bd428cb63`:
https://www.ti.com/en-us/support/faqs/purchasing-online/authorized-distributors

This option preserves electrical performance but does **not** lower total cash needed for a100-board lot relative to buying100 at the earlier external planning tier. It solves currently documented manufacturer-identical availability by buying a larger lot. No purchase, cart, request, supplier contact or board edit was performed.

## Smaller prototype lot

Coordinator's independent live normal public US Mouser page lists61 TPS65217DRSLT. USD tiers1=$9.64,10=$7.50,25=$6.96,100=$6.37. Stock covers2/10/50 before losses, not100. `mouser-exact-pmic-stock.json` binds the existing coordinator HTML by rawSHA/mtime; this worker did not refetch that same page. Older EUR/25stock or indexed601 are superseded for this comparison; currencies were not converted or mixed.

## Other same-device routes

- JLC C544571(T) and C702315(R): coordinator live checked0available; stale indexed2324 is not accepted.
- DigiKey bothT andR: independent prior direct live captures at06:03UTC0stock,2027 incoming dates. Not currently available.
- TI public page: out of stock. No account probing or login attempted.
- ArrowR direct page currently rendered blank product identity/generic fallback, so neither stock0 nor stale aggregator594 is accepted as a verified current product offer.
- Distributor aggregators and unverified independent sources were used only to find primary listings, never as stock guarantees.

TI directly identifies DRSLT andDRSLR as the exact same product with different carrier quantities250/2500; original evidence is `/workspace/hdmi-cost-optimization/functional/ti-pmic-carrier.json`. Both retain D startup defaults and RSL48. A/B/C variants remain excluded.

## Integration decision

Keep the released fitted TPS65217DRSLT and its geometry. Record exact source options separately. A PMIC silicon swap is unnecessary. A public distributor offer is not a JLC inventory reservation or confirmation of supplied-parts acceptance. All quantities and displayed dispatch times remain unreserved snapshots, and the board's physical prototype qualification scope is unchanged.
