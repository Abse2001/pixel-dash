The adapted reference-tool screen is favorable for a first protected 720p60 prototype, subject to its declared I/O and return assumptions. It does not establish actual MS7210/receiver/cable behavior or HDMI compliance.

Actual execution
- Exact unit-native4f2e744a and native polygon adapter; all8 source-to-sink paths and two via chains per leg confirmed. A reference centerline-only discontinuity of88nm onTX2N was repaired in the MODEL by an ideal contact only after exact native wire-union coverage proved existing copper connected. No board copper changed.
- Analytical25/100/200ohm current-ramp controls at the original reference1ps/100GHz defaults:6.49ppm late voltage error. A preliminary5ps/20GHz shortcut failed a0.1% control and was abandoned; no gain fitting or mask waiver.
- TX0 pilot25.72s; remaining11 cases42.77s total. Four nominal lanes, then weak/heavy and strong/light generic I/O scenarios. Actual AM3354 module geometry, JLC06101 nominal stack; no RK carrier, LPDDR4X or unrelated interfaces.
- Independent ngspice44.2 runtime obtained from official Debian, InRelease signature checked against installed archive keys, compressed index and binary package SHA verified. Runtime+package14.15MB, workspace only, no global install. Initial extraction included regenerable manuals; size check rejected it before execution, retained runtime/copyright and omitted manuals with hashes. Four weak-load crosschecks completed;100ohm control exact. Frequency-domain lines versus2ps RLC ladders differ by at most6.0–7.45mV on actual step responses and0.85–3.52mV in corrected eye height. The physical geometry/field and I/O assumptions are shared.

Reference reducer issue, preserved rather than hidden
The original reference engine centers its sampling phase on argmax of a flat-topped one-UI pulse. An exact ideal1V,100ps ramp is falsely assigned only.537/.507UI crossing width at the data/clock toggle rates. A separately named cursor using the first50%-step crossing plus UI/2 gives.9993/.99985UI. All12 original results/raw waveforms remain unchanged. Corrected results are sidecars. Independent reviewer confirmed the analytic counterexample and all12 re-reductions. This correction is validated for the current positive main crossings/default taps, not universally for ringing/equalized channels.

Computed scenario ranges after correction and HDMI-only coupling penalty
- Reference eye height: approximately762–1168mV.
- Reference crossing width: approximately.993–1.000UI.
- Assumed worst aligned HDMI-only same-layer coupling penalty:5.8–29.3mV.
- The comparison uses400mV height plus.70UI width and.10UI added jitter allowance. The approximately110–114mV combined score is WIDTH converted by.4/.7; it is not actual vertical headroom, a pointwise diamond-mask test, or guaranteed HDMI margin.

Limits that matter
The field solver assumes ideal reference planes. Actual mixed/coplanar return geometry and broadside coupling are not faithfully modeled. Source edges/swing/current, source impedance, package/pad/receiver loads, via45ohm/6.96psmm/.3pF, tanDelta.02, roughness1um and soldermask are engineering scenarios, not guaranteed fitted-device or manufacturing values. Only other HDMI lanes are aggressors in the added coupling calculation; GPIO/DDR/other sources are excluded. Clock74.25MHz is represented by148.5Mb/s alternating-toggle timing, not742.5Mb/s data. No cable or RK CM4IO carrier is appended. Circuit-engine agreement does not bound these physical model errors. Existing actual-return small2D results remain separate sensitivity evidence.

Files and reproduction
reference-pin.json pins commit9e5dd2c9 and original sources. adapted/ has the native-pad/contact changes; configure.py holds the actual stack/scenario settings. prepare-native-inputs.py builds the locked inputs4f files. topology.py performs geometry-only controls. calibrate.py uses independent analytic standards. run-hdmi.py --lane TX0 is the pilot; run-finite-batch.py is the serial finite batch. phase-controls.py and reduce-phase.py preserve the cursor repair. crosscheck-spice.py and reduce-spice.py compare independent circuit engines. crosstalk-hdmi.py and build-final-results.py apply declared penalties/reduce actual outputs. Reproduce only in a fresh output directory to retain the current results. No long OpenEMS run was restarted.

new-ms-screen.json is the final actual dataset, dashboard-bridge.json is its typed presentation adapter. Raw NPZs contain actual computed step responses, not measured eyes. Original stock reference metrics, actual netlists and model/source hashes are retained per case. DDR3L checks were not borrowed from LPDDR4X; existing separate AM3354 DDR3L evidence must be used with its own contracts.
