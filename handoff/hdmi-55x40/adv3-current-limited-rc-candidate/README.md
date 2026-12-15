# Current-limited ADV3.3 RC alternative — review candidate

This is one explicit replacement for the held L_ADV_3 filter, with editable
source and footprints. It is ready for independent engineering review, not
native adoption or manufacturing. The existing95-owner power contract is
unchanged. Retain the recovered design and earlier conditional inductor review.

The proposed path is PRE-limiter CARRIER_LDO_3V3→TPS22950YBHR→10Ω0805→ADV_3V3,
retaining the existing10µF and endpoint100nF capacitors. It replaces the10µH LC
section with an RC section to avoid its startup resonance. This is a documented
deviation from the ADI reference filter. It does not replace the three1.8V
quiet-star branches, connect the receiver to RAW, or claim equal RF behaviour.

The actual held50 output has exactly the receiver pin29, the old inductor
output and10µF/100nF capacitor ports. Their bound record hashes are preserved
in `retained-endpoint-binding.json`. Its12.12µF maximum nominal+tolerance
capacitance is covered by a15µF effective upper requirement; the.5µF lower
requirement still needs actual bias/temperature evidence.

The exact low-current switch uses19.1kΩ+100Ω series programming resistors,
nominal19.2kΩ, and a local1µF input capacitor. ON ties to its own input; FLT is
unused. The C/L variants start at0.5A and are excluded. The existing downstream
PG top resistor changes explicitly from40.7kΩ/T-50 to40.2kΩ/T-50; its7.5kΩ
bottom resistor, sense endpoint, ports and physical pattern stay unchanged.
The producer emits that separate source operation and five new parts. It does
not silently append a second L_ADV_3 path or change the95-part contract.

## Conditional electrical result

The component-corner calculation gives3.222580..3.372829V, including8mV required
source dynamic reserve and another2mV DC allowance. Its PG interval is
3.155233..3.204874V, leaving17.706mV static release margin. The5mA receiver
allocation remains an engineering budget; it is not a universal ADI maximum.
The actual distribution/current/transient values must satisfy these conditions.
An extra1mA PRE-filter input reserve covers switch quiescent/programming/leakage
until measured; it adds.001816W to the carrier-LDO dissipation model. It must
be added to the adopted source ledger rather than taken from the5mA receiver.

The full-temperature/input-range current-limit row gives34..66mA with an exact
19.2kΩ fixture at0.5V switch drop. Resistor-corner scaling by the typical
equation is identified as sensitivity; it is not an invented guaranteed row.
The candidate requires an actual30..70mA limit envelope and ≤116mΩ switch
resistance at its final operating rail/load. With70mA, the resistor dissipates
.04932W against the.063636W general-operation envelope at100°C local ambient.
The resistor film must stay≤125°C, including the fault. This preserves the
general-operation8000h drift basis; advanced mode has no8000h row. The
switch fault model dissipates.23554W; the vendor board theta is a reference,
not a measurement of this board. A typical5µs response or thermal shutdown
threshold is not promoted to a guaranteed protection limit.

Required residual tests include the initial short-current excursion, response,
retry duty/average dissipation and resistor pulse envelope at each corner;
regulator collapse/backfeed and receiver power sequencing; final5mA budget;
effective output capacitance.5..15µF, source reserve, filtered ripple/noise and
physical PG behaviour. A practical short test must demonstrate return to≤70mA
within2ms, pulse peak≤1.2W for that interval and average resistor dissipation
below its qualified local-temperature envelope. These are acceptance
requirements, not completed measurements. The output current, hot Ceff,
source/switch ramp and real thermal path remain open. Do not infer a board
ambient rating or arbitrary brownout timing guarantee.

## Footprint and actual export evidence

The manufacturer six-ball TOP mapping, maximum.726×1.126mm body/H.4mm,
.4mm grid, CuØ.2, selected NSMD MaskØ.3 and.21mm square/R.05 paste are
independently checked. The primary drawing marks.05MAX for NSMD enlargement;
the preferred SMD alternative has.05MIN overlap. They are not interchangeable.
The stencil example uses.075mm thickness; a whole-board stencil and CPL
convention are still to be qualified. Both actual schemas preserve all77
fragment records/raw fields and all26 IC coupon records in each orientation.

The real pinned converter and independent Gerbonara readback pass both sides.
Nine wrong-data controls reject changed copper radius, omitted/changed mask,
unrounded paste, wrong L variant, mirrored ball registration, duplicated ball,
grounded ON and missing copper. A symmetric six-pad CAM union alone cannot
prove source-net handedness: the native source/ball/port registration audit is
essential. All package outputs are isolated coupons, not whole-board artwork.
Passive stencil patterns remain for the existing manufacturer overlay process.

Run from any directory with the established Python/Shapely/Gerbonara runtime:

```sh
python run-review.py NODE_MODULES REPO/handoff/hdmi-55x40/carrier-ldo-candidate/voltage-thermal-contract.json FRESH_WORK
```

The28-step replay includes the actual producer, electrical rejection controls,
both real schemas, actual converter, plotted copper/mask/paste and nine actual
counterexample exports. It pins four JS implementation files before/after and
records exact source/tool/output hashes. No production tools, native geometry,
protected references or existing contract are changed. Before adoption, retire
the old owned L source/ports/copper once, bind all global nets canonically,
apply the PG source operation explicitly, perform actual placement/routing,
and rerun full native/source/DRC/CAM/DC/BSP gates on the same revision.
Manufacturing HOLD.
