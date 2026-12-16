The short answer: the original MS7210 board's TMDS routing looks likely to work at 720p60 (742.5 Mb/s per data lane), with moderate confidence from this quick PCB-only screen. I found no obvious routing showstopper. This does not establish that the complete chip, pixel-clock interface, receiver and cable system works.

The screen uses the final native 4f2e744a board. All 57 TMDS trace/via records are exactly unchanged from the recovered 957df71c original. The existing numerical operator also has all eight signal conductors connected separately, a common ground and the intended sixteen 50-ohm engineering reference loads. Those loads define a fixture; they do not prove that the traces have 100-ohm impedance.

| Pair | P / N trace length, mm | Trace-only skew at Er=4.7, ps | Representative nominal Zdiff, ohm |
|---|---:|---:|---:|
| TX0 | 16.265 / 16.137 | 0.93 | 107.5 |
| TX1 | 15.904 / 15.469 | 3.14 | 94.6 |
| TX2 | 18.324 / 18.033 | 2.10 | 103.6 |
| CLK | 15.172 / 14.112 | 7.66 | 107.5 |

Each leg has two 0.15-mm-drill vias. The largest trace-only skew is 0.57% of the 1346.8-ps data unit interval. That is a useful scale comparison, not an imported HDMI pass limit. Representative propagation delay is approximately 108–126 ps including the vertical via travel, about 8–9% of one data UI. The clock lane itself carries 74.25 MHz; the data UI is used as a conservative common comparison scale. Package, connector and cable skew are excluded.

Impedance was screened with small two-dimensional electrostatic cross-sections at an actual long straight segment on each pair. The model includes nominal dielectric layers and actual GND pours/traces in those sections. It solves the fixed +0.5/-0.5 V charge projection and its vacuum counterpart, using Z=1/(c*sqrt(C*Cvac)). In asymmetric ground this projection is an approximation, not an exact mixed-mode eigenvalue. Foreign metal, pads, via launches and longitudinal geometry changes are omitted. No whole-board FDTD was run for this screen.

The 10-to-5 um grid change was about 1.5 ohm on the inner3 samples and 10.2–10.5 ohm on inner1. Two bounded inner1 refinements to 2.5 um changed the results another 1.40 ohm (TX1) and 0.84 ohm (TX2). A larger far box on TX2 changed its 5-um result by 0.43 ohm. These checks support a useful near-100-ohm estimate; they are not manufacturing-corner or whole-route certification. Er 3.8–4.7 is an engineering scenario for timing scale, not a guaranteed board-material tolerance.

Return paths deserve the most attention in a prototype check. Nearby receiver GND vias are approximately 0.44 mm from the signal vias; source-side nearest GND vias are 1.22–1.75 mm away. Ground-plane projection varies along the routes, and same-layer coplanar ground also contributes. Projection percentages or nearest-via distance alone neither prove nor disprove a usable return. This screen does not establish launch common-mode behavior or EMI.

The practical conclusion is favorable short routing, small pair skew and representative impedance near the intended value. Remaining uncertainty is mainly actual MS7210 output behavior, pixel-clock/input electrical conditions, manufactured stack/etch, launches, receiver/cable loading and a real display test. A prototype bring-up is the next decisive evidence; this screen is not an order instruction or a production-release approval.

The long TX2 FDTD capture was deliberately stopped through its verified supervisor on the user's request to use this faster qualitative approach. Its incomplete source pulse and partial response are preserved separately and are not an RF result. The historical accepted -44.76 dB value remains an energy residual; it is not HDMI insertion loss.

Reproduce with the pinned final native file available at the paths in the scripts, NumPy/SciPy/Shapely, and the preserved source files. Run screen.py, cross-section.py, refine-small.py, check-far-boundary.py, then summarize.py. No native file is modified. Results are in assessment.json; exact profiles and intervals are retained in the other JSON files.
