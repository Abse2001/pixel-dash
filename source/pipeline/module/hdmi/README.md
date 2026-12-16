# HDMI routing and release checks

> **Historical notes below:** the withdrawn layout and old release instructions are archived, not current package, drilling, control-pin or firmware authority. The current routed MS7210 board uses QFN64 + exposed pad65; all1,027 via holes are0.150mm (1,015 lands0.250mm and12 lands0.300mm). Current MS108 uses SDA V8/GPIO1_5, SCL V7/GPIO1_1 and reset V17/GPIO1_27. Initialization is a one-shot userspace script; hotplug/status polling is not implemented. See the [current reviewed kit](../../../../handoff/hdmi-55x40/ms-current-review-kit/README.md) for exact artifacts and remaining holds.

The 55 × 40 mm layout is on manufacturing hold. See the [active handoff](../../../../HANDOFF-HDMI-55x40.md) for the current routing candidates and checks.

## Withdrawn tab layout

This branch adds an HDMI output to the 55 x 40 mm AM3354 CM4-format module. The
AM3354 LCD controller (16-bit RGB565 parallel on LCD_DATA[15:0], PCLK on ball V5) drives a MacroSilicon
MS7210 HDMI transmitter (JLCPCB/LCSC C2914249) on a tab south of J2. The MS7210
drives the CM4 HDMI0 pins on J2, so the carrier's HDMI connector works unchanged.

**Status: REJECTED. Do not order or publish this layout.** The tab extends the
board to 55 x 50.4 mm, 10.4 mm past the CM4 outline, where it would sit over carrier
parts. The module must stay inside 55 x 40 mm. The `fab-hdmi/` package, the HDMI
root layout and the HDMI Linux changes were withdrawn; tscircuit 0.9.0 (the tab
layout) is superseded by 0.9.1 (the CM4-shaped board). This directory is kept as
the record of the attempt: the circuit, control wiring, MS7210 register
sequence (`ms7210-init`, in git history) and checks can be reused by a layout
that fits inside the outline.

## Release gate

The HDMI release gate is `check-order-readiness-hdmi.py`. It uses the pre-HDMI gate as its baseline with these changes:

| Pre-HDMI gate | HDMI gate |
|---|---|
| 166 connected nets | 187 connected nets |
| `check-ddr-freeze.py` (DDR block digests identical) | `check-ddr-measured.py` (DDR copper unchanged; new copper clearances measured; SI-proven 0.25 mm plane rule) |
| `check-linux-copper-delta.py` (identical to 0.8.3) | `check-hdmi-copper-delta.py` (compared with the pre-HDMI board `fd210f3`: every pad, via, trace, pour and hole change is HDMI copper listed in `hdmi/`) |
| 104 courtyard overlaps | Exact HDMI component pairs in `reviewed-courtyard-pairs.txt`, with a separate body-clearance check |
| Retained DDR routing validation | Retained routing validation and a full signal-integrity run on `JLC06101H-3313` |

The pre-HDMI checks are unchanged and still describe the pre-HDMI board.

## Factory process

6 layers, 1.0 mm, ENIG, 0.10 mm through drills with 0.30 mm pads. The stackup,
epoxy-filled via-in-pad and dense-assembly notes in `fab/README.md` still apply.

## Circuit

- MS7210 (QFN-56) with a TLV75512PDRVR 1.2 V LDO (WSON-6, 0.8 mm tall, C2866903; the SOT-23-5
  version is too tall for the 1.5 mm underside gap), local decoupling and
  PESD5V0S1UL ESD (C85402) on hot-plug and CEC.
- Control lines are plain AM3354 GPIOs (GPMC pins, GPIO_IO domain):
  - ball V6: HDMI_I2C_SDA, 4.7k pull-up to GPIO_IO;
  - ball V7: HDMI_I2C_SCL, 4.7k pull-up;
  - ball V8: HDMI_RST_N, 10k pull-down, so the MS7210 is held in reset until
    Linux releases it. The CPU drives reset.

  SCL and RST were swapped between V7 and V8 so the two escapes do not cross;
  the device tree must use this mapping. The selection is `CTRL_BALLS` in
  `parts.py`.
- The MS7210 interrupt output is not connected (no escape was left between
  LCD_PCLK and the oscillator). The driver polls hot-plug and interrupt status
  over I2C.
- The SYSBOOT strap resistors on LCD data lines (R_SYSBOOT2/3/6/7/10..15) moved
  to the tab beside the MS7210. Their nets and values are unchanged.
- Linux needs an MS7210 bridge driver, or a userspace init over the bit-banged
  I2C, plus the LCD pin mux at slow slew (SLEWCTRL = slow; that is what the LCD
  SI below assumes).

## Parts moved by design (`MOVED` in `parts.py`)

| Part | Why |
|---|---|
| R_SYSBOOT2/3/6/7/10..15 | the escape pocket under balls T3..V5 needed their vias |
| C_HS_CPU_T18 | moved 0.6 mm south (same balls, same VDDS_DDR/GND pair); its via-in-pad sealed the pocket |
| U_CM4_PG1, C_CM4_PG1 (CM4 1.8 V supervisor) | moved to (11.8, -12.7) beside the intact 1.8 V sense strip; the old strip is crossed by the LCD bus on every layer |
| C_BANK2_BULK (PMIC_LDO2 10 uF) | moved to the bottom side at (5.25, -13.95) on the intact PMIC_LDO2 strip |
| C_HDMI_P34/P35 | 0.03 mm, to keep the 0.18 mm pad spacing |
| R_HDMI_CEC_PU | 0.1 mm, for 0.1 mm body clearance to the CEC ESD diode |

## DDR rule

DDR copper, DDR bypass parts, the stackup and the USB/SD/oscillator copper are
unchanged. `check-ddr-measured.py` enforces:

- new traces and pours stay at least 0.5 mm from DDR copper (achieved: 0.521 mm);
- new vias stay at least 0.3 mm from DDR copper (achieved: 0.649 mm);
- new copper stays at least 0.2 mm from DDR bypass lands;
- reference planes within 0.25 mm of DDR traces are unchanged (the owner's
  decision, narrowed from 0.4 mm and proved by the SI below);
- no new drill sits in a USB, SD or oscillator window.

## Results on this copper (`hdmi/copper.json`)

| Check | Result |
|---|---|
| `check.ts` whole-board check (connectivity, spacing, drills, pads, keep-outs) | PASS |
| `check-ddr-measured.py` | PASS |
| `check-rendered-freeze.py` (816 original lands) | PASS |
| DDR SI (`si/ddr_si3.py`) | PASS at 40, 48 and 60 ohm drive; worst skew ADDR/CTRL+CK 49.2 ps, byte 0 21.8 ps, byte 1 42.3 ps |
| DDR reference-plane via holes (`si/ddr_antipad.py`) | PASS, no new via near a DDR trace |
| LCD bus SI (`si/lcd_si.py`) | PASS, worst skew 110 ps = 0.81 % of the 13.47 ns pixel period |
| TMDS (J2 to MS7210 stubs) | PASS, worst reflection 1.5 % (limit 7 %), intra-pair skew <= 0.3 ps |
| IR drop (`check-rail-drop.py`, 0.025 mm grid), all 4 GPIO x carrier options | PASS |
| `check-rendered-connectivity.py` | PASS, 187 nets, 0 disconnected, 0 shorts |
| `check-carrier.py` (plug alignment, holes, underside height in the 1.5 mm gap) | PASS |
| `check-courtyard-exceptions.py` | PASS, 112 overlaps reviewed by body envelope, minimum body gap 0.146 mm |
| `check-usb-device-isolation.py` | PASS |
| `check-package-copper-freeze.py` | PASS |
| `check-hdmi-copper-delta.py` | PASS |
| Refined IR (0.0125 mm grid): VIN_5V, VDD_3V3, GPIO_IO, CM4_3V3 at 3.3 V carrier load; CM4_1V8 at 1.8 V | PASS |
| Gerber CAM audit (`audit-gerbers.py`), both assembly options | PASS |
| Official tscircuit CLI build of the staged project (local only, not published) | PASS, all 11754 records identical |
| `check-order-readiness-hdmi.py` (release gate) | PASS: READY FOR LOCAL PROTOTYPE FABRICATION PACKAGE |
| `check-locked-routing-feasibility.py` (read-only diagnostic) | runs; 0 disconnected rendered-metal groups |

The Gerber audit found four 0.02 mm gaps where bottom traces ended at the
rounded tips of MS7210 pads (HDMI_I2C_SCL, VDD_3V3 to AVDD33, HDMI0_CEC,
HDMI0_SDA). The traces now end inside the pads.

Two IR results to note:

- GPIO_IO is 3.1383 V against a 3.135 V minimum (1.7354 V against 1.71 V in the 1.8 V option).
- VDD_1V8 is 1.7157 V against a 1.71 V minimum.

The reports and check logs are in `hdmi/verification/`.

GPIO_IO regained its margin through a 0.6 mm bottom-layer GPIO_IO link east of
the CPU, which bypasses a thin inner3 trace.

## Rebuilding

`hdmi/copper.json` is the final routed copper. To rebuild, run from
`source/pipeline`:

```
python3 module/hdmi/apply.py && bun module/build.tsx && bun module/check.ts
python3 module/check-ddr-measured.py && python3 module/check-rendered-freeze.py
bun module/export.ts && python3 module/layers.py
```
