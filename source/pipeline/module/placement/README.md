# Qualified MS7210 assembly placement export

This is the supplier-aware production CPL producer used by `handoff/hdmi-55x40/prototype-order/build-single-board.py`. It leaves the routed native and artwork unchanged. Install the pinned small runtime with:

```sh
npm ci --prefix source/pipeline/module/placement --omit=dev --ignore-scripts --legacy-peer-deps
```

`prepare-qualified-placement.py` binds the exact recovered native to reviewed metadata and exact selected BOM identities, changing only the assembly input's orientation metadata and documented procurement overlay. `export-supplier-placement.mjs` executes the published helper plus strict supplier conversion, rejects missing or incorrect metadata and checks every output against the full-number contract. One specifically identified manufacturer/nonpolar resistor exception is explicit and counted separately; no guessed supplier metadata is permitted.

Run the default packaging/verification entry points in the handoff, not a legacy raw-native CPL. Full evidence, reproduction commands and separate factory/physical readiness scopes: [rotation-fix handoff](../../../../handoff/hdmi-55x40/prototype-order/evidence/rotation-fix/README.md).

The producer also accepts the independently reviewed Samsung512 native digest `f7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe`, requiring K4B4G1646E-BYMA/C2940213. The two exact accepted revisions retain every strict metadata/geometry/angle guard. Default order packaging now selects Samsung512; see the HDMI adoption record.
