# Original routed MS7210 board — release evidence audit

The original board remains the exact recovered native957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8.
It was not replaced by the unfinished ADV board. The preserved fitted outputs
are1.8V850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33
and3.3V5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e.
Actual archived rendered-metal checks report206 nets, zero opens/shorts for
both. Thus “fully routed original board” and “not qualified to order” can
both be true. The ADV disconnected-net/unplaced-part counts do not describe
this original board.

The exact native's population defaults to R_GPIO_3V3 fitted and R_GPIO_1V8 DNP.
The TLV75518 device remains physically present. The generator produces the
separate1.8V selection; it must not be silently substituted for the3.3V fit.

## Original fitted voltage boundaries

The1.8V fit loads TLV75518PDRVR with modeled262.044mA. With3.432V input,
1.764V regulator reference output and1mA engineering ground-current allowance,
dissipation is.440521W. At the JEDEC DRV reference100.2°C/W and hypothetical
85°C ambient, Tj=129.140°C exceeds125°C by4.140°C. This arithmetic is valid;
the PCB's actual theta and loaded ground-current maximum are not established.
Zero-margin allowable ambient under exactly those assumptions is80.860°C;
that is not a board operating rating. At85°C, theta would need≤90.802°C/W
before measurement uncertainty. A mounted junction/power/thermal-path bound
is needed. No pin-compatible regulator substitution is adopted.

The3.3V fit does not use that loaded1.8V GPIO path. The129.14°C result therefore
does not establish a3.3V-fit GPIO-LDO thermal failure. It also does not qualify
the other regulators, PMIC or CPU thermally. The separate MS HDMI LDOs remain
TLV75512PDBVR and TLV75533PDRVR; keep their loads/package columns distinct.
All board thermal envelopes must cover the actual assembly, CPU D-grade90°C
junction ceiling, temperature-rated passives, enclosure and uncertainties.
The user did not specify85°C ambient; it was a harsh comparison screen.

Full archived static power cases pass the repository model. GPIO1.8 low DC
is1.733648V (23.648mV model margin); GPIO3.3 low DC is3.139155V (4.155mV model
margin). The3.3V upstream modeled load394.743mA has only5.257mA to its400mA
screen. The later1.8V-model input correction adds1mA upstream and leaves
other rails unchanged. These are conditional DC screens, excluding contact
resistance/ripple and using stated regulator/load assumptions. They are not
guaranteed production DC/transient/thermal results. The separate connector
review also applies to the original600mA carrier stress: total modeled VIN
1.835A exceeds six×.3A even before unequal-sharing analysis. This can motivate
an explicitly bounded original-board operating/load envelope. Exact nativeJ1
also assigns3.3V to pins84/86 and1.8V to88/90. A600mA rail load equals
two×300mA only under ideal equal sharing; that sharing is not guaranteed by
the archived solver, which excludes contact resistance. This does not
authorize silently adopting the ADV/AUX architecture or reducing a feature.

## PCLK and MS7210 receiver evidence

Exact pin51 is PCLK, connected through R_LCD_PCLK_SRC. Pin52 is data D8 tied
externally to GND, not a dedicated silicon ground; EP65 is ground. Keep that
distinction in receiver-return modeling and mounted probing.

The manufacturer-authored MS7210 PDF reviewed through the C2914249 link
identifies the correct part/pins but supplies no numerical guaranteed PCLK
VIH/VIL, input admittance, powered/unpowered clamp current or complete
production-corner receiver model. Timing table11.1 is explicitly simulation-
derived (setup.879ns/hold.22ns). Those values cannot be promoted to measured
production guarantees. No new such limits were recovered by this audit.
The saved source-recheck documents the403 local-byte fetch limitation rather
than inventing a PDF hash. Missing public guarantees are an evidence gap,
not automatic permission to redesign the board.

The stock fitted values are51Ω/412Ω/487Ω for1.8V and52.3Ω/750Ω/511Ω plus
BAT24-02LS E6327 for3.3V. Both retain C9=20pF and C13=27pF. The original
reduced-model diagnostic gives only19.36ps setup margin for1.8 nominal;
3.3V weak cases fail by84.89..99.89ps. Those results are model scope, not a
measured board verdict. An external clamp alone does not establish pin51
junction current/stress; BAT24's4V limit needs its junction waveform.

The existing-land C13→24pF candidate is a minimal MS-only path. Its archived
extended tolerance diagnostics pass selected eight-anchor/end-point cases,
with roughly38..39ps minimum setup margin. The archives explicitly retain
sectional/package/coupling/PDN assumptions and incomplete switching coverage.
The Fenghua0402CG240J500NT/C285039 listing confirms24pF±5%,50V,C0G0402,
but manufacturer drawing/land/process verification and fitted parasitics
remain open. The archived substitution preserves copper/paste/placement and
is reversible; it is not adopted on original957 here. It cannot by itself
close missing receiver limits, calibrated field extraction or mounted tests.

## Original boot-image status — corrected

The current canonical MS7210 source already has a matching completed103-check
engineering image with Linux74.25MHz cap. The older102-check image is historical;
the main handoff's earlier statement that the new capped image still needs
building is stale. This audit independently re-hashed all15 current software
inputs and streamed the compressed image to verify its raw image hash. All
match the retained103-check receipt. No duplicate build was run.

Compressed image6,305,204B SHA077e0f8126b84a47fd644d5b2b98fba18f6b387b2443bc7faab9b3f5fccb39e7;
raw202,375,168B SHAa360c72213d919424d637fb5ad19bd1764590e74531e31605632725d6a65b500.
The actual wrong-cap compiled-DTB control rejects74.25→148.5MHz and image/DTB
mismatch. CPU600MHz/source OPP setup is not physical LCDC/L3 supply/clock
readback. Public copied MS initialization-register semantics also remain
unverified by a manufacturer guarantee.

“Image built/verified” does not mean “board booted.” Both original image
receipts explicitly say hardwareBootTested=false and ddrPhyCalibrated=false.
No accessible physical boot trace was recovered. The separately named ADV
VGA/disabled-video image targets changed hardware and must not be treated as
the original board's firmware. The original MS103 artifact remains the
matching engineering image. BR2_REPRODUCIBLE is off; exact bytes are retained
without an independent byte-for-byte rebuild claim.

## Why ADV was pursued, and the narrow original-board path now

ADV was explored as a separate transmitter with public interface/model data
when the missing MS receiver guarantees and1.8V thermal screen prevented a
release claim. Its1.8V interface then required translation, power and OE work,
which grew into a replacement design. That engineering detour did not arise
from the original board becoming unrouted and was not required to preserve it.
The original remains active; ADV/TMUX expansion is paused.

Remotely actionable original-only work is to pin the exact fitted variant,
complete the C24 manufacturer's package/land/sourcing evidence, reproduce its
minimal delta and diagnostic inputs, preserve receiver-source findings, and
stage original-board bring-up against the matching MS103 image. Existing
native/CAM/DDR receipts must retain their exact revision/assumption scope.
No new IC architecture or regulator substitution is necessary to do that work.

Irreducible release evidence remains guaranteed receiver limits (or an
explicitly narrower, reviewed characterization basis), mounted pin51/data/
rail/return-path measurements across selected corners, actual thermal bounds
for the chosen load/ambient/fit, and physical boot/DDR/HDMI tests. A bench
sample qualifies the measured conditions, not all production corners by itself.
The historical TX2−44.76dB pilot has been accepted by the user; it is not
silently relabeled−50dB or used to imply unrelated gates passed.

This is a read-only audit. Original source/native/image bytes are unchanged.
No order, vendor contact, new audience, or manufacturing approval occurred.

Evidence: release-replay/RESTORED-ASSEMBLY-BINDING.md,
restored-assembly-binding.json, restored-fitted-native-connectivity-summary.json,
thermal-review/{README.md,screen-review.json,model-consistency-summary.json},
full-dc/full-static-summary.json, ms7210-cap-replay/{README.md,bsp-validation.json,
completed-image-receipt.json,clock-negative-control.json},
pclk-24pf-{assembly-verification,sensitivity-evidence}.tar.gz,
exact-recovery/coordinator/MS7210-SOURCE-RECHECK.md and candidate-index/README.md.
Fresh software/image identity evidence is bsp-readonly-revalidation.json here.
