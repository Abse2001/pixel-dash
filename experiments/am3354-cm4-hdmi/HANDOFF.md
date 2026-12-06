# Published experimental snapshot

This directory contains the exact best checked partial HDMI support model, compressed inputs, verification evidence, local experiment scripts and explicitly unapplied trial data. It does not replace the working board. The full engineering handoff follows below.

Run `python3 experiments/am3354-cm4-hdmi/verify_snapshot.py` to verify packaged artifact integrity and read the known failures. This verifies preservation of the snapshot, **not board acceptance**. Restore a review copy with `python3 experiments/am3354-cm4-hdmi/restore.py /tmp/cm4-hdmi-review`; with NumPy and Shapely installed, running its `check-rendered-connectivity.py` is expected to fail on six open nets. Do not overwrite the active production module. The Linux patch in `unapplied-trials/` is incomplete and does not implement validated DE-only operation. Historical scripts retain local workspace paths and need deliberate path adaptation before reuse; they are development provenance, not a one-command accepted board generator.

# AM3354 CM4 HDMI experiment — release handoff

Date: 2026-12-06. **EXPERIMENT ONLY. INCOMPLETE. NOT READY TO ORDER.**

The user subsequently authorized pushing this unfinished experiment to a separate GitHub branch. This overrides the earlier all-checks-pass condition for this experimental snapshot only. The working-board branch and active build files are unchanged. Do not publish to tscircuit, merge as production, fabricate, or claim readiness. Failed and unverified acceptance gates remain explicit.

## Baselines and candidate

Production repository: `/workspace/pixel-dash`, branch `am3354-cm4-drop-in`, commit `f6cdcc307ed9bca1f9130128ee178e07d87ce526`. Production remains clean. Target 1.0 mm PCB; do not apply the historical 1.6 mm handoff.

Best checked HDMI support stage: `/workspace/cm4-hdmi-preserved/models/hdmi-support-ground-repaired-v2` (symlink into `/tmp/cm4-hdmi-preserved-models`). Circuit SHA-256: `3792718af7602517a5bb3b6604a532faa99b492aa8d5cb2f9ae364345e3a8121`. Files in `/tmp` must be preserved or regenerated before the environment is discarded. This is the best checked *partial support stage*, not a complete HDMI board or a claimed globally optimal routing score.

Latest acceptance ledger: `github-release-gate.json` in this directory. Its failed/unfinished gates prohibit production release and fabrication; the separate experimental snapshot is explicitly authorized.

## Checked progress

- Full IT66121FN 65-pad candidate footprint, retaining all 18 prior signal pads. Manufacturer 9 mm body, 0.5 mm pitch, proposed 3.8 mm exposed pad. Final supplier land/paste/mask review remains open.
- Seventeen support parts / 37 support pads: TPS7A2012PDBVR regulator from VIN_5V, input/output capacitors, minimum-load resistor, 11 supply bypass capacitors, REXT and ENTEST resistors. Generic passives and the candidate 0201 footprint are not procurement-qualified. Regulator DBV low-voltage tolerance is **+/-40 mV**, not the DQN variant's tolerance.
- Repo solver produced 16 accepted first-pass Top support traces from 21 trials. Independent trace copper spacing passes 0.10 mm. Support-pad/old-hole audit on the preceding stage checked all 37 new pads and 77 wire segments: minimum old-hole-wall-to-new-Cu gap 0.313227 mm, above the 0.20 mm requirement.
- Three additional standard 0.30/0.10 mm ground stitches reconnect added frame ground islands. No new via-in-pad. Ground connected; 186 native nets; zero short contacts. The three stitches pass independent copper, 0.20 mm hole-to-Cu and 0.30 mm drill-wall spacing checks.
- All **998 original traces, 871 original vias and 1,131 original pads** remain exact, and original protected planes remain unchanged. Existing historical added GPIO via inside the DDR box is retained from the starting experiment; it is not a new violation introduced by these stages. DDR timing baselines were not edited.

These are partial physical checks, not full-board manufacturing, power, timing, signal-integrity, Linux, thermal or mechanical acceptance.

## Current hard failures

Exact rendered connectivity still reports the following nets and disconnected component counts:

| Net | Components |
| --- | ---: |
| GPIO_IO | 3 |
| HDMI_1V2 | 5 |
| HDMI_ENTEST | 2 |
| HDMI_REXT | 2 |
| VDD_3V3 | 5 |
| VIN_5V | 2 |

Do not run the full power checker on disconnected copper and call it passing.

## Later trials — not accepted

1. `models/hdmi-support-unrouted`: rejected. Placement ROI omitted existing copper below y=35, causing four shorts around C_HDMI_PIN56. Corrected ROI and smaller capacitor were used for v2.
2. `hdmi-support-via-bridges-v2/HDMI_REXT_1-trace.json`: the unchanged repo grid/heap found a two-via REXT path. Its independent physical route clearance passes; this alone does not establish whole-board acceptance.
3. Conservative ENTEST multilayer trial with REXT held fixed exhausted the finite grid without a path. This is not proof rerouting protected copper is necessary.
4. `models/hdmi-support-controls-routed-v2`: **REJECTED**. Moving ENTEST resistor to (-51.5,47.5) creates two shorts with the ADDED CM4_3V3 bridge. New REXT clearance also creates a ground split. Do not use this combined trial.
5. `models/hdmi-support-rext-routed-v2`: reconstructs only REXT from the checked ground-repaired base, retaining the earlier ENTEST placement. It is a pending trial: native/clearance/preservation checks and any new ground-island repair are required before acceptance.

## Work required before a production commit/push

1. Complete support power/control connections using the repository's solver; move/reroute added circuitry as needed. Keep original DDR, secondary protected copper, original pads/vias/traces and reference planes frozen. User-authorized limited signal changes must stay within `/workspace/cm4-six-lcd-reroute/SCOPE-REVIEW.md`; no timing baseline changes.
2. Complete verified host-I2C/reset, carrier HPD/DDC, protection and HDMI control circuitry. Singleton logical nets are not proof of actual carrier wiring. Use the official CM4 IO connector pin map and actual IT66121 electrical requirements. Datasheet requires ENTEST tied low **via a resistor**; do not silently replace that requirement with a direct ground short.
3. Implement the small secure 1.8/3.3 V selector, explicit voltage labels and readable power-off/match-carrier warning. Existing power checkpoint assumes an 11 mOhm assembly link, not the requested switch. A generic miniature slide contact may exceed the GPIO voltage-drop budget. Actual selector topology, MOSFET max resistance versus voltage/temperature, sequencing/backfeed and procurement remain unresolved.
4. Re-run all four complete GPIO/carrier mode power cases with real HDMI loads and selector resistance. Earlier `models/main1v8-hotspot-wide-050` passes all four nominal-Cu 85 C DC cases at 0.025 mm mesh, but has a different circuit and loads. Do not transfer its pass to this board. The later CM4_3V3 bridge's two changed-rail DC passes also predate current support loads. Validate rail minima/noise, startup/transients, thermal and regulator margins separately.
5. Qualify LCD setup/hold, clock skew, TMDS differential impedance/skew, vias and return paths against the actual 1 mm stackup. Unchanged DDR copper is necessary but does not qualify new coupling or reference-plane changes. No working HDMI claim follows from length matching alone.
6. Complete and build Linux tilcdc/IT66121 integration, mode/DE-only programming, device tree and SD image. Existing bridge/RGB565 patch does not implement proven DE-only sync generation. Grounded HSYNC/VSYNC require a validated programming sequence. Read-only proprietary reference files must not be redistributed or committed. Physical boot/video, DDR PHY calibration and production qualification require hardware and must remain explicitly unverified until performed.
7. Verify the extended 57 x 55.8 mm stepped outline and actual component heights/underside against the official Raspberry Pi CM4 IO board in 3D. Original holes/connectors staying fixed is not sufficient mechanical proof.
8. Resolve requested VIN_5V neck improvements; retain original timing-sensitive geometry. Complete final supplier BOM/CPL, paste/mask, courtyard review, drill/process quote, CAM and all applicable full-board checks. Copper-to-copper 0.10 mm and hole-wall-to-Cu 0.20 mm are distinct rules; never claim all copper clearance is 0.20 mm.
9. Update release checks for legitimate changed topology/outline only with explicit technical justification; never weaken thresholds or alter baselines simply to pass. Preserve source/circuit/report hashes. Stage reproducible required source/build changes plus this handoff in an isolated branch. Commit and push **GitHub only** once all required software/design acceptance gates genuinely pass. Return the real commit URL then. Do not push generated fabrication files to tscircuit.

## Reproduce the current failed release gate

Python: `/workspace/cm4-python/bin/python`. Repo solver: `/workspace/cm4-local-solver`; Bun: `/workspace/cm4-tools/bun`. Local wrappers import the repo solver without changing its source; no performance benchmark claim is made.

```sh
/workspace/cm4-python/bin/python /workspace/cm4-hdmi-preserved/models/hdmi-support-ground-repaired-v2/check-rendered-connectivity.py
/workspace/cm4-python/bin/python /workspace/cm4-hdmi-preserved/check-preservation.py /workspace/cm4-hdmi-preserved/models/hdmi-support-ground-repaired-v2
/workspace/cm4-python/bin/python /workspace/cm4-hdmi-preserved/audit-new-clearances-cached.py hdmi-support-ground-repaired-v2 /workspace/cm4-hdmi-preserved/hdmi-support-ground-stitches-audit.json
```

The first command must currently fail for the six open nets. The other two passing does not authorize fabrication or publication. Detailed intermediate scripts, reports and rejection history remain in this directory and `LATEST.md`.
