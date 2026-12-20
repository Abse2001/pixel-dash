# Repaired whole-board conditional channel screens

Board: original AM3354/DDR3L/MS7210, native SHA256 4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6. No PCB changes.

528 distinct channel-setting cases = 504 main +24 separate carrier-buffer segments. Three declared I/O sensitivity scenarios are assumptions, not guaranteed silicon PVT. Existing HDMI simulations and root-owned power/control/firmware checks remain separate evidence. Completion is coverage, not protocol compliance.

The former528 outputs are withdrawn: 66 receiver paths and18 additional branch models omitted physical contacts. Three other initially flagged LCD_DE branches were legitimate series-RC branches. All528 circuit netlists changed and all528 were recomputed. The repair uses proven same-net copper intersections, including wire T junctions and42 signal pours; no arbitrary nearest-gap healing. Pours are lumped conductive lands, not a full-wave spreading model.

## Reproduction

Python3 with NumPy, SciPy, Shapely. Run with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1. Sources adapted from Abse2001/rk3566-lpddr4-module commit9e5dd2c9f69adb79cf3d21e952516d3d6913d50c research/all-via-020-experiment/fullsim. Hardware inputs, population, stack, rates and model adaptation are this AM3354 board, not RK3566. See preserved source notices and reference pin.

`MODEL_LIB_DIR="$PWD/repair-lib" python replay-portable.py CASE_ID` replays one saved repaired circuit with the recorded10/20/40ns support and compares its601 recorded samples. This is the simplest portable numeric reproduction. Numerical field-cache.json is retained and pinned separately. No external solver binary is included. Optional selected SPICE comparisons require a separately installed ngspice; their ladder netlists and raw comparison arrays are retained.

To rebuild extraction, apply-contact-adapter.py, repaired-model.py and audit-contact-repair-final.py document exact inputs and physical-contact gates. Historical metadata source paths are original provenance, not portable file locators; relocate those paths in a scratch copy before invoking the original orchestration scripts. Never change the source hashes of the executed snapshots and then describe them as executed code. Native itself is not duplicated; obtain the exact SHA-bound board separately if rebuilding its pad/pour adapter. The exact reduced copper/pad inputs are included.

## Evidence and limits

repaired-finalcase-index.json binds every result/compact waveform/plan. repaired-executed-bundle.json pins executed sources, population and plans (post-run verification, not a cryptographic prelaunch attestation). repaired-cache-provenance.json adds the loaded numerical cache. Independent geometry and electrical-semantic admission receipts are distinct from solver completion.

All528 source/probe conductive paths, non-ground AC branch reachability and positive per-leg transfer assertions passed. Legitimate nonground series capacitors count for branch reachability; ground capacitors cannot bridge islands. Per-leg signs are execution assertions; compact outputs retain combined signals, not every raw leg. The36 selected full1ps kernels retain legs and are chosen by observed settling ripple per group/corner, not worst eye margin. Independent final admission compares DC plausibility and waveform evidence. Results still contain independentDCAdmissionPending:true from execution; a later independent sidecar supplies that admission without altering original results.

Adaptive horizons417x10ns,92x20ns,19x40ns met the selected last20% ripple proxy. That proxy does not prove indefinite settling or receiver timing. Four separate SPICE checks use2ps RLC ladders and share source/geometry/reference assumptions. Nominal ideal reference planes, generic I/O resistance/capacitance/edges, loss parameters, missing nonlinear silicon/IBIS/SSO/real return-current paths remain limitations. No full-wave, device eye-mask, setup/hold, USB compliance or physical board pass is asserted.
