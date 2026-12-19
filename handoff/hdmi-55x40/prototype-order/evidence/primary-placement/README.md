# Exact4f critical placement primary review

**Result:** the 21 previously CSV-native-only references now have primary-source ordinal/polarity checks bound to the actual current native lands. Fifteen existing same-native reviews replayed (138 pins); six newly reviewed diode/crystal references add 14 pins. **No source-number/function-to-pad orientation mismatch was found in this 21-part / 152-pin scope.** The [all28 critical table](all28-critical-primary-preview-targets.csv) also incorporates the seven earlier BGA/MS/reset/transistor/header witnesses, preserving the header and marking gaps. This is a placement-preview reference, not a converted factory CPL or an assembly approval.

Native SHA-256: `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. The current 265-reference CPL stays byte-identical at `6f20a97a698c5ccc577a609bcc5a9abea5a78dab82c88fe44446443bea87ab61`. No board, BOM, CPL, Gerber, source footprint or vendor job was changed.

## Concrete preview targets

Use `all28-critical-primary-preview-targets.csv` for the exact pad1/A1 coordinate, side, actual raw angle, explicitly named primary-reference angle and review scope of every critical reference. Coordinates use native board-TOP X right/Y up, origin at board center. For bottom parts, the own-side witness reflects X about that origin; this viewing operation does not prescribe the vendor's CPL bottom transform. Manufacturer-reference angles describe the cited diagram, not the vendor library.

The new [diode/crystal vector witness](diode-crystal-preview-witness.svg) identifies the actual cathode pads and numbered crystal pads, viewed from each part's side. Red is native pad1, which is cathode for all five diodes. Primary sources confirm the following incoming/preview targets:

| Ref | Physical mark/pad target in own-side view | Current pin1 board-TOP coordinate mm |
|---|---|---|
| D_HDMI_SCL, BOTTOM | Cathode bar **left**, signal side; anode to GND | (−12.025007,−19.100000) |
| D_HDMI_SDA, BOTTOM | Cathode bar **right**, signal side; anode to GND | (−12.024993,−14.800000) |
| D_HDMI_HPD, BOTTOM | Cathode bar **up**, signal side; anode to GND | (−4.750000,−14.225007) |
| D_HDMI_CEC, TOP | Cathode bar **up**, signal side; anode to GND | (−1.700000,−17.925007) |
| D_HDMI_CEC_BIAS, TOP | Cathode band **right**, toward R_HDMI_CEC_PU pin2; anode to VDD_3V3 | (−1.690000,−15.650000) |
| Y_OSC0, TOP | Lid-outline pin1 **SE**; 1/3 resonator, 2/4 case GND; long axis vertical in current board view | (+7.500011,−13.300074) |

[Nexperia PESD5V0S1UL p2](https://assets.nexperia.com/documents/data-sheet/PESD5V0S1UL.pdf) explicitly binds cathode/bar to pin1 and anode to pin2; the native C/A port hints and actual nets agree for all four instances. [Onsemi RB751S40T1/D Rev9 p1/p3](https://www.onsemi.com/pdf/datasheet/rb751s40t1-d.pdf) gives the same numeric polarity and Style1 band. **The onsemi microdot may occupy either location and must not be used as the polarity indicator.** All new pin-to-land bindings and current source cohorts are in `new-diode-crystal14.json`; this is not an ESD, leakage or circuit-performance qualification.

The exact [Yajingxin/雅晶鑫 crystal manufacturer-authored sheet, distributor mirror p1](https://datasheet.lcsc.com/datasheet/pdf/91642ed9226ccc2fc79e135d8be61f58.pdf?productCode=C362341) supplies both opposite-view numbered outlines and the connection diagram. This is not a TXC part or a generic 3225 substitution. Current R90 placement agrees with its lid-outline numbering under a rigid rotation. The document does **not** specify a distinct visible lid pin1 mark, so none is invented here. A 90° placement mistake swaps resonator and case-ground groups; 180° exchanges the symmetric 1/3 and 2/4 pairs. Preserve numbering/assembly traceability rather than assuming an unshown dot.

## Existing primary checks independently replayed

The archived `original-ms-power-pin-review` and `original-ms-active67-pin-review` were executed against the exact current native. Their manufacturer PDF bytes were rehashed successfully; `reused-primary-digests.json`, `replayed-power71.json`, `actual67-pin-review.json` and `replay-adaptation.json` retain the receipts. The power checker is copied unchanged with its primary contract; the active67 checker changes only its output-directory assignment, keeping native reads and all original checks unchanged.

Additional 180° footprint-reference offsets appear for **U_CM4_3V3, U_CM4_1V8, U_HDMI_1V2, U_LS, U_RUNPG, U_CPU_COLD, U_CM4_PG3 and U_CM4_PG1**. They are supported comparisons to specified TI TOP diagrams. U_EXTRST's earlier 180° and U_HDMI's earlier 90° reference differences remain in the full table. These are review targets, **not established numerical corrections to the JLC library**. TI functional and mechanical drawings can themselves use different reference rotations; the table/contract identifies the selected reference.

The earlier BGA TOP/A1 evidence remains U1 NW and U_DDR NE in board-TOP view. The official CM4IO numbered-array comparison establishes intended connector direction/spacing, while **J1/J2 physical plug index, exact carrier acceptance and machine zero remain unverified**. No header physical mark is manufactured from a catalogue handling picture. Incoming exact-package identification/marks and the controlled TCA occupied-envelope condition retain their existing separate acceptance scope.

## Normal vendor-preview completion

An actual assembly preview has not been available to this worker. Therefore **no numeric vendor correction is established yet**. In the actual job, inspect the part index/band and every numbered contact against this table and the existing native atlas on the correct side. If a model's mark points at the opposite pad, correct that individual vendor placement and recheck the complete numbered ordering; do not apply a blanket 180° correction to every DBV or alter the source CPL by guesswork. For diodes, compare the cathode bar/band, not the rendered text or microdot. For the crystal, check numbered groups and long axis; for headers, correlate the actual selected mate and physical contact numbering.

Record the actual vendor job/file hashes, displayed model/part identity, accepted origin/side conventions and final per-reference orientation once preview is available. Root owns that live interaction. This worker performed no vendor login, contact, upload, quote mutation, CAD export or order. Physical incoming marking and assembly/mating acceptance remain open; nothing here declares the board ready to pay or order.

Replay with `python check-primary21.py`. It replays the two existing checks, binds the new 14 pins, verifies current raw CPL rows and regenerates the 21/28-reference tables and original vector witness. Local primary PDFs/page images were used for visual review but are not republished. New document digests and URLs are in `new-primary-download-receipts.json`. This work adds no solver, rebuild, electrical/thermal/boot or physical test claim.
