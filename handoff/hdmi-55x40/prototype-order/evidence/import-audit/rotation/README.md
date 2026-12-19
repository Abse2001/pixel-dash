# Exact supplier-reference placement candidate

**Stable result:** `supplier-reference-CPL.csv` preserves all265 centers/sides and all BOTTOM angles. It changes only seven TOP rotations to the selected EasyEDA library references. Native/copper and production CPL are untouched by this worker.

| Ref | Current | Supplier-reference candidate |
|---|---:|---:|
| Q_CARRIER_DISCHARGE |90|0|
| U_CARRIER_LEVEL |0|270|
| U_CARRIER_I2C |0|270|
| U_CM4_PG1 |90|180|
| U_GPIO_1V8 |0|180|
| U_CPU_WARM |90|270|
| U_CARRIER_DISCHARGE |90|270|

`candidate-reference-changes.json` records each exact supplier-code/package UUID/raw-response hash, every matched numbered pin and the cardinal positive-axis topology proof. U_CPU_WARM is a full5-pin rigid fit (max0.0000899mm): its selected C7830 library reference differs180degrees from the native footprint reference. The other six preserve full numbered topology under a cardinal rotation and positive independent axis spans, with normalized residual below0.000001mm. This establishes their angle reference despite geometric land variants; it does not approve replacing copper with supplier dimensions. See sibling `geometry/critical-arbitration.json` for the independent primary land-capture review. No centroid shifts are justified by the asymmetric rigid-fit residuals of Q/G04, so all centers remain unchanged.

## Coverage and exceptions

All265refs/53selected codes were considered.52current supplier footprints produce250exact numbered-center fits and12orientation fits with explicit span variants. Two header exceptions and one missing-CAD resistor remain.237known two-terminal nonpolar R/C/L/FB refs keep the nearest180degree-equivalent original angle; that equivalence is never applied to polarized diodes, transistors or ICs.

J1/J2 remain selected DF40C-100DP-0.4V(51)/C531031. Supplier CAD uses1..50along one row and51..100back along the other; native/officialCM4 numbering interleaves odd/even contacts. Neither rotation nor mirror alone can fix the raw label scheme (about14mm residual). At unchanged BOTTOM R0, the explicit diagnostic adapter `native(2k-1)->supplier(101-k)` and `native(2k)->supplier(k)` aligns all100electrical centers per header within0.000102mm. `header-numbering-diagnostic.json` preserves this comparison. This is a CM4 logical-label adapter, not a claim that Hirose labels its physical contacts that way. The earlier officialCM4IO witness independently verifies intended array direction/33.92mm center spacing/four mounting-hole centers; its receptacle-versus-plug land rows differ0.185mm, as recorded there. Use a native/CM4-numbered custom reference or witnessed manual override; do not silently use supplier perimeter numbers as native nets. Header physical manufacturer index and actual vendor mapping remain open; their CPL rows are not changed.

R_CM4_3V3_FB2 / ARG02BTC3601 / C5137158 has no available exact-code supplier CAD (public response component-not-found). Its original angle is retained, not substituted. Y_OSC0 aligns at current90degrees, while its exact primary sheet does not specify a distinct visible lid pin1 mark. That marking gap remains.

## Coordinate and export evidence

Derived source attribution: **JLCEDA/EasyEDA Official Library**, where the supplied records identify official origin: https://lceda.cn/ and https://easyeda.com/. The sibling supplier cache retains immutable raw responses/identity receipts; this folder holds derived results.

[EasyEDA Standard file format](https://docs.easyeda.com/en/DocumentFormat/3-EasyEDA-PCB-File-Format/) documents footprint-head origin fields and10mil stored units (0.254mm each). [Standard editor FAQ](https://docs.easyeda.com/en/FAQ/Others/) states Xright/Ydown. Parse centers as `p=((x-headX)*.254,-(y-headY)*.254)` into native Xright/Yup. [Footprint attributes](https://docs.easyeda.com/en/PCB/Footprint-Attributes/index.html) documents automatic mirroring when changing sides. This audit makes its parity explicit: TOP `q=R(theta)*p+t`; BOTTOM `q=R(theta)*Mx*p+t`, where `Mx(x,y)=(-x,y)`. Full pin numbers determine orientation; no pad1-only inference is used. This is the named audit transform, not an undocumented claim about every machine's bottom zero.

[EasyEDA pick-and-place export](https://docs.easyeda.com/en/PCB/Export-Coordinate/index.html) distinguishes midpoint `Mid X/Y`, reference origin `Ref X/Y` and first-pad coordinates, and states JLCPCB does not need the optional extra mirror of bottom coordinates. [JLC CPL specification](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) requires millimeter component-centroid coordinates and positive CCW angles. Thus no globalXY mirror, arbitrary whole-board translation or substitution of raw library-head origin for the current centroid is made. These documents support coordinate/export conventions; they do not prove selected CAD zero equals machine/feeder zero.

## Checks and integration scope

`python fit-import.py` regenerates the all265table, exact-cache full-number fits, seven-change supplier-reference candidate and11negative controls. Controls reject opposite asymmetric ICs, pin1/pin2 rebinding, wrongYsign, omitted bottom parity in the explicit custom header reference, and raw header numbering as a rigid correction. The invalid raw header is never used as a good labelled-fit baseline. Candidate readback verifies265centers/sides exactly unchanged and only the seven named TOP angle edits.

CandidateSHA256 `a6d228560990d03ee76c8265ab1639b80debc479aacd45693abdd8d205e33e22`; originalCPLSHA256 `291d2b212fbe3bd35b1e291202f750af93bd45e3fc30faa9c08ea1db280605ba`; nativeSHA256 `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`.

Root owns canonical integration. This is the concrete selected-supplier-reference import fix candidate, with remaining exceptions exposed. It is not a machine-approved placement release: actual vendor preview must still reconcile exact models/index marks, particularly the custom header reference and crystal mark gap, against the existing primary28table. No quote/contact/upload/order, term acceptance, geometry change, solver or manufacturing approval was performed by this worker.
