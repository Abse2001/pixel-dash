# Original MS7210: receiver reference and inherited assembly geometry

This is an independent, read-only review of original957 and the held
33626ecf8651843bd6327afc7640ffac9efe5bf2df19b264ca1b9e49437f3db8
translation trial. It changes no copper, native, software, chip architecture
or manufacturing decision. The unchanged MS103 actual103-check PASS remains
preserved in `../original-ms-release-audit/MS103-RESTORATION.md`.

## PCLK: external reference is not die ground

Manufacturer MS7210 table8.1 identifies PCLK51, D8_52 and E-PAD65 as ground.
The complete table provides no other dedicated ground pin. Original source
intent ties16 of this device's ports to board GND, but15 are unused data,
audio or strap inputs; they are **not**15 additional package-ground bonds.
The actual51/52/65 source ports, PCB ports and SMT lands are fully bound in
`ep65-reference-contract.json`, and are unchanged in the translation trial.

Historical51-minus52 **passive PCB-port** evidence need not be discarded:
an externally grounded D8 land can serve as a convenient board reference.
It must not be promoted into an internal VSS connection, or used directly
as die-input voltage without the transfer to EP65 and package terms:

`Vdie_input − Vdie_VSS = (Vpad51 − Vpad52) + (Vpad52 − Vep65) − (Vpad51 − Vdie_input) − (Vdie_VSS − Vep65)`.

The corrected receiver topology returns its input capacitance, input
conductance and ESD/clamp model to DIE_VSS through the qualified EP65
package connection. D8 remains a grounded **input cell**, with its own
unknown input parasitics, not a parallel ground bond. EP65 PCB copper,
associated GND vias and actual board return geometry must be retained.
No zero-impedance EP package path is invented.

`receiver-reference.py` enforces that topology and converts supplied
waveforms using all four voltage channels. Four meaningful negative controls
reject a D8 ground bond, a missing D8-to-EP transfer, a capacitor returned to
D8, and a missing waveform channel. The synthetic test verifies signs and
nonzero reference correction; it is not actual PCLK data. If independently
justified voltage-error bounds are Bboard, Bsignal and Bvss, the total error
is bounded by their sum. A timing bound additionally requires a strictly
positive minimum crossing slope. Its numerical example is explicitly
synthetic; no production R/L/C or timing margin is fabricated.

The accessible fitted-sensitivity archive contains a wrapper plus logs. Its
causal core `split.py` and `linked-data-caps-expanded.py` remain unavailable
at the saved `/workspace/scratch/pclk-3v3-source-split/clamp` path. Therefore
this review does not assert the unavailable model already makes or fixes
a particular die-return mistake, and does not rewrite an absent solver.
It supplies a guarded corrected reference interface for the actual model/
field-waveform integration. Numeric EP transfer, package impedances,
receiver admittance and guaranteed pin51 limits remain unestablished.
No field solver was run.

## Actual translations and inherited via-in-pad

`audit-translation.py` independently confirms all1027 via rows, routes,
pours, drills, board and logical ports equal original957. Exactly the two
reviewed source-order operations occur;24 passive pads keep their shape,
size, pin, side and relative pose while moving with their12 components.
All15 original via/pad intersections associated with these pads are same
net, with unchanged via identity and geometry. Polygon refinement128→256
segments changes retained-overlap ratios by less than0.0001.

The root search's55% preservation metric means:

`area(new pad ∩ original SAME-NET via land) / area(original pad ∩ that via land)`.

It is enforced only in its **preserve** connection mode. Its explicit
**repair** mode permits loss of that contact with reviewed reconnection.
It is not a universal original-pad-area or solder-joint capture rule. In
this trial13 of15 contacts meet it. C_HDMI_3V3_OUT/m_via_938 retains42.5041%;
C_HDMI_3V3_IN/m_via_940 retains0%. These require explicit connection review/
repair under that policy, rather than a silent preservation claim. The first
still has finite same-net copper contact; this metric alone does not prove
an electrical open. The trial's full connectivity is still pending.

C_HDMI_3V3_OUT also has32.6148% overlap with its **old pad location**. That
different metric was initially flagged too broadly and is recorded here
with the correction: component and its solder lands move together, so old
pad overlap is not the new joint's component-to-pad capture. It can matter
for retained route/via reconnection. Moving it back solely to satisfy that
unrelated metric could reintroduce the body collision it was intended to
resolve. No such move is recommended here.

Production gate `native_gate_common.review_contract()` requires exact
baseline/candidate SMT-pad hashes and an independently registered native
review for intentional land changes. It supplies no automatic55% pose
waiver. CPU, DDR and both connectors remain protected. Final moved poses
must be reviewed and registered for the **final** repaired native; this
held trial's report cannot approve a later SHA. The older rendered-freeze
check likewise uses exact equality outside explicitly declared MOVED parts.

## TPS3808 land example versus required lead geometry

The proposed exact TPS3808G01DBVR source order is manufacturer-listed and
the device's physical rows/functions are unchanged. TI DBV0006A page37
labels its2.6mm row-centre spacing a **LAND PATTERN EXAMPLE**. The actual
native2.7mm spacing uses the same.6×1.1mm rectangular pad dimensions and
.95mm pitch. Difference from that example alone is not a mandatory
package-dimension violation or a reason to redesign the footprint.

Using the actual pad pose and TI page36 package limits, the positive row
pad spans.8..1.9mm from centre. The package's2.6..3.0mm total lead span
places lead toes1.3..1.5mm from centre, within that land; the tipward.3mm
lead segment is also covered at nominal alignment. Maximum.5mm lead width
fits the.6mm land with.05mm lateral margin each side. This supports nominal
geometric lead capture. It does not bound assembly placement error, solder
volume, fillet formation or joint quality. Square pad corners versus the
example'sR.05 TYP are a process detail requiring the chosen aperture/process
review, not an assertion of failed lead capture.

Actual pin1 geometry corresponds to the TI physical reference rotated270°,
while native metadata says90°. The explicit180° CPL/reference transform
must follow pin functions and physical pin1; changing an order string does
not establish a factory library zero angle. No CPL was silently corrected.

## Existing filled/capped process, not a new feature

The original handoff already requires filled-and-capped via-in-pad. This
trial retains six layers/1mm and all nominal.15mm via holes;1015 lands are
.25mm and12 are.30mm. Same-net overlap with an SMT land is intentional
under that process, not foreign-net drill clearance. Keeping an open hole
or substituting soldermask tenting/plugging would change the assembly basis
and can cause solder wicking or uneven joints.

[JLCPCB's capability table](https://jlcpcb.com/capabilities/Capabilities?type=1)
currently describes epoxy- or copper-paste-filled, plated-over VIP for
nominal.15..55mm vias and calls that process the default for6+ layers.
This supports the **process class**, not an acceptance receipt for this
particular artwork. The final job must preserve its filled/capped selection,
flat plated soldering surface, exact final drills/annular lands, mask/paste
apertures, package/CPL mapping and solder-process review. No vendor contact,
new process upgrade or factory approval is claimed.

## Remaining bounded work

Root owns explicit copper reconnection and final-native integration;
recovery owns real export/CAM and exact review registration. This packet
supports their process reasoning without changing their files. Fresh
same-revision source/connectivity/drill/CAM checks must follow those repairs.
Power and software can then be rebound to that final SHA. Actual pin51
die-referenced waveforms, receiver guarantees/accepted characterization,
mounted thermal/current/contact behavior and board boot remain physical
evidence gaps. These are not permission for ADV or another architecture.
