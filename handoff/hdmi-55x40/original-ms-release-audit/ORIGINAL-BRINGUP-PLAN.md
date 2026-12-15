# Original MS7210 bring-up and production evidence sequence

This plan targets original957 and its explicitly selected C27 fitted output:
default3.3V5f0dbdcc… / optional1.8V850e9f8c…. Use the matching MS103 image
077e0f81…cb39e7. The two NOT-MEASURED JSON templates bind these identities,
recipe values and image; they deliberately keep receiver limits/captures/serial
unknown and both fail the existing readiness checker. They are not test results.

1. **Identity and unpowered population.** Record board serial, actual native/
   Gerber/BOM/CPL digests, voltages and physical fitted part/value photograph.
   Default module R_GPIO_3V3/carrierR5 fitted, R_GPIO_1V8/carrierR4 absent;
   reverse both only while unpowered for the1.8V profile. Keep P16 isolated
   from connector101. Verify reset pull-down and clamp/DNP recipe against the
   chosen fit. C13 remains27pF unless a separately reviewed C24 delta is chosen.
   Do not infer the populated board merely from a source file.
2. **Instrument and source readiness.** Calibrate voltage/time/probe loading,
   current shunts, thermal method and uncertainty. Declare selected ambient,
   enclosure/airflow and external carrier load. Current-limit power and measure
   individual connector-feed/return currents; do not assume equal sharing or
   treat600mA rail stress as a certified connector rating. Keep external
   loads absent until their actual operating envelope is accepted.
3. **Power/reset before normal boot.** Start without the SD card. Capture5V,
   DDR1.35V, core/MPU1.1V,1.8/3.3V and GPIO_IO at actual endpoints, startup,
   reset/nEXTRST and discharge/brownout. Initial project GPIO rail windows are
   3.135..3.465V for3.3V,1.710..1.890V for1.8V; include uncertainty and dynamic
   extrema, not only DC averages. Other rail limits come from the selected
   component/processor specifications. Reset alone does not prove all LCD
   inputs are electrically safe; do not activate the receiver without accepted
   pin51/interface limits and planned capture conditions.
4. **Controlled boot readiness.** UART uses the chosen1.8/3.3V logic, header8
   moduleTX/E16, header10 moduleRX/E15, header6GND;1152008N1, no adapter power
   or RS-232. Re-read the programmed card and compare image bytes. Capture SPL,
   U-Boot, DRAM size, Linux and boot failure messages. The compiled U-Boot has
   CONFIG_VIDEO unset; confirm that stage before relying on no display output.
   Normal Linux brings up LCDC and S60ms7210 automatically programs/releases
   MS7210: there is no disabled-video promise for this original image. A debug
   boot path must therefore be reviewed before using it as a boot-only test.
   Do not silently substitute the ADV disabled-video image.
5. **Actual boot/DDR evidence.** Record PRCM/LCDC/L3/OPP supplies and clocks,
   reset, DDR training/configuration readback, memory size and sustained memory
   stress at the chosen corners. The retained103 static checks and prior DDR
   simulation are prerequisites, not hardware boot or PHY-calibration logs.
6. **PCLK/data capture.** In original coordinates, receiver pin51/PCLK pad
   pcb_smtpad_1202 is at(−12.075028,−16.550058). Pin52/D8 pad1201 at
   (−12.075028,−16.049932) is externally grounded DATA, not dedicated silicon
   ground. EP65 pad1156 is centred(−16.550254,−13.8). Select an actual adjacent
   ground stitch/EP reference and document the probe return/load. Capture pin51,
   local receiver supplies and data relative to PCLK, rising/falling edges,
   independent switching patterns, timing/overshoot/settling and powered/off
   clamp currents. Compare to an explicitly accepted guaranteed/characterized
   limit source; do not insert guessed VIH/VIL or simulation timing as a
   production guarantee. The24pF experiment does not remove this requirement.
7. **Thermal/rail transients.** For1.8V GPIO, capture TLV75518 input/output/ground
   current and rail droop at the actual load. Bound junction temperature plus
   uncertainty≤125°C using a justified mounted thermal method, not a package-top
   reading alone. For default3.3V GPIO, that loaded1.8V-LDO estimate does not
   apply; still capture PMIC, HDMI1.2/3.3 LDO, CPU and local capacitor/connector
   temperatures and startup/load-release. Use actual source/load dependencies,
   not the hypothetical85°C ambient as an invented requirement or rating.
8. **HDMI functional and release evidence.** Capture initialization/I2C results,
   EDID/HPD/DDC behavior, intended mode/pattern, clock/data receiver/transmitter
   waveforms and cold/warm resets/hotplug. User acceptance of−44.76dB TX2 pilot
   energy convergence is preserved for that metric; it neither becomes−50dB nor
   gives an unrelated5dB tolerance to electrical limits. Bind all accepted
   records to the same final fitted revision, hardware serial, instruments,
   software image and operating profile before release review.

Remotely ready: exact matching engineering image, known recipes, source/image
hash checks, original connectivity receipts, C24 in-memory identity experiment
and missing-evidence inventory. Physical captures and missing receiver
guarantees remain unrecovered. No build, source/native change, order or
hardware pass is included in this plan. Manufacturing HOLD.
