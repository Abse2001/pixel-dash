# Current original MS7210 review kit — manufacturing hold

**Current user scope: [quick engineering feasibility](../CLOSEOUT.md).** Full formal simulation/qualification is separate; completing the long EM case is not a universal prerequisite for an initial prototype decision. The completed [four-lane fast screen](../ms-fast-hdmi-screen/README.md) supports moderate PCB-only confidence in nominal720p60 operation, with no obvious routing blocker. Existing receipts below remain preserved.

This snapshot indexes the current 55 × 40 mm board and its tested engineering outputs. It retains the original MS7210 architecture. It is an integrity/review index, not an additional fabrication or physical qualification gate. Later evidence may be added alongside it without changing these archived receipts.

| Identity | SHA-256 |
|---|---|
| Exact recovered routed original | `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8` |
| Minimal clearance/identity repair parent | `0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a` |
| Current connector-paste assembly revision | `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6` |

The current revision changes only the width/height fields of 200 J1/J2 paste records from the repaired parent. Its copper, lands, source components and all other records equal that parent. The parent contains the reviewed local repairs; it is not silently relabeled as the recovered original.

**Current software: MS108,110static checks,19canonical sources.** The actual initializer now emits register LOW,HIGH,VALUE, matching the executable authored reference. The older MS107 image had a real HIGH,LOW transport defect despite passing its earlier static checks. The board/HDMI architecture and native4f are unchanged. [Wire-order evidence](../ms-i2c-wire-order/README.md).

## Verify and restore

From a complete repository checkout root, check the 49 current pinned files, including all 19 canonical inputs read by the actual MS108 build:

```sh
sha256sum -c handoff/hdmi-55x40/ms-current-review-kit/SHA256SUMS-MS108
python3 handoff/hdmi-55x40/ms-connector-paste/build-proposal.py \
  handoff/hdmi-55x40/ms7210-minimal-clearance/held-native.circuit.json.gz \
  source/pipeline/module/hdmi/prepare-pclk-assembly.py \
  /absolute/new-ms-review-output
gzip -dc /absolute/new-ms-review-output/candidate.circuit.json.gz | sha256sum
```

The last digest must equal the current revision above. The pinned generator is used only for its reviewed paste operation; this does not adopt its historical clock-fitting proposals. Use a fresh output directory. SHA checks verify identity, not electrical performance. The final native is reproduced without requiring access to the old cloud workspace.

The new current checksum set is `SHA256SUMS-MS108` (49files). The original42-file `SHA256SUMS` is BYTE-UNCHANGED and historical. After this deliberate source update, verify it using `python3 handoff/hdmi-55x40/ms-current-review-kit/verify-historical-ms107.py`: it resolves exactly17old canonical source files to [explicit snapshots](historical-ms107/source-snapshot.json), retaining the other25original artifacts. Do not interpret the historical107checker as validating corrected transport.

## Completed evidence

- [Actual production export](../ms-connector-paste/actual-export-4f2e/README.md): real entry point exits zero; gateVersion3 passes 19 checks, including 206 connected nets, zero opens/shorts, source/body/native and actual CAM checks. The engineering Gerber ZIP is pinned. Its BOM/CPL retain their original review status.
- [Separate exact-sourcing overlay](../ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/replay-receipt.json): resolves the two corrected catalogue identities without overwriting the original export. Both captured catalogue stock levels were zero; availability and assembly acceptance are open.
- [Current corrected-wire MS108 image](../ms108-wire-order/README.md): actual `build.sh` completed with110checks and19source inputs. The register-address byte order now matches all50 executable-reference transactions. The falling-drive kernel/DTB/bootloader are unchanged fromMS107. [Independent streamed image/rootfs readback](../ms108-wire-order/recovery-peer/README.md) verifies the actual embedded init. No hardware boot or independent byte-identical rebuild is claimed. MS107/its107checks remain historical with the known wrong I2C byte order.
- [DDR configuration and 200 cases](../ms-ddr-configuration/README.md): actual MLO settings and declared load/termination cases are bound to the retained image and native. All 200 requested static analytical cases pass. [52 additional DQS cases](../ms-ddr-phy-and-dqs/README.md) pass for matched-route templates only. Neither suite establishes paired DQ/DQS setup/hold, dynamic ODT transitions, package/PVT limits or mounted calibration. The [compiled EMIF command review](../ms107-emif-timing/recovery-peer/README.md) verifies nominal command/refresh values and reference-consistent reserved programming; extended-temperature self-refresh remains unqualified.
- [Accepted TX2 pilot](../continuation/TX2-PILOT-USER-ACCEPTANCE.md): −44.76 dB is a solver global-energy residual, not HDMI signal loss. −50 dB is not required. Its acceptance does not substitute for settled, calibrated full-board HDMI evidence. Current HDMI model/run evidence is in [new-dut-fixture](../new-dut-fixture/). The first common whole-board coarse operator is [rejected by numerical topology](../new-dut-fixture/common-whole-board/coarse-aabb-outcome/README.md). The [targeted mesh repair](../new-dut-fixture/common-whole-board/mesh-repair1/recovery-peer/README.md) independently passes13target graph checks; bounded throughput/field tests remain separate from HDMI qualification and native board connectivity.

## Current drill identity and process scope

The actual final4f native contains **1,027 through vias, all with 0.150 mm holes**: 1,015 have 0.250 mm outer lands and 12 have 0.300 mm lands. Its board record is nominal 1.0 mm, six layers. The actual retained ZIP's plated Excellon has only `T10C0.150000` and exactly 1,027 hits; the separate NPTH file has four 2.700 mm holes. [Direct native/Excellon evidence](current-drill-identity.json) binds these facts without regenerating or changing the fabrication files.

The board's 0.100 mm minimum-via-rule field is a capability floor, not an actual drill tool. Older non-HDMI prototype documentation and historical handoff paragraphs describing 0.100 mm drills do not define this assembly. Preserve the current [filled-and-capped via-in-pad requirement](../ms-final-assembly-review/README.md#actionable-assembly-and-bench-handoff); tenting or plugging alone is not automatically equivalent. Exact layer table, cap/fill construction and factory process acceptance remain required. These measured file identities are not a factory approval or a claim that a board has been made.

## Independently reviewed model and height update

The [conditional VIP/open-via model](../new-dut-fixture/vip699-process-model/recovery-peer/README.md) preserves all native copper while modeling 699 both-face capped vias and 328 open vias. Static selection, actual cap/open samples and all 13 topology targets pass. The frozen 95,934-step TX2 capture was interrupted by environment loss. The last log reports61,318steps, actual completed steps are unknown, and no normal completion receipt exists. [Preserved partial diagnostics](../vip699-reduction-peer/README.md#actual-interrupted-capture--separate-diagnostic) do not establish a settled response or HDMI qualification. Actual manufacturing construction and acceptance remain open.

The [exact underside-height review](../original-ms-bottom-height-closure/README.md) now binds 148 physical BOTTOM components and separates four virtual routing anchors. The maximum nonconnector package is 0.90 mm. Nominal remaining budget is 0.60 mm with a 1.5 mm mate, before carrier occupancy, seating, tolerances, warp and assembly allowance. This is not guaranteed mating clearance or probe access. [Pre-Linux bench staging](../ms107-bench-matrix/BOOT-STAGING.md) is bound to the actual U-Boot configuration; it has not been exercised on hardware.

The [five-power-IC pin review](../original-ms-power-pin-review/README.md) independently binds all71 numbered lands to TI functions and actual source cohorts. Four real-record mutation controls reject pin/port, mirror, EP and function errors. No mismatch was found in this scope; factory-library zero angles, solder/process and full application/physical qualification remain separate.

The [populated supplier-identity review](../ms-populated-supplier-identity/README.md) now independently binds all53catalogue codes and265populated native/BOM references with literal MPN equality; availability and factory acceptance remain separate. The [CPU/TwinDie ball review](../original-ms-bga-orientation-review/README.md) checks420land coordinates,52CPU DDR roles,96RAM roles and50model endpoint labels. Its inherited lower-byte DQ3/DQ7 swap is consistent with the cited TI-family guidance and preserves primeDQ0/DQ8; no boot or timing result is inferred.

The [remaining10active-part/67-pin review](../original-ms-active67-pin-review/README.md) and [LCD/RGB565 default-path review](../original-ms-lcd-format-review/README.md) retain actual pin/net and compiled-artifact bindings. The [233typed passive nominal check](../ms-populated-supplier-identity/README.md#nominal-passive-metadata-cross-check) independently matches catalogue metadata, with two custom untyped records explicit. These checks do not establish electrical tolerance, timing, process or physical performance. The VIP model now also has a [fresh committed-loader staging proof](../new-dut-fixture/vip699-process-model/recovery-peer/fresh-loader-chain.json); actual capture interpretation remains pending.

The [CM4 output-limit review](../original-ms-cm4-output-limits/README.md) preserves the primary±2.5% output specification and600mAper-rail target. It separates the modeled module-land point from the actual module terminal/carrier consumer and explicitly does not adopt a±5% output waiver or ignore contact loss.

## Remaining release work

1. Use the completed nominal four-lane screen for the initial feasibility decision. Full source/receiver/material corner studies and compliance remain separate qualification work; they are not a universal pre-order prerequisite. Neither the screen nor the AIR fixture establishes physical HDMI operation.
2. Capture actual clock register state and mounted pin51/data timing referenced to EP65, with probe/loading uncertainty. Pin52 is a grounded data input, not the die VSS reference. Verify the initialization's actual sampling behavior. The [bounded exact-register lookup](../ms7210-register-map-lookup/README.md) confirms sequence lineage but retrieves no verified sampling field definition. [Clock procedure](../ms-clock-polarity/ON-TARGET-CLOCK-READBACK.md).
3. Establish power/contact sharing, transient, effective-capacitance and thermal margins at the intended simultaneous loads. The [source-bound coupled budget](../original-ms-source-power-binding/binding-and-coupled-budget.json) retains the older1.835354 A independent stress as historical. Simultaneous600 mA on each carrier rail plus the stated internal loads requires at least1.846810 A at4.75 V even at ideal conversion, above six0.3 A contacts' aggregate1.8 A. A stated85% conversion/150 mV system-path/10 mA reserve example requires2.078990 A. These are explicit stress assumptions, not a measured normal workload or guaranteed efficiency. No load derating or ambient guarantee is silently adopted.
4. Review factory/library placement angles, exact sourcing, conditional TCA incoming envelope, via-in-pad construction, mating and stencil/print/fillet process. Connector apertures meet their nominal area target; uniform 120 µm paste transfer for the board is not established. [Assembly and bench handoff](../ms-final-assembly-review/README.md#actionable-assembly-and-bench-handoff).
5. Perform actual first-power/startup/brownout, hardware boot, 1 GiB memory alias/stress and DDR calibration, then HDMI sink/eye and operating thermal checks on the recorded fitted revision.

**Factory assembly readiness, physical electrical qualification, and manufacturing approval remain false. This index does not claim a physical test or approve ordering.** The [release matrix](../release-gate-v2/CURRENT-RELEASE-MATRIX.md) retains fuller scope and historical failures.

The subsequent [default-FP post-plane setup](../new-dut-fixture/post-plane-native-admission/README.md) completed native preprocessing in304.09seconds. All eight decoded array payloads equal the admitted parent and all13 topology checks pass, with independent receipt replay. This admits the declared numerical setup only; its0/10GHz source and56 observation probes are explicit changes. The subsequent [3-thread throughput pilot](../new-dut-fixture/post-throughput-3t/README.md) completed exactly1000 native iterations with all88 fresh finite monotonic probes:197.64seconds marching,482.287seconds total. Its Gaussian is deliberately truncated; this is throughput/I/O evidence, not a settled response or channel capture. At that pilot checkpoint, no3-thread long field run had been authorized; the later dispatch below was separately authorized. The separately bounded1-thread comparison also completed:242.23seconds marching,838.9055seconds total; all88probe arrays and et/ht are numerically exact versus3T. Three threads were selected for the new finite raw-capture policy, without changing numerical acceptance.

[Portable model-only staging](../new-dut-fixture/post-plane-staging/README.md#bootstrap-before-an-operator-exists) now includes the exact essential EP parent input and frozen no-march bootstrap. Actual staging/import controls pass without generating XML or running a solver; operator regeneration and reviewed admission remain separate.


The [actual context entry-point replay](../new-dut-fixture/post-plane-staging/context-replay/replay.json) regenerated the expected raw3ef6c35… and gzip8e34e16… bytes in the pinned environment, reproducing every original generator receipt field. It ran no EM, wrote no raw JSON, and deduplicated only its verified completed output. This closes the separate ALL-context input reconstruction gap without publishing a41MB duplicate.

One [declared95934-step TX2 capture dispatch](../new-dut-fixture/post-forward-launch/README.md) is recorded separately from results. Its finite40000-second resource authorization does not waive settling, mesh/window or physical criteria. The [actual full-source token check](../current-full-excitation-peer/README.md) verifies all22669 et/ht samples and H half-step timing, not a channel response or completed capture. It was subsequently [intentionally stopped](../new-dut-fixture/post-forward-user-stop/intentional-stop.json) for the user-requested fast-screen pivot, with last logged6,923steps and actual end step unknown. There is no completed field or RF result, and no solver is being restarted for this screen.

The [source-power accounting review](../original-ms-power-assumptions/README.md) preserves the stress/guarantee distinction and adds the enabled-but-unselected GPIO-LDO idle input current once through LDO4/PMIC/VIN. Its nonnegative sensitivity is not a universal vendor bound and cannot improve the already failing simultaneous600mA aggregate lower bound. Older receipts remain unchanged. [Verified reproducible build-cache retention](../ms108-resource-retention/README.md) preserves the image and compiled/source artifacts; restore the sparse raw image before a future verifier run, outside active field work.
