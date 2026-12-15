# Deliberate body catalogue r5 — manufacturing HOLD

R5 catalogue `c013f111b474866dafa31371aebc676e7d924693274f8b34271701afc0bc85cc` adds exactly seven authored PRIMARY95 orders: CL05B103KB5NNNC, TPS62913RPUR, TFM201610ALM-2R2MTAA, TNPW040231K2BEED, SN74AUP1G07DCKR, TNPU060318K5HWEA00 and TNPW04021K50BEED. No family/suffix aliases or custom-wire envelope are added. Source-pin cardinality and actual land-to-body axes remain strict. Exact primary facts/source hashes are from frozen PRIMARY95 body-facts18f1; source/procurement/hot-parameter qualification remains separate. Four future passive-contract orders are not admitted by this revision.

The existing LT3045IDD#TRPBF profile keeps its3.1mm square maximum body and11pins. Its pin1→5 canonical axis changes Y→X after independent full11-function/land comparison against the manufacturer-derived TOP DD10 coupon and actual62 BOTTOM projection. That peer replay is byte-identical; native source, pads, placement and CPL are untouched. Every other existing catalogue profile remains unchanged. R4 catalogue/shared-contract bytes are preserved in inputs; previous receipts stay frozen.

| Same native | Known | Unknown | Body conflicts | Axis failures |
|---|---:|---:|---:|---:|
| v62 with r4 |267|11|12|1|
| v62 with r5 |277|1|12|0|
| original fitted MS3.3, r4 |252|17|12|0|
| same original fitted MS3.3, r5 |252|17|12|0|

The remaining v62 unknown is J_AUX_WIRE custom2×20AWG termination. All12 body finding objects are unchanged, including west caps, retained control/receiver conflicts and REXT/LDO overlap. Full reports and unchanged-original checks are preserved. There is no body or manufacturing pass.

Actual body checker geometry `c5ccba60…` is unchanged. Shared contract is `f4bd08158025e050d631cdd475f5d30fc0eb8fea63002f54cd9bd022f949a2cd`. Forty-nine actual strict units/negatives pass: actual packages, wrong90° metadata, duplicate pins, unreviewed suffixes/legacy aliases, tiny wire box and altered-catalogue digest. Fifteen real export.ts controls plus composite/standalone assembly/positive body-unit checks pass expected outcomes, with no DFM solver or artwork. New actual entrypoint cases cover RPU/AUP axes, duplicate source pin, invalid resistor alias and custom-wire fallback rejection.

The actual locked r5 production entrypoint on unchanged62 `e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce` exits1 at147source-completeness failures/49unplaced, before body/DFM. It generates no artwork. Standalone body results are not substituted for this production stopping gate. All15 source/data dependencies and four actual JS implementation files are pinned before/after, and its staged plan matches the source-bound receipt.

Reproduce catalogue: `python build-catalog.py REPO OUT`. Body units: `python test-body-contracts.py REPO V62_GZIP FRESH_WORK RECEIPT`. Actual export runner: `adv7513-candidate/run-r5-native-export.py REPO CANDIDATE_DIR BOUND_CHECKER_DIR NODE_MODULES FRESH_OUTPUT` using the established Python/Shapely runtime. The actual-source regression CLI is recorded in test-actual-entrypoint.py. Own completed source-copy stages and raw duplicate were reclaimed only after byte/hash comparison to retained repo/bound inputs; receipts document regeneration. No SI/power/current native asset was removed.

This improves current-revision body knowledge and enforces errors; it does not qualify all placements, height/CPL/stencil, electrical/source values, native continuity/DFM/CAM, power/thermal/PDN/PG/OE, DDR/HDMI/full simulation or hardware. The final required simulation/specification matrix must bind all gates to one final common revision and population. Manufacturing HOLD.
