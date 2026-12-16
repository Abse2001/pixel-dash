# Fast original4f HDMI screen — independent peer

**Qualitative result: the reviewed lengths/skew and representative cross-sections support a plausible nominal720p60 prototype. They do not demonstrate a gross pair-length or uniformly wrong-impedance problem. No routing/chip change is established as necessary by this screen.** This is not an eye diagram, receiver/cable model or HDMI compliance pass. No new EM/capacitance solve or full-board gate replay was run by this peer.

## Targeted geometry and timing sanity

`check-numeric.py` independently reads only targeted TMDS trace/via primitives from exact4f after verifying its native hash, re-sums Euclidean same-layer centerlines and checks eight leg lengths/two signal vias per leg against SI's stored geometry. Lengths are14.11–18.32mm. Most TX1/TX2 routes are inner1/.135mm; TX0/CLK inner3/.120mm, with shorter.110mm fanouts and some TOP pieces. The records do not describe a uniform two-plane stripline.

| Pair | Trace-only P/N mismatch | Conditional Er4.7 delay mismatch | Fraction of742.5Mb/s data UI |
|---|---:|---:|---:|
| TX0 | .128mm | .93ps | .069% |
| TX1 | .435mm | 3.14ps | .233% |
| TX2 | .291mm | 2.10ps | .156% |
| CLK | 1.059mm | 7.66ps | .569% |

Units check: delay=length(mm)×sqrt(4.7)/c×1e9 ps/mm;742.5Mb/s data UI=1346.80ps. Er4.7 is an explicit homogeneous timing sensitivity, not a measured effective dielectric constant or upper bound on every discontinuity. CLK's percentage uses the data UI as a comparative scale; it is not a requirement on the forwarded74.25MHz clock period. Trace centerlines omit internal pad/package/connector/cable propagation and the3D via field/stubs. Equal two-via counts do not prove equal transition delay. Small trace-only mismatch supports feasibility, not complete skew/setup/hold closure; fast edge bandwidth is not limited to371.25MHz simply because that is data Nyquist.

## Cross-section method peer

SI's two-dimensional finite-volume Laplace calculation uses actual transverse GND-pour/GND-trace intersections at the midpoint of the longest P segment and the nearby same-layer N conductor. It assigns±.5V to the pair,0V to ground/far boundary, harmonic neighboring permittivity and sums conductor-face flux. Relative-permittivity conductances are dimensionless geometric ratios; multiplying flux by epsilon0 yields F/m. For this driven differential projection Cdiff=(Qp−Qn)/2 with1V differential. Repeating in vacuum givesC0. The stored formulas `Z≈1/(c√(Cdiff*C0))` and `delay≈√(Cdiff/C0)/c` have correct quasi-TEM units and are independently recomputed from every stored capacitance without rerunning the solver.

Representative5µm-grid values are TX0~107.5Ω,TX1~96.0Ω,TX2~104.4Ω,CLK~107.5Ω: encouraging near the intended100Ω scale. However10→5µm changes are1.49,10.23,10.54,1.50Ω.15.2µm copper and staircase edge/ground geometry remain only coarsely resolved. This is not a rigorous error bound or converged±15% impedance qualification. Do not report every centimetre of these routes as100Ω merely because one slice per pair is near100Ω.

The crucial limitations are explicit:
- Only GND pours and GND traces are retained; other nets are omitted, **not** silently made ground. Their real electromagnetic effects may change the result in either direction. Pads, vias, launches, periodic apertures and longitudinal changes are outside the2D section.
- Finite4mm×1.7mm calculation box has grounded boundaries; nominal layer depths/dielectrics and filled former-copper-cell permittivities are assumptions. No far-boundary or independent field convergence proof is supplied.
- Where geometry is asymmetric, the fixed±.5V projection is not necessarily an uncoupled differential eigenmode of the full multi-conductor capacitance/inductance matrices. Differential/common conversion is not determined here.
- The electrostatic model has no conductor/dielectric loss, frequency-dependent laminate dispersion, package/receiver loading or cable. It does not produce insertion loss, reflections versus frequency or an eye.
- Ground-pour centerline coverage is a geometric projection, not the fraction of return current or a continuity verdict. It excludes GND traces/pads/vias that also participate. Nearest GND-via distance is a useful location flag, not proof of a low-inductance complete return loop. Source-side distances~1.2–1.75mm deserve first-hardware attention; receiver-side~.43mm is not an automatic pass either.

All actual native source/Cu/firmware remain unchanged. Existing206/0/0 connectivity and CAM evidence are separate. The deliberately stopped long run is not presented as completed; this finite screen is the user's requested qualitative alternative, not an excuse to relabel it. Combined with the [MS108/default RGB565/rail feasibility review](../original-ms-fast-feasibility/README.md), basic nominal functionality is credible to try on a protected engineering prototype once the known factory/process items are accepted. The input contact/full600mA-each guarantee remains separately open; this signal screen neither worsens nor waives it.

The peer receipt pins all five consumed SI producer/result files and the native4f hash. It records only targeted geometry arithmetic and stored-capacitance formula sanity, with no new physical pass.

## Final bounded refinement readback — SI cd07101

The two already-completed2.5µm inner1 cases and one larger-box sensitivity were subsequently read, not re-solved. TX1 is94.6489Ω (5→2.5µm change1.3952Ω); TX2 is103.5899Ω (change.8414Ω). TX2's larger far-box5µm value104.8597Ω differs from its original104.4313Ω by.4284Ω. The stored capacitance formulas reproduce these values, assessment fields agree, and all six final producer/result/prose files match the SI packet bytes. Source refinement calls the same solver on the same two sections; the far-box case retains only the original±2mm ground intervals and is explicitly numerical boundary sensitivity, not a whole-native extended-metal model.

These bounded checks improve confidence that the sampled sections are near100Ω; they do not erase the listed physical/model limitations or establish a rigorous error bound. Final representative estimates: TX0/CLK~107.5Ω, TX1~94.6Ω, TX2~103.6Ω. **Moderate-confidence PCB-only “likely to work at720p60” is a reasonable qualitative verdict; no obvious routing fix is demonstrated.** Complete-chip/PCLK/sink/cable behavior, factory process and the separate source-current guarantee remain outside that verdict. No more accuracy cases are required for this requested qualitative screen.
