# MS7210 sampling-register lookup — bounded evidence

The current MS107 initialization still writes `0x1281=0x04` and `0x0016=0x04`. No verified public MS7210 field definition for these writes was retrieved. No firmware, image or native board change results from this lookup.

The pinned public BigPig table has the same 50 writes in the same order as the current script; its author describes copying the ALIENTEK example without the manual. This confirms lineage, not the configured sampling edge. The public board manual only names “MS7210 Register Map.pdf”. MS7200 register meanings were not transferred.

The observed manufacturer homepage and product route both returned HTTP 503 connection errors; the archive query also returned 503. These responses do not prove the document is unavailable globally or requires authentication. Exact routes, hashes and bounded queries are in `lookup-receipt.json`.

The public MS7210 timing diagram provides a rising-edge SDR reference. The actual internal sampling-mode semantics after the opaque register sequence remain unverified. The compiled MS107 SoC falling-launch correction and its 107 software checks remain separate evidence; they do not establish receiver pin-51 setup/hold, die-VSS behavior or a physical sampling window.

A genuine revision-bound MS7210 register map or a measured fixed-sequence functional sampling-window test is still needed. No unknown register was experimentally toggled and no vendor was contacted.
