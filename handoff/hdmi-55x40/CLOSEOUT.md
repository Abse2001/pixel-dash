# Original MS7210: quick feasibility closeout

**The original PCB is fully routed.** We are assessing whether native **4f2e744a / MS108** is a plausible working720p60 prototype, using reviewed checkpoint **9e9e842**. Full formal simulation accuracy is not required for this first assessment. The ADV alternative remains parked.

**Current engineering judgement:** a plausible prototype, with physical operation still unproven. No new HDMI chip or speculative PCB redesign is selected. [Nominal assessment](original-ms-fast-feasibility/README.md)

## Finished

- [Routing/export](ms-connector-paste/actual-export-4f2e/README.md): **206 nets, 0 opens, 0 shorts; 19 production-export checks pass**, including CAM readback. Engineering Gerbers and BOM/CPL exist.
- [MS108 firmware](ms108-wire-order/README.md): **110 static checks pass**; corrected register byte order matches all50 executable-reference transactions.
- [Source/context replay](new-dut-fixture/post-plane-staging/context-replay/replay.json): exact input hashes reproduce. Numerical setup passes eight array comparisons/13 topology checks; paired pilots match all90 arrays. These are engineering checks, not hardware results.

## Remaining work and minimum exits

| Item | Minimum exit |
|---|---|
| **Fast feasibility screen** | Nominal analytical/small-cross-section checks across all four lanes, combined with existing clock/power/software evidence. State assumptions and any concrete fault. A full95934-step EM capture is **not a universal pre-order gate**. |
| **Fab/assembly process — before prototype order** | Reviewed six-layer/drill/plating and filled/capped via-in-pad process; controlled stencil plan for small apertures and80.09697% connector paste; carrier mating clearance. Verify print/joints on first articles. |
| **Parts/CPL — before prototype order** | Exact parts available or explicitly reviewed substitutions, and factory pin-1/rotation conventions confirmed. Two corrected references previously showed zero stock; catalogue identity is already resolved. |
| **Power guarantee — still open** | Keep both600mA-each targets. Establish the intended workload/current bound and each input contact's≤0.3A limit with sharing/uncertainty. A protected/current-limited prototype can measure this. The declared stress lower bound≥1.84681A exceeds the necessary1.8A aggregate limit; it is **not a measured normal-workload failure** or a selected PCB fix. |

[Detailed prototype/bench matrix](original-ms-preorder-decision/README.md) · [Assembly handoff](ms-final-assembly-review/README.md)

## After a prototype exists

Measure mounted PCLK/data timing and levels, actual HDMI/EDID/HPD/CEC, power/contact sharing and temperature. Perform first-power/brownout, hardware boot, memory stress and DDR calibration. These are first-hardware checks; they cannot be measured before building the prototype.

## Time and next action

The long capture has been requested to stop gracefully and preserve its data. The new target is a **roughly20–30minute fast-screen assessment**, not another multi-hour convergence gate. Stop/result receipts will be indexed when verified.

**Total release ETA remains unknown** until the power and manufacturing/procurement decisions close. Immediate action: finish the fast screen and close the actual fab/parts/CPL items with a protected prototype test plan. This page does not approve or place an order.

[Full reviewed kit and receipts](ms-current-review-kit/README.md)
