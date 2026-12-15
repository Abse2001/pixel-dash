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
legacy fallbacks. The old ignored-flags decision fails the MS-DT vector.
The main verifier additionally requires the real kernel patch, actual
compiled driver object and explicit DTB edge selection. The preliminary
host test passes; a real new kernel/image build is still required before
calling these candidate source changes a completed software artifact.

This corrects deterministic configuration propagation. It does not establish
receiver VIH/VIL, EP65/package bounds, actual pin51 setup/hold or the
undocumented MS initialization registers' internal sampling selection.
Half-cycle phase intent is not a fabricated electrical timing margin. Board
register/clock and mounted captures remain required. No manufacturing or
hardware-boot approval is included.
