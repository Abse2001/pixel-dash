# HDMI 55 × 40 mm engineering handoff

The board remains on hold for ordering. Read HANDOFF-HDMI-55x40.md first. This supplement records verified local work from the engineering workspace, which went offline before its layout and raw evidence could be committed. The results below apply to local artifacts, and the published branch needs an exact artifact match before inheriting them.

## Verified progress

- The 55 × 40 mm CM4 layout retained the connector and mounting-hole locations. All 206 nets passed connectivity. Native and Gerber geometry checks passed, including 0.150 mm minimum drill. J1/J2 paste coverage was 80.10%. Exact native circuit SHA-256: `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`.
- DDR SI passed on JLC06101H-3313 and the reference was rebaselined. Verify the evidence against the recovered layout before releasing.
- The downstream LCD_PCLK_HDMI route was preserved. Fitted termination values were 51/412/487 Ω at 1.8 V and 52.3/750/511 Ω at 3.3 V. The available MS7210 data omit the guaranteed pin 51 thresholds and clamp limits needed for fitted electrical sign-off.
- The fitted TLV75518PDRVR thermal screen estimated 129.14 °C at 85 °C ambient against a 125 °C limit. A TPS7A2618DRVR trial estimated 117.15 °C and passed scoped DC and geometry checks. It remains a candidate pending mounted thermal and load-transient validation.
- All four TMDS pairs passed native openEMS conductor continuity after aligning zero-thickness foil elevations exactly to the existing mesh planes. TX0 already used matching values. This was a simulation-only correction. The corrected TX2 separate-source run reached −50.24 dB solver residual. Its raw far/near peak voltage ratio rose from 0.000231 to 0.862. That ratio is diagnostic because the radiative drive has no calibrated incident differential wave.
- The compact collocated-source current-balance check closed to 0.94% RMS. A native 100 Ω reference measured about 99.8 Ω at two stations and 49.63 ps propagation delay versus 50.03 ps expected. The verified-source full-route waveform runs were active at disconnect. Their completion and calibrated transmission remain unverified.

## Recovery

Restore access to the original workspace and check for saved terminal receipts before relaunching simulations. The exact engineering layout delta was staged at `handoff/hdmi-55x40/layout-zero-clearance.engineering-delta.json.gz` (SHA-256 `905ce8281af90c8b2f510eda5e6ef28961120197d4a6c3c56dcbfb783fbb0825`), with a local extended handoff and `zero-clearance-engineering-checks.json`. Verify the recovered layout digest before applying the fabrication or DDR results.

The waveform runs and analysis were under `/workspace/scratch/rail64-independent`. Look in `precision-final-{tx0,tx1,tx2,clk}-discrete-bounded-diagnostic-snapped-foil` for `diagnostic-receipt.json` and terminal traces. TX2 preliminary wave processing was queued through `analyze_tx2_collocated_waves.py`. Inspect the native source readback and the matched-line reference before treating the preliminary ratios as S-parameters. If the unavailable executor lost a capture, use the verified deck reconstruction and foil-alignment recipes rather than older uncorrected solver inputs. Preserve the routing and CM4 mechanical envelope.

Release still requires calibrated HDMI transmission, fitted MS7210 pixel-clock validation at both supply voltages, and mounted 1.8 V regulator thermal and transient validation.
