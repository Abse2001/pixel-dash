# Supplier-aware rotation fix integrated into the real order export

**Corrected engineering-prototype files pass.** The actual default `build-single-board.py` entry point now executes the published `circuit-json-to-pnp-csv@0.0.23` orientation helper and supplier-aware row converter, with `supplier: "jlcpcb"` and **`requireSupplierRotation: true`**. The normal `single-board/CPL.csv` is regenerated from that implementation; these corrections are no longer an unused candidate. Independent readback found no remaining rotation correction in the reviewed scope.

The original routed55 ×40mm MS7210 native remains **4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6**. No component, copper, net, footprint geometry, side or raw native placement angle was changed. All13 Gerber geometry members remain byte-identical to the reviewed real export, with all drill coordinates preserved. There is no redesign or new HDMI chip.

## Exact changes

| Reference | Previous raw angle | Corrected supplier-reference angle |
|---|---:|---:|
| Q_CARRIER_DISCHARGE |90|0|
| U_CARRIER_LEVEL |0|270|
| U_CARRIER_I2C |0|270|
| U_CM4_PG1 |90|180|
| U_GPIO_1V8 |0|180|
| U_CPU_WARM |90|270|
| U_CARRIER_DISCHARGE |90|270|

All265 XY coordinates and sides are retained. Bottom angles are numerically unchanged; the published converter's modulo normalization changes some float text at approximately1e−13degrees, without a physical angle change. The wrapper uses official rows and preserves XY at8decimals, avoiding the converter CSV formatter's otherwise3decimal quantization.

The saved native's orientation hints could not safely be reused:98 authored-frame labels differ from the freshly verified metadata convention, including the CPU/DDR and headers. The input is therefore constructed from the actual pads plus the full numbered-pad contract, rather than trusting old labels or selecting enums merely to obtain a desired number. [Full derivation and controls](metadata/README.md).

- **264 placements** use actual supplier metadata and strict conversion, with zero warnings. CPU/DDR use A1/A2 as auxiliary geometric labels on both sides of the comparison; functional ball numbers/nets remain unchanged. Headers use the same supplier-perimeter auxiliary labels on native and supplier geometry through the200-contact CM4 adapter; native logical pin1 is not confused with supplier perimeter pin1. Mechanical fittings are excluded from electrical frame analysis.
- **One explicit exception:** ARG02BTC3601/C5137158 has no exact returned supplier CAD. Its exact manufacturer0402 body/terminal capture and nonpolar long axis support the retained90degree placement. That one row is exported separately without the supplier option; no unavailable supplier frame is invented and it is never counted among264 strict-qualified rows. Only0/180 electrical equivalence is allowed;90degree mistakes are not equivalent. [Exception policy](metadata/manufacturer-nonpolar-exception.json).
- PMIC selection remains the existing manufacturer-proven TPS65217DRSLT/C544571 reel-carrier overlay. It is not a functional device, package or copper change.

## Executed checks

The actual published package and source-map modules were verified against pinned upstream commit80d040650dfe2b84ad6540c9c9c52abe3bdcc3cc. Its strict default was reverted before release, so **updating the package without explicitly enabling strict mode is insufficient**. [Published fix provenance](upstream-provenance/README.md).

A fresh isolated runtime installation from pinned dependencies was executed and used for the real export. Runtime peers are explicit in `package.json`; the lock contains no workspace symlinks. All265 positions/sides and angles were checked against independently derived full-pin targets. Three coupled semantic CLI mutations update the input hash but remove/misstate real component metadata; all fail before emitting a CPL. Seven metadata controls,11 full-pin orientation controls and five row mutations also reject. [Independent final report](independent/README.md), [actual strict export receipt](strict-export-receipt.json), [native binding](native-binding.json).

The default order packager was executed and then verified through `verify-order.py`, including actual15-member ZIP readback, all265 BOM/CPL references, existing19-check real-export/CAM binding, exact unchanged four-lane SI geometry binding and MS108 image hashes. No new Cu/route geometry was introduced, so no new long EM run or claimed hardware simulation result is needed for this assembly-reference change. No physical HDMI, thermal or boot test is claimed.

## Readiness decision

The corrected files are ready as a **protected engineering-prototype order packet**. `engineeringPrototypeOrderFilesReady` and `supplierPlacementExportQualified` are true. The live order/payment release is separate and remains false: this task did not open the assembler's current placement/handling preview, reserve parts, match build quantity/attrition, accept terms or submit an order. Normal preview/stock confirmation must still occur before accepting manufacture; public CAD qualification does not assert the factory feeder/model preview was observed. The user expressly stopped that quote workflow, and it was not restarted.

Physical performance remains first-hardware work: protected power/contact/thermal, mounted PCLK/TMDS, DDR/boot and the requested full600mA-each envelope. File readiness does not claim the prototype has already worked on a bench.

## Reproduce

From the repository root, using Node24 (tested), Python and NumPy:

```sh
npm ci --prefix source/pipeline/module/placement --omit=dev --ignore-scripts --legacy-peer-deps
python handoff/hdmi-55x40/prototype-order/build-single-board.py
python handoff/hdmi-55x40/prototype-order/verify-order.py
```

To independently regenerate the metadata from the recoverable exact4f native:

```sh
HDMI_METADATA_OUTPUT=/tmp/hdmi-frame-replay node handoff/hdmi-55x40/prototype-order/evidence/rotation-fix/metadata/derive-contract.cjs /path/to/exact-4f-native.json.gz
node handoff/hdmi-55x40/prototype-order/evidence/rotation-fix/metadata/check-contract.cjs
python source/pipeline/module/placement/prepare-qualified-placement.py --native /path/to/exact-4f-native.json.gz --evidence handoff/hdmi-55x40/prototype-order/evidence/rotation-fix --published-module source/pipeline/module/placement/node_modules/circuit-json-to-pnp-csv/dist/index.js
```

The portable derivation was executed against a fresh dependency installation; all five principal metadata/exception outputs matched the independent worker's saved files byte-for-byte. Source cache attribution remains **JLCEDA/EasyEDA Official Library** where indicated: [JLCEDA](https://lceda.cn/) / [EasyEDA](https://easyeda.com/). Original source/copyright fields are retained in the earlier cache. Nothing here contacts a vendor, uploads files, starts a quote, orders or pays.
