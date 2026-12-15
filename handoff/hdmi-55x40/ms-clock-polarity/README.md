# MS7210 clock-edge propagation software fix — engineering candidate

Hardware context is routed RAW0358325d… derived from original957. No chip,
copper, passive value or fitted PCLK network is changed. The four-component
historical fit is not adopted. Existing MS103 bytes and their103-check receipt
remain preserved separately.

The current DTS already requests `pixelclk-active=0`. Linux6.12.117's OF
parser converts this to falling-edge data drive; absent `syncclk-active`
inherits that edge. `panel-simple` forwards both flags to connector display
information. But tilcdc's panel/bridge path selects `panel_info_default`,
which leaves pixel-clock inversion and sync edge zero. Its modeset uses
those legacy fields and ignores connector flags. The103-check verifier
validated DTB contents but did not test propagation to actual driver logic.

TI SPRUH73Q page1979 Table13-26 defines IPC/bit22:0 drives data on rising
LCD_CP,1 drives on falling; sync-control25/edge24 likewise select sync launch.
Public MS7210 B/0 page14 Figure4 places SDR setup/hold around rising PCLK.
The two primary PDFs were retrieved normally and visually inspected; hashes:

- TI SPRUH73Q:4c069cba3fe69df2f4873dad424536d27cc49450429d23120dad383f1d832c07.
- MS7210:be817ef43ceafac1178a734c21081295fef005a783e99a6f52ef666c146931d2.

MS PDF metadata says MS1820 while its body identifies MS7210; it has22pages.
Poppler reports malformed stream lengths but renders the actual timing page
legibly. No guarantee or repaired PDF bytes are fabricated. The old403 local
fetch limitation has now been resolved by a normal public-URL fetch.

The minimal Linux patch honors explicit connector pixel/sync launch flags
and retains legacy panel defaults when flags are absent. On this existing
DTS the resulting register polarity mask is0x03400000 (IPC22,sync24/25),
instead of the old0x02000000. No timing property,720p60 mode, RGB565 wiring,
CPU clock or MS7210 register sequence is changed.

`verify-clock-polarity.py` compiles the actual resolver function extracted
from the patched kernel source, with the actual kernel structure/constants.
Eight primary-derived register vectors cover both edges, mixed edges and
legacy fallbacks. Contradictory positive+negative flags retain the legacy per-field value; malformed combinations are not validated as an error. The current canonical negative-edge-only DT is covered. The old ignored-flags decision fails the MS-DT vector.
The main verifier additionally requires the real kernel patch, actual
compiled driver object and explicit DTB edge selection. The real ARM driver object now compiles and passes these checks. The actual
`build.sh` entrypoint completed with107/107 checks PASS, then finished image
compression; `bsp-validation.json` and `completed-image-receipt.json` bind the
17 source-file hashes, artifacts and actual compiled object. This replaces
the source-only status, while the old MS103 image remains separately preserved.

This corrects deterministic configuration propagation. It does not establish
receiver VIH/VIL, EP65/package bounds, actual pin51 setup/hold or the
undocumented MS initialization registers' internal sampling selection.
Half-cycle phase intent is not a fabricated electrical timing margin. Board
register/clock and mounted captures remain required. No manufacturing or
hardware-boot approval is included.

The retained new engineering image is `MS7210-74M25-FALLING-DRIVE-ENGINEERING-NOT-HARDWARE-BOOTED.img.xz` (6,305,696 bytes), SHA256 `7b9c315cdb1aeb5f2fa6b8fa3218053ae1d24833d0f48daeb34958d3db6b17eb`. Stream decompression matches tested raw202,375,168-byte image SHA256 `5b7a5f6e2d78c9d4b564302e6547ac0b02f9bb7d5f5586310fb37519a1cbcfa9`. KernelzImage is `3c61b33781524035cd3688228e1284129d5f18ccc97eed1eea43e8f86be0fda6`. MLO, SPL, U-Boot and DTB are byte-identical to the prior MS103 release. The actual Linux configuration remains exactly `9f0d11d28e064c8e8eed196808c0f57cd76287b8a43280f65119b8ee9e32fae7`; 600MHz OPP100, GPIO3.3V, RGB565 and74.25MHz/720p60 are unchanged.

Hardware context is final4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6: its only differences from routed035 are200 approved connector paste aperture dimensions. No fitted four-part PCLK cohort or C24 component change is adopted. The image is compatible with that unchanged source/port/copper context; software validation is not a board power/timing/thermal pass. Original contact-current, mounted thermal, pin51 input/package-reference, DDR calibration and assembly process checks remain separate. The image retains original automatic S60ms7210 startup; it is not an OE-disabled first-power safety image.

The build reused only a disposable common-source kernel compile cache to save disk. Before building, exact MS configuration/DTS and all four ADV-modified driver files were restored, and copied display-driver objects removed; no ADV image/configuration was adopted. Pinned-archive restoration recovered pruned Kconfig/Makefile/script/DT-binding inputs when needed. Actual Kbuild then rebuilt the ARM kernel, driver and linked System.map, and the full entrypoint generated and checked the on-card filesystems. Logs and restoration receipts are retained. Those staging helpers describe this workspace's disk-limited recovery, not prerequisites for a fresh build. In a complete repository checkout, use `JOBS=1 software/am3354-cm4/build.sh /absolute/build/work`; the canonical entrypoint downloads full pinned sources and applies the committed Linux patch. Do not use the old MS103 verifier with this new image.

BR2_REPRODUCIBLE is unset. These are repeatable pinned-input build instructions; byte-for-byte reproducibility across independent full builds has not been established. The exact tested image is retained for that reason. Its built project target filesystem showed no host credential/personal-data injection; the receipt scopes that review. No raw202MB image, full buildtree or private primary-PDF dump is published in this packet.

The separate [on-target readback handoff](ON-TARGET-CLOCK-READBACK.md) uses the existing driver debugfs interface with explicit runtime-PM/active-display conditions. Seven parser fixtures independently replayed; no actual board readback or hardware-provenance claim was made.
