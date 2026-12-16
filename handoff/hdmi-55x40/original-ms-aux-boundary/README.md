# Original MS7210 auxiliary interface boundary

Read-only audit of native4f `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. No ECO, hardware test or factory approval. `read-boundary.py` reconstructs all28 selected source-port bindings and complete row hashes from the exact native. Run it with the gzip native and compare its JSON to `boundary.json`.

J1/J2 are DF40C-100DP-0.4V(51) board-to-board connectors. There is no Type-A HDMI connector or external HDMI connector pin18 on this module. J2 local51/global151 CEC→MS7210 pin17; local53/global153 HPD→pin14; local99/global199 DDCSDA→pin15; local100/global200 DDCSCL→pin16. External HDMI +5V feed, its protection and current rating belong to the selected carrier. Module VIN4.75V minimum must not be compared directly with an external HDMI connector +5V source limit to declare a module defect.

Both DDC pullups are1.8kΩ to VIN_5V, HPD has100kΩ to GND. CEC has27kΩ to HDMI_CEC_BIAS, supplied from VDD_3V3 through RB751S40T1G anode2→cathode1. Each of SCL/SDA/HPD/CEC has PESD5V0S1UL,315 cathode1 at signal and anode2 at GND. MS host-I2C pins11/12 are separate GPIO_IO-level signals; they are not the dedicated DDC pins15/16.

Primary application intent matches: MS7210 B0 application p12 depicts5V DDC pullups and27k CEC pullup with a diode from3.3V. Its note about host SDA/SCL pullup matching DVDD concerns host I2C. The dedicated published pin table identifies14 HPD,15 DDCSDA,16 DDCSCL,17 CEC. It does not provide dedicated pin absolute-voltage/Ioff/VIH/VIL/sink-current guarantees. The public Raspberry Pi CM4 datasheet separately lists151/153/199/200 as5V-tolerant with27k/100k/1.8k/1.8k terminations. That CM4 guarantee cannot be transferred to the MS7210 merely because the interface and application circuit agree.

Component limits are not board guarantees. Nexperia PESD5V0S1UL Rev5 (2025-12-01), p2–3: VRWM5V; at25°C IR max1µA at5V, Cd max200pF at0V/1MHz, VBR6.4–7.2V at5mA, VCL max9V at1A or20V at15A (8/20µs). Thus VIN5.25V is outside the specified5V standoff/leakage fixture; breakdown voltage does not establish an operating rating. This is a characterization gap, not proof of damage. TVS clamping and component ESD results do not establish receiver5V tolerance or assembled-board ESD immunity.

Onsemi RB751S40T1/D Rev9 (July2024), p1–2: exact G orderable, cathode1/anode2; continuous reverse30V, peak40V, continuous forward30mA. At25°C VF max.37V at1mA and reverse leakage max500nA at30V. These are fixture-specific, not full-temperature system backfeed guarantees.

Conditional initial-tolerance calculations: with1% resistor tolerance, VIN5.25V and a zero-volt DDC sink, current≤2.94613mA (2.72166mA at VOL.4V). This is a load demand, not a demonstrated MS/sink VOL guarantee. TVS200pF alone with1.818k gives30–70% RC rise≈.308µs; MS pin, carrier, cable and other capacitance add to it. This is not a measured total bus rise time or adopted HDMI limit.

Physical readiness checklist: measure dedicated DDC/HPD/CEC high/low levels, EDID transactions and rise/fall times across actual carrier/cable and supply corners; verify signal exposure during module-off/startup/shutdown and current/backfeed at the dedicated MS pins; verify HPD/CEC behavior and assembled-board ESD protection. VIN/DDC pullups can remain powered while GLOBAL_EN disables the downstream PMIC, so that sequence belongs in the test. Public B0 does not close it remotely, and absence of those guarantees is not automatic permission to redesign. Confirm the selected carrier's external HDMI +5V source separately. No confirmed functional fault or source/native change follows from this audit.

Sources:
- MS7210 B0 PDF, local `ms7210-primary.pdf`, SHA256 be817ef43ceafac1178a734c21081295fef005a783e99a6f52ef666c146931d2; pp9,11–13.
- Raspberry Pi Compute Module4 datasheet, https://datasheets.raspberrypi.com/cm4/cm4-datasheet.pdf , §2.6 and interface pin table; live/current colophon2022–2026. No assumption that the module contains the CM4's HDMI05-CL02F3 protection.
- https://assets.nexperia.com/documents/data-sheet/PESD5V0S1UL.pdf , Rev5. Reviewed public primary text; no locally preserved PDF-byte hash claimed.
- https://www.onsemi.com/download/data-sheet/pdf/rb751s40t1-d.pdf , Rev9. Reviewed public primary text; no locally preserved PDF-byte hash claimed.
