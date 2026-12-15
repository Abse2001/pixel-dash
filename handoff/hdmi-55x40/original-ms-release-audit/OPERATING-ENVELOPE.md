# Original MS operating envelope: requirements versus stress assumptions

The available handoff and canonical software specify the1280×720p60 path,
74.25MHz Linux pixel-clock cap and separate GPIO3.3V/default and1.8V fits.
They do not establish a user-specified85°C ambient product rating. The solver
explicitly chooses **85°C copper**, **1.25A PMIC input stress**, and **600mA
on one carrier rail**. Copper temperature is not ambient temperature, and a
chosen stress load is not a measurement of normal power consumption.
The separate regulator screen then also used85°C ambient as a harsh example.

The official Raspberry Pi CM4 reference interface does specify output±2.5%
and300mA/contact,600mA per output rail; those are genuine compatibility
constraints if full CM4 output compatibility is required. Its own BCM2711
module ambient rating must not be transferred to this AM3354 board.
Primary PDF RP-008168-DS-4 SHA
d6946f8bb3e0276defa95b99b9d402a01a4805d3de02d53f835e93044ea7af97,
[manufacturer URL](https://pip-assets.raspberrypi.com/categories/634-raspberry-pi-compute-module-4/documents/RP-008168-DS-4-cm4-datasheet.pdf),
pin table84/86/88/90 and§5.4. §5.4 says **each** rail600mA; the old solver's
comment calling this a combined CM4 limit is not the primary wording. This
does not silently expand the original selected-one-rail test or adopt a new
current requirement. Complete original user requirement history is not
replaced by an inference from that comment.

## Conditional component thermal arithmetic

The table preserves the same stated worst input/output/load assumptions and
JEDEC reference thermal paths. It changes only the example ambient. These are
component screen results, **not a rated board ambient range**.

| Example ambient | Loaded GPIO1.8 TLV75518 DRV | HDMI1.2 TLV75512 DBV | HDMI3.3 TLV75533 DRV |
|---|---:|---:|---:|
|25°C|69.14°C|58.41°C|40.34°C|
|40°C|84.14°C|73.41°C|55.34°C|
|50°C|94.14°C|83.41°C|65.34°C|
|70°C|114.14°C|103.41°C|85.34°C|
|85°C|129.14°C **over125**|118.41°C|100.34°C|

All three devices' recommended junction ceiling is125°C. GPIO1.8 retains
262.044mA,3.432V input,1.764V output and1mA engineering ground-current
allowance:0.440521W,100.2°C/W. HDMI1.2 uses the actual **DBV**231.1°C/W
JEDEC column, not DRV100.2 or EVM100.8:3.366V input,1.176V output,
64.48mA load plus1mA allowance gives0.144577W. HDMI3.3 uses DRV100.2°C/W,
5.25V input,3.234V output,73.33mA plus1mA allowance:0.153083W.
The source/load model and public TLV755P SBVS320D sections5.3/5.4 supply
these values; the same datasheet hash45404def…3438 is retained in the earlier
thermal source receipt. Ground-current maxima and mounted thermal paths
remain unestablished. The new HDMI columns are arithmetic sensitivities,
not previously measured results.

Thus the optional1.8V fit's85°C example fails by4.14°C; no4°C waiver is
appropriate. At40°C the **same loaded-LDO model** has40.86°C junction margin;
at70°C it has10.86°C. This is a meaningful operating-condition distinction,
not a new regulator requirement or proof of a whole-board rating. The default
3.3V fit does **not** load that GPIO1.8 regulator at262mA. Its idle dissipation
still exists, but that optional-fit overtemperature result does not apply.

For an actual selected ambient/load, require
`T_ambient + theta_effective × measured/upper-bounded power + uncertainty ≤125°C`
for each LDO. Separately, exact AM3354BZCZD80 has a90°C junction ceiling;
at40°C ambient its allowed junction rise including uncertainty is50°C, and
at85°C only5°C. PMIC heating, enclosure, neighboring heat, local X5R/component
temperatures and the connector's85°C case/operating limit including rise
must be bounded separately. They cannot be cleared by the LDO table.

## Supply/current boundaries and proposed qualification examples

The archived model's unchanged source graph gives, in amperes,
`I_VIN = 1.344951888 + (3.3×I_carrier3V3 + 1.8×I_carrier1V8)/(4.75×0.85)`.
The1.34495A intercept includes the chosen1.25A PMIC stress and modeled
onboard loads. The85% conversion efficiency is an engineering assumption.
This is current bookkeeping, **not a new copper solve or a guaranteed
converter-efficiency bound**.

| External carrier example | Model VIN total | Mean of six5V contacts | Required maximum/mean ratio to keep each≤.3A |
|---|---:|---:|---:|
|None|1.34495A|.22416A|≤1.3383|
|100mA at3.3V|1.42669A|.23778A|≤1.2617|
|300mA at3.3V|1.59015A|.26503A|≤1.1320|
|600mA at3.3V|1.83535A|.30589A|**Impossible even with equal sharing**|
|600mA at1.8V|1.61244A|.26874A|≤1.1163|

These are explicitly named examples, not an adopted output derating. The
600mA compatibility target stays visible. Six×.3A=1.8A is necessary, not
sufficient; real individual feed **and return** currents and contact
temperature must comply. No equal-sharing guarantee is claimed. The archival
solver fixes source pad potentials and excludes connector contact resistance,
so it cannot establish those ratios. With90mΩ published contact resistance,
a.3A contact can lose27mV; actual source voltage must be checked at the
module-side pins, not inferred from a carrier5V supply label.

The1.25A PMIC input value is also a stress assumption, not a measured normal
load. Keeping the full600mA3.3V output, the same bookkeeping requires PMIC
input≤1.214646A merely to meet the1.8A **aggregate** input-contact ceiling.
For example,1.00A actual PMIC input would give1.585354A VIN total while still
providing600mA externally; individual sharing/return/temperature checks would
still be required. This is an explicit conditional alternative to declaring
the full output feature impossible. It does not silently change the stress
case or guarantee CPU/HDMI performance at a lower PMIC current.

The full-stress modeled GPIO lows are1.733648V versus1.710V and3.139155V
versus3.135V. All four original DC cases pass their stated source/copper
model; this does not bound ripple, actual PMIC full-load accuracy or contact
sharing. In the600mA3.3 carrier case, the model's **module connector land**
voltage is3.218380V versus3.217500V, only.880mV low margin. A mated contact
may add27mV; if the carrier's consumer requires the same lower floor **after
that contact**, that strict screen does not pass. Do not widen±2.5% silently,
nor double-count contact loss when the requirement is defined at a different
measurement point. The actual carrier load/voltage requirement and reference
plane must be explicit. Individual external output contacts also stay≤.3A.

A useful **proposed commissioning example**, not a product rating or feature
change, is default3.3V GPIO, MS103720p60,25..40°C selected ambient, and initially
no external carrier load, followed by an explicitly recorded low-load test.
In that example the optional loaded1.8V thermal failure is inapplicable and
the unchanged HDMI-LDO arithmetic has large junction margin. Acceptance
still requires actual CPU/PMIC/component temperatures, module-pin supplies,
individual contact currents, reset/rail transients and MS interface behavior.
The1.8V GPIO variant can be characterized separately under its own bound.
Neither profile needs a new transmitter/regulator architecture simply to
perform those tests.

## Meaning for readiness

The85°C loaded1.8V stress result is not a reason to declare the default3.3V
original board unusable at every ambient. Conversely, no complete normal-
consumer operating rating can truthfully be guaranteed from these conditional
screens alone. Pin51 production guarantees remain absent; selected timing
models and mounted characterization must retain that qualifier. MS103 now
passes its actual103 static checks again, with unchanged engineering image
bytes; it remains not hardware booted. Original assembly/body/CPL/process
items are separate from these stress conditions. Manufacturing HOLD remains
as directed, with no orders or redesigned architecture adopted.
