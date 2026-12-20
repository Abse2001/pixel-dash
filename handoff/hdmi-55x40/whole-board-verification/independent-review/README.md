# Independent whole-board control and SI setup peer

`review.py` replays scalar arithmetic and checks source/population/plan bindings only; it does not execute a numerical board-channel solve. `review.json` freezes the observed source hashes. No active output or other agent's file was changed.

Verified: 13 fitted pull-ups×3 load sensitivities=39 RC cases;16 physical strap bits×3=48 strap cases; total87. Actual265-reference population and206-net endpoints match the report. Physical pull polarities form0x4017. All saved RC crossing and strap settling/leakage arithmetic agrees independently. NXP UM10204 Rev7 Table11 gives1000ns Standard/300ns Fast rise maxima; equation7.1's0.8473RC is ln(7/3)RC. These comparisons are rise-only, not I2C/boot qualification. The actual DTS specifies hardwareI2C100kHz and HDMI i2c-gpio delay5us, approximately100kHz; bitbang delay is not a measured bus period. Declared cap/leak/R sensitivities are not guaranteed fitted bounds.

SI setup: expanded504-case index correctly removes phantom120-ohm receive terminations from all27 address/clock cases and retains those earlier numerical outputs as rejected. DDR voltage1.35V and selectedGPIO3.3 agree with actual software/population. StaticRTT120/60 data/DM/DQS scenarios do not model ODT transitions/training.

Necessary model correction identified and sent to SI/root: both DQS write plans inherit49.9-ohm data-drive nominal, while the independently decoded processor contract assigns clock/DQS43.912ohm. All12 expanded DQS-write corner/RTT combinations require correction or explicit generic-sensitivity relabeling; old results must not count as the compiled-nominal screen. No PCB/firmware defect follows.

Amplitude clarity: paired sources use +io.v and−io.v, so differential incremental step is2×io.v. Thus rawDDR2.7V/USB1.6V differential step amplitudes are linear-step normalizations, not literal physical swing assertions. A literal differential io.v contract would require half-amplitude per leg. Do not apply physical swing masks to the current doubled waveform or call it USB/DDR compliance. Scalar normalization controls are valid but do not validate field geometry.

Completion bookkeeping recommendation: process exit0/result-presence is insufficient final admission. Require matching case/native/population/model hashes and finite arrays/metrics, exclude all rejected model versions, and report electrical status separately from execution completion. I did not independently rerun channel numeric cases or claim they pass.

No native, software or fabrication changes were proposed by this review; all findings concern modeled cases and reporting.
