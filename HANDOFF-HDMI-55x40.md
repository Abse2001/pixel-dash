# Handoff: HDMI (MS7210) inside the 55 x 40 CM4 outline

Branch `am3354-cm4-hdmi-55x40`. **Not order-ready**: routing is repaired but the check pipeline has not been run on it.

## Goal and constraints

- Route the MS7210 HDMI transmitter inside the CM4 board shape (55 x 40). Nothing may stick out; the tab layout was
  rejected. Release 0.9.1 (branch `am3354-cm4-drop-in`) is the same board without HDMI.
- No relaxed rules or checks to make routing pass. All parts from JLCPCB. 0 ohm jumpers are allowed if DDR checks pass.
- Measured DDR rule: new traces >= 0.5 mm from DDR copper on their layer, new vias >= 0.3 mm on all layers, >= 0.2 mm
  from DDR bypass cap lands; DDR pours unchanged.
- Do not publish to tscircuit without asking; no PRs without asking.

## Where things are

Everything lives in `source/pipeline/module/hdmi/` (run all tools from that directory).

| File | What it is |
|---|---|
| `copper.json` = `wip/copper_seq3.json` | **Current best copper** (identical files). |
| `wip/copper_zero.json` | Router output before pour-split repair: 0 geometric conflicts, 12 nets split by the pour cut-back. |
| `wip/copper_lc.json` | Intermediate: copper_zero plus the repairs that did not need inner2. |
| `route.py` | Tasks and pinned escapes (`POCKET`) the copper was routed with. |
| `negotiate.py`, `verify.py`, `repair.py`, `carve.py`, `apply.py` | Router, split/spacing check, repair-task writer, pour cut-back, write-back. |
| `tools/` | Probes and repair tools, see `tools/README.md`. |

## State of `wip/copper_seq3.json`

- Every net that the pour cut-back had split is joined again (repair tool reported no failures): CM4_1V8, CPU_PORZ,
  GND, GPIO_1V8, GPIO_IO, PI_LED_NPWR, SYSBOOT8/9/11, VDD_1V8, VDD_3V3.
- Fast probes pass: no overlaps between new nets, 0 new-vs-published spacing violations, 0 DDR rule-3 violations,
  VDDS_DDR plane on inner2 not split.
- **Not confirmed:** `verify.py` (full split check, 10+ min) was interrupted and must be rerun. Repair traces cut new
  slots into pours, so new splits are possible; VIN_5V showed 4 pieces in an earlier verify and was not re-checked.

## Next steps

1. `python3 verify.py` -> must print `splits 0 spacing violations 0`.
   If nets are split: `XCACHE=<dir> USE=0,1,2,3,4,5 DEPTH=3 POWERRIP=GPIO_IO python3 -u tools/exact-repair.py
   copper.json out.json NET,...`, then probes, then verify again. Run repairs **one process, sequentially**:
   parallel runs produced links that collided when merged (PI_LED_NPWR every time).
2. `apply.py`, build, then the full pipeline: check.ts, DDR measured/freeze, carrier + outline, courtyard,
   SI (LCD bus, TMDS, DDR), IR drop for all combinations, exports/audits, HDMI gate, tsci checks.
3. Restore the HDMI BSP (git history), package, commit, push. Ask before publishing.

## Things to judge in the checks

- Long thin repair links: CM4_1V8 to U_CM4_PG1.pin5 (power-good sense input) is about 41 mm at 0.1 mm;
  GPIO_IO links up to about 10 mm at 0.2 mm; VDD_1V8 5.9 mm and VDD_3V3 4.6 mm at 0.2 mm. IR drop decides.
- Short links on inner2 (the supply-plane layer) slot VDD_3V3 / VDDS_DDR fill without splitting it: SYSBOOT9,
  CPU_PORZ (4 mm), GPIO_1V8 (5.6 mm), GND, CM4_1V8 (2.9 mm). DDR freeze and SI decide.
- LCD_DE, LCD_HSYNC, HDMI_I2C_SCL and SYSBOOT9 were locally re-routed during repair: recheck LCD bus timing/length.

## What was tried and dropped

- New south-west ball-corner escapes (pk11/pk12): clashed with about a dozen existing routes; old escapes restored.
- Whole-net rip-up and re-route in the repair tool: never succeeded; local rip-up (cut a few mm, re-join) does.
- Banning all inner2 plane crossings: CPU_PORZ, GPIO_1V8, PI_LED_NPWR, CM4_1V8 and one GND piece cannot be joined then.
  Published connections of SYSBOOT9 and CPU_PORZ are inner2 strips, so inner2 is needed.

## Other open items (not HDMI routing)

- Out-of-stock part swaps are committed here (7ea274c); rail-drop check must be rerun in the pipeline, BOM re-exported.
- Branch `am3354-cm4-tsx-schematic`: TSX entry + schematic sheets; 104 courtyard errors still fail tsci-checks.sh.
- VIN_5V bottom loop removal on the release; 230 floating pour islands on the release (may need sign-off).
