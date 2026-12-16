# Actual MS107 EMIF command-timing review

The actual compiled MLO constants support CL6/CWL5 and the listed command-timing minima at nominal 400 MHz. This is a command-register review, not a DDR setup/hold, boot or temperature qualification. No firmware/native change was made.

`decode-compiled-ddr.py` was rerun against the retained ARM board object, linked SPL, bare SPL and actual MS107 MLO. Its complete output was byte-identical to the committed `e59fe665…` receipt. The new decoder pins that receipt, actual literal values and 400 MHz PLL decode; changed-literal/clock controls reject before reporting.

| Parameter | Compiled effective value | Applicable primary minimum/reference |
|---|---:|---:|
| tRP / tRCD | 15 / 15 ns | 13.91 / 13.91 ns |
| tWR | 15 ns | 15 ns |
| tRAS / tRC | 35 / 50 ns | 34 / 47.91 ns |
| Four-activate pacing | 40 ns | 30 ns x8 tFAW; controller reg_t_rrd encodes tFAW/4 |
| tWTR / tRTP | 10 / 10 ns | max(4 CK, 7.5 ns) = 10 ns |
| tXP / tCKE | 7.5 / 7.5 ns | max(3 CK, 7.5 ns) = 7.5 ns at DDR3L-800 |
| tRFC | 350 ns | 260 ns for each 4Gb die; conservative 350 ns also meets generic 8Gb row |
| tXSNR | 360 ns | max(5 CK, tRFC + 10 ns); 270 ns using die minimum, 360 ns with configured 350 ns RFC |
| tXSRD | 512 CK / 1280 ns | tDLLK = 512 CK |
| ZQCS / ZQCL / ZQINIT | 64 / 256 / 512 CK | 64 / 256 / 512 CK |

The exact TwinDie primary (Rev C, p1) says two 4Gb **x8** dies and explicitly delegates unspecified electrical/timing specifications to MT41K512M8. The applicable -107 speed-bin table permits CL6/CWL5 at tCK 2.5–3.3 ns (base Rev I p77), so nominal 2.5 ns is an allowed setting. This does not measure actual clock/jitter or turn source impedance models into calibrated PHY guarantees. Initial PHY ratios and the separate static-analog/DQS results remain conditional as documented in their own packets.

`REF=0x618` is 1560 clock periods = nominal 3.900 µs. The anti-lockup minimum clamp is 1142 periods, below 1560. The exact primary 32 ms/8192 rolling-window basis is 3.90625 µs; the printed 3.9 µs is rounded. Thus nominal external refresh satisfies that basis, with 6.25 ns per-period difference. This is not a measured oscillator/rolling-window guarantee. No hypothetical crystal error has been invented here. ZQCS period is 19428 refresh intervals = 75.7692 ms, within the TRM's stated 256 ms scheduling range. CS0 and exit-ZQCL are enabled; CS1 and dual calibration are disabled. tRASmax field is 0xF, as required by the TRM for DDR3. PHY DLL unlock field5 represents 640 clocks, not six clocks; no independent minimum was assigned to it.

## High-temperature/self-refresh boundary

Actual `MR2=0x400` sets dynamic write RTT120; **SRT=0 and ASR=0**. A faster external refresh rate does not enable extended-temperature self-refresh. Exact TwinDie p10 note4 says case TC above 85°C requires 2x external refresh and SRT or ASR enabled. The base p181 explanation specifically disallows self-refresh above85°C with both bits clear. Accordingly the present image must not be advertised as qualified for the full95°C case envelope; its README's broad “covers >85 C” sentence is incomplete. The present command review uses TC≤85°C as the unambiguous normal self-refresh boundary. That is a component-case boundary, not a newly specified ambient requirement or whole-board rating.

The captured real SPL disassembly/source shows: the EMIF4D `config_sdram` path writes timing, refresh and ZQ but does not select self-refresh; documented PWR_MGMT_CTRL reset0 has LP_MODE0. The alternative 4D5 routine writes0xA0, also LP_MODE0. Neither branch selects automatic self-refresh. Hardware register readback was not performed; boot/reset provenance and any external monitor actions are not measured. Current Linux has CONFIG_SUSPEND, CONFIG_CPU_IDLE and CONFIG_TI_EMIF disabled; CONFIG_PM remains enabled for runtime device PM. Therefore a self-refresh command is not established merely by CONFIG_PM. AM33xx sleep assembly contains self-refresh support, but that source's existence is not proof this image invokes it. No guarantee is made for an unreviewed future suspend/clock-stop/shutdown path. Enabling such a path or claiming TC>85°C requires explicit SRT/ASR and exit/retention review first.

Reserved fields received a separate source review after the timing decode. TRM Table7-230 labels TIM2[27:25] reserved R/W with reset2, and Table7-232 labels TIM3[23:21]/[14:13] reserved R/W with resets7/3. These tables give no must-preserve-reset instruction; actual3/0/0 therefore differs from reset but is not, by that fact alone, an explicitly prohibited write. The TRM revision history records the 2016 change of TIM2[27:25] to Reserved.

The exact retained TI-authored U-Boot2025.01 `ddr_defs.h` supplies `MT41K256M16HA125E_EMIF_TIM2=0x266B7FDA` and `TIM3=0x501F867F`. Both reserved-field patterns match the current MS107 literals exactly (including TIM2=3 and TIM3 zeros). The entire differences are defined tXSNR/tRFC fields, each increased90ns for this board. Several other DDR3 reference definitions in that header also use this pattern. This is positive reference-programming provenance, so there is no demonstrated reserved-write violation or justification for speculative firmware cleanup. It does not assign undocumented silicon functions to those bits. `reserved-fields-review.json` and the exact hash-bound reference header preserve the distinction. A fresh public TI cgit retrieval returned HTTP403 and was not used as evidence; the already-pinned build-source header is the reference actually inspected.

## Primary and artifact binding

- TI SPRUH73Q SHA `4c069cba3fe69df2f4873dad424536d27cc49450429d23120dad383f1d832c07`: pp935,937,939,941,943–944,960; MR2 mapping p922.
- Exact TwinDie Rev C SHA `b3a96043ad46a6e18c5ff53c95afd37ff33103efbb085b8bb566c4923ce895c0`: p1 delegation, p10 temperature note.
- Applicable 4Gb Rev I SHA `55bb327511103b8af777740587172255fd70908cd29bf36fde5c8f05a359e852`: p77 -107, pp82–84 command/calibration/refresh, p181 SRT/ASR.
- Actual MS107 MLO SHA `b32ea3c2a8fa7d1680aca0cd61140a97522297aa05bff5cbd0b3771d68b592b6`; full image SHA `7b9c315cdb1aeb5f2fa6b8fa3218053ae1d24833d0f48daeb34958d3db6b17eb`.
- Hardware context remains final4f native; source, compiled object, linked ELF and MLO identity are in the referenced existing receipt. This review does not alter or replace the 107 software-check evidence.

Replay: `python handoff/hdmi-55x40/ms107-emif-timing/decode-timings.py`. Output must match `timing-decode.json`. Runtime/source hashes and actual SPL excerpts are preserved alongside it. No on-target readback, retention test, calibrated DDR eye or thermal measurement has been performed.
