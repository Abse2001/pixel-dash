# Passive, connector and assembly cost review

Read-only review of the released original routed MS7210 Samsung512 board. No board, BOM, CPL, model or Git release file changed. Candidate prices are public direct JLC supplier observations captured in this audit; not checkout quotes or reserved stock. All quantity arithmetic follows the current estimator's low-cost spare model and is a candidate line comparison, not a new complete CLI quote. The root coordinator owns complete quote totals.

## Actionable stock replacements for review

| Item | Present part | Candidate | Candidate available | 100-board present/candidate line costs | Decision |
|---|---|---|---:|---:|---|
| Sixteen 1.8k boot straps per board | RC0201FR-071K8L / C295785 | 0201WMF1801TEE / C473568 | 54,562 | $4.015 / $1.7666 | Strong readiness candidate; same nominal, tolerance, TCR, power, voltage and terminal dimensions. Final catalog CAD/process check still required. |
| 3.6k feedback bottom resistor | ARG02BTC3601 / C5137158 | RT0402BRD073K6L / C852769 | 9,930 | $2.1094 / $2.7984 | Strong readiness candidate, $0.689 more per100. Same3.6k,0.1%,25ppm,50V,1/16W,-55..155C. Yageo body L tolerance expands from1.00±.05 to1.00±.10mm; final component/adjacent clearance and land contact check required. |

No tolerance downgrade is proposed. Existing electrical nominal/tolerance simulations need not change for these ideal resistor envelopes, but the actual source-bound export/readback and placement must be rerun if adopted. This review does not certify those runs occurred.

Primary manufacturer evidence downloaded and hashed locally:

- https://yageogroup.com/component-documentation/download/specsheet/RC0201FR-071K8L — present1.8k:0.60±.03×0.30±.03×0.23±.03mm; terminals0.10±.05/0.15±.05;1%,200ppm,25V,50mW,-55..125C.
- https://www.royalohm.com/assets/pdf/products/smd/1.pdf — candidate0201 WM: identical body/terminal dimensions;25V,50mW,1% option;>10ohms200ppm. Manufacturer0201 operating range covers original range. JLC/LCSC exact candidate identity https://www.lcsc.com/product-detail/C473568.html.
- https://www.viking.com.tw/en/product/ARG02BTC3601.html and https://www.viking.com.tw/Templates/att/ARG_Series.pdf?lng=en — present3.6k body1.00±.05×0.50±.05×0.30±.10mm, terminal lengths.20±.10mm,50V,1/16W,-55..155C.
- https://yageogroup.com/component-documentation/download/specsheet/RT0402BRD073K6L — candidate3.6k,0.1%,25ppm,50V,63mW,-55..155C;body1.00±.10×.50±.05×.30±.05;terminals.20±.10/.25±.10mm. Leadless, nonpolarized standard two-ended resistor, yet exact footprint/source import still pending.

Direct public JLC pages for candidates: https://jlcpcb.com/partdetail/C473568 and https://jlcpcb.com/partdetail/C852769. Current originals are insufficient stock (33 and0 respectively), per root's fresh53-line capture. AlternateVikingAR02BTC3601/C317920 only35available and25V supplier rating, so not preferred.

## Further savings retained as unapproved alternatives

| Item | Candidate | Available | Saving per100 boards versus fresh current exact part prices | Missing evidence / potential impact |
|---|---|---:|---:|---|
| Two Hirose headers per board | XY-100DP-DF40C / C53200820 | 4,944 | $171.94 parts ($1.7194/board) | Cross-mating, pad/pin geometry, height, contact resistance/current, retention, cycles and supply quality are unverified. Performance/reliability impact cannot be quantified from matching name/pitch. Do not substitute automatically. |
| 26 small100nF25VX5R10% caps per board | SamsungCL03A104KA3NNNC/C307379 |358,289|$7.0362 ($0.0704/board)|Same headline capacitance/rating/tolerance/package does not prove effective capacitance vsDCbias,ESR/ESL or PDN response. No substitution approved.|
| Same26 caps | HRE CGA0201X5R104K250ET/C6119754 |72,482|$9.3816 ($0.0938/board)|Same DCbias/ESR/ESL and physical/source checks absent. Tiny savings do not justify unmeasured PDN loss.|

The genuine Hirose(58) suffix/C6021443 costs $184 more per100boards than retained(51), so rejected for cost. Exact duplicate MPN cheaper codes were not established for the major passives/headers. Precision1k alternatives inspected:EverOhmsC5184075 is more expensive andonly5stock;PanasonicC1717786 stock0;RESIC328418 reduces temperature rating155→125C andpower62.5→60mW, so no automatic change. PT0402-R-070RL is a3A≤10mohm jumper, not interchangeable with a typical1A50mohm0402 link just because both say0ohm (manufacturer evidence https://yageogroup.com/component-documentation/download/specsheet/PT0402-R-070RL).

## Consolidation and remaining passives

The current Standard PCBA estimator charges $1.53 for every loaded distinct BOM line, whether basic or extended. Evidence: new-cli/quote-package/package/lib/estimate/estimate-assembly-fees.ts, estimateStandardFees. Changing a part's catalogue basic flag alone produces **zero** feeder savings. Only genuine SKU consolidation removes a loading line; no beneficial value/footprint-preserving consolidation was found. The diverse damping/clock/VREF/feedback resistor and capacitor values must be retained; unifying values would change timing, rail ratios or startup behavior. Any maximum $1.53/line setup saving should be compared against this engineering impact before proceeding.

Capacitors' DCbias/ESR, ferrites' impedance/current/DCresistance and inductors' saturation/DCresistance constrain further substitutions. Retain all existing values/models until primary evidence supports a replacement and actual gate reruns bind to that revision. Copper remains untouched; no claim of rerun simulation or new board release is made here.

## Files and limits

- candidate-cost-comparison.csv gives baseline and candidate costs/spares for2,10,50,100boards, including out-of-stock baseline hypothetical prices for comparison only.
- candidate-supplier-facts.json is sanitized public price/stock identity capture; stock is not reserved.
- evidence-sha256.json hashes manufacturer PDFs/text and machine-readable candidate outputs.
- Network: public JLC part pages and manufacturer PDFs worked. JLCSearch exact-MPN API and EasyEDA product component API returned HTTP403 to plain urllib. No bypass was attempted. CAD/source validation remains pending; public standard manufacturer dimensions provide useful evidence but do not replace exact supplier import.
