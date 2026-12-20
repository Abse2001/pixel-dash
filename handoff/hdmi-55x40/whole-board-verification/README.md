# Original routed MS7210 — whole-board engineering screen

The 55 × 40 mm AM3354 / DDR3L / MS7210 board is unchanged. Exact native SHA-256: `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. Checked BOM/CPL (including supplier-aware rotation fixes) and Gerbers retain their previous hashes. Population is 265 fitted and 11 DNP references, with default 3.3 V GPIO. This report does not declare order readiness or physical qualification.

## Actual evidence

| Check | Scope and result |
|---|---|
| Fresh channel runs | **528** distinct cases: DDR address/control, CK, DQ/DM/DQS; 25 MHz SD; USB HS connector segment; RGB565/PCLK/sync; GPIO/UART; separate buffer-side segments. All corrected circuits rerun, no old numerical reuse. |
| Independent admission | All 528 source/probe paths, AC branches, polarity, nonzero finite output, hashes and saved time windows checked. Worst late-response/DC-reference discrepancy **0.22705%** against a declared 0.5% numerical screen. Not a device-voltage tolerance waiver. |
| Native extraction | All 127 modeled physical-net graphs. Independent native re-read verified 56,350 wire/wire, 77 wire/pour, 49 annular-via/pour and two pad/pour contacts. Signal pours remain lumped conductive lands. |
| Fresh ngspice comparisons | Four strict transients, DDR/SD/USB/RGB; actual native full-time support and normal completion checked. Maximum step differences **2.32–9.60 mV**. Geometry and generic I/O assumptions remain shared. |
| Estimated eyes | 528 finite-kernel LTI reductions. 36 selected full 1 ps kernels: maximum observed sampling discrepancy **0.0135%** of final voltage and **0.001 UI**. Positive opening is not a receiver/protocol pass. |
| DDR rate study | **1,218 derived case/rate evaluations**, 42 plotted worst points at 400–1,600 MT/s, reusing 174 kernels. **Zero extra channel solves.** Write RTT 60/120 Ω; common read cases retain RTT off. Firmware stays at 800 MT/s; no physical speed limit inferred. |
| Static controls | **96** fresh analytic cases: 39 pull-up RC, 48 strap RC/leakage and nine VREF-divider sensitivities. Actual fitted parts, explicitly assumed loads/leakage. Independent arithmetic and fresh-directory 96-case replay passed. |
| Coupling screen | 131 victims × three declared edge contexts = **393 static rows**, with 72 fresh private nominal-stack coefficient cells. First-order same-layer NEXT/FEXT prioritization, not simultaneous noise, a physical worst bound or an eye penalty. One projected-gap case unsupported. |
| Power/thermal | 17-rail inventory, geometry-bound retained DC evidence, five fresh passive LC sensitivities and conditional thermal/current ledgers. Not regulated-loop stability, ground bounce or measured thermal validation. |
| Real firmware entry point | Fresh unchanged MS108 `verify.py`: **110/110** checks passed. Actual SPL/DTB agree on 1.35 V DDR, DDR400 MHz/800 MT/s, RGB565 720p60 and four-bit 25 MHz 3.3 V SD. No new image rebuild or hardware boot claimed. |
| Full inventory | **206** physical net groups; 1,333 source ports = 1,143 connected +190 NC. An inventoried net is not a protocol pass. Oscillator, nonlinear reset/enables, switching/feedback and actual ground/return dynamics remain explicit gaps. |
| Retained HDMI | Earlier 12 TMDS cases and four ngspice comparisons on the same native are separate. Historical −44.76 dB pilot is not full-path HDMI qualification or a fresh result. |

See [channel runbook](channels/REPAIRED-RUNBOOK.md), [independent final review](independent-review/REPAIRED-FINAL-REVIEW.md), [power](power/README.md), [coupling](coupling/README.md) and the [current walkthrough](../simulation-walkthrough/).

## Model correction

Initial 528 outputs were held after 66 exact-zero source/probe disconnections. An AC-aware audit confirmed 18 other missing modeled branches, while clearing three legitimate LCD_DE series-RC flags. This was an extraction failure, **not proof of PCB opens**. Actual same-net/layer copper intersections and 42 signal pours repaired the models, without arbitrary nearest-gap healing or PCB edits. All 528 changed netlists were recomputed. Final semantic/DC sidecars supersede the earlier finite/hash-only admission; original snapshots are not silently relabeled.

## Reproduce

The 13,502,670-byte channel evidence archive is split into seven ordered parts. Reassemble to a fresh output path:

```sh
python channels/reassemble.py --out /tmp/ms7210-repaired-evidence.tar.gz
# SHA-256: 9d2f65fe383edbfed137072c92a8a5b5fb1dbf846b28d6b06bdbc81772c2e164
mkdir /tmp/ms7210-evidence
tar -xzf /tmp/ms7210-repaired-evidence.tar.gz -C /tmp/ms7210-evidence
cd /tmp/ms7210-evidence
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MODEL_LIB_DIR="$PWD/repair-lib" \
  python replay-portable.py SD_CMD-to-card-weak_heavy
```

Python, NumPy, SciPy and Shapely are required. All 2,744 archive payload hashes were verified; a fresh extracted-directory replay reproduced the selected case with exactly zero saved-sample difference. Inputs, population, source/stack/cache provenance, all 528 plans/netlists/results/601-sample steps, 36 full-rate kernels, strict SPICE decks/native data/logs and peer receipts are preserved. Runtimes, withdrawn results and large transient fields are excluded. Exact native/order inputs remain in their existing handoff locations.

Original extraction/orchestration scripts retain executed workspace paths. Relocate those paths in scratch copies for a new workspace; do not mutate frozen snapshots then describe them as executed sources. [Display reducers](display-reduction/) preserve actual aggregation/LTI code. The frozen 8 MB bridge is separately losslessly compressed with raw/compressed checksums. The portable saved-circuit replay above is the tested numerical entry point, not a complete physical re-extraction proof.

Control replay: `controls/stage-replay.py --stage /absolute/fresh/directory --primary-pdf /path/to/UM10204.pdf`. Source URL/revision/table/checksum are preserved, without redistributing the manufacturer PDF. Power/BSP prerequisites are documented under `power/`.

## Remaining release boundary

Generic I/O/edge models, nominal dielectric and ideal return planes limit these results. Nonlinear silicon/IBIS, full-board 3D return/coupling/PDN, dynamic ODT/training, receiver masks, timing closure, cable/receiver behavior, oscillator startup, regulated feedback and mounted thermal/boot operation are not established.

The simultaneous 600 mA-per-output internal stress ledger exceeds the input contacts' necessary 1.8 A aggregate ceiling even at ideal buck efficiency. These project stress currents are not demonstrated normal-workload consumption. Actual workload/current sharing, MS7210 pin-51 voltage/timing, sequencing, regulator temperature, DDR stress, HDMI and boot remain external evidence requirements. No order, payment, vendor contact, new quote, merge, force-push, chip change or routing redesign was performed.
