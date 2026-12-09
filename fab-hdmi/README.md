# Validated 1.0 mm prototype fabrication package (HDMI board)

The local release gate passes. No assembled board has been powered or qualified.
Use one complete assembly folder; never mix its BOM/CPL/paste with the other option.

This revision isolates AM3354 analog USB0_ID from carrier pin101 with a 0.40 mm
copper gap. USB0 is device-only; J11 may connect to a PC after assembled-board
checks. The carrier USB host hub is unsupported. Older tscircuit 0.8.3 lacks
this fix and must not be used for J11 boot. Linux BSP and first-board procedures
are in `software/am3354-cm4/` on GitHub; they are not tscircuit build inputs.
DDR calibration and hardware Linux boot remain unverified.

| Assembly | Module fitted | Module empty | Official CM4 IO Board fitted | Carrier empty |
|---|---|---|---|---|
| gpio-3v3 (default) | R_GPIO_3V3 | R_GPIO_1V8 | R5 | R4 |
| gpio-1v8 | R_GPIO_1V8 | R_GPIO_3V3 | R4 | R5 |

Change both selectors only while unpowered. Use YAGEO PT0402-R-070RL,
LCSC C2129351, maximum 10 milliohms; generic 50 milliohm jumpers are not equivalent.
GPIO_VREF pin 78 is isolated. External peripherals must match the selected voltage.

## Required factory process

55 x 40 mm, six layers, 1.0 mm, ENIG, 0.10 mm through drills,
epoxy-filled/copper-capped via-in-pad. Preserve the checked stackup and all locked
copper. Do not enlarge DDR vias, change layer spacing, or repair locked copper.
Outer prepreg: 1080 or 3313 (2116 only under the existing SI cases); no 7628.
Ask the factory to confirm this actual six-layer stackup and fine-drill/via-in-pad
process before submitting the order. A 1 mm thickness quote alone does not confirm
these processes or their cost. See the repository module README and si/README.md.

The 112 conservative courtyard overlaps (104 original, 8 at the HDMI cluster) were reviewed against maximum body
envelopes: no physical body overlap, minimum calculated gap about 0.146 mm.
The full review is in verification/courtyard-exceptions.json. The assembly factory
must accept this dense placement/process; do not move locked support components.

## Qualification and limitations

Carrier output load: 600 mA total across 3.3 V and 1.8 V. DC reports cover both
GPIO options, temperature/tolerance corners and PCB distribution; connector contact
loss, ripple and transients require measurements. GPIO load limits also apply.

Before relying on carrier operation, measure startup/shutdown, rapid restart,
reset delay, output/GPIO levels, thermal performance and DDR operation on a
current-limited prototype. Confirm connector seating, standoffs and screw engagement:
this board is 1.0 mm; the official CM4 PCB is 1.2 mm. AM335x bootloader, DDR setup,
pin mux and operating-system support are required. Raspberry Pi firmware does not
run this module, and unsupported CM4 peripherals remain unconnected.

Both assembly folders use identical copper/drills/mask/outline; only selector
population and top paste differ. Each contains the audited fabrication ZIP, BOM,
CPL, pin map, placement-pad orientation data and independent CAM audit.
The release manifest hashes every supplied artifact. No actual order was placed.

## HDMI variant

This package is the HDMI board: MS7210 HDMI transmitter on the tab, driven from the
AM3354 16-bit RGB565 LCD bus, with its own TLV75512 1.2 V regulator, DDC/CEC/HPD level
handling and ESD (source/pipeline/module/hdmi/README.md). The release gate is
check-order-readiness-hdmi.py: 187 connected nets, the measured DDR rule
(check-ddr-measured.py) and the documented HDMI copper delta against the pre-HDMI
board (check-hdmi-copper-delta.py). TMDS, LCD-bus and DDR SI are simulated only;
an HDMI monitor test on assembled hardware is still required, and the Linux device
image enables the LCD controller at 1280x720p60 and programs the MS7210 at boot
with ms7210-init. Its register table comes from a public MS7210 design with the
same input, not from MacroSilicon documentation, so the first monitor test is the
proof (software/am3354-cm4/README.md).
