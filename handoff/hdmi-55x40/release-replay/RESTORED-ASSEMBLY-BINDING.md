# Exact restored board and fitted assembly binding

The restored native SHA-256 `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8` now reproduces both archived fitted assembly hashes exactly:

| Variant | Native assembly SHA-256 |
| --- | --- |
| 1.8 V | `850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33` |
| 3.3 V | `5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e` |

Run `python3 replay-restored-assemblies.py /absolute/path/layout-zero-clearance.circuit.json.gz /absolute/output/path`. The wrapper first requires the exact restored digest; its scoped in-memory allowlist extension changes no project generator file. It then requires each archived expected result digest. The original three downstream PCLK trace records remain unchanged by identity and content; the fitted network adds branch traces. A provisional overbroad comparison initially included these new branches and was corrected to compare the original trace IDs. `restored-assembly-binding.json` records recipes, capacitor values, the fitted clamp and actual receiver pin 51 metadata.

The fitted 1.8 V regulator remains **TLV75518PDRVR** in both outputs. The separate TPS7A2618DRVR trial is not adopted. Its pin-5 grounding, footprint and mounted thermal/transient checks remain a separate candidate qualification effort. The archived thermal estimate retains negative 4.14 C junction margin at 85 C ambient; successful assembly regeneration cannot close this gate.

The recovered sensitivity archive's `final-regulator-headroom.json` references a different circuit hash (`4a222aa7...`) for its TLV75518 cases, rather than either exact assembled hash above. Those load-ramp sensitivities are historical model evidence and must not be presented as a fresh exact-board DC or transient replay. Its zero-incremental-current, capacitance/ESR/ESL and ramp assumptions remain model assumptions.

`restored-board-bsp-binding.json` verifies every BSP source hash against the already completed 102-check image receipt. The restored source graph declares V8 as HDMI I2C SDA, V7 as SCL and V17 as transmitter reset. Receiver pin 51 connects to pin 2 of R_LCD_PCLK_SRC. These are source-graph checks; exact copper connectivity is verified separately by the recovery workstream. A redundant full build is unnecessary because software inputs are identical.

The old plan.json pad map is stale for this native cohort. The recovery workstream initially observed PCLK splits and NC-pad short contacts with that plan, then recovered the authored source mapping and reported a passing 206-net native continuity replay. Fitted and DC checks must use a staged plan bound to each fitted circuit, not stale baseline maps or an unrelated prior assembly receipt. This workstream has not run a new DC, receiver waveform or thermal simulation against the restored assemblies at this checkpoint.

Guaranteed MS7210 receiver limits, actual mounted pin-51 waveform/timing, instrument loading, correlated DVDD, powered/unpowered clamps, thermal measurements, hardware boot and DDR PHY calibration remain unavailable. Manufacturing HOLD remains.
