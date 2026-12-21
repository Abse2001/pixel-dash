# XYECONN connector substitution: independent review

**Decision: retain the released Hirose DF40C-100DP-0.4V(51). Do not adopt XY-100DP-DF40C/C53200820 automatically under the user's unchanged-spec/performance/readiness constraint.** The XY part is a credible mechanical candidate, not a proved electrical/mechanical failure. No physical sample was tested. No board or release file changed.

## Positive evidence recovered

The exact XY manufacturer drawing was recovered through the publicly linked LCSC/EasyEDA supplier footprint SVG, whose package metadata points to the original PDF:

https://atta.szlcsc.com/upload/public/pdf/source/20251218/EE7714D3CFF009453287FAA51F295638.pdf

The document is manufacturer-branded Xiamen XinYi Xyeconn Electronics Co.,Ltd, drawing XY-NDP-DF40C, revision A. Its100-pin table explicitly identifiesXY-100DP-DF40C. SavedPDF SHA256: `ad3ab7bcc659e0eb5746933e8aeec9655fa8792077ad30fa56d9f059a8c0236e`. The PDF is mostly line art, so the rendered drawing was visually read rather than relying on its sparse text layer.

The primary Hirose drawing and specification were independently retrieved from official product-page document links:

- https://www.hirose.com/en/product/p/CL0684-4032-1-51
- https://www.hirose.com/en/product/p/CL0684-4032-1-51/documents?path=/api/v1/products/CL0684-4032-1-51/documents/drawing_2d/content?lang%3DEN
- https://www.hirose.com/en/product/p/CL0684-4032-1-51/documents?path=/api/v1/products/CL0684-4032-1-51/documents/spec_sheet/content?lang%3DEN

| Characteristic | XY manufacturer drawing | Hirose manufacturer documents | Finding |
|---|---|---|---|
|100-contact length|21.52±0.2mm|21.52±0.2mm|Matches|
|First/last contact span|19.6±0.08mm|19.6±0.08mm|Matches|
|Contact pitch|0.40±0.05mm|0.40±0.05mm|Matches|
|Housing width|1.85±0.2mm|1.85±0.2mm|Matches|
|Overall terminal width|2.97±0.2mm|2.97±0.2mm|Matches|
|Plug body height|1.14±0.15mm|1.14±0.15mm|Matches|
|Contact width|0.15±0.02mm|0.15±0.02mm|Matches|
|Coplanarity|0.10mm|0.10mm maximum|Matches|
|Pickup length|3.2±0.2mm|3.2±0.2mm|Matches|
|Contact current|0.3A|0.3A|Headline limit matches|
|Contact resistance|90mΩ maximum|90mΩ maximum with stated test and qualification conditions|Numerical limit matches; XY test conditions absent|
|Insulation resistance|50MΩ minimum|50MΩ minimum at100VDC|Numerical limit matches; XY test condition absent|
|Rated voltage|30VAC/DC|50VAC/DC|Lower XY rating; still above this module's nominal5V interfaces|
|Withstand|100VAC/minute|150VAC/minute|Lower XY proof rating; not itself evidence of a5V board violation|
|Temperature|-35..85°C|-55..85°C including current rise|XY range covers a0..85°C commercial target; this alone does not establish mounted ambient qualification|

Root coordinator separately ran the official CLI exact-footprint JLC import successfully and compared all104 centers to both exact-nativeJ1/J2 placements. Its report `../connector-pad-comparison.json` finds a maximum center residual0.000242mm under the tested axis transforms. That result supports a shared physical land pattern. It does not prove pin identity or a mated assembly.

Important source distinction: supplier CAD numbers contacts sequentially by row1..50/51..100; the current source uses the CM4 odd/even function map. Blindly importing its pin labels would not preserve the source port mapping. This is **not an original-board wiring fault**. Any adoption would require an explicit reviewed physical-pad/function map, preserving current copper and routing. Root owns that exact-native comparison; this peer report does not claim an independent duplicate execution.

XY's recommended nominal0.23±0.02mm signal-land width differs from the supplier-import0.20mm width. The current native0.25mm lands reach the drawing's upper tolerance bound. Thus replacing the circuit footprint wholesale with the supplier CAD is neither necessary nor justified by this evidence.

## Evidence still missing for unchanged-spec adoption

The one-page exact XY manufacturer drawing does not specify:

- Gold contact plating, minimum thickness or nickel barrier. Hirose specifies gold0.05µm minimum on contact/SMT lead over nickel1µm minimum.
- Mating with genuine Hirose DF40C-100DS/DF40HC sockets, contact engagement/retention tolerances, or cross-vendor qualification. Shared nominal dimensions alone do not guarantee mating-force/contact-force/cycle performance.
- Mating-cycle qualification. Hirose explicitly qualifies30 insertions/extractions and maintains90mΩ maximum.
- Shock, vibration and environmental qualification comparable to Hirose's published qualification conditions.
- Reflow profile/material temperature durability. Hirose specifies its soldering profile and maximum twice-action; the XY exact drawing supplies no equivalent.
- High-speed electrical characterization. Matching routed PCB geometry cannot establish an unchanged connector's internal impedance/crosstalk/eye result when replacing its contact system.

Manufacturer website was reachable. The published DF40 search returned no exact-series product entry; all seven pages in its board-to-board category and its public download index yielded no further DF40 specification/cross-mating guarantee. Additional exact-MPN manufacturer/cross-mating/plating searches found supplier listings and the same drawing, not missing qualification data. No vendor was contacted, no access restrictions bypassed, no sample/order purchased.

## Savings and performance statement

Fresh direct supplier comparison from the sibling cost audit, before shipping/tax/assembly premiums:

|Boards|Two original Hirose headers/board|Two XY headers/board|Parts saving|
|---:|---:|---:|---:|
|2|$7.9332|$4.0516|$3.8816|
|10|$35.4660|$16.4140|$19.0520|
|50|$148.8300|$62.8600|$85.9700|
|100|$297.6600|$125.7200|$171.9400|

The100-board saving is **$1.7194 per module** before modelled landing charges. Candidate stock was4,944 available in the captured JLC observation, enough for200 headers; not reserved. Both alternatives have the same nominal0.3A and90mΩ contact limit: the simple0.3A×0.09Ω worst-limit arithmetic is27mV per contact in either case. That calculation does not fill in the absent mating/plating/reliability or signal-integrity guarantees. No defensible percentage degradation or failure-rate increase can be assigned from the available documents. Consequently the savings are reported as an optional unqualified substitution, not booked into an unchanged-performance order package.

The exact original Hirose package and existing prototype release remain intact. Missing evidence blocks this optional cost substitution, not a claim that the unchanged board has just developed a connector fault.
