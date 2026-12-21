# Independent Samsung512 engineering-release peer

**Conditional static engineering candidate PASS.** No board defect is demonstrated by this review. Publishing/order-package adoption remains the coordinator's gate, including the actual candidate source/process/export/readback checks; this peer does not publish, order or claim physical qualification.

Actual candidate SHA `f7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe` was independently compared with published1GiB SHA `8f109e8c3464fc70c18bbfe02a624396787449f35c7ff4a8c0892aee6e7ee9b3`. Exactly oneU_DDR source record changes toK4B4G1646E-BYMA/C2940213; every PCB and other native record is identical.

- Original candidate verifier actually ran again:112/112 checks PASS using an isolated symlink stage; no image copy or rebuild. Exact MLO/source/object/linkedSPL/bareSPL checks also ran, proving compiled512MiB geometry, TIM1=0x0aaae523, config=0x61c05332 and safe mtestend0x9e000000. Kernel/rootfs remain unchangedMS108; no fresh wholeBuildroot/kernel build is asserted.
- All top-level SI functionASTs and mainASTs match the reviewed original adapter; only capacitance fixtures/contract change. Actual saved200-case coverage and eight meaningful completion controls were rerun without a solver. All194 non-clock saved-metric predicates were independently recomputed. Six clock overshoot limits are checked; per-bit crossing flags are source-reviewed/log-bound, with no retained full waveform for independent replay. Scope is90address,6clock,96write,8read across five address/four data victims, not200nets or DQSanalog.
- All50 DDR wire-segment multisets independently match the actual candidate after documented translation, at1e-8mm coordinate quantization. This does not make the abstract via/package/plane model a physical3D extraction.
- Independent timing decode confirms tRP/RCD/WR15ns, tRAS37.5ns,tRC52.5ns,tRRD12.5ns,tWTR10ns,tFAW50ns,tXP7.5ns,tXSNR360ns,tXSRD512clocks,tRTP10ns,tCKE7.5ns,tRFC350ns,ZQCS64/ZQCL256/ZQinit512clocks. OldTIM1's40ns tFAW is a rejected negative control for Samsung x16DDR800. CL6/CWL5 at2.5ns agrees with SamsungTable47. Mode controls retainMR1=0x4/MR2=0x400, nominal40Ω drive/60Ω RTTnom/120Ω dynamicwriteRTT. These are compiled intentions, not hardware readback. TIM3RASmax0xF is mandatory forDDR3 underTRM; mDDR's formula is inapplicable.
- 3.9us active refresh is preserved. SRT/ASR remain clear; no claim of qualified>85°C-case self-refresh or unreviewed suspend operation is made. There is no new85°C ambient product requirement.

## Four-ball urgent mapping arbitration

The alleged T2/T3/T7/T8 reset/address defect was not present. Exact Samsung primaryp6 top-view roles and TI **ZCZ** pin-table roles agree with native physical pitch projections:

| Samsungball/function | ActualCPUball/primaryfunction |
|---|---|
| T2RESET# | G2DDR_RESETn |
| T3A13 | H3DDR_A13 |
| T7A14 | H4DDR_A14 |
| T8A8 | D4DDR_A8 |

`four-ball-primary-peer.json` binds actual endpoints, padXY,0/270-degree component projections and primary text/PDF digests. WrongZCE-column and incorrect four-function permutation controls reject. The unsupported earlier G2=A8/H3=RESET/H4=A13/D4=A14 lookup must not become a copperECO. A real reset/address miswire would not be a firmware-remap fix, but this four-ball failure is not present.

## Inheritance and release limits

Unchanged physical records preserve underlying geometric DRC/drill/connectivity/CAM evidence and HDMI routing evidence. They do not relabel an old Micron source-hash/BOM/body/assembly receipt as a fresh Samsung release. The candidate actual entrypoint must bind its exact source identity, explicit Samsung body/pin/land/mask/paste process review, newBOM, unchanged265supplierCPL, actual generated order files, readback/manifests and matching512MiB image. A wrong-plan alias replay must be recorded separately from corrected-input execution, not hidden.

Retained0.394mm lands versus supplier0.350mm reference do not automatically require an ECO; the coordinator's fresh manufacturer/process review governs that choice. Real solder/process yield, DDR training/calibration, boot, dynamicODT, exactPVT/IBIS, thermal and mountedHDMI testing remain first-hardware/qualification evidence. Under the user's accepted assumption-based prototype scope, those unmeasured physical facts are not circular prerequisites to merely publishing engineering files. Do not say every physical specification passed.

Machine evidence: `independent-review.json`, `four-ball-primary-peer.json`, `si-metrics-routes-peer.json`, fresh`output/images/bsp-validation.json`, `compiled-512-receipt.json`, SI completion/negative-control receipts and scripts. No heavy conversion, solver or build was rerun. Disk remained above the64MiB guard; source/build inputs were read only.
