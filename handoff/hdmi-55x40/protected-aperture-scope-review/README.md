# Protected-aperture scope — read-only, not a plane waiver

The original lower TOP90 opportunities can satisfy the existing protection-region condition. The tempting higher two-via option cannot. No via, trace, pour, native, protected data, guard or baseline was changed; no diagnostic candidate was created.

Authority is bounded. HANDOFF-HDMI-55x40.md lines171/173 describe historical changed pours outside the buffered DDR corridor/secondary windows, with finite-frequency return qualification still open; line303 describes two small protected-plane apertures outside DDR/secondary corridors. These are specific prior results, not a general whole-plane waiver or a maximum permissible area. The current coordinator authorization permits only an isolated held diagnostic outside ALL existing windows, preserving guards and CPU/DDR signal/component geometry. It does not authorize a release or reference weakening.

## Actual checker contracts

* source/pipeline/module/check-ddr-freeze.py uses frozen-layout.json protectedBox and per-layer protected-secondary.json signatures. Its new-drill predicate reference_near adds.275mm to the circumscribed secondary corridor radius. The manifest protects38source/reference files; every current file hash passes. It does not hash entire plan.json/routes.json/pours.json files.
* source/pipeline/module/check-package-copper-freeze.py compares actual polygon copper clipped to that DDR rectangle and the secondary polygons. It rejects finite changed copper inside those ROIs, independent of unrelated exterior polygon serialization. This review does not claim a complete legacy package/plan replay passed; it proves the proposed change supports are exterior to those ROI sets relative to the bound current geometry.
* source/pipeline/module/ddr/check-reference-revision.py independently authenticates18approved native records:8traces,7vias and only three whole pours m_pour_2923/m_pour_2924/m_pour_2925. Current v49 passes this unchanged checker. **m_pour_2930 VDDS_DDR is not one of those whole-record hashes.** Neither are the listed opportunity vias813/817/826/870/935 or foreign pours3745/3784. This is not permission to change2923/2924/2925 or the regional copper/parts/signals.
* Current SI projected DDR guard is actual52DDR_* traces +97DDR_* vias buffered.5mm. That is measured separately from the historical rectangle; the full immutable ledger and all CPU/DDR protected-object invariants remain applicable.

The protection-data hashes are fixed in review-sites.py. review-original-opportunities.py reuses only its version-pinned read-only geometry initialization. Neither script offers a baseline-update or caller exemption. Reproduce either script with REPO V49_GZIP BOUND_PLAN_JSON OUTPUT. The original-opportunity input is an exact SHA-pinned snapshot of the coordinator's read-only search result, not an adopted placement.

## Frames and rejected option

Native v49 fac367c5 is centred at(0,0); bound legacy edge−77.7..−22.7/−3..37 has centre(−50.2,17). Native→legacy adds that offset. Two actual existing via positions independently match legacy V_HDMI_54/159; stale legacy diameter fields are explicitly not used. Actual vias have.15mm bores/.25mm lands.

The historical rectangle transforms to native[−28.8501,−11.15,4.2499,14.4]. Tentative818→(−18.4,−10.8) and923→(−17,−10.6) lie inside it. Their nominal.275mm antipad discs lie wholly inside; prospective VDDS_DDR m2958 removal is.020907/.030476mm² and entirely inside the rectangle. They are outside the narrower DDR.5buffer and secondary corridors, which is insufficient: the ALL-windows condition fails. Those two points stay rejected.

## Original lower TOP90 opportunities

The following gaps use the conservative old→new centreline swept by.300mm. This covers both old/new subtraction discs, a possible straight.150mm GND stub and its.175mm foreign-copper clearance envelope. It is a geometric envelope, not a designed/staged stub or a new manufacturing rule. Positive gaps are to the whole existing rectangle, actual buffered DDR copper and ALL436secondary polygons, not selected nearby windows.

| Via and supplied new centre(mm) | DDR rectangle gap | DDR.5buffer gap | Nearest secondary gap |
| --- | --- | --- | --- |
|813→(−12.075,−16.8499)|5.399900|5.622137|16.243601|
|817→(−19.25,−13.6)|2.150000|4.544588|22.583111|
|935→(−19.9,−15.55)|4.100000|6.572768|23.444892|

Every old/new disc, possible stub/envelope and swept envelope has zero intersection with every protected ROI; existing new-drill reference_near predicates also return zero failures. All five original current-anchor.300mm discs813/817/826/870/935 are exterior too. This does NOT supply unresolved new positions for826/870, or cover the later fine TOP90 centre(−15.95,−15.45) and its revised site search.

Read-only.300mm new-disc intersections with actual foreign copper are:813 removes hypothetical.019026mm² from VDDS_DDR2930,.011592from CPU_PORZ3745 and.004076from PI_LED_NPWR3784;817/.105155 and935/.169154 from2930. None is whole-record ledger-bound, and every removed-copper support is outside all measured ROIs. Circle/capsule numerical areas use512segments/quadrant; margins are millimetres, far larger than sub-micrometre chord error. These are analytical prospective differences only; no copper subtraction was written.

A future actual candidate must demonstrate only its named allowed differences, unchanged18-record/149DDRsignal-via protections and protected components, exterior changed-copper supports on every affected layer, correct reconnection, no new/worsened native electrical/clearance findings, updated DC/CAM and relevant return-path qualification. An exterior antipad is not a global power-plane, SI or manufacturing pass. The current board remains HOLD. No order, contact, merge or reference rebaseline.
