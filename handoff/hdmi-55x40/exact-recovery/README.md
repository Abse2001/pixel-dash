# Verified exact HDMI layout restoration

**Manufacturing HOLD.** The missing exact artwork has now been recovered from transfer commit `9a0770dafd6e6566cef6ca981601199b2ca7990f`. The transfer's old BSP-open statement is superseded by the preserved fresh102-check software build. Physical/vendor/HDMI release gates remain open.

The18parts concatenate to the exact5,059,617-byte compressed engineering delta SHA-256 `905ce8281af90c8b2f510eda5e6ef28961120197d4a6c3c56dcbfb783fbb0825`. The existing documented delta replay command completed successfully with archived118 input, producing50,290,609 native bytes/13,387records SHA-256 `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`. See restoration-receipt.json and per-part provenance. The delta is now retained beside the118base and replay utility, so the parent README command works; raw50MBnative and duplicated18parts are omitted.

The GitHub root index.circuit.json/index.tsx remain the older prototype source. The restored native is the exact editable current artwork represented by the digest-bound delta; router/production sources have not been silently backported or published. Reconstruct in an isolated directory before using current geometry. No reconstruction candidate has been substituted.

## Fresh native evidence

The actual `check-rendered-connectivity.py` entry point initially failed against stale archived plan labels. Its report is retained as `checks/exact-native-connectivity-summary.json`:206nets, two PCLK splits and45contacts, many involving newly added termination pads classified NC. This is not a valid current-board verdict.

`tools/bind-native-plan.py` binds pad net intent through the native authored source-port/connectivity keys and source-trace-to-explicit-net labels, requiring unique names. It changes no copper. It corrects the old U_HDMI.pin51 label from LCD_PCLK to LCD_PCLK_HDMI and adds22component label cohorts missing from the archived planner. Re-running the same independent native entry point with this audited source-bound input passes **206nets, zero disconnected nets, zero shorts**. The compact report keeps all net group/pad topology and a hash of the full repetitive output. Source-bound plan gzip and binding receipt are included; its label-only added part entries are not a general production planner replacement.

The exact0.150mm drill/0.200mm foreign-copper audit is explicitly scoped. The historical rule class (all foreign traces, inner-layer pours and inner-layer via lands) has **zero findings** within1nm numerical tolerance; category minima are0.200mm. A broader universal0.200mm-to-any-copper diagnostic reports279union witnesses/297overlapping primitive witnesses, in outer pads/pours, minimum0.151885mm to bottom GPIO_IO pour at via717. Those broader findings are not the same rule scope and are not waived or labeled manufacturing failure without applicable rules. See coordinator/DRILL-RULE-SCOPE.md. Actual minimum via drill is0.150mm and minimum wall-to-wall gap0.250mm. These checks do not certify every track/pad spacing or physical process tolerance.

The unmodified legacy `check.ts` was also invoked and blocked on missing `plan-items.json`. It additionally hardcodes0.100mm drill assumptions. Its missing staged planner input and outdated rules prevent a fresh full-native-DRC pass claim. We retain the failure, not a fabricated passing receipt. CAM/fitted replay status is recorded separately as results complete.

## Reproduce isolated checks

Create a detached checkout of `c8edf136383307b5fb1596738d81954052995a6a` at WORK/project; create WORK/restored and WORK/checks. Replay the retained delta to WORK/restored/layout-zero-clearance.circuit.json.gz, then decompress without changing bytes. Run `python tools/bind-native-plan.py --work-root WORK`. Invoke the repository `check-rendered-connectivity.py` with `FEASIBILITY_CIRCUIT` pointing to native JSON and `EXACT_REPORT` to a new path; use Shapely2.1.2. The two drill auditors accept `--work-root WORK` and preserve category scopes. Do not treat stale planner files or full historical reports as current checks.

`tools/export-exact.mjs` uses circuit-json-to-gerber0.0.125 and the manufacturing-only TP/DNP filter and copper ordering from the repository's export.ts. It does not bypass or claim the complete exporter freeze/qualification gates. Its plan/voltage/input paths are explicit. The package lock is retained compressed to pin the installed build context.
