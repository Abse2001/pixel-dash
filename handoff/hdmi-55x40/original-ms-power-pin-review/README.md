# Original MS power-IC pin and numbered-land review

Exact native `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6` passes this independently authored **five-IC / 71-numbered-land** review. No concrete pin-number/function-to-authored-connection mismatch was found in this scope. Every physical land is bound through its PCB port to the actual numbered source port, its full-row hashes and authored connectivity cohort. This adds manufacturer function checks to the existing source/body gates; it does not infer functions from generic `pinN` names.

| Actual part | Manufacturer function check | Native rotation | Pose against the explicitly identified TI TOP reference |
|---|---|---:|---:|
| U_PMIC / TPS65217DRSLR | All48pins plus ground EP; DCDC switch/feedback endpoints, SYS/input, output, ground, control and unused-pin cohorts |270°|270° against p5 functional TOP ring |
| U_CM4_3V3 / TLV62569DBVR |1EN,2GND,3SW,4VIN,5FB; actual inductor and both feedback-resistor endpoints |0°|180° against DBV0005A mechanical TOP p22 |
| U_CM4_1V8 / TLV62569DBVR |Same five functions, separately bound to the1.8V cohort |0°|180° against the same DBV outline |
| U_HDMI_1V2 / TLV75512PDBVR |1IN,2GND,3EN,4NC,5OUT |90°|270° against Figure4-2 / DBV0005A TOP |
| U_HDMI_3V3 / TLV75533PDRVR |1OUT,2NC,3GND,4EN,5NC,6IN; EP7GND |270°|270° against Figure4-4 TOP |

Angles are CCW in boardXY. TI's TLV62569 p3 functional drawing itself differs by90° from its vertical DBV mechanical drawing: relative to that functional drawing the buck poses are90°, not180°. The PMIC mechanical page also uses separately rotated top/bottom views. The checker compares the complete numbered ring/rows, not just a picture corner. These review references must not be mistaken for an established factory-library zero angle, and **no native rotation or CPL row was changed**. Any eventual library-angle normalization needs its own witnessed factory convention.

The independent checks use the TI pin tables and visibly reviewed package/pin1 diagrams, whose URLs/pages/full PDF hashes are in `primary-contract.json`. Local primary PDFs and rendered pages remain outside Git. RSL has48external terminals plus its grounded thermal pad; DRV has6external terminals plus internally grounded EP7. Both DBV and DRV NC positions remain authored unconnected. Generic PMIC/buck source names are retained, not silently rewritten to the derived function labels.

The numeric source-role checks verify actual authored nodes, including PMIC L1/L2/L3 to their respective inductors and feedback/output nodes; VIN_DCDC/SYS connections; PG/control/I2C/ground nodes; buck VIN/GND/enable/inductor/divider; and both HDMI LDO input/output/enable/NC/EP roles. This is not a full PMIC application, startup, unused-feature configuration, compensation, current, voltage, sequencing or temperature review. A pin-role match does not independently qualify those behaviors.

Four actual-record mutation controls reject a numbered pad/PCB-port swap, mirrored buck lands, a disconnected DRV exposed-pad source cohort and a swapped HDMI LDO function name. All mutations exist only in memory. The original PCB, software/image,42review-kit pins and factory files remain unchanged. Land center/ring alignment is checked; worst-tolerance lead wetting, complete solder coverage, mask/paste, placement tolerance and assembly process are not newly qualified by this audit.

Replay with a fresh output filename:

```sh
python3 review.py /path/to/final4f.circuit.json.gz /path/to/new-power-pin-review.json
```

Factory CPL zero, solder/process acceptance and physical electrical/boot qualification remain open.
