# Normal55 ×40 mm CM4-size single-board settings

Primary files: `single-board/MS7210-CM4-55x40-gerbers.zip`, `single-board/BOM.csv`, `single-board/CPL.csv`. **One normal 55 ×40 mm board**, original routing/MS7210. Do not select "customer panel" for these files or mix them with the optional four-up CPL/BOM.

| Setting | Value |
|---|---|
| Unit dimensions |55 ×40 mm; retain exact supplied rectangular outline/mounting holes |
| Board | Six-layer FR4, nominal1.0 mm, retained JLC06101H-3313 copper/dielectric construction, ENIG |
| Via process | All1027 Ø0.150 mm L1–L6 vias epoxy-filled and copper capped both faces, preserving existingØ0.250/0.300 mm lands and supplied mask; tenting alone is not equivalent |
| NPTH | FourØ2.700 mm unit mounting holes, open/unplated |
| Population |265 placements,53 selected MPN/code pairs; two DNPs and TP metadata excluded |
| Assembly | Standard, both sides; Economic is unsuitable for the double-sided0201 population |
| Assembly handling | Handling remains an order check: the live automatic editor currently shows V-CUT only, with zero row/column spacing disabled. **Do not use that default on the original unit borders.** Keep finished units55 ×40 mm. Published routed/tab handling is required; an independently checked optional customer-panel archive already exists, but no handling path has been accepted in a live assembly quote. |
| Stencil | Separate TOP/BOTTOM80 µm framed laser/electropolished foil, supplied fitted apertures unchanged. Fine-powder/qualified printing with SPI; no broad step or assumed jet service |
| Procurement overlay | U_PMIC uses TPS65217DRSLT/C544571, manufacturer-proven identical TPS65217D/RSL48 device with different reel quantity. Never label the R-part codeC702315 as T. All other selected parts unchanged. |
| CPL frame | Global board TOP, X right/Y up, millimeters, origin at board center; raw native CCW angles, Top/Bottom labels, no mirrored bottom coordinates |

Normal checkout still includes exact stock/attrition and component matching, plus reviewing the placement/CAM preview against the supplied pin1/A1 drawings. Those are ordinary order steps. Current stock is not reserved, and no upload/order/payment/contact is authorized or performed here.

Build-time controls: exact incoming MPN/marks/traceability; PMIC MSL3/dry-pack handling; controlled TCA9517DR all-material envelope6.2 ×5.3086 ×1.75 mm; paired DF40 registration/coplanarity/mating; repaired/partially captured passive-land inspection; SPI/AOI/X-ray/connector fillets. Uniform80 µm supplies two-thirds of the same connector apertures'120 µm recommended-condition volume; retain first-article joint/retention checks, without calling it qualified yield.

Use MS108 for protected first power with external loads disconnected, current limits and per-contact current/temperature observation. Full600 mA-each output capability, real HDMI/PCLK, boot/DDR and thermal performance are unqualified until measured. Do not exceed0.300 A per contact or waive the target. See the existing power/bench matrix. These are first-hardware tests, not a demand to test nonexistent hardware before ordering a prototype.
