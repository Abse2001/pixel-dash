# AUX300-3V3 power configuration — incomplete engineering candidate

This is an explicit feature change from the preserved 600 mA stress configuration. It accepts a separate auxiliary 5 V input and offers a 200 mA external carrier DC design budget, subject to the remaining routed and mounted checks. Its carrier current cap stays below 300 mA combined. It does not claim 300 mA usable output, a tested HDMI board, an ambient rating or manufacturing approval.

The six carrier 5 V lands remain physically present but must be individually isolated in source connectivity AND actual copper. The module receives power only from the new auxiliary input. Carrier 1.8 V output pins 88/90 are isolated. Pins 84/86 receive one aggregate current-limited 3.3 V supply. No equal current sharing or higher contact rating is assumed: even if all output current flows through one contact, the selected DC limit remains below 300 mA. Ground return and other I/O are additional explicit gates.

```mermaid
flowchart LR
  AUX["Isolated floating auxiliary source\n4.90–5.10 V at lands, rated 3 A"] --> F["TPS259470LRPWR\nreverse blocking / latch-off eFuse"]
  F --> VIN["Protected VIN_5V"]
  VIN --> PMIC["Existing PMIC and internal rails"]
  VIN --> B["TPS62824ADMQR\nprecise forced-PWM 3.3 V buck"]
  B --> RAW["CM4_3V3 raw\nnominal 3.322689 V"]
  RAW --> ADV["Dedicated ADV 1.8 V regulator\nBEFORE carrier limiter"]
  RAW --> L["TPS2553DBVR\n105 kΩ current setting"]
  L --> C["CARRIER_3V3_LIMITED\ncarrier pins 84/86 and carrier-side buffers"]
  C --> PG["Existing PG3 sense → internal 1.8 V\n→ PG1 / RUN_PG → carrier buffers"]
  NC["Carrier 5 V: 77/79/81/83/85/87\nCarrier 1.8 V: 88/90\nINDIVIDUALLY DISCONNECTED"]
```

`source-binding.json` is authoritative for old-cohort retirement and every changed existing endpoint. `build-footprints.py` generates editable native source/footprint records. It intentionally does not create global copper, claim connectivity, or mutate an existing board. Rebind existing global net IDs and apply a separately audited routing delta. The fragment's custom hand-soldered wire termination is not an orderable connector or an SMT assembly item; its exact dimensions, wire/strain-relief requirements and pending harness qualification are explicit.

The auxiliary input eFuse is an actual orderable TPS259470LRPWR. Its back-to-back FETs provide true reverse-current blocking, input reverse-polarity protection, adjustable current limiting and latch-off behavior. Selected 1.33 kΩ ILM gives a conservatively modeled 2.246–2.770 A limit after resistor and IC tolerance. Its maximum on-resistance is 45 mΩ across the specified range. Upper UV/OV divider resistors are 402 kΩ, satisfying TI's minimum 350 kΩ recommendation for possible reverse input polarity. UV uses 140 kΩ lower; OV uses 118 kΩ lower. The divider/leakage/temperature worksheet bounds rising UV at 4.509–4.807 V and OV at 5.137–5.468 V. A 10 nF dVdt capacitor is fitted; ITIMER, AUXOFF and FLT are deliberately unconnected. Overvoltage response time and startup energy remain validation items, not ideal instantaneous protection.

The auxiliary source must deliver 4.90–5.10 V **at the solder lands**, including its tolerance, harness drop and load transient. Generic USB 5 V ±5% does not satisfy this contract. The current estimate preserves the 250 mA GPIO bank stress, PMIC input stress and provisional ADV/AVC allocations. Replacing the 600 mA carrier load with 200 mA and adding a separate 20 mA new-control/FPWM engineering allowance gives approximately 1.723 A auxiliary input. With 45 mΩ eFuse plus 20 mΩ allocated branch resistance, protected VIN remains at least 4.788 V in this diagnostic arithmetic. This is a load graph estimate, not a common-native DC or guaranteed dynamic-current pass.

TPS2553DBVR with 105 kΩ ±0.1%, 25 ppm/K ILIM resistance has a calculated DC limit of approximately 222–291 mA after the stated 100 K/TCR and aging assumptions. The 200 mA external budget plus 16 mA allocated carrier-side buffer/pull-up demand fits below the minimum current-limit threshold. All those supplies and pull-ups move behind the limiter; no raw 3.3 V bypass is allowed. Another 5 mA is reserved for carrier return/I/O not already included in that limited supply, keeping the summed DC return below 300 mA without relying on sharing. Actual return topology, externally driven signals, ground loops and individual contact temperatures must be checked. TPS2553 short-circuit response is typically 2 µs; the DC calculation does not bound peak fault current. External drive of the module's carrier power outputs is forbidden by this profile.

The original TLV62569 ±2% feedback source cannot absorb the added switch loss while retaining the official CM4 3.3 V ±2.5% interface range. The separate candidate therefore replaces that buck, its inductor, divider and capacitors. TPS62824ADMQR provides forced PWM and 594–606 mV feedback limits over its stated input and junction range. Selected feedback is 16.2 kΩ / 3.57 kΩ, ±0.1%, 10 ppm/K, with an additional 0.1% aging allowance. Those manufacturer-encoded Vishay TNPW order descriptions are specified; stock and procurement are not asserted.

The selected buck needs 0.47 µH TFM201610ALM-R47MTAA, at least 3 µF effective input capacitance and **10 µF** effective local output capacitance. Three local 10 µF output capacitors are included; their hot/bias/aging total is still unqualified. The previous TPS62821 investigation's 5 µF minimum must not be reused for this device. The required feedforward capacitor is approximately 12 µ / 3570 = 3.361 nF; proposed 3.3 nF C0G is a standard-value candidate requiring loop review. Post-limiter hold capacitance and wiring must also be included in the loop model.

The worksheet retains a worst case of all 200 mA through one 90 mΩ contact plus 135 mΩ maximum switch resistance and 2 mV allocated PCB loss. With a separately labeled doubled typical load-regulation sensitivity, it gives 3.2216–3.3772 V against 3.2175–3.3825 V. Only about 4 mV low and 5 mV high margin remain for ripple, transients and further uncertainty. Those margins are requirements for validation, not evidence that dynamic behavior passes. No feedback source is moved behind the current limiter; doing so could overdrive the raw internal rail when the limiter opens.

The internal footprint guard checks only this fragment: 23 components, 66 pad rectangles, minimum unrelated-pad separation 0.200 mm and same-side body separation 0.550 mm. It excludes all existing board copper, drills, components, mounting and DDR/reference geometry. The west block spans x[-26.9,-21.45], y[-14,-8.8]; limiter bottom x[-18.15,-12.55], y[5.2,9.825]; precise buck top x[-20.45,-12], y[6.8,14.3]. SI owns subsequent native integration; none of these results adopts the candidate.

The auxiliary source must have a floating isolated output with its return connected at the module. Any additional shared supply/earth/HDMI return requires a separate current analysis. An intentional carrier 3.3 V output is distinct from unwanted feeding of the carrier's isolated 5 V input. Validate every aux/carrier power combination, powered-down I/O, reset, brownout and fault recovery before acceptance.

85°C is the connector component-temperature limit including current rise. It is not a demonstrated board ambient rating. Regulator and capacitor mounted thermal/Ceff evidence remain open. Manufacturing HOLD remains.
