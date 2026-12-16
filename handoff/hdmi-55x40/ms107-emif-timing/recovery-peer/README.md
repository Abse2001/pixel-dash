# Independent compiled EMIF command review

The actual MS107 source/object/linked SPL/bare SPL/MLO decoder was freshly rerun and its complete output again matched the frozen compiled receipt `e59fe665…` byte-for-byte. The separate timing decoder output also matched byte-for-byte. The peer independently recomputed cycle/ns values, 3.900us nominal refresh versus the32ms/8192=3.90625us reference, ZQ pacing, MR2 SRT/ASR bits, all runtime source/config hashes and two actual changed-input rejection controls.

TRM935/937/939 timing-field definitions, exact TwinDiep10 and base DDR3Lp181 self-refresh conditions were reviewed against the pinned primary PDFs. Nominal command minima pass; no numeric source slew/PHY timing calibration is inferred. The PHY DLL unlock quantity is reported but has no independently established minimum here.

The peer also matches the complete TI-authored reference header to the actual retained U-Boot build input. Every reserved mask matches; all actual-versus-reference differences are defined XSNR/RFC fields. This is positive programming provenance, not a new undocumented bit-function guarantee or a demonstrated prohibited write. No reserved-bit cleanup is justified solely by reset differences.

Current MR2 SRT/ASR are both clear. Linux SUSPEND/CPU_IDLE/TI_EMIF are disabled, and the reviewed boot functions do not select automatic self-refresh. These source observations are not live register readback. Full high-case-temperature/self-refresh, future sleep paths, oscillator/jitter, boot, setup/hold, retention and physical calibration remain unqualified. No firmware, image or native file changed.

Run `review-emif-timings.py PACKET_DIR OUTPUT_JSON` using the retained actual build sources/configuration. No build or field solver is invoked. The original owner manifest and frozen42-file review-kit pins remain unchanged.
