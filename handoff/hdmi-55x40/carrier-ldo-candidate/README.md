# LT3041 carrier supply — incomplete AUX300-3V3 candidate

This packet replaces the narrow-margin precise buck with a dedicated LT3041ADE#TRPBF carrier LDO. It restores the original TLV62569 raw CM4_3V3 buck for ADV/internal loads. It is a distinct candidate, not an update to the recovered MS7210 board. No manufacturing, common-native, hardware-boot, thermal, HDMI or DDR approval is claimed.

The profile retains the explicitly changed 200 mA external 3.3 V carrier DC design allocation plus 16 mA internal post-limiter allocation. “300” is a current ceiling, not a usable-load rating. Carrier 1.8 V outputs and all six original carrier 5 V inputs remain individually isolated. Auxiliary 5 V must be a floating, isolated 4.90–5.10 V source rated 3 A at the solder lands. The 600 mA stress target remains a separate future harness profile.

## Electrical path and integration

`AUX5V_IN -> TPS259470L -> VIN_5V -> LT3041 -> CARRIER_LDO_3V3 -> TPS2553 -> CARRIER_3V3_LIMITED`.

The raw restored buck is a separate `VIN_5V -> CM4_3V3` path feeding ADV/internal loads before the carrier limiter. Restore its six components once; remove all ten PRECISE-buck components. Replace the entire old AUX/limiter cohort by name. Neither a parallel ILIM resistor nor a second raw buck may remain. The original raw extraction includes owned source/lands only, no global routes/vias/pours. Its previously unlabeled switch net is verified against the archived authored plan; all global net keys must be rebound by reviewed integration.

`integration-contract.json` carries the exact fragment hashes, retirement list, retained isolation and post-limiter source bindings. Root owns the independent manufacturer-derived mask/paste coupon; this fragment deliberately emits no paste. All pours must be regenerated. It must not be appended to native without retiring the old owned records and reviewing attached routes.

## DC and thermal evidence

The full line/load/temperature LT3041 table gives 99–101 µA ISET and ±2 mV offset. The 16.5 kΩ + 16.7 kΩ TNPU e3 precision series pair plus 45.3 Ω TNPW e3 trim sets nominal 3.32453 V. Manufacturer order descriptions for TNPU are authoritative; exact distributor order codes/availability remain unverified. The 3.01 kΩ bleeder is before the limiter and provides more than 1 mA minimum output load. SET current is not counted as output load.

`check-corners.py` includes initial tolerance, 100 K TCR excursion, endurance drift and a conditional total 10 nA external SET-node leakage allocation. It subtracts **49.16 mV**: 216 mA through 135 mΩ limiter, 200 mA through one 90 mΩ carrier contact, and 2 mV allocated PCB loss. No equal current sharing is assumed. Remaining 1000-hour low/high DC margins are about 19.3 mV; the 8000-hour screen is about 17.7 mV. Ripple, transients and hot SET leakage are not qualified. TNPU's 125°C endurance rows support both durations; TNPW's 8000-hour general-operation drift is a film-temperature/load-mode bound, not a claim of an 8000-hour hot-storage test.

The LT3041 explicitly blocks output-to-input reverse current with IN open, grounded or intermediate. Its 25°C, SET-open reverse-leakage table row does not guarantee loaded-SET hot leakage. VIOC/PG float; ILIM is grounded; PGFB connects to protected VIN. Negative VIN is outside this profile. OUTS must use a local Kelvin connection; SET needs a guard, clean local return and low-leakage measurement. An ordinary 10 MΩ scope on SET violates the 10 nA budget.

At the separately named hypothetical 85°C ambient screen, a 50 mA engineering ground-current allowance yields about 0.649 W. The vendor reference-board 34–37°C/W suggests 107–109°C junction, but that board is not this board. Effective mounted thermal resistance must be below roughly 61.6°C/W merely to remain below 125°C before margin/uncertainty. No ambient operating rating is established. The 85°C copper-resistivity stress is a different assumption.

Six CL10K106MP8NRWC 10 µF input capacitors and two CL31B226KPHNNNE 22 µF output capacitors are selected candidates. Manufacturer 25°C typical bias curves plus explicit sensitivity factors suggest adequate capacitance, but do not establish guaranteed hot/aged Ceff. Required effective input is ≥10 µF; output ≥20 µF, ESR <20 mΩ, ESL <2 nH. The output 1206 parts can be 1.8 mm high: mechanical qualification remains open. CSET/PCB/probe total leakage ≤10 nA remains unqualified.

## Geometry checkpoint

Fragment `9fce01a2...80cc6` contains 27 components/83 land rectangles. Local different-net land gap ≥0.125 mm and same-side body gap ≥0.15 mm pass. Intentional same-net joined lands are reported, not hidden. These are local checks, not a selected manufacturing-rule waiver.

`placement-projection-v6.json` binds actual SI native `8e7deae0...b87d3`. It excludes only the old 23 owned AUX/precise-buck component land/body records and all pours, retaining traces, via lands and drills. The new fragment has no projected DDR/VREF/VDDS_DDR guard, body-envelope or edge findings. Foreign signal copper/via findings remain and require actual rerouting. Earlier failed placement receipts remain preserved. Native body dimensions for oscillator/output-pullup neighbors use stated conservative envelopes pending exact manufacturer confirmation. There is no full native connectivity/DRC/DC pass.

## Reproduce

Run from the repository root:

```sh
python handoff/hdmi-55x40/carrier-ldo-candidate/check-corners.py
python handoff/hdmi-55x40/carrier-ldo-candidate/build-fragment.py
/workspace/hdmi-exact/venv/bin/python handoff/hdmi-55x40/carrier-ldo-candidate/audit-local.py
python handoff/hdmi-55x40/carrier-ldo-candidate/restore-raw-buck.py /workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json
/workspace/hdmi-exact/venv/bin/python handoff/hdmi-55x40/carrier-ldo-candidate/audit-projection.py /workspace/hdmi-adv-carrier-i2c-v11 --expected-sha256 8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3 --out /tmp/lt3041-projection.json
python handoff/hdmi-55x40/carrier-ldo-candidate/check-controls.py
```

The projection requires Shapely and its archived extractor. Explicit digest rejection and voltage/load/leakage negative controls are recorded. After integration: actual common-native source connectivity, copper/drill/body/height audits, full source/return DC, manufacturer-derived manufacturing export, ADV software binding, startup/shutdown/brownout captures, current-limit transients, rail ripple, calibrated thermal/SET leakage and HDMI/SDRAM tests are still required. Preserve old BSP/image as MS software-only evidence, not an ADV validation result.
