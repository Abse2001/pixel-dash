# Exact source identity overlay

The corrected native part identities now have directly verified LCSC records:

| Reference | Exact manufacturer / MPN | Catalog code |
|---|---|---|
| U_EXTRST | TI TPS3808G01DBVR, SOT-23-6 | [C19653](https://www.lcsc.com/product-detail/C19653.html) |
| Q_CARRIER_DISCHARGE | DIODES DMN2053UW-7, SOT-323 | [C2960346](https://www.lcsc.com/product-detail/C2960346.html) |

The public HTTPS pages' structured Product records independently name the MPN,
brand, package and code. Their minimal retained records and hashes are verified
against the selected native source rows by `verify-catalogue-evidence.py`.
`supplier-mappings.json` is an engineering BOM manifest overlay; no source,
copper, footprint, part value or native hash changes. The old supplier codes are
not aliases and are not reused.

**Identity is resolved; availability is not approved.** Both captured structured
offers report `OutOfStock` and inventory zero. Other distributor search results
show differing, older stock snapshots, so no current delivery promise follows.
The exact MPNs also have distributor listings at
[DigiKey: TI](https://www.digikey.com/en/products/detail/texas-instruments/TPS3808G01DBVR/666713)
and [DigiKey: DIODES](https://www.digikey.com/en/products/detail/diodes-incorporated/DMN2053UW-7/10706892).
These are candidate procurement/consignment routes only. No order, reservation,
vendor contact, factory sourcing acceptance or CPL orientation approval occurred.

Apply the overlay only through a separately recorded actual assembly export
manifest, preserving the earlier fabrication-run manifest and receipts. All
physical, stencil and electrical qualification holds remain explicit.

The independent [actual same-native assembly replay](assembly-overlay-replay/replay-receipt.json) reruns the real assembly exporter and source-completeness guard on4f2e with the exact overlay. It exits0, closes missing exact-source references to zero, and leaves CPL bytes identical to the actual native/CAM export. Both observed catalogue stock levels are zero; no availability, factory sourcing, orientation or assembly acceptance is granted. The original full export receipts remain unchanged.
