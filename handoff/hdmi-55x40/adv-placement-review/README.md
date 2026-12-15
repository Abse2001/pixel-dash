# Bounded ADV7513 placement opportunities and rejected candidates

These read-only searches use the incomplete AUX native `14583095480c2639de6f678cf3bc1aab8a3b67183b62e164e8431db153205516`. No native field, DDR lock, mounting hole, source or copper is changed. They help choose the next concrete relocation; they do not pass a routed board or establish that the whole 55 × 40 mm design is impossible.

The first right-region search checks 1,558 centers at 0.1 mm steps over x[17.5,21.2], y[-11,-7]. It checks the actual 65 ADV pads against all 709 other top pads, excluding only the separately moving carrier-I2C IC, plus board edge and mounting bores. None passes even the initial 0.09 mm pad screen. Its raw best 45-contact point at (19.1,-10) also intersects the right mounting bore and is explicitly rejected. A minimum-contact score alone is insufficient.

A separate 936-center left-region search uses 0.15 mm pad spacing over x[-19,-12], y[-14,-9], at 0.2 mm steps. The best small-cohort opportunity is around (-13,-13): its five pad contacts and two conservative body conflicts involve only U_CM4_PG1 and C_CM4_PG1. The one-point `search-left-clear` report explicitly excludes those two refs as a proposed relocation, and then passes the pad/body/edge/NPTH opportunity screen. It does not pretend those parts have actually moved.

**That left point is rejected by the next independent DDR screen.** `ddr-opportunity.json` checks all 5,820 actual native DDR signal segment/layer-via primitives using analytic pad-to-line/point distance minus wire/via radius. The proposed ADV pads intersect DDR_VREF vias and DDR_A14/A15 routes; this is not resolved by moving PG1. The positive limited pad result remains preserved alongside the stronger rejection. No DDR geometry is edited or grandfathered.

The right-region rerun uses 0.15 mm pad spacing and ranks edge/bore violations before distinct retained relocation refs. Its best sampled center is (20.6,-7.8), with no edge/bore violation in that screen. It still needs a substantial coherent PMIC/control cohort relocation: U_PMIC, L_PMIC2, L_PMIC3, C_PMIC_IN3, C_PMIC_OUT2, C_PMIC_OUT3, U_RUNPG, C_RUNPG, R_PU_RUN_PG, R_PU_ID_SD, C_BULK_1V8, Q_CARRIER_DISCHARGE, C_I2C_A, C_I2C_B, C_TX_B, R_SDA0_OUT, R_SCL0_OUT, R_SD_PWR_OUT and R_DUMP_GATE. That is 19 distinct refs and 67 pad contacts, in addition to the separately moving carrier-I2C part. The returned witnesses identify what must move; they are not an accepted floorplan. The smaller PMIC/support cohort may have different placement opportunities from the larger ADV package, requiring its own actual geometry and PDN checks.

Body screening uses retained native component envelopes, often larger than actual bodies, with a 0.1 mm candidate gap. Mount-body screening adds 0.5 mm beyond the 1.35 mm bore radius. These are explicit exploratory screens. The general pad search does not check traces, pours, vias, opposite-side body assembly, new passive placement or complete projected DDR/return planes. Circle geometry there is polygonized; production analytic DFM must determine acceptance. The separate DDR check is stronger for its named primitives but still excludes reference-plane integrity and all global routing.

Executed source scripts and result hashes are preserved unmodified. Their original absolute locations are provenance. The wrapper relocates only input/output paths, enforces the native hash and retains the executed source identity:

```sh
python replay-search.py search-left-clear.py /path/to/native-floorplan.circuit.json.gz /fresh/result.json
python replay-search.py check-ddr-opportunity.py /path/to/native-floorplan.circuit.json.gz /fresh/ddr-result.json
```

Use Python with Shapely and set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. The first wrapper replay was exercised and produced a byte-identical result. No raw 49 MB native duplicate is included; reconstruct it using the separately retained candidate delta. Manufacturing HOLD remains; these are reversible design tasks, not external measurement blockers.
