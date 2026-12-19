# Adapted reference-tool simulations — original MS7210 board

Completed finite engineering screens on exact native SHA `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. Architecture: AM3354 + DDR3L + MS7210, 55 × 40 mm. No RK3566/LPDDR4X hardware results were reused as passes.

The public presentation is https://abse-ms7210-simulation-lab-55x40.absesoftwaredev.chatgpt.site . This directory preserves the underlying source and finite numerical evidence. `receipts/RESULTS.md` explains results and limits. `receipts/new-ms-screen.json` is the final dataset. A completed scenario is not a hardware or HDMI-compliance pass.

## Contents and provenance

- `reference/`: small upstream source/docs, pinned to Abse2001/rk3566-lpddr4-module commit `9e5dd2c9f69adb79cf3d21e952516d3d6913d50c`; exact individual hashes in `receipts/reference-pin.json`. Original authorship/docstrings retained. These upstream custom tools are attributed here, not represented as a standardized/vendor simulator. No separate upstream license file was present in the selected fullsim subtree; attribution does not grant additional rights.
- `adapted/`: native-polygon contact adapter; no RK field cache. `frozen-source/`: exact executed adapter/control/reducer/orchestration sources. `assets/native_pad_geometry.py`: exact reviewed native geometry helper.
- `inputs4f/`: hash-locked, derived copper/pad inputs. They contain actual native trace/via IDs and original pad records/polygons. Full 50 MB native is deliberately not duplicated. The authority remains the 4f native archived elsewhere in this handoff; the original workspace path was `/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz`. Its decompressed SHA above is enforced by input preparation.
- `results/`: all 12 original stock-reducer outputs, exact per-case models/netlists and computed voltage-step NPZs. Stock outputs are retained even where their phase-cursor bug produced false negative widths.
- `receipts/phase-cursor-control.json`, `phase-corrected-results.json`: separately named corrected reductions of the same raw arrays. `cursor-peer/`: independent reviewer’s analytical counterexample and all-12 reduction replay. This peer verifies the cursor/algebra only, not the physical I/O model or SPICE.
- `spice-results/` and related receipts: four weak-load independent ngspice circuit solves, raw finite step arrays and ladder netlists. Agreement is between independent circuit engines sharing geometry/field and assumed I/O models, not independent physical validation.
- `prior-native-topology-peer/`: prior independently reviewed all-eight native PEC connectivity/16 fixture-resistor evidence on the same unit geometry. It supports native topology, not the new line-model assumptions. The new native-polygon channel topology is separately recorded in `receipts/topology.json`; do not call that an independently reviewed new electrical model.
- `runtime-provenance/`: signed Debian release, signature verification log and package metadata/checksums. Executable runtime, Debian package, dependency binaries, gnupg home, caches and spatial field dumps are excluded.

## Results in brief

12 declared I/O scenarios, four independent SPICE weak-load checks, analytic 25/100/200-ohm normalization controls and all eight source-to-sink topology checks completed. After the independently checked phase-cursor repair and the HDMI-only same-layer coupling estimate, reference eye heights are about 762–1168 mV and crossing widths 0.993–1.000 UI. The 110–114 mV combined comparison score is **width converted by 0.4/0.7**, not vertical headroom or pointwise HDMI compliance. FD-versus-SPICE actual step differences are at most 7.45 mV.

Actual MS7210/cable/receiver models are unavailable. Source swing/edges/load/package/via parameters and loss are engineering scenarios. Ideal reference planes do not fully represent real coplanar/return gaps. Coupling includes only other HDMI lanes, excluding GPIO/DDR/broadside. The original stock and corrected results must remain distinct. No long FDTD, geometry change, purchase or production approval follows from these simulations.

## Portable reproduction

Do not execute inside the frozen evidence tree. Choose a fresh working directory:

```
python3 stage-portable.py /absolute/fresh/ms-sim-run
cd /absolute/fresh/ms-sim-run
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
# Use a Python environment with NumPy, SciPy and Shapely; original versions are below.
python3 calibrate.py
python3 topology.py
python3 run-hdmi.py --lane TX0
python3 run-finite-batch.py
python3 phase-controls.py
python3 reduce-phase.py
# Supply a verified workspace-local ngspice runtime as documented below before these:
python3 crosscheck-spice.py
python3 reduce-spice.py
python3 crosstalk-hdmi.py
python3 build-final-results.py
```

Staging preserves exact frozen inputs and records every path-only source substitution. No algorithm is silently changed for portability. `prepare-native-inputs.py --native /path/to/exact4f.circuit.json.gz --out /fresh/output` can regenerate the derived inputs; do not overwrite staged locked inputs. Original environment: NumPy 2.5.5, SciPy 1.16.3, Shapely 2.1.2, Debian 13, ngspice 44.2+ds-1. Floating-point last-bit variation on other dependencies is possible; do not silently rebaseline evidence hashes.

Independent SPICE reproduction requires an explicitly installed or workspace-extracted, checksum-verified ngspice. The frozen `fetch-ngspice.py` documents official signed-index verification and runtime-only extraction. For exact historical reproduction use the `Filename`, `SHA256`, version and dependency list in `runtime-provenance/receipt.json`; a future moving Debian index may select a different version. Place the verified executable under the staged `ngspice-runtime/root/usr/bin/` layout. No root/global installation is required. Runtime is intentionally not bundled here.

Original resource policy: one CPU/job, BLAS one thread, RSS ≤3 GiB, pilot ≤300 s, finite batch ≤900 s, total new outputs ≤64 MiB and ≥1 GiB disk free. No field dumps. The controls and source-to-sink checks precede actual scenario runs. Existing field cache must not be copied from RK or a different stack/model.
