# Handoff: make the AM3354 CM4 module a 1.6 mm board

Historical handoff: the current local task retains the published **1.0 mm** board and freezes the DDR layout. Do not apply this 1.6 mm conversion to that task. See [the current review](CM4-COMPATIBILITY-REVIEW.md).

Goal: the same module (AM3354 + DDR3L, CM4 form factor, version 0.7.0 in this branch) ordered from JLCPCB as a
**6-layer 1.6 mm** board. Today it is 1.0 mm because every via is a 0.1 mm hole, and JLCPCB offers 0.1 mm holes only
on boards of 1.0 mm or less (ENIG). At 1.6 mm the smallest via is **0.15 mm hole / 0.25 mm pad**.

## What has to change

1. **Vias.** All 738 through vias go from 0.1/0.3 mm to 0.15/0.25 mm (or larger). The hole is bigger, so every hole
   wall moves 0.025 mm closer to its neighbours. JLCPCB needs **0.2 mm from a via hole wall to any other copper**
   (tracks, pads, pours, inner layers too). Expect violations in both 0.8 mm ball fields and in the DDR block; fix them
   by moving the vias and re-routing the affected nets. Via-in-pad stays (epoxy filled and capped, free on 6 layers).
2. **Stackup.** Use JLCPCB **JLC06161H-1080A** (1.6 mm), the one the RK3566 module uses:

   | Layer | Today's use (keep) | Dielectric to the next layer at 1.6 mm |
   |---|---|---|
   | L1 top | DDR + connector signals, BGAs | 1080 prepreg 0.0764 mm, Er 3.91 |
   | L2 | ground | core 0.6 mm |
   | L3 | VDDS_DDR / 3V3 / VSYS / CM4 rails | 3313 prepreg 0.0994 mm, Er 4.1 |
   | L4 | DDR stripline, VDD_CORE, VDD_MPU, 1V8, VIN_5V | core 0.6 mm |
   | L5 | ground (+ PMIC control traces east of the CPU) | 1080 prepreg 0.0764 mm |
   | L6 bottom | DDR + connector signals, decoupling, connectors | |

   The outer layers keep a 1080 prepreg to their plane, so the 0.102 mm outer traces stay near 56-63 ohm (TI: 50-75;
   recompute with `si/`). **Layer 4 changes the most:** its reference planes move from thin prepregs to 0.1 mm (L3)
   and 0.6 mm (L5) away, so the L4 trace width must be recalculated for 50-75 ohm, and L4's delay per mm and the
   coupling to L3 change. Re-run the field solve (`si/`) before routing.
3. **Re-route the DDR block** with the solver (next section) under the new via size, then re-plan the rest of the
   board around it with the pipeline (`source/pipeline/module/make.sh`).
4. Set `thickness={1.6}` and `minViaHoleDiameter={0.15}` in `source/pipeline/module/build.tsx` and
   `source/pipeline/module/tsx/index.tsx` (and `index.tsx` here after packaging), and update the README ordering notes.

## What must not change

- Part placement except where a via move needs it (approve any move first); the DDR memory stays on top.
- CM4 mechanics and pinout: 55 x 40 mm, M2.5 holes inset 3.5 mm, both DF40C-100DP headers on the bottom at the CM4IO
  receptacle lands, every pin's net as in `fab/cm4-pinmap.csv`. `check.ts` checks all of it.
- Through vias only (no blind/buried vias at JLCPCB for this job).
- Power tree, boot straps and pull-ups (README "Power tree" and "Boot and reset").

## Specs the result must meet

- **TI AM335x DDR3L (SPRS717L):** Tables 7-68/7-69 lengths and skews (25 mil inside every class; CK and DQS pairs
  matched), at most two vias per signal, equal vias on both members of a pair, spacing 3W inside a class and 4W to
  other DDR signals and around the pairs outside the ball fields, bypass per Tables 7-64/7-65 (processor 20 x 100 nF
  within 400 mil, memory 12 within 150 mil, 2 x 10 uF bulk each), a VDDS_DDR-ground capacitor within 5 mm of every
  layer change between a ground-referenced layer and L4, single-memory topology (Figure 7-48, no VTT).
- **Delay, not just length:** L4 is slower than the outer layers (about 19 % at 1.0 mm; recompute at 1.6 mm). Check
  every net's flight time per layer (`si/ddr_si3.py`, `si/results3.txt`).
- **JLCPCB 6-layer:** trace/space 0.1 mm (0.09 allowed in BGA fan-outs), via 0.15/0.25 mm, via hole wall to other
  copper 0.2 mm, drill walls 0.3 mm apart, pad to track 0.1 mm, SMD pads of different parts 0.18 mm (0.15 for
  0201/0402 pairs), parts 1.0 mm from a BGA body. The RK3566 repo's `JLC-RULES.md` lists every rule with its source.
- **CM4** (Raspberry Pi CM4 datasheet section 3.1, Figure 4, Table 6, section 5.1): see `README.md` "CM4 compatibility".

## Tools

- **DDR router:** `solver/` here holds the two local bus-lanes-solver branches as patch sets (`solver/README.md` says
  how to rebuild them). The AM3354 DDR core was routed with `NegotiatedRouteSolver` on the `am3354-core` problem,
  built from the module plan by `scripts/negotiated/build-am3354-core.ts` (branch `feat-hypergraph-ddr`); pass the via
  size (0.15/0.25) and the 0.2 mm hole-to-copper rule in the problem's options. The grid router in `local-ddr-spec`
  (used for the RK3566) adds rip-up-and-reroute repair of single nets (`repair.ts`) and frozen-copper spacing: use it
  to fix only the nets a via move breaks instead of re-routing the whole block.
- **Pipeline** (`source/pipeline/`, the working tree this package was built from): `module/make.sh` runs pin map ->
  `plan.ts` (places parts and vias around the routed DDR core `module/ddr/ddr-cpu-ram.routed.json`) -> `route.sh`
  (connector signals) -> `TOPUP=1 plan.ts` -> `planes.ts` -> `build.tsx` -> `check.ts` -> `export.ts`/`layers.py`
  (fab) -> `tsx/gen.ts` + `tsx/package.sh <dir>` (this package). `module/ddr/import-route.py` takes a solver result
  into `module/ddr/`.
- **Checks to pass before publishing:** `check.ts` (19 checks incl. CM4), `audit-gerbers.py` (0 shorts/opens),
  `irdrop3d.py` and `hs_loop.py` (`power-results.txt`), `si/ddr_si3.py`, and the tscircuit build of `index.tsx`
  checked by `check.ts` again.

## Working rules from the owner

- Push only to the owner's repositories (`Abse2001/...`); changes for tscircuit repositories go as pull requests
  only, never merged by an agent. Keep bus-lanes-solver changes local (this folder is the record).
- Reroute only what a change affects; save the whole board before changing it; if blocked, make a picture of the
  blocked area and send it.
- Publish to tscircuit.com as a TSX project (`index.tsx`) and check the published build against the local one.
