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

The old plan.json pad map is stale for this native cohort. The recovery workstream initially observed PCLK splits and NC-pad short contacts with that plan, then recovered the authored source mapping. This workstream projected the fitted source labels into staged plans, retained the old part codes and added the four fitted clock-network parts with their native MPNs. Both fitted assemblies pass actual rendered-metal connectivity with 206 nets, zero disconnected nets and zero short contacts. `restored-fitted-native-connectivity-summary.json` binds the plan/input and full local report hashes.

## Scoped DC replay

Actual scoped DC solves at 85 C and 0.025 mm raster pitch now pass the modeled bounds for VDD_3V3 and GPIO_IO in both assemblies, plus loaded GPIO_1V8 in the 1.8 V assembly. GPIO_1V8 is unloaded and skipped in the 3.3 V assembly. The carrier setting is recorded per case; these selected rails do not test the changed carrier's VIN/system feed loading. They are **not full-board DC passes**.

| Fitted variant | VDD_3V3 current | GPIO_IO low DC | GPIO_IO minimum allowed | GPIO_IO current |
| --- | --- | --- | --- | --- |
| 1.8 V | 392.173 mA | 1.733648 V | 1.710 V | 262.044 mA |
| 3.3 V | 394.743 mA | 3.139155 V | 3.135 V | 264.614 mA |

The 3.3 V GPIO modeled low margin is only 4.155 mV; VDD_3V3 load headroom against the model's 400 mA scale is 5.257 mA. These static screens do not establish transient or thermal margin. The CPU bank loads, transmitter current maxima, grounded-receiver termination bound and additional 6 mA driver allowance are unchanged solver assumptions.

The original DC staging attempt stopped before solving on stale signal via label V_HDMI_32. For this limited rail scope, 736 plan via labels outside the selected rails were excluded; all 67 selected-rail labels remain and map uniquely under the solver's existing distance/ambiguity assertions. All 1,027 actual native vias, barrels, copper and loads remain physically modeled. `scoped-via-binding.json.gz` records every excluded name/net and selected label's exact native coordinate; the sourcebound plans are archived compressed. Native connectivity was replayed after updating the plan hashes. No stale retained-land ledger was substituted.

`scoped-dc/` preserves each actual output, resource receipt and log. Runs use one solver thread, an 8 GiB address-space cap and a 3 GiB free-disk guard. Initial missing scipy and cm4/io-domains.json dependencies were resolved by isolated package installation and copying the tracked static domain file. The highest successful observed RSS is recorded per case (about 2.1 GiB). Use `run-scoped-dc.py` with a stage containing the archived plan, generated assembly, matching native receipt and repository solver dependencies to repeat the invocation. This does not run receiver waveform or thermal qualification.

Both carrier settings were actually run; the selected rail results agree because carrier-feed effects lie outside this scope. The native sourcebound plans archived here are the exact electrical-check inputs. Separate `*-cam-sourcebound-plan.json.gz` files add population metadata only when native `manufacturer_part_number == DNP` and `pcb_component.do_not_place == true` both agree. This covers the inactive GPIO selector and the 1.8 V variant's clamp. `fitted-dnp-binding.json` also flags inherited C_CM4_EN1V8 (`MPN=DNP` but `do_not_place=false`) for population review; that disagreement was left unchanged. The electrical plan and receipt hashes were not rewritten after the DC runs.

## Subsequent full static suite

The earlier limited rail scope has now been extended: all four full static power cases pass the repository solver with `RAILS` unset. See `full-dc/README.md`, `full-dc/full-static-summary.json` and the per-case reports for the actual 18-rail (1.8 V assembly) and 17-rail (3.3 V assembly) results, inputs and resource receipts. All former scoped rail result dictionaries match exactly. Full-suite stages restore 263 power/source/load/feedback via labels and exclude only 540 unused signal/ground labels; all native geometry remains intact. This closes the fresh modeled static suite replay gap, while mounted thermal/transient, receiver and boot gates remain open.

Guaranteed MS7210 receiver limits, actual mounted pin-51 waveform/timing, instrument loading, correlated DVDD, powered/unpowered clamps, thermal measurements, hardware boot and DDR PHY calibration remain unavailable. Manufacturing HOLD remains.
