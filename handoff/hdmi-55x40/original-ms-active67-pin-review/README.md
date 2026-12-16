# Original4f: remaining10active parts/67pins

All67actual source-port→PCB-port→SMT-land bindings agree with the reviewed primary pin numbers/functions and current authored nets. The sidecar covers only the10original parts requested; it does not repeat the71power-pin,420BGA or MS7210/EXTRST atlases. No native, footprint, chip, CPL,17software or42kit input was changed. [ActualTOP atlas](active67-top-atlas.svg).

| Ref / exact order | Primary pin functions | Actual critical net binding |
|---|---|---|
| U_LS TPS22918DBVR |1VIN,2GND,3ON,4CT,5QOD,6VOUT|VIN_5V→PMIC_AC; ON=GLOBAL_EN; CT=PMIC_LSCT; QOD tied PMIC_AC|
| U_RUNPG SN74LVC1G07DBVR |1NC,2A,3GND,4Y-open-drain,5VCC|PMIC_PGOOD→RUN_PG; powered VDDS_RTC|
| U_CPU_COLD SN74LVC1G07DBVR |same noninverting OD map|RUN_PG→CPU_PORZ; powered GPIO_IO|
| U_CPU_WARM SN74LVC1G07DCKR |same noninverting OD map|NEXTRST→NEXTRST_MR; powered GPIO_IO|
| U_CARRIER_DISCHARGE SN74LVC1G04DCKR |1NC,2A,3GND,4Y-inverting-push-pull,5VCC|CM4_EN1V8→CM4_DUMP_GATE; powered CM4_3V3|
| U_CARRIER_LEVEL TXU0104PWR |1VCCA;2–5A1–A4 inputs;6/9NC;7GND;8OE;10–13B4Y–B1Y outputs;14VCCB|GPIO_IO→CM4_3V3 domain; OE=RUN_PG; four outbound pairs below|
| U_CARRIER_I2C TCA9517DR |1VCCA,2SCLA,3SDAA,4GND,5EN,6SDAB,7SCLB,8VCCB|GPIO_IO/SCL0/SDA0↔CM4_3V3/SCL0_OUT/SDA0_OUT; EN=RUN_PG|
| U_CM4_PG3 TPS3808G33DBVR |1RESET,2GND,3MR,4CT,5SENSE,6VDD|SENSE=CM4_3V3; RESET=CM4_EN1V8; VDD/MR=VDDS_RTC; CT open|
| U_CM4_PG1 TPS3808G18DBVR |same DBV map|SENSE=CM4_1V8; RESET=RUN_PG; VDD/MR=VDDS_RTC; CT open|
| U_GPIO_1V8 TLV75518PDRVR |1OUT,2NC,3GND,4EN,5NC,6IN,EP7GND|OUT=GPIO_1V8; EN/IN=VDD_3V3; both ground pins=GND|

## Exact variants, directions and documented choices

**TXU0104 is four A→B channels, not3+1.** TI Table4-1 explicitly calls A1–A4 inputs and B1Y–B4Y outputs for PW. The3+1family assumption belongs to a different TXU variant and must not be transferred here. Actual pairs are pin2→13 PI_NLED_ACTIVITY→PI_NLED_ACTIVITY_OUT,3→12 PI_LED_NPWR→PI_LED_NPWR_OUT,4→11 CAMERA_GPIO→CAMERA_GPIO_OUT and5→10 SD_PWR_ON→SD_PWR_ON_OUT. All are authored outbound roles; OE-high enables them. This review verifies the physical direction and nets, not that every GPIO/mux is exercised by current firmware. No part substitution follows from the earlier variant-reference confusion.

TPS22918 QOD pin5 tied directly to VOUT pin6 is explicitly one of TI's documented ways to enable its internal quick-discharge resistor; it is not a misconnected second output or a mandatory external-resistor omission. CT remains connected to its actual timing net. Startup/discharge current, ramp and thermal evidence retain their separate limits.

TPS3808 DBV is RESET1/GND2/MR3/CT4/SENSE5/VDD6; the DRV variant's different order was not used. Both fixed-threshold variants bind their intended rail to SENSE, with MR inactive-high at VDDS_RTC. OpenCT selects the published default delay; it is not an unknown missing pin. Threshold/release corner, output pullup/loading and actual sequencing remain the previously documented power checks, not closed merely by this pin audit.

TCA9517 supplies and sides are A=GPIO_IO and B=CM4_3V3; EN is RUN_PG. Its primary states logic/I/O are powered by VCCB and specifies a0.9–5.5V A-side supply and2.7–5.5V B-side supply. No unselected GPIO1.8 profile or powered-off behavior is inferred from the default3.3V mapping. The original part is TOP; the archived ADV bottom relocation remains inapplicable.

The three G07s are noninverting **open-drain**, while G04 is an inverting push-pull gate. These types were not interchanged. The TPS65217D primary specifically describes PMIC_PGOOD pin26 as **push-pull**, resolving the earlier speculative need for a pullup on that input net; LDO_PGOOD pin46 is separately push-pull. RUN_PG/CPU reset pullup, rise-time and brownout/startup limits remain separate electrical/measurement requirements. No archived ADV G17 Schmitt proposal was applied to original U_CPU_COLD.

TLV75518 uses DRV6+EP, not DBV5 or a TPS7A replacement pin map. The default assembly selects GPIO3.3 via R_GPIO_3V3 and omits R_GPIO_1V8, so this regulator's GPIO_1V8 output is not selected onto GPIO_IO. The regulator is still supplied/enabled from VDD_3V3; “unselected” does not mean physically removed or disabled. The selected1.8V loading/thermal corner remains a separate optional assembly check, not a default3.3V thermal pass or automatic alternate adoption.

## Package references and assembly convention

The audit compares each numbered pad's center to its PCB/source port, then verifies normalized physical ordering against the primary TOP pin diagram under rotations only. All67match, requiring no mirror. Relative to TI TOP reference diagrams, native footprint-zero offsets are180°for U_LS, U_RUNPG, U_CPU_COLD, U_CM4_PG3 and U_CM4_PG1, and0°for the other five. Native placement rotations are recorded separately. This is a footprint reference convention; it is **not** proof that a supplier's assembly-library angle is wrong or permission to add180°to CPL. Actual native CPL rows are retained unchanged, with factory zero-angle unqualified.

Normalized ordering is not a dimensional lead-capture/solder-joint approval. Existing DBV2.7mm row-span versus TI2.6mm example, TCA occupied/flash incoming envelope, manufacturer land recommendations and stencil/process qualifications retain their separate prior reviews. No supply tolerance, dynamic timing, reverse/backfeed, thermal, discharge fault or hardware boot claim is created here.

`actual67-pin-review.json` preserves every actual pin/function/net/XY/pad ID and placement. `primary-sha256.json` identifies the retained manufacturer PDFs: TPS22918 SLVSD76C p3; LVC1G07 SCES296AG pin diagrams; LVC1G04 pin diagrams; TXU0104 Table4-1 PW; TCA9517 pin-functions table; TPS3808 SBVS050N DBV Figure5-1/Table5-1; TLV755P SBVS320D DRV Figure4-4/Table4-1; TPS65217D PGOOD pin table. `check.py` replays exact-native source/land/net and ordering checks without EM or manufacturing writes.
