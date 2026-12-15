# Saved HDMI signal-integrity continuation

Manufacturing hold. This audit targets sealed evidence at baseline `8f68e73f381c631ee3cd705da96f59867f87c9e4`, not a new solver run or a mounted measurement. Replay with `python3 handoff/hdmi-55x40/continuation/audit-saved-si.py`; its JSON output is saved beside it.

The archive audit verifies all 50 native manifest entries, the native archive checksum, the nested pilot archive checksum and all 12 pilot raw captures. It also verifies the controlled TX1/TX2 terminal hashes. No raw dump is duplicated in this continuation.

The saved TX2 separate-feed pilot independently corroborates the prior report: its last solver entry is step 14,256, −44.76 dB, at the planned 0.337167 ns endpoint. The receipt reports exit 0 and cap reached. This misses −50 dB by 5.24 dB. It is distinct from the earlier mesh-aligned separate-source full-channel run that reported −50.24 dB at 23,760 steps. Neither is calibrated full-path HDMI acceptance.

The pilot is bound by its plan to native layout SHA-256 `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`, parent deck `ade4760f2b85a8c75e9a9f3752ad6e2724ae670b71c6818c5dab1f6385554be7`, pilot deck `95445546e28db6b3700d3d46ee48546041bba3d43641839528718921d206985d`. This audit verifies archived receipt consistency; exact deck bytes are absent from these sealed archives and have not been regenerated here.

The 28-sample pilot port-1 voltage ends at 86.85% of its own captured peak; port-1 current ends at 87.62%. Port-2 voltage ends at 2.07%. These are raw terminal values, with no modal de-embedding. They establish that the receiver-side waveform was still substantial at the pilot cap. Source-gap voltage ends at 0.000269% of its captured peak. A decayed local source and a scalar residual cannot establish receiver settling.

Native E and H records differ by half a solver step (~11.8254 fs). The archive retains the native timestamps; align them before signed power or wave decomposition. The source H contours have different realized index support, and their peaks differ considerably. They are not interchangeable accepted-source currents. The saved reference manifest calls for signed source validation, three native standards plus an independent holdout, and characterized thru/second length for transmission. Those native measured standard datasets are absent from this recovered set. Do not invent standards or infer source power from H alone.

The structured `zero-clearance-engineering-checks.json` contains early `marchingSteps: 0`, unverified coefficients and an “active” boundary-control status. These are historical preparation states, not current runtime status. Later main handoff text records completed continuity, foil-elevation correction, and convergence runs. The additional sealed pilot receipt/log establish the still later short pilot result above. Preserve these provenance layers rather than silently treating early JSON flags or historical “running” prose as live jobs.

## Lane status and reproducibility blockers

| Lane | Recovered material | Remaining evidence |
| --- | --- | --- |
| TX0 | Original and snapped solver logs, partial receive current/voltage captures, baseline preparation receipts | Exact final deck, full terminal capture, calibrated incident/receive waves, converged receiver settling and boundary/return comparison |
| TX1 | Controlled four-terminal raw capture and receipt, capture scripts and source readback | Disk-aborted at 30,408 steps, last residual −8.47 dB; no convergence or qualified transfer |
| TX2 | Original/corrected/separate-source terminal captures, controlled run, source-local separate-feed pilot and reference plan | Pilot receiver settling, signed source normalization, actual calibration standards/holdout/thru, return and boundary sensitivity, full-path acceptance |
| CLK | Original and snapped solver logs and baseline contact evidence | Full terminal capture, calibrated waves, complete settling and converged return/boundary evidence |

Historical helpers reference `/workspace/scratch/rail64-independent`, native operator files and `/workspace/hdmi-em-tools/root/usr/bin/openEMS`. Those paths and the solver binary are absent in this fresh worker. No `.xml` deck was found in the recovered archives. `tx2_calibrate_separate.py` reads unavailable old-workspace receipts before handling even supplied measurements. Restoring geometry alone does not make this solver entry point replayable. Recover exact deck/operator/tool dependencies or reconstruct with explicit byte/hash comparison before launching a pinned run.

For a future run, use one coordinator-controlled solver slot, preserve raw terminal traces and metadata before large fields, set a bounded iteration cap, reserve disk headroom, and checkpoint outputs at each completed run. Do not describe a restarted solve as resuming native field state unless an actual solver checkpoint is recovered. Compare crop/PML changes at matched physical times with identical source, mesh interior and signed port normalization. Final qualification also needs receiver/loading and the actual mounted return network; ideal continuous-plane impedance screens do not supply these.

Run `python3 handoff/hdmi-55x40/continuation/preflight-si-run.py --archive-pilot` to verify the sealed pilot cap/hash contract. Live preflight requires explicit exact deck hash, native binary, cap and a new output directory, checks the native residual criterion, requires at least 1 GiB reserve and rejects another openEMS process. It never launches a solver; the coordinator must stage the verified decompressed XML and actively monitor disk during execution. Missing live paths fail closed (checked). The archive contract passes; it explicitly reports solver replay unavailable. This preflight does not replace geometry/fixture binding or manufacture physical evidence.

## Additional saved-pilot reduction

`python3 handoff/hdmi-55x40/continuation/reduce-pilot-settling.py` (NumPy 2.x) verifies the nested raw hashes and reduces native E/H timestamps on their common support, with linear interpolation and trapezoid quadrature. `pilot-settling-reduction.json` preserves every reported metric. The passive `-H` current convention gives 1.19% RMS mismatch against V/100 at port 1 and 2.62% at port 2; these are resistor consistency checks, not independent source/incident calibration. Ignoring the ~11.8254 fs native H offset increases them to 1.24% and 2.65%, respectively.

At port 1, the final 20% of the pilot's time support contains 80.71% of the captured V²/100 dissipation proxy. The captured waveform is strongly weighted toward its ending interval, supporting the need for a longer receiver capture. At 0.7425 GHz, the port-1 voltage integral differs from the full captured-window result by 58.94% when stopped at 80% of the window, and 12.43% at 90%. These compare truncations of the same incomplete waveform; they do not bound its eventual transform or represent transmission loss. Port 2's final-20% proxy fraction is only 0.137%, so near-terminal decay cannot stand in for far-terminal settling.

The same-side nested source H contours disagree by 12.98% normalized RMS on the low side and 64.53% on the high side, relative to each side's outer contour. Interpolation cannot remove this difference because both contours share the same native timestamps. Recover the actual field support and an independent signed source/displacement-current accounting before interpreting either as accepted feed current. No source power is inferred by this reduction.
