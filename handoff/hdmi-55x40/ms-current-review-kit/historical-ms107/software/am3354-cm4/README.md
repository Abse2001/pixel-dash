# AM3354 CM4 Linux bring-up

This BSP targets the **1 mm AM3354BZCZD80 / MT41K512M16VRP-107 IT:P
module**, on the official Raspberry Pi CM4 IO Board. It is a first-board,
headless image, not a Raspberry Pi OS image. No assembled board has been booted.
Successful cross-compilation and static checks do not qualify DDR calibration,
power sequencing, connector mechanics or USB signal integrity.

**Hardware prerequisite:** use the revised fabrication files with the USB-ID
isolation cut. Published tscircuit 0.8.3 directly connected carrier pin101 to
AM3354 P16. Do not attach J11 to a PC with that revision. The revised module
leaves P16 electrically open, as required for AM335x USB device boot. Carrier
R8/R11 and U13 select J11 independently. USB host operation through the carrier
hub is unsupported on this peripheral-only revision.

## What boots

Buildroot 2025.02.20 LTS, U-Boot 2025.01 with the included board and USB-driver
patches, and Linux 6.12.117. The image contains a BusyBox shell, UART0 console,
USB Ethernet gadget, libgpiod tools, i2c-tools, usbutils and memtester. CPU speed
is fixed at 600 MHz, with VDD_MPU/VDD_CORE at 1.1 V; CPU frequency scaling and
suspend are disabled for initial qualification.

There is no eMMC or other on-module boot storage. Use the carrier's microSD slot.
ROM SYSBOOT = 0x4017 selects MMC0, SPI0, UART0, then USB0; the crystal is 24 MHz.
nRPIBOOT does not change that order. Raspberry Pi `rpiboot`, Pi boot firmware and
Pi device trees cannot boot this processor. Ethernet RJ45, CSI/DSI, PCIe,
wireless and USB host hub are not supported by this image.

## HDMI (HDMI board only)

On the HDMI board the AM3354 LCD controller drives a MacroSilicon MS7210
transmitter, which drives the carrier's HDMI0 connector. The image enables:

- the LCD controller (`tilcdc`, DRM) with `blue-and-red-wiring = "straight"`:
  16-bit RGB565 on LCD_DATA[15:0], matching the board wiring
  (LCD_DATA[15:11] red, [10:5] green, [4:0] blue). The framebuffer console runs
  at 16 bpp. Use RGB565 in user space: 24/32-bit formats would drive pins that
  are not connected;
- a fixed 1280x720p60 mode (74.25 MHz, active-low HSYNC/VSYNC, active-high DE),
  described as the MS7210's RGB input (`panel-dpi`). There is no EDID or hot-plug
  handling;
- the MS7210 control bus as a bit-banged I2C bus (`i2c-gpio`, about 100 kHz):
  SDA ball V8 (gpio1_5), SCL ball V7 (gpio1_1). The MS7210's SA pin is tied to
  GND, so it answers at 0x2B (0x56 8-bit) with 16-bit register addresses;
- the MS7210 reset, ball V17 (gpio1_27), named `HDMI_RST_N`. A 10 kohm pull-down
  holds the transmitter in reset until software releases it.

`/usr/sbin/ms7210-init` resets and programs the transmitter; `/etc/init.d/S60ms7210`
runs it at boot when the device tree has the `i2c-hdmi` bus (log in
`/var/log/ms7210-init.log`). Options: `--dry-run` prints every `i2ctransfer`
command, `--bus N` overrides the bus, `--no-reset` skips the reset pulse. Re-run it
after connecting a monitor if needed.

The register table is **not** from MacroSilicon documentation. It is the
50-write sequence of a public MS7210 FPGA design
(github.com/ccank/dynamic_vision_720p, `rtl/hdmi/i2c_ms7210_cfg.v`) that drives the
same input: RGB565 expanded to 24 bits with the low bits zero, 1280x720 at
74.25 MHz, active-low syncs, DE, address 0x2B, 16-bit register addresses. The
script replays it exactly, with its timing (reset, 5 ms settle, 6 ms pause before
the 21st write). The register meanings are undocumented here. The MS7210
interrupt pin is not connected, so there is no hot-plug handling.

To check on hardware:

- `ms7210-init` reports "MS7210 answers": the reset, 1.2 V rail and I2C work;
- picture stable: if not, try `pixelclk-active = <1>` in the device tree (that
  design delays the clock 45 degrees after data changes on the rising edge, which
  does not settle which edge the MS7210 samples);
- colours: red/blue swapped means the 16-bit wiring assumption is wrong.

On the pre-HDMI board these pins are unconnected; the LCD outputs are harmless
there, but this device tree is written for the HDMI board.

## Build

On an ordinary Linux build host with the Buildroot prerequisites installed:

```sh
./software/am3354-cm4/build.sh /absolute/path/to/build-work
```

The script downloads and verifies the pinned Buildroot archive, then builds the
BR2_EXTERNAL configuration in this directory. Source archives are checked by
Buildroot's hashes. `output/images/` contains `MLO`, `u-boot.img`, `zImage`,
`am3354-cm4.dtb`, bare `u-boot-spl.bin` for recovery, rootfs and `sdcard.img`. `verify.py` checks the actual compiled
configurations, image headers, partition contents and DTBs. Build output,
toolchains and downloaded sources are not tscircuit project inputs.

## Prepare the first board

1. Use current-limited carrier power. Confirm module 5 V, DDR 1.35 V, core/MPU
   1.1 V, 1.8 V and 3.3 V rails; capture cold/warm reset and nEXTRST timing.
2. Select matching voltages while **unpowered**: default module R_GPIO_3V3 and
   carrier R5 fitted, R_GPIO_1V8/R4 absent; reverse both for 1.8 V. Verify P16 is
   isolated from connector pin101 and that no external pull-up drives it.
3. Connect a UART adapter using the selected **3.3 V or 1.8 V logic**. Header
   physical pin8 is module TX (AM3354 E16); pin10 is module RX (E15); pin6 is GND.
   Cross TX/RX at the adapter. Do not connect adapter power or RS-232 levels.
   Terminal: **115200, 8N1, no flow control**.
4. Write `sdcard.img` to a removable card using a verified imaging tool. Confirm
   the selected device is the card; writing an image destroys that card's data.
   Re-read and compare the written image. Insert it into the unpowered carrier.
5. Power up and capture the entire UART log. Expect SPL, `DRAM: 1 GiB`, U-Boot,
   Linux 6.12.117, then an `am3354-cm4 login:` prompt. The prototype's serial
   account is `root`, initially without a password. Set a password immediately
   with `passwd`. No SSH server is enabled by default.

The 64 MiB FAT32 partition contains MLO first, u-boot.img, zImage and the custom DTB.
U-Boot loads Linux from MMC0 partition1 and rootfs from `/dev/mmcblk0p2`.
The SD bus is fixed at 3.3 V, 4-bit and capped at 25 MHz for initial bring-up.
No stock BeagleBone EEPROM autodetection, card-detect, write-protect, eMMC or
Ethernet PHY configuration is used.

## DDR qualification is still required

The fitted RAM is a **single-rank TwinDie device: two 4-Gbit x8 dies, one CS,
16 row bits, 10 column bits, eight banks, 1 GiB**. It supports the TPS65217D's
1.35 V DDR rail. The port uses 400 MHz DDR clock, CL6/CWL5, conservative
350 ns tRFC / 360 ns tXSNR, and 3.9 us refresh for temperatures above 85 C.
40-ohm SDRAM drive and the existing AM335x I/O drive setting are retained.

The TI reference PHY ratios are initial values, **not calibrated board values**.
SPL checks walking data bits, six memory patterns and the 1 GiB address
geometry, and stops on failures or aliasing, but that is not an
eye-margin or stress test. Before accepting the first board, calibrate the PHY
against this exact layout, then run repeated cold/hot boot, U-Boot memory tests
and `memtester 768M 10` in Linux while checking the kernel log. Do not infer
operating-temperature margins from a successful single boot. Record the working
ratios, voltage measurements, board serial and UART logs before calling the
module Linux-qualified. The locked DDR copper must not be rerouted to do this.
If SPL stops before U-Boot, rebuild with updated PHY ratios in the board patch
and load bare SPL through ROM UART recovery. That permits initialization work
without depending on an already working DDR-resident bootloader. Do not bypass
the SPL memory checks to conceal a failing PHY setting.

## USB device operation and SD flashing

Power the carrier normally; J11 alone does not power this module. With the
revised hardware, connect J11 to a PC. Linux loads `g_ether` and assigns
192.168.7.2/24 to usb0. Assign 192.168.7.1/24 to the host's USB Ethernet interface
and ping 192.168.7.2. The prototype MAC addresses in `S40usbnet` are locally
administered; assign unique values before deploying multiple modules together.

To expose the **whole microSD card** for flashing, interrupt U-Boot on UART and
run:

```text
mmc dev 0
mmc rescan
ums 0 mmc 0
```

The host sees a USB disk. Identify it carefully, write and verify the image,
then eject it. Stop UMS with Ctrl-C and reset the board. Do not expose a mounted
Linux rootfs as USB mass storage while Linux is running. U-Boot also includes
DFU support; UMS is the simpler recovery workflow once U-Boot is running.

For a completely unbootable card, remove it before reset to let ROM fall through
to UART0/USB0. UART ROM accepts bare `u-boot-spl.bin` using XMODEM; SPL then loads
`u-boot.img` using YMODEM. Use the bare SPL binary, not SD's MLO header. ROM waits
only briefly, so start the receiver/host tools before reset. Reinsert an SD card
once U-Boot is available, then use UMS. A USB-only ROM path requires a Linux host
with TI RNDIS + BOOTP/TFTP setup: ROM receives bare SPL, which re-enumerates and
requests u-boot.img. This is **not USB DFU in ROM**. See TI's official network
boot guide before setting up that host; the exact host enumeration path still
needs validation on the prototype.

## References

- TI AM335x TRM, boot chapter26 and EMIF chapter7:
  https://www.ti.com/lit/ug/spruh73q/spruh73q.pdf
- AM3354 electrical limits, especially USB0_ID:
  https://www.ti.com/lit/ds/symlink/am3354.pdf
- TPS65217D reset defaults and protected voltage registers:
  https://www.ti.com/lit/ds/symlink/tps65217.pdf
- Micron exact single-CS TwinDie geometry and voltage compatibility:
  https://s3.amazonaws.com/snapeda/datasheet/MT41K512M16VRP-107_IT-P_TR_Micron_Technology.pdf
- TI USB ROM network-boot host setup:
  https://software-dl.ti.com/processor-sdk-linux/esd/docs/06_03_00_106/linux/How_to_Guides/Host/How_to_Setup_Ubuntu_1404_Network_Boot.html
