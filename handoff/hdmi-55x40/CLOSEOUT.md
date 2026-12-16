# Original MS7210: quick feasibility closeout

**The original PCB is fully routed.** We are assessing whether native **4f2e744a / MS108** is a plausible working 720p60 prototype, retaining reviewed checkpoint **9e9e842**. Full formal simulation accuracy is not required for this first assessment. The ADV alternative remains parked.

**Current engineering judgement: likely to work as a nominal 720p60 prototype, with moderate PCB-only confidence.** The completed four-lane screen found no obvious routing blocker. Physical operation remains unproven; no new chip or speculative routing fix is supported. [Fast screen and assumptions](ms-fast-hdmi-screen/README.md) · [Independent peer](fast-screen-independent-peer/README.md)

## Finished

- [Routing/export](ms-connector-paste/actual-export-4f2e/README.md): **206 nets, 0 opens, 0 shorts; 19 production-export checks pass**, including CAM readback. Engineering Gerbers and BOM/CPL exist.
- [Four-lane fast screen](ms-fast-hdmi-screen/README.md): representative nominal differential impedance **94.6–107.5Ω**, trace-only skew **0.93–7.66ps** (maximum0.57% of the data UI). Small refinements support a near-100Ω estimate; launches, actual devices/cable and manufacturing corners remain outside this screen.
- [MS108 firmware](ms108-wire-order/README.md): **110 static checks pass**; corrected register byte order matches all50 executable-reference transactions.
- [Source/context replay](new-dut-fixture/post-plane-staging/context-replay/replay.json): exact input hashes reproduce. Numerical setup passes eight array comparisons/13 topology checks; paired pilots match all90 arrays. These are engineering checks, not hardware results.

## Remaining work and minimum exits

| Item | Minimum exit |
|---|---|
| **Fab/assembly process — before prototype order** | Reviewed six-layer/drill/plating and filled/capped via-in-pad process; controlled stencil plan for small apertures and80.09697% connector paste; carrier mating clearance. Verify print/joints on first articles. |
| **Parts/CPL — before prototype order** | Exact-part routes identified: fresh Mouser listings show both previously missing selected MPNs. No reservation or factory sourcing acceptance. All265 placements now match native data; factory pin-1/library-zero translation still requires the assembler's returned preview. |
| **Power guarantee — still open** | Keep both600mA-each targets. Establish the intended workload/current bound and each input contact's≤0.3A limit with sharing/uncertainty. A protected/current-limited prototype can measure this. The declared stress lower bound≥1.84681A exceeds the necessary1.8A aggregate limit; it is **not a measured normal-workload failure** or a selected PCB fix. |

[Concrete fabrication/procurement sheet](original-ms-order-packet/README.md) · [Prototype/bench matrix](original-ms-preorder-decision/README.md)

## Manufacturer review prepared

[Single reproducible review package and unsent request](manufacturer-review/README.md) now bind the unchanged Gerbers/BOM/CPL to all265 placement witnesses, the official CM4IO numbered connector array, an all1027-via nominal cap-clearance check and actual-paste stencil measurements. The package supplies an explicit filled/capped process and a qualified-printing proposal; it does not claim the factory has accepted either. A broad step near J2 is not a supported shortcut. Both exact sourcing gaps have fresh positive distributor listings; no parts were reserved or substituted. No factory contact, upload or order occurred.

## After a prototype exists

Measure mounted PCLK/data timing and levels, actual HDMI/EDID/HPD/CEC, power/contact sharing and temperature. Perform first-power/brownout, hardware boot, memory stress and DDR calibration. These are first-hardware checks; they cannot be measured before building the prototype.

## Time and next action

The long capture was intentionally stopped and preserved: last logged6,923steps; actual final step unknown. It is not a completed capture or RF pass. The fast screen is now complete. A full95,934-step capture or formal HDMI compliance is **not a universal pre-order gate** for this requested nominal assessment. [Intentional-stop receipt](new-dut-fixture/post-forward-user-stop/intentional-stop.json) is retained.

**Total release ETA remains unknown** until the power and manufacturing/procurement decisions close. Immediate action: close the actual fab/parts/CPL decisions and use a protected prototype test plan. This page does not approve or place an order.

[Full reviewed kit and receipts](ms-current-review-kit/README.md)
