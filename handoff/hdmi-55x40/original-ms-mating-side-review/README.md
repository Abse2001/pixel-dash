# Original MS board: actual side and mating-height review

**The suspected TCA9517DR underside collision does not apply to the current original board.** Exact final4f places U_CARRIER_I2C on **TOP**, center(23.6,−11)mm, rotation0, source_component_174/pcb_component_174. Both J1/J2 are BOTTOM. The TI D0008A maximum1.75mm is outward on the top side, not in the module/carrier mating gap. Archived ADV bottom-side relocation narratives must not be transferred to this original-MS revision. No height-driven IC/footprint/native ECO is justified by this finding.

`native-binding-and-inventory.json` preserves full exact source/placement rows, row digests and the actual catalogue profiles. The board SHA is4f2e744a…; catalogue08e91abd… is the R6 catalogue actually used by the export, not a candidate geometry-derived fallback.

| Current item | Actual side | Height evidence | Mating implication |
|---|---|---|---|
| U_CARRIER_I2C / TCA9517DR | TOP | TI SCPS242D D0008A,1.75mm max | Does not occupy underside gap; enclosure above remains a separate mechanical interface |
| J1/J2 / DF40C-100DP-0.4V(51) | BOTTOM | Exact Hirose drawing EDC3-311351-00 rev10,1.29mm standalone max | Interlocking connector bodies; standalone height is not subtracted from the specified mated board separation |
| Other bottom components with exact-catalogue height | BOTTOM | Known nonconnector maximum0.90mm | No catalogued known height exceeds1.5mm; this alone does not prove mating |

## Exact interface choices and remaining finite proof

Hirose's current exact product pages list the original plug's mating alternatives: DF40C-100DS-0.4V(51) gives1.5mm mated height; DF40HC(3.0)-100DS-0.4V(51) gives3mm. Both are explicit receptacle choices, not an assumed arbitrary standoff or permission to partially mate the1.5mm connector. Product-table values are not a complete tolerance stack. No3mm carrier option was silently adopted. The attempted current Raspberry Pi full-PDF retrieval returned403; no inaccessible drawing was treated as reviewed. The independent Hirose pages establish the two mating options directly.

The152BOTTOM component records comprise only C/R/D/FB/J/testpoint references, **no bottom IC references**.79records have exact-MPN catalogue heights;73do not. The73are69parts across12exact passive/ESD MPNs plus4testpoint records without an MPN. Their absence from the height catalogue is not proof they collide; it is also not permission to infer height from package name or a successful XY-body audit. All are listed by ref/MPN/XY in the inventory. The largest currently catalogued nonconnector underside height is0.90mm. Nominal1.5−0.9=0.6mm and3.0−0.9=2.1mm are arithmetic budgets before carrier components, solder seating, board warp, connector/mount tolerances and assembly allowances; neither is a guaranteed minimum clearance.

Actionable closure is to bind the intended carrier's actual mating receptacle, opposing component/keepout map and tolerance stack, then supply the12remaining exact-part height facts and classify the4testpoints as bare lands or populated hardware. At each overlapping XY occupied region, the guaranteed minimum board separation must exceed both opposed mounted component heights plus the assembly/warp allowance. A carrier cutout helps only at its actual dimensioned location; a3mm receptacle also requires matching supports/enclosure and mating review. No cutout, taller receptacle or relocation is shown to be necessary solely because TCA is1.75mm—the TCA is TOP.

No guaranteed physical collision was demonstrated by this review. Full mating is still unqualified, with the above specific finite inputs outstanding. The existing265known/0XY-findings body result is an XY/axis gate, not complete height qualification. Current source/footprint/copper and original MS architecture remain unchanged.

Primary provenance and exact URLs are in `primary-interface-facts.json`. The retained TI PDF SHA3affd28b… identifies SCPS242D/D0008A; the Hirose drawing SHA25ef53c6… is already preserved by the connector body review. Current Hirose primary pages were observed2026-12-16. No hardware was measured or vendor contacted.

The subsequent [exact-part height closure](../original-ms-bottom-height-closure/README.md) resolves the12MPNs and classifies all4TPrecords as landless virtual anchors. The earlier73-missing-height count above is the preserved initial inventory, not the latest completion status. No mechanical fit approval follows.
