# HDMI 55 × 40 mm engineering checkpoint

**Current checked 512 MB prototype — 0.9.8-hdmi-512m-prototype:** [Download the exact order ZIP from tscircuit.com](https://tscircuit.com/abse/am3354-ddr3-module/blob/dist/order/MS7210-CM4-55x40-512MB-prototype-order.zip?version=0.9.8-hdmi-512m-prototype). Use the file Download icon. All four real file downloads and the full native match checked GitHub bytes; Samsung K4B4G1646E-BYMA/C2940213 and all rotation fixes are included. [Publication/readback receipts](ddr512-samsung-candidate/tscircuit-publication/).

The default order producer/verifier now selects Samsung512 and `single-board-samsung512`; the original1GiB packet below is preserved as an archive. The original MS7210 and every physical PCB record remain unchanged. All remotely verifiable controlled-prototype gates pass; physical qualification remains first-hardware work.

**Archived 1 GiB prototype download — 0.9.7-hdmi-order:** [Download the exact order ZIP from tscircuit.com](https://tscircuit.com/abse/am3354-ddr3-module/blob/dist/order/MS7210-CM4-55x40-prototype-order.zip?version=0.9.7-hdmi-order) using the file download icon beside its name. Actual browser download matches the checked GitHub Gerber ZIP, BOM and rotation-corrected CPL byte for byte (outer ZIP SHA256 `f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898`). Use this preserved file; the top-level regenerated Fabrication Files command has documented metadata/rounding differences. [Download audit and reproduction](tscircuit-registry-download-audit/README.md). This is the unchanged original routed MS7210 prototype, with physical qualification still to be performed; it does not mark an assembled production order accepted. Historical release/hold statements below retain their original scope.


**Start here: [one-page closeout and minimum next steps](CLOSEOUT.md).**

Start with the [current MS7210 review kit](ms-current-review-kit/README.md): one49-file current MS108 checksum index with the historical42-file MS107 set preserved, native reconstruction command, completed evidence and five remaining release actions.

**Active held board: original MS7210 minimal-repair/paste revision `4f2e744a`**, derived from the preserved routed `957df71c`. The [actual final-paste engineering export](ms-connector-paste/actual-export-4f2e/README.md) passes276/276 source placement,206 nets with zero opens/shorts, R6 body clearance with zero unknown/conflicting bodies, actual geometry/CAM checks and all200 approved80.09697% connector apertures. [Current release matrix](release-gate-v2/CURRENT-RELEASE-MATRIX.md). Factory/process, sourcing/CPL and electrical/physical approval remain on hold. The [current MS108 engineering image](ms108-wire-order/README.md) passes110checks against19canonical source files. Its actual initializer fixes the register LOW/HIGH wire order and matches all50 executable-reference transactions; the falling-drive kernel/DTB/bootloader are unchanged. MS107/its42-input set and the older103image remain historical; MS107 had the now-corrected byte-order defect. Hardware boot remains unverified.

The [five-part,274-pin placement atlas and reference-angle proposal](ms-final-assembly-review/README.md) makes MS/TPS native-versus-primary offsets explicit without changing any CPL angle. Header manufacturer/library zero angles remain unverified. [Assembly/process and bench actions](ms-final-assembly-review/README.md#actionable-assembly-and-bench-handoff) preserve stencil/VIP, incoming inspection and actual timing holds.

The [final DDR stock replay](ms7210-minimal-clearance/DDR-REPLAY-SCOPE.md) passes on the exact modeled wires. The [actual boot-configuration decode and adapter peer](ms-ddr-configuration/RECOVERY-PEER-REVIEW.md) bind separate49.9Ω/43.912Ω, TwinDie-capacitance andODT cases without changing numerical math or thresholds. All200 requested static actual-setting cases now pass unchanged thresholds, with exact coverage independently validated; [All52 periodic DQS matched-template cases](ms-ddr-phy-and-dqs/recovery-peer/README.md) also pass independently validated coverage; no paired DQ/DQS setup/hold or hardware calibration is claimed.

The [common whole-board mesh repair](new-dut-fixture/common-whole-board/mesh-repair1/recovery-peer/README.md) now passes independently replayed target signal/ground/resistor topology checks. The earlier coarse rejection is preserved; throughput, AC convergence/deembedding and physical HDMI qualification remain separate. No board copper changed.

**ADV redesign parked.** ADV69 and rejected70–72 are retained as separate incomplete archives and are not the active board or replacements for the routed original. Their unplaced-source/open-net counts must not be attributed to957. No new receiver/regulator architecture is adopted.

## Parked alternative reviews and candidate repair

The [bounded PMIC relocation search](pmic-floorplan-search/README.md) is a read-only21-part/89-land proposal on v11. Its explicit core-capacitor sideflip preserves global pin coordinates/nets and passes the scoped neighbor screen, but the selected PMIC transform still has39 pad and13 native-body conflicts. Three negative controls replay successfully. It is not a pass for a subsequent SI native trial, screw-head clearance or full placement.

The [separate closer-COUT85-land trial review](carrier-ldo-closeout-manufacturing-review/README.md) preserves the current AVC-source ledger mismatch and a new manufacturing-only overlay without native adoption. Converter/schema/geometry checks pass, but four same-net paste overlaps retain a process hold, and the power trial still has188 projected copper/32drill conflicts. The earlier83-land CAM is not evidence for this trial.

The [carrier LT3041 manufacturing fragment review](carrier-ldo-manufacturing-review/README.md) preserves the separate27-part power proposal and its repaired standalone budget dependency. Its15-land pin/orientation audit, two schema checks and actual fragment CAM pass with all83 copper lands unchanged. RPW/LT3041/DBV aperture transfer and candidate passive paste remain subject to stencil/process qualification; the power fragment is not adopted into a common native board.

The [GPIO lifecycle source review](video-oe-review/README.md) checks the optional Linux request only. The [completed124-check diagnostic rebuild](adv7513-oe-bsp/README.md) now preserves the matching compiled kernel/U-Boot image, with video-enable opt-in absent and hardware qualification still open. The [TFP410-EP review](tfp410-ep-review/README.md) is a conditional DVI-video-only alternative, with no native/BSP pivot. Its published thresholds support further common-rail analysis, not a power-off or timing qualification.

The [ADV limiter repair](adv7513-candidate/limiter-repair-increment/README.md) preserves native8e7deae0 and removes all five new short-pair regressions from the rejected prior trial. Independent eight-route/retained-placement replay matches its archived receipts. The whole candidate still has72 disconnected nets,102 short contacts and591 actual production DFM findings; no artwork or release is approved. The exact recovered MS7210 native957df71c remains unchanged.


Start with the [main handoff](../../HANDOFF-HDMI-55x40.md). This folder captures experimental geometry and verification evidence. Fabrication and assembly release remain on hold.

## Recovered MS7210 artwork and archived v1 results

**Recovery status:** exact delta and native layout recovered and hash-verified from final-transfer commit `9a0770dafd6e6566cef6ca981601199b2ca7990f`. The replay below now works. See [exact restoration and fresh checks](exact-recovery/README.md). Manufacturing hold remains; current checks and physical qualification must retain their stated scope.

The combined 55 × 40 mm artwork passes the native and writer-rounded clearance checks, retains all 206 functional connections and passes the independent Gerber audit at both fitted voltages. Physical pixel-clock and full-path TMDS qualification remain open. The [engineering delta](layout-zero-clearance.engineering-delta.json.gz) recreates the exact candidate from the archived 118-site layout without running the router.

```sh
python3 compact-circuit-delta.py apply layout-118.circuit.json.gz \
  layout-zero-clearance.engineering-delta.json.gz layout-zero-clearance.circuit.json.gz
```

The replay verifies the SHA-256 of the uncompressed input and result. The candidate native SHA-256 is `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`. The compressed delta SHA-256 is `905ce8281af90c8b2f510eda5e6ef28961120197d4a6c3c56dcbfb783fbb0825`. The [engineering verification record](zero-clearance-engineering-checks.json) binds the corrected artwork, both fabrication checks, the fitted DC cases and the local tscircuit CLI build to this layout.

## Archived 118-site checkpoint

| Area | Archived result and remaining work |
| --- | --- |
| Connectivity | All 206 nets connected, zero shorts. The connectivity report uses a geometry view with retained lands represented for electrical connectivity. The native snapshot and retained-land ledger control the exact artwork. |
| JLCPCB | 118 offending drill sites remain. The six-layer JLC06101H-3313 stock baseline uses 0.150 mm drills, 0.250 mm via lands and 0.200 mm drill-to-foreign-copper clearance. Nominal track spacing is 0.090 mm, with 0.100 mm pad-to-track, 0.150 mm unlike-pad, and 0.200 mm edge rules as documented in the handoff. Exact Gerber/Excellon audit, connector paste aperture and assembly review remain open. The published filled-and-capped via-in-pad process starts at 0.150 mm. |
| 1.8 V pixel clock | Selected split-divider tests passed. Worst settling was 2,644.35 ps against 2,694 ps with 41.11 ps minimum linked setup. The exact mounted power and return paths and full corners remain open. |
| 3.3 V pixel clock | 16 selected modeled cases passed with BAT24-02LS, 52.3 Ω source and 1.07 kΩ/634 Ω divider. Worst settling was 2,692.350 ps versus 2,694 ps and peak excursion 19.810% versus 20%. A 1.0 nH/0.15 Ω shared return reached 20.104%. Extract the mounted return, qualify the custom assembly lands and rerun both voltage options on the final geometry. The revised bypass lead's rounded minimum drill gap is 0.21010 mm. |
| HDMI TMDS | Board target is 85–115 Ω differential and no more than 7% calibrated reflection. The historical TX2 separate-feed −44.76dB global ENERGY residual is explicitly accepted for retention; no mandatory −50dB chase remains. This is not HDMI insertion loss or a full-path pass. Require same-revision calibrated terminal evidence with metric-specific settling, window/mesh and error budgets relative to actual electrical margins. Local diagnostics and earlier raw reflections do not establish full-path compliance. The discrete bottom 100 Ω reference finished at −50.06 dB, with 0.0273 Ω maximum complex error and less than 0.53% error at the closest field-energy contour. Complete additional standards (25 Ω and 400 Ω as fit candidates, 200 Ω as an independent holdout), top calibration and full-path replay on final artwork. |
| DDR | Six short DDR trace adjustments are included in the snapshot. All 90 selected local perturbation comparisons passed the tested repository model. Worst control/data access was 475/213 ps versus 2,100/1,000 ps and excursion was 0.3225 V versus 0.4 V. Broadband coupling and final timing qualification remain open. |

The compressed native snapshot is `layout-118.circuit.json.gz`. Its **uncompressed** SHA-256 is `7a6b0ad2826a9003a0c292847b4cc77396616909fc3547a544e917f00fbb568b`. Verify using `gzip -dc layout-118.circuit.json.gz | sha256sum`. The per-site manufacturing inventory is `complete-via-blockers.json`. Reproduce or extend the work by using the snapshot for geometry, the ledger for retained circular flashes, and the repository's native solver and CAM tools. Run exact connectivity, spacing, finished-artwork DFM, mounted clock and full-path TMDS checks on the same final revision before release.
