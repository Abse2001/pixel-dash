# Deliberate body catalogue r3 — manufacturing HOLD

Catalogue r3 `24ef27ed` adds exactly five peer-reviewed retained profiles over frozen r2 `01520fc4`. Every prior exact-MPN profile, archived source binding, population exclusion and gap criterion remains equal. Only the catalogue and its fixed shared-contract digest advance; body geometry code is unchanged. Native source/copper/placement geometry is unchanged. `build-catalog.py REPO OUT` reproduces r3 from its preserved r2 snapshot and exact reviewed fact digest. `peer-review.json` records the independent coordinator review of the actual primary drawing/spec-sheet pages.

Added exact parts: Micron MT41K512M16VRP-107 IT:P max8.1×14.1/H1.2mm; TPS65217DRSLR max6.15square/H1.0; RT0402BRB072KL and RT0402BRB071KL max1.10×.55/H.35; PT0402-R-070RL max1.10×.55/H.40. The Micron evidence is explicitly manufacturer-authored industrial RevC03/2020 mirrored by DigiKey, not a newly established current vendor-hosted maximum specification. Its decoder matches VRP/IT:P and the detailed outline supplies maxima; nominal catalogue dimensions were not substituted. All96 source ball names and the A1→T1 body-axis direction bind that profile. This does not validate DDR ball-net functions, timing, signal integrity, training, hardware or electrical operation.

| Same native | Frozen r2 unknowns / body findings | r3 unknowns / body findings | r3 axis failures |
| --- | --- | --- | --- |
| ADV v35 `0a5db20f` |23 /16 |18 /18 |0 |
| MS fitted1.8 `850e9f8c` |21 /11 |16 /12 |0 |
| MS fitted3.3 `5f0dbdcc` |22 /11 |17 /12 |0 |

All old body witnesses remain identical. New v35 witnesses are U_CM4_1V8/R_CM4_1V8_FB1 (.00875mm² maximum-envelope overlap) and R_CM4_1V8_FB2/C_PRECISE_IN_A (.1925mm²); complete envelopes and all original fitted findings are in `comparison.json`. These are nominal maximum-envelope/project-gap findings, not measurements of physical interference. Neither the smaller unknown count nor a source-axis pass is full-native approval.

`test-body-contracts.py REPO V35_GZIP FRESH_WORK RECEIPT` invokes the actual current body checker on five retained native units. It also rejects wrong DDR ball name, duplicate pin number, inconsistent body-axis rotation, the actual still-unqualified Fenghua and DMN-TP parts, and a similar unreviewed MPN. All11 expected unit outcomes pass. Ten actual production export rejection controls plus composite/BOM controls pass with all15 current source/data dependencies recorded. The fresh actual v35 export continues to stop at168 source failures/56 unplaced before body/DFM/artwork; no downstream success is invented.

Fenghua0402B102K500NT and native DMN2053UW-TP remain unknown. Manufacturer -7/-13 orders are not aliased to -TP. The other16 v35 unknowns are old power/AUX/precise-buck/custom-termination records; newer proposals do not qualify or retire them without explicit ECOs. Source fact packet adoption flags describe that packet's creation checkpoint; r3 builder/index are the current explicit catalogue adoption. The original r1/r2 gate/report hashes remain available and are not relabelled. Height/lead interactions, CPL, mask/paste, factory process, thermal/current/PDN/hardware and full common-revision routing/CAM qualification remain open. No order, merge or native adoption.
