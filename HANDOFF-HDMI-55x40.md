# Handoff: HDMI (MS7210) inside the 55 x 40 CM4 outline

Branch `am3354-cm4-hdmi-55x40`. **Manufacturing hold.** The rotated candidate passes the measured freeze. Routing connectivity and TMDS signal integrity still block release.

## Current candidate

- The local `hdmi-55x40-rotated-experiment` branch at `d197680` contains the rotated transmitter, relocated bypass capacitors and raw routing checkpoint `source/pipeline/module/hdmi/wip/rotated-decoupling-reset-candidate.json`. The published root layout is the pre-HDMI routing base.
- HDMI reset moved to AM3354 ball L15 (GPIO2_20). The reconnected checkpoint passed the measured DDR and protected-copper freeze at 0.518 mm trace, 0.316 mm via and 0.211 mm bypass-land clearance. It has zero spacing violations and 30 split nets in the fast copper model, including power, DDC and SYSBOOT.
- The clearance trial using the relocated capacitor placement passed native outline, mounting, connector, spacing and short checks. Every capacitor supply pad is within 1.23 mm of its supply via. All 117 native courtyard markers passed the maximum-body review at 0.125 mm minimum gap. The experimental release tools bind that review to the exact component pairs and circuit hash.
- The latest native checkpoint is `source/pipeline/module/hdmi/wip/rotated-ground-neck-candidate.json` on the experimental branch. It reconnects VDD_1V8 and a point-touching bottom GND strip, and corrects six via-wall gaps. Native and independent exact geometry both report 158 of 187 nets connected, 29 split nets and zero shorts. All other native board checks pass. The 117 reviewed body pairs still pass. The measured freeze passed on this checkpoint. Continue repairs serially.
- Experimental commit `ae38f9b` adds the SYSBOOT12 connection and partial repairs on four display nets. Both the copper model and exact rendered geometry report 28 split nets and zero shorts. The native drill-wall check flagged one 0.19990 mm gap at SYSBOOT12 beside the TX2_P via. The corrected candidate at `c7cb471` passed the native via-wall clearance check. Its native and exact checks still report 28 split nets and zero shorts. Experimental commit `8e89a3b` joins the DDC SCL connector, ESD diode and pull-up on the bottom, with no spacing violations in the copper model. The transmitter leg still requires a route.
- Experimental commit `4698438` adds the HDMI SDA transmitter-to-ESD leg, the hot-plug connector tie and host-side I²C connections. The copper model reports 27 split nets and zero spacing violations. Experimental commit `e1e5bff` removes the detached legacy host clock trace, leaving both host I²C nets connected in the copper model. It reports 26 split nets and zero spacing violations. The exact native render of the preceding DDC and I²C checkpoint confirmed 27 split nets with zero shorts, and found one 0.19990 mm via-wall gap beside the new HDMI SDA trace.
- Experimental commit `00168b3` raises the SDA clearance in the geometry model and adds a complete HDMI SCL route using top and bottom copper. The native and exact rendered checks confirm 162 of 187 nets connected, 25 split nets and zero shorts. Via-wall clearance and all other native checks pass. Experimental commit `19b41da` joins the SDA transmitter, diode and J2 pad and restores the C_HDMI_P8 ground with a 0.20 mm inner3 tie. Native and exact checks confirm 25 split nets and zero shorts, with the SDA pull-up still open at this checkpoint. All other native checks pass.
- Experimental commit `1c75857` moves the SDA pull-up to `(-10.8, -12.15)` and connects it with a 0.33 mm trace. The native and exact checks confirm 24 split nets and zero shorts, with all other native board checks passing. All 117 reviewed courtyard pairs still pass at a 0.125 mm minimum body gap.
- Experimental commit `3275c85` connects VDD_3V3 with a 0.20 mm route and restores the ground isolated by its pour cut-back. Commit `855bd59` adds the compatible GPIO_IO repairs, reducing that net from seven pieces to four. The combined copper model reports 23 split nets and zero spacing violations. Native and exact geometry confirm 164 of 187 nets connected and zero shorts. The native check found two sub-0.20 mm via-wall gaps on the new GPIO_IO copper beside the reset via. Experimental commit `6130e6e` fixes both via-wall gaps. The native and exact checks confirm 23 split nets and zero shorts, and all other native checks pass. Indexed pour replay produced byte-identical plan, pour and pad model files for the SDA pull-up checkpoint. Indexed copper verification also produced an identical report for the combined power candidate.
- The HSYNC trial in experimental commit `73a9c07` passed the copper connectivity model but violated the measured DDR bypass limit. It reached 0.135 mm at C_HS_CPU_U8.pin1 against a 0.20 mm minimum. The trial remains outside the native checkpoint. A revised routing search includes the exact bypass land polygons. The separate SYSBOOT0 and three-stitch candidate reports 22 split nets and zero modeled spacing violations. Experimental commit `01d346a` applies the corrected HSYNC route with its unused legacy branches removed and includes SYSBOOT0. The copper model reports 21 split nets and zero spacing violations. The measured DDR freeze and native render pass. The native and exact checks confirm 166 of 187 nets connected, 21 split nets and zero shorts. All other native checks pass.
- The exact repair tool now uses the planner bypass polygons for clearance masks, including the existing moved lands. It no longer relies solely on the smaller rendered pad geometry for that guard. A bounded LCD_PCLK smoke run exercised the guard and produced a normal no-route result.
- On `01d346a`, measured copper clearance is 0.507 mm for new traces and pours, 0.316 mm for vias and 0.211 mm at DDR bypass lands. The current LCD slow-slew model reports zero cases over its limits, with 19% worst over/undershoot and 297 ps estimated skew. Electrical closure remains dependent on finished LCD routes and a multilayer TMDS transition model.
- Experimental commit `1788b86` joins LCD_PCLK from the AM3354 ball to the existing intermediate copper. The native render still has 21 split nets and zero shorts, with the clock reduced from three pieces to two. The transmitter leg is open. Commit `61607c4` joins the HDMI SCL pull-up to VIN_5V and restores the CEC pull-up’s VDD_3V3 feed. The native and exact checks confirm VIN_5V reduced from five pieces to four, VDD_3V3 connected, 21 split nets total and zero shorts. All other native checks pass.
- The REXT via can fit in the transmitter pad after moving C_HDMI_P19 and removing two adjustable ground traces. The relocation trial has a 1.00 mm VDD_3V3 route to the cap, but leaves two bypass ground pads isolated and the REXT resistor open. The trial remains outside the native checkpoint.
- The HDMI DC model now includes MS7210 table 9.2 maximum currents at 1080p60, including 64.48 mA on the transmitter’s 1.2 V domains, 7.85 mA on its 3.3 V domains and the selected I/O current. It includes the pull-up sinks and a 1 mA TLV755P ground-current allowance. Load pins and regulator source were checked against both board configurations. DC solving remains gated on complete exact connectivity. [MS7210 datasheet](https://datasheet.lcsc.com/datasheet/pdf/e4439f1d9c6dbcdd582eb2467d0e45cf.pdf?productCode=C2914249) · [TLV755P datasheet](https://www.ti.com/lit/ds/symlink/tlv755p.pdf)
- MS7210 figure 3 shows a Schottky diode in series with the 27 kΩ CEC pull-up and separate 90 Ω at 100 MHz ferrite beads on AVDD33 and AVDD12. The current draft has the 27 kΩ pull-up directly to VDD_3V3 and shares the analog and digital rails. CEC power-off leakage and analog supply noise need qualification against the application circuit. The datasheet gives 1.08–1.32 V for both 1.2 V domains, 2.97–3.63 V for the 3.3 V domains and 1.7–1.9 V for DVDD at 1.8 V. [MS7210 datasheet, table 9.2 and figure 3](https://datasheet.lcsc.com/datasheet/pdf/e4439f1d9c6dbcdd582eb2467d0e45cf.pdf?productCode=C2914249)
- Both clearance-checked SDA pull-up relocations still trap the 5 V pad. A CM4_1V8 sense trial joined the functional pads but disconnected PI_NLED_ACTIVITY, SCL0 and SD_PWR_ON after the pour cut-back, even with CPU_PORZ, SYSBOOT9 and VDD_3V3 restored. A VIN_5V fragment tie also split GND and PMIC_LDO2. Those trial routes stay outside the accepted layout. Current searches preserve the affected pours and test LCD_DE against the existing intermediate copper.
- Experimental commit `3079d5a` joins the MS7210 LCD_DE pad to intermediate copper. The copper model reduces LCD_DE from four pieces to three and reports zero spacing violations. The native and exact checks confirm the three LCD_DE pieces, 21 split nets total and zero shorts. The AM3354 leg is still open. All other native checks pass. The DDR write guard now checks the pending candidate before installing it. A valid plan installed successfully, and a test plan missing a frozen DDR via was rejected with the original file preserved.
- Replay isolates a TMDS reference regression to the partial LCD_DE route in `3079d5a`. Inner2 VDDS_DDR projected coverage falls from 91.5–92.8% to 78.8–81.9% on TX1 and from 92.3–93.5% to 72.9–82.8% on TX2. Use `61607c4` as the preferred native checkpoint while routing around the reference corridor. The 5 V pull-up and CEC feed repairs did not change those projections.
- Replay of `61607c4` reproduced the same circuit hash, plan, routes, pours and exact connectivity. Experimental commit `5f75cec` removes 20 isolated generated traces and six isolated vias. No locked copper or component terminal was removed. The copper model still reports 21 split nets and zero spacing violations, with fewer disconnected pieces on CM4_1V8, LCD_DE, SYSBOOT3–5 and VIN_5V. Native and exact connectivity checks confirm 166 of 187 nets connected and zero shorts. The measured DDR freeze and all other native board checks pass. The 117 reviewed courtyard pairs still have a 0.125 mm minimum body gap. Projected inner2 reference coverage stays identical on all TMDS lanes, and inner4 GND coverage improves slightly on TX1. Use this cleanup as the next routing base.
- The cleaned candidate still has no LCD_PCLK route in the full-board grid search. Its nearest inner1 crossing spans the TX0 and TX2 copper corridors. The closest bottom-layer regions are 4.07 mm apart and cross adjustable SYSBOOT4, HDMI reset, ground, 1.2 V and HDMI SDA routes. A scratch rip-up tests this bottom corridor with those six traces removed. Any usable clock route must also restore those nets and pass the full native and SI checks. The LCD_DE reachability probe finds a 0.28 mm gap only near the far west board edge at the closest bottom-layer approach. That result identifies a geometric boundary and provides no timing evidence.
- JLCPCB’s public impedance page shows a 1.0 mm thickness control, but the published six-layer stackup tables in its returned HTML only list the 1.6 mm JLC06161H family. Confirm a controlled-impedance six-layer 1.0 mm stackup and its dimensions with the supplier before qualifying TMDS for fabrication. [JLCPCB impedance calculator](https://jlcpcb.com/impedance)
- The rendered TMDS vias at J2 all have a ground barrel within 0.626 mm of their pair midpoint. At the transmitter the nearest barrel is 2.439 mm from CLK, 2.465 mm from TX0, 1.894 mm from TX1 and 0.806 mm from TX2. The new ground barrels lie 1.638 mm from CLK, 1.077 mm from TX0 and 1.150 mm from TX2. TX2 already had a nearer barrel on its opposite side. The launch geometry and actual reference copper still need electrical validation.
- In the cut-back pours, the inner2 VDDS_DDR plane covers 92–94% of the TX0/TX2 inner1 centreline lengths and 91–93% of the TX1 inner3 centrelines. The adjacent inner4 GND pour covers 64–74% of TX1. CLK on inner4 has no continuous adjacent reference plane, and its maximum sampled centreline distance to coplanar GND is 0.423 mm. The clock’s typical outside coplanar gap is 0.13 mm, with a 0.825 mm uninterrupted span above 0.25 mm on the N leg. For a 0.125 mm pair gap, ideal cross-section estimates are 104.9–109.9 ohms at a 0.13 mm ground gap and 113.0–118.6 ohms at a 0.30 mm ground gap. These estimates omit the actual transitions and discontinuities.
- The L15 BSP SD image passed 100 static build checks, including the GPIO2_20 reset mapping in the compiled DTB. The compressed image passed its integrity check. Local outputs are under `/workspace/hdmi-bsp-l15/output/images/`. Hardware boot and DDR PHY calibration remain prototype bring-up work. TMDS multilayer signal integrity and the final fabrication release checks remain open.

## Earlier unrotated checkpoint

- The copper from `f021309` had three split nets and zero spacing violations. Repaired GND, VDD_3V3 and VIN_5V. `verify.py` on the current `copper.json`, including new lands in pour cut-back, reports 56 nets checked, zero splits and zero spacing violations.
- The exact repair search now covers the 55 × 40 mm board with a 0.3 mm centreline inset. The old search window missed two GND pieces and three VIN_5V pieces. The repair search now enforces the DDR bypass land clearance on traces and vias and excludes the protected USB, SD and oscillator regions.
- The GND bottom trace that was 0.095 mm from a DDR bypass land has been replaced with a top trace. The PI_LED_NPWR reroute moved two drills out of the protected windows, including the via at (4.2796, -10.4) that failed the bypass-land clearance. Four drills still intersect the protected windows: HDMI_RST_N at (4.425, -9.675), CM4_1V8 at (5.775, -14.675) and (5.05, -9.2), and LCD_DE at (4.8199, -10.0201). Protected inner1 oscillator and inner4 USB reference pours still need attention after rerouting.
- LCD bus SI passed with slow slew and 132 ps worst skew. The prior TMDS stub model estimated 8.7% reflection against a 7% limit. This 55 × 40 mm layout routes TMDS on multiple layers and uses vias. Its impedance and transitions require route-specific analysis. The SI script now fails when the bottom-layer-only model is inapplicable or its limits are exceeded.
- A diagnostic render with the protected-window copper trimmed passed the measured freeze, carrier outline and alignment, rendered land freeze and DDR antipad SI. The native check found opens on the diagnostic, J2 pad spacing, drill spacing, mounting-screw and mounting-hole clearances, and inner trace-to-pour spacing. Three duplicate drills were removed from the checkpoint. The native outline test now enforces the rectangular CM4 outline and rejects the retired tab.
- The diagnostic render has 117 courtyard markers. With the Hirose connector envelope and the Nexperia SOD882 maximum package dimensions, three actual envelope overlaps remain: J2 with C_HDMI_P18, C_HDMI_P19 and R_HDMI_REXT. The ESD diode height check passes at 0.50 mm maximum package height plus the existing 0.10 mm allowance. See the JLCPCB C85402 datasheet, Figure 10.
- The HDMI BSP is restored from `8a53d52`. Shell syntax and the MS7210 dry run passed, including all 50 register writes. The compiled BSP passed 98 static checks for the current pin map, including SPL, U-Boot, Linux, DTBs and the SD image. In this workspace the validation report is in `source/pipeline/module/dist/linux-bsp-build.json` and the build outputs are under `/workspace/hdmi-bsp-build/output/images/`. A pin-map change requires fresh firmware evidence. The replay script retains the 16.2 kΩ and 3.6 kΩ feedback divider from `7ea274c`.

## Rotated placement experiment

- Local branch `hdmi-55x40-rotated-experiment` at `827c54e` contains the placement and fanout prototype. Its MS7210 is at `(-16.55, -13.8)`, rotated 90°. It gives the southwest mounting screw clearance by moving the supervisor capacitor C_CM4_PG1 and shifts C_HDMI_P18, C_HDMI_P19 and R_HDMI_REXT west of the J2 body.
- The placement-only render passed the measured freeze, carrier outline and alignment checks. All 117 courtyard records meet the 0.10 mm geometric body gap, with a minimum gap of 0.1193 mm. Zero rendered pads intersect the 5 mm mounting-screw keepouts. The courtyard count still requires review against the final routed board.
- The transmitter fanout first used 32 vias and 12 short traces that shift the via away from its pad. The full fixed seed passed the overlap, published spacing, DDR clearance, mounting-hole and drill separation probes. Commit `e8d6b89` adds a legal TX0_N escape. Its 33-via seed passed overlap, published spacing and DDR clearance.
- All four TMDS pairs connect geometrically in the rotated trial. Their combined seed passed the overlap, published spacing and DDR clearance probes. In the latest experimental pair routing TX0 and TX2 use inner1, where the original inner2 supply pour covers 100% of the TX0 traces and over 96% of TX2. TX1 uses inner3. CLK uses inner4 and needs coplanar return analysis. Route-specific SI still needs the actual return copper, fanout and via transitions. The starting retained-backbone trial checked 56 nets and reported 35 splits and zero spacing violations.
- The verified display-and-power input at `/workspace/hdmi-runs/rotated-display-power-input.json` reduced this to 31 split nets with zero spacing violations. The last measured freeze on the earlier rotated backbone flagged the pinned V8 reset drill and its inner1 oscillator return-copper change. Local alternate escape searches have yet to remove both failures. The power repair writes completed net results to `/workspace/hdmi-runs/rotated-power-repair.json.part`.
- A 0.110 mm trace with 0.150 mm edge gap models at 95.5–109.7 Ω differential on the outer-layer prepreg cases and 93.7–104.5 Ω on inner3. These are ideal cross-sections. They do not qualify the routed pairs.
- The HDMI release gate now checks carrier mechanics, DDR via effects and LCD/TMDS SI. It checks that the copper used for SI matches the board inputs checked by the native build. The repair router also applies the existing mounting-hole and drill spacing rules while choosing vias.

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
| `copper.json` | Earlier unrotated copper on the requested branch. See Current candidate for the rotated worktree snapshots. |
| `wip/copper_seq3.json` | Original handoff snapshot from `f021309`. |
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

## Remaining work

1. Reroute the copper that cuts protected reference pours and relocate the offending vias with the existing clearance rules. Re-run the probes and `verify.py`. Run repairs **one process at a time** because parallel candidates collided when merged.
2. `apply.py`, build, then the full pipeline: check.ts, DDR measured/freeze, carrier + outline, courtyard,
   SI (LCD bus, TMDS, DDR), IR drop for all combinations, exports/audits, HDMI gate, tsci checks.
3. Build and verify the restored HDMI BSP, package the passing board, commit and push. Ask before publishing.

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
