# Connector verification and exact PMIC sourcing — 21 December 2026

**Keep the original routed MS7210 board, Hirose headers and fitted TI TPS65217DRSLT.** No newly substituted part satisfies all unchanged-spec adoption conditions. Exact-part PMIC supply was found; a different PMIC is unnecessary. Original geometry, BOM, placements, firmware and released0.9.8 fabrication files remain unchanged.

## Cheaper connectors: checked, not approved for substitution

The exact XYECONN XY-100DP-DF40C/C53200820 manufacturer drawing and original Hirose drawing/specification were recovered and compared. The official current CLI successfully imported the exact JLC footprint with `import C53200820 --jlcpcb --use-exact-footprint --exclude-pin-attributes`. No guessed or regenerated generic footprint was used.

All104 land centers match the physical pad set of each original J1/J2 within0.000242mm. Both manufacturers document21.52mm length,19.6mm contact span,0.4mm pitch,1.14mm body height,0.3A contact current,90mohm contact resistance and50Mohm insulation. The native0.25mm signal lands reach the XY drawing0.23±0.02mm upper bound; the imported0.20mm land width differs from the drawing and was not copied onto the board.

The supplier library uses sequentialrow numbering; the current board uses CM4 odd/even pin functions. A blind import/BOM swap cannot establish an identical functional map; this is not a fault in the original routed board. No copper or pin mapping was changed.

The XY primary evidence does not establish genuine Hirose cross-mating/contact force, gold/nickel plating,30-cycle qualification, reflow/process or high-speed equivalence. Its lower30V/-35C limits alone do not prove a violation of this5V/commercial board, but identical headline geometry also does not prove identical reliability. Manufacturer website, search/category/downloads and primary exact drawing were exhausted without that evidence. No vendor contact or physical sample test occurred.

**Decision: retain Hirose.** The optional$171.94/100-board parts saving remains unqualified and is not booked. There is no quantified safe performance/reliability penalty available to present as an approved tradeoff. Complete dimensional comparison, primary source URLs and PDF hashes are in connector-peer/REVIEW.md. The source import and per-pad comparison are retained for future sample/document verification; they are not a new production footprint.

## Same TI PMIC: in-stock routes found

| Board quantity | Exact device/source | Live snapshot | Parts-only cash before sourcing/freight/tax |
|---|---|---|---:|
|2|TPS65217DRSLT, MouserUS|61 available; buy2 at$9.64|$19.28|
|10|TPS65217DRSLT, MouserUS|61 available; buy10 at$7.50|$75.00|
|50|TPS65217DRSLT, MouserUS|61 available; buy50 at$6.96|$348.00|
|100|TPS65217DRSLT, Arrow|250 available; MOQ/increment250 at$5.122|$1,280.50 for250|

These are the **identical fitted manufacturer MPN**, preserving D startup defaults, electrical/thermal characteristics, RSL48 footprint and pinout. No reroute, firmware, rotation or supplier-model swap is needed. TI's current authorized distributor list includes Arrow outsideJapan; peer receipts preserve this primary evidence. Arrow displays Europe inventory/shipping Netherlands, dispatch2days, datecode2326; stock and dispatch are unreserved observations.

For100boards the Arrow reel leaves150 devices: fitted100 account for$512.20, remaining150 cost$768.30. The purchase cash is$1,280.50, **not$512.20**. Compared with the earlier unfulfilled100×$5.3484 planning allowance,$745.66 more cash would be tied up before other charges. Mouser small-lot costs also exceed that earlier planning assumption. No further PMIC saving is claimed.

JLC currentT/C544571 and equivalentR/C702315 both remain stock0 in a fresh06:25UTC capture. LCSC liveR stock is also0; an indexed2324 figure was stale. TI identifies T/R as the same device with different reel quantities, but cheapR stock was not found at an authorized source. Do not substitute A/B/C startup variants.

**Use the existing TPS65217DRSLT identity and the documented source options for procurement planning.** No purchase/reservation, supplier contact, new quote, supplied-parts acceptance or consignment handling is claimed. Normal assembly sourcing/reeling/moisture handling/freight/taxes remain additional; a distributor reel is not JLC inventory. No order is authorized or placed. selected-exact-pmic-sources.json records the reviewed quantity-dependent options, not an order or stock reservation.

## Checks and release status

- Actual default `python handoff/hdmi-55x40/prototype-order/verify-order.py` rerun:25/25pass, exact original order ZIP37379b0242e5bfa65731e6d6d2d4dc0f3cc5318bdfc135b3fe9c328aed422b65.
- Eight SI completion/negative controls rerun, validating the stored complete200-case conditional analytical run and rejecting invalid coverage/verdicts. This is a fresh evidence-validation run, not200 new simulations, full-pathHDMI qualification or new physical data.
- Compiled BSP binding rerun from actual source to object, linkedSPL, bareSPL andMLO; agrees with512MiB configuration and112 retained static build/image checks. No new fullkernel build or physical boot is claimed.
- Native SHA remainsf7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe. No electrical component, routing, native, firmware, BOM, CPL, Gerber or simulation input changed. Existing exact native/CAM/connectivity receipts retain the same revision. No fresh fullnativeDRC or electrical solver run was represented as completed for an unadopted candidate.
- All physical qualification and outstanding unrelated component-stock/assembly gates retain their earlier scope. This optional connector decision does not mean a new wiring defect was discovered.

Because no substitution was adopted, no changed-board package or new tscircuit version was published. The checked0.9.8 prototype package remains the download. Evidence is hash-bound in MANIFEST.json; raw providerHTML, account fields, signedimageURLs and transient renderedpages are excluded.
