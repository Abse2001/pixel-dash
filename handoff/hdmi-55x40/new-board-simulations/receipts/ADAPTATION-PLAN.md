PREPARED ONLY — wait for coordinator's publication-complete go before any solve.

Reference commit: 9e5dd2c9f69adb79cf3d21e952516d3d6913d50c, Abse2001/rk3566-lpddr4-module experiment/all-via-clearance-020. Individual downloaded blob/SHA256 hashes are in reference-pin.json. No old RK board/results/cache/locks were imported or resumed.

Transferable: channel.py copper topology/branches/via-stubs, field2d.py capacitance matrices, engine.py RLGC ladder and pulse-distortion screen, fdsolve.py frequency-domain nodal solution, independent ngspice re-solve idea, locked-input hashes, and actual-waveform site JSON rendering.

Must change: JLC06121 1.2mm stock STACK/LAYERS to actual JLC06101 nominal 1.0324mm/0.9974mm outer-Cu-center span. Source native is fixed4f2e744a. Preserve exact source IDs, widths, trace paths, actual .15drills/.25lands and all via stubs. Native rotated pills/rounded pads cannot be replaced silently by channel.py's axis-aligned rectangular pad_shape; use the reviewed native polygon helper, then require source-to-sink topology against the existing native graph.

HDMI: four HDMI0_TX0/TX1/TX2/CLK P/N pairs U_HDMI→J2, data742.5Mbps, clock74.25MHz. No RK3566 driver registers, HDMI2.0/5.94G, assumed source termination, or official CM4IO carrier continuation. Treat source current/swing,75–100ps reference edges, pad/package/sink parasitics and Rsource variants as declared scenarios, not MS7210 guarantees. Keep output metrics/raw eyes separate from a guaranteed source-eye pass. The reference 'diamond' is a simplified height/crossing-width screen, not a pointwise compliance mask.

DDR: DDR3L/AM3354/Micron actual nets and existing current-BSP rate/drive/ODT/timing contracts replace ALL LPDDR4X3120MT/s masks/registers. Do not run stock sweep_ddr or site RAM sweep. Other interfaces only if fitted and with actual supply/mode/device contracts; no imaginary PCIe/MIPI/eMMC-HS400 jobs on this board.

Field approximation: reference field2d assumes ideal reference planes and omits actual coplanar returns/broadside/plane gaps. Preserve the previous actual4f small2D screen and show a separate line-value sensitivity, never silently replace its physical assumptions. Reference tanDelta=.02/roughness1um/mask15um are scenarios, not certified laminate facts. Discard RK field-cache.json. Isolate new cache/output; hash stack/model settings as well as board bytes.

Crosscheck: ngspice is currently NOT on PATH; no packages installed. After go, either obtain a small pinned workspace-local ngspice runtime with independent provenance, or report the independent-SPICE check unavailable. Existing RK OpenEMS S2P coupons cannot calibrate this board: keep as method demonstration only; do not launch new long OpenEMS. A small uniform-line analytical limit can check the adapted solver before bounded actual-lane cases.

Proposed finite execution after go: 1CPU,1job at a time; <=300s pilot,<=900s per finite batch; RSS<=3GiB; <=64MiB total new outputs; no spatial fields. Existing free disk about1.83GB means the old2GiB-heavy-EM floor is not met: do not launch heavyEM. For these tiny analytical outputs use a separately approved resource policy, preserving >=1GiB+64MiB or coordinator's chosen floor. Begin4 nominal HDMI lanes, then3 declared I/O scenarios per lane and finite Z/delay/return sensitivities; report observed runtime before expanding. Do not run the stock hundreds-of-jobs run_all/site/sweep entrypoints.

Actual PREPARATION command (no numerical solve):
OPENBLAS_NUM_THREADS=1 /workspace/hdmi-exact/venv/bin/python /workspace/hdmi-ms-new-sims/prepare-inputs.py --native /workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz --out /workspace/hdmi-ms-new-sims/inputs4f

Reference callable numerical entrypoints to wrap AFTER adaptation/go: engine.run_link(copper,pads,[(P,'U_HDMI','J2'),(N,'U_HDMI','J2')],io,742.5,mask,xt_model,carrier=None), and fdsolve.solve(the_same_exported_netlist,probes,tstop). Clock period/rate must be handled explicitly, not copied from the stock 3400Mbps clock job. No adapted solve launcher is claimed complete yet: stack, native-pad adapter and model/corner manifest are required first. All scripts run from the new workdir; no canonical/Git writes.

Site: board viewer may accept native circuit after architecture/labels fixed; summary/eyes/sweep scripts all import RK run_all, so replace with adapters to actual new results. Pending runs display pending, not old green RK results. Dashboard owner receives typed fresh/historical records; only actual arrays become plots.
