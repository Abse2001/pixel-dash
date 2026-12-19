# Exact ordering-part CAD source cache

**JLCEDA/EasyEDA Official Library** source attribution where carried by the supplied records: [JLCEDA](https://lceda.cn/) / [EasyEDA](https://easyeda.com/). All returned copyright/source metadata is preserved. Public CAD origin is not manufacturer approval or job-specific factory acceptance.

All53 exact ordering-BOM C-code pairs were read from `https://easyeda.com/api/products/{Ccode}/components`, with anonymous public JSON requests and Date/hash receipts. **52parts have exact MPN/code matches and complete symbol plus package shapes; one part has no returned CAD.** The cache is about1.54MB, below the10MiB guard. No3D model, STEP, largePDF, account, quote, upload, vendor contact or order was used.

`manifest.json` records exact MPN/Ccode,265 references, observed UUIDs, datastrid revisions, update times, editor versions, response timestamps/Date headers, original responseSHA256 and compactJSONSHA256. The orderingBOM is `handoff/hdmi-55x40/prototype-order/single-board/BOM.csv`; its SHA256 is bound in the manifest and verification. It includes TPS65217DRSLT/C544571, preserving the package-only ordering overlay; R/C702315 is not reused.

## Consumer paths and schema

- `raw/Ccode.json`: immutable compact complete public product response. Top-level `success`, `code`, `result`. Symbol is `result.dataStr.head` and `.shape`; package is **`result.packageDetail.dataStr.head` and `.shape`**. Do not mistake symbol artwork for physical pads. Every PAD string remains intact.
- `C128768-component.json`, `C2831669-component.json`: supplemental observed-UUID public componentGET responses. CPU/DDR top symbolshape arrays are empty because their symbols have `result.subparts[]`. Each of the two subparts includes UUID, revision, updateTime and `dataStr.head/shape`. These supplemental package shapes equal the original product-response shapes exactly. CPU324pads, DDR96pads.
- `cad-index.csv` / `verification.json`: offline verified52-record index and explicit missingCAD list. `manifest.json` includes all53 source responses and initial top-level shape counts; consult verification for resolved multipart symbols.
- `*-receipt.json`, `extra-receipts.json`: exact public URLs, responseSHA/timestamps. Full response JSON is compacted by parsing/reserializing without removing fields; raw response-byte hash and compactcache-byte hash are separately identified.

This public legacy endpoint is used by the established [easyeda2kicad client](https://github.com/uPesy/easyeda2kicad.py/blob/master/easyeda2kicad/easyeda/easyeda_api.py). No stable officially documented REST contract is asserted. The older version-query URL returned403 and was stopped; the client's current noquery endpoint returned200. Supplemental `https://easyeda.com/api/components/{observedUuid}` is an existing public Standard record route. No authenticated Pro endpoint was called.

## Exact gap

**ARG02BTC3601 / C5137158 / R_CM4_3V3_FB2** returns HTTP200 with `success:false, code:404, message:Component not found`. A bounded publicSVG lookup returned API422 (schematic not drawn); the public numbers lookup returned an empty result. All failure receipts are retained. A catalogue identity/0402 case is not a substitute for this missing exact CAD record, nor does it prove assembler library orientation. No alternative part, assumed generic CAD, geometry change or reroute was adopted.

Root can review `C5137158-manufacturer-exception.json` as a nonpolarpassive exception without substituting the selectedpart. The exact Vikingproductpage verifies0402imperial(1.0×0.5mm),3.6kΩ,0.1%,25ppm/°C,1/16W. Its smallseriesPDF defines body/terminaldimensions and recommendedlands.0/180degreeelectricalequivalence is an engineeringinference from a two-terminalresistor; actualnative fit remains withgeometryreview. UnavailableexactCAD is recorded and doesnot byitself establish aboarddefect. Other streams independently compare numbered pads, body geometry, symbology and orientation; this source retrieval alone does not label the board order-ready.

## Reproduce offline

Run `python /workspace/hdmi-import-audit/supplier/verify-cache.py`. It verifies the exact orderingBOM hash, all52 identity and cache hashes, multipart UUID/revision/package consistency and52fullsymbol/package records. Wrong PMICR MPN and C702315-for-C544571 code controls reject. `fetch-cad.py` reuses completed caches and is an optional network entry point; `fetch-extra.py` documents the bounded supplementary reads. Consumers should not duplicate network calls or overwrite this cache. Root is the sole canonical/Git writer.

## Primarysupplements

`C5137158-manufacturer-exception.json` binds actualVikingproductHTML and seriesPDF responses/rows bySHA; sourcebody1.00±0.05×0.50±0.05mm confirms0402imperial,not0201. Nonpolarpassiveexception isproposed forrootreview; nogeometrychanges.

`primary-supplement-receipts.json` and `Hirose-numbering-source-review.json` bind DP/DSsmall2Ddrawings. DPnote2fourcornerterminals arenonelectricalmetalfixings. No1..100manufacturerterminalnumbermap wasobserved; do notpromote arbitrarysupplierCADrowlabels tomanufacturernumbering. PDFtemporarypaths werehanded togeometry. No networkwork remains.
