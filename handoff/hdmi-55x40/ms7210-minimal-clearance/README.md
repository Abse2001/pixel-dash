# Original MS7210 minimal clearance ECO — engineering hold

This work continues the original routed 55 × 40 mm MS7210 board. It does not
change the HDMI transmitter or architecture. The immutable recovered input is
`957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`.
The provisional repaired native is
`0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a`.
It is a **held engineering revision**, pending the real complete export/CAM
replay and power/clock fit decision. It is not ready to order.

Twelve existing passive components move on their original side and angle,
by 0.05–0.331 mm. Their own lands, paste, ports and drawing records move with
them. All chips and connectors stay fixed. Two incorrect order identities
become manufacturer-listed DMN2053UW-7 and TPS3808G01DBVR; unverified old
supplier assignments are removed rather than reused for a different MPN.

Seven short same-net ties restore or strengthen the affected connections.
Five local CM4_3V3 trace records are replaced by one local route at the same
0.10 mm minimum width. Five TOP pours receive clearance cuts totaling about
0.346 mm². These are explicitly VDD_CORE, GPIO_IO, VDD_3V3 and SD_PWR_ON_OUT
cuts, not a blanket ground-plane change. No new hole or via is introduced;
all 1,027 original vias remain unchanged. The MS7210 differential routes,
processor, memory and connector lands remain unchanged.

Recorded checks on this provisional revision:

| Check | Result and scope |
|---|---|
| Actual connectivity engine, compact diagnostic | 206 nets; zero disconnected nets; zero shorts |
| Analytic native DFM | Zero findings; 29,698 primitives; 21,181 trace segments |
| Scoped drill policy | Zero findings; original 1,027 through vias; foreign traces and inner copper ≥0.20 mm |
| Whole-board body spacing before Cu repair | 265 known fitted bodies; zero unknowns/findings; Cu repair does not change their geometry |
| Portable Cu repair replay | Reproduces the exact retained native bytes |
| Actual private local CLI build | Exit 0; all 13,255 staged records retained exactly; only 135 inherited courtyard diagnostics omitted from CLI input |
| Retained-original comparison | All eight differential-conductor Cu projections, DDR Cu, chip/connector physical records, logical ports/traces/nets and all drills/vias retained |

The body result retains the controlled TCA9517DR occupied-envelope incoming
inspection condition; it is not a universal manufacturer resin/flash guarantee.
Outer-pad/pour drill diagnostics, process capability and physical assembly are
separate from the scoped drill result.

No actual DDR signal copper, its 0.5 mm exclusion region, or any of the 436
protected secondary windows is edited. Three foreign-net passive ties lie inside
the historical broad DDR bounding box and are individually recorded for ECO
review. **The historical rendered-freeze check is not declared passed**: it
already reports failures on the recovered original. Independent explicit pose
and land review is required by the native export path; protected J1/J2/U1/U_DDR
references cannot be exempted.

Reproduction uses Python 3.12.14, Shapely 2.1.2 / GEOS 3.13.1 and the pinned
`native_pad_geometry.py` SHA
`ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c`.
First reconstruct and verify the original as documented in
[the exact recovery handoff](../exact-recovery/README.md). From the repository
root, with that uncompressed input at `WORK/original.circuit.json`:

```sh
python handoff/hdmi-55x40/ms7210-minimal-clearance/build-translation-trial.py \
  WORK/original.circuit.json \
  handoff/hdmi-55x40/original-ms-six-identities/guarded-source-operations.json \
  WORK/placements

python handoff/hdmi-55x40/ms7210-minimal-clearance/repair-local-copper.py \
  WORK/placements/candidate.circuit.json \
  handoff/hdmi-55x40/ms7210-minimal-clearance/runpg-v2-route-proposal.json \
  WORK/repaired
```

The first result must hash to `dc8594a478bf2b09ad74ce9a255cbf1d716475cb56a81498977520e004c83a2e`;
the second must hash to `0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a`.
`HDMI_NATIVE_MODULE` optionally selects an explicitly staged copy of the same
pinned repository module. `--verify-existing` repeats the full Cu producer and
compares bytes without duplicating the retained native. Earlier screen and
trial-v1 files preserve rejected or superseded opportunities; they are not
release results. The v1 producer is separately archived at its exact old hash.

Remaining work: real source/body/native/CAM export on the selected exact fitted
revision; calibrated and settled HDMI evidence; review of the original PCLK
termination cohort and receiver guarantees; fitted DC/thermal evidence and DDR
checks; exact assembly source/orientation review; actual mounted clock,
receiver, HDMI, thermal, boot and memory tests. Existing MS103 software-image
verification and historical TX2 −44.76 dB solver-energy pilot must retain their
own revision and scope. −50 dB is not mandatory, and the residual is not HDMI
signal loss.

## Actual complete production export

[Native035 engineering artwork and complete real-entrypoint receipts](actual-export-0358/README.md) now pass the geometry/CAM composite. Assembly/order approval remains false; the separately approved connector paste-only update is still required.
