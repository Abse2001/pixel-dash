# Exact-board release gate inventory

Manufacturing HOLD. This is a source audit of the pinned baseline, not a new board-validation result. Original final-transfer approval/export is still pending; no reconstruction candidate has been created or renamed.

## Entry point limitations

`source/pipeline/module/check-order-readiness-hdmi.py` is the existing combined fabrication evidence entry point. It requires both assembly directories, project staging/manifest and actual CLI build output. It binds native checks to plan/routes/pours, connectivity, isolation, copper delta, DDR/freeze, CM4 geometry, rail cases, CAM/BOM/CPL, drill minimum, courtyard review, project byte equality, DDR solver and BSP receipt. It writes `dist/order-readiness-hdmi.json`; it must run from a complete staged project with its dependencies and receipts.

Its net-count handling is revision-specific: lines 31–32 accept 206 only when the native file hash is `8c0a8edca798542666182626a5869c105dfadf0a1585c53d28b93241b247a7b8`; every other hash expects 197. The exact latest candidate expected by the handoff is `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`, so its 206-net receipt cannot pass this old dispatch unchanged. This is not justification to relax net checks or change a digest without reviewing the actual restored source and complete required-net set.

The combined entry point invokes `si/lcd_si.py`. Its lines 118–120 explicitly reject TMDS geometry containing anything except bottom-layer 0.1 mm traces. Its subsequent impedance/reflection screen assumes 0.4 mm pitch and a one-leg bottom-stub approximation. The current multilayer/via channels require exact calibrated field/terminal evidence; this legacy screen cannot qualify them. Removing its failure, supplying a short-window diagnostic or reusing an old passing receipt would not establish compliance.

## Required common-revision evidence

| Gate | Required proof before release |
|---|---|
| Geometry/source | Restore bundle/delta, verify expected digest, preserve editable native inputs and source entry point; prove 55 × 40 envelope, connectors, bores and protected regions on that exact candidate. |
| Native copper | Run check.ts, exact rendered connectivity with all 206 required nets, shorts, physical spacing/drill and reviewed courtyard checks; bind checker/input/circuit hashes. |
| Fabrication | Both fitted assemblies, native and writer-rounded Gerber/Excellon copper/drill/mask/paste audits; minimum 0.150 mm plated drill, documented stackup, identical common artwork and selector-specific BOM/CPL. |
| DDR | Exact frozen-region/change review and full JLC06101H-3313 rebaseline with source and native geometry binding; retain hardware calibration and stress requirements. |
| Power | All voltage/carrier load cases, exact mounted rails and returns, transient headroom and mounted regulator thermal evidence. Historical DC pass does not close the 1.8 V thermal failure. |
| PCLK/LCD | Guaranteed receiver pin-51 limits and admittance/clamps, fitted termination/return model, timing/phase/slew correspondence, measured local-ground/DVDD correlated-switching and instrument loading evidence. |
| HDMI | TX0/TX1/TX2/CLK calibrated fixtures and actual return paths, native conductor/source verification, receiver settling, frequency/window support and adequate residual; bidirectional exact-path result where required. |
| Software | Actual build entry point, final matching source hashes/images and verify.py receipt; then physical boot, clock/configuration readback, DDR PHY calibration and stress logs. |
| Integration | Replace revision-specific legacy gate assumptions through reviewed exact-input checks and preserve all unresolved physical gates; do not mark ready based only on compilation or a prototype-fabrication script's label. |

## Transfer recheck

One requested remote recheck found original heads unchanged: recovered `8f68e73f381c631ee3cd705da96f59867f87c9e4`, 55x40 `084eb88639af40c03ab215916f1cbe2e0b109105`. Visible-room recovery attachment search still returned no file ID. This does not resolve the original task's visible bundle/pending approval. The parent must coordinate that supported original export; no approval button was clicked by this worker.
