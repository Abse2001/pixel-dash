# Original MS7210 release audit

The original recovered **957df71c** remains fully connected under its authored native net model: the preserved source-bound report and later radius-aware replay both show **206 nets, zero disconnected nets and zero short contacts**. Fresh current r5 source-completeness also passes: all276 sources have physical components and bound ports. No original copper or source was changed for this audit.

“Fully routed” did not establish release readiness. The archived analytic copper DFM passed. The archived zero drill finding claim has an explicit scope: foreign traces on all layers plus inner-layer pours/via lands. A broader all-primitive0.2mm diagnostic reports297 witnesses including outer pads/pours; that is a different rule scope, not a silent reversal of the earlier pass.

Both separately fitted1.8V and3.3V variants generated real Gerber archives with actual CAM audit passes under their stated checks. Their factory readiness receipts remain false: missing sourcing entries and factory-library/CPL orientation review. Exact-MPN external sourcing is an option requiring traceability and factory acceptance, not a requirement to invent LCSC codes. These fitted hashes are not base957.

The old body pass covered only135 diagnostic pairs using older envelope tables. The fresh whole-board, primary-profile r5 check of exact957 now finds259 known bodies, six unsupported identities and12 maximum-envelope clearance findings, with zero axis failures. The findings include15µm J2/pullup separation versus the project100µm rule and permitted package flash envelopes. These are nominal maximum-envelope design checks, not proof every real assembled unit overlaps. Resolving them requires primary evidence or reversible layout changes and fresh gates. The fitted3.3 body result has17 unknowns, not the base’s six.

Order blockers therefore include complete assembly/body and height evidence; exact source/package/orderable identities; sourcing/orientation/process acceptance; and the separately tracked receiver, PCLK, thermal, boot/DDR and full HDMI electrical/physical qualification. The accepted historical TX2−44.76dB pilot remains retained under its explicit scope. Neither it nor copper connectivity proves the full transmitter/receiver path. The archived evidence inventory lists nine missing external evidence classes; the parent is separately reviewing original clock/power constraints.

ADV69’s110 disconnected nets and49 unplaced sources describe a separate unfinished redesign. They do not describe original957. No manufacturing approval is granted by this audit. `audit.json` pins each reviewed existing receipt; two fresh lightweight gate outputs are retained alongside it.

The independent [original power/BSP review](POWER-AND-BSP-REVIEW.md) verifies all15 current canonical source hashes and the retained103-check image streams. It separates original default3.3V configuration from the1.8V fitted thermal model and records receiver/PCLK limitations.

The [C24/mounted readiness follow-up](ORIGINAL-MS-FOLLOWUP.md) preserves unadopted timing experiments and explicit NOT-MEASURED templates. The [R6 package/gate checkpoint](../release-gate-v2-r6-ms/README.md) admits exact passive evidence and conditional TCA occupied bounds; original957 remains held by two legacy order strings and12 spatial findings until reviewed native fixes are adopted.
