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


## Final four-site fine-TOP90 opportunity

`joint-four-review.json` separately covers the final supplied TOP90 centre(−15.95,−15.45), keeps826 fixed and binds the exact root17-artifact search packet/joint selector. The selector is independently replayed byte-for-byte; this does not rerun or endorse all finite metal-search predicates as a full routing pass. Candidate sites813→(−13.325,−18.4999),870→(−13.75,−18.45),817→(−18.55,−12.75),935→(−19.85,−16.05) remain opportunities, not native moves.

| Via | .300mm swept-envelope gap to DDR rectangle | DDR.5buffer gap | Nearest secondary gap |
| --- | --- | --- | --- |
|813|5.599900|5.727571|16.264486|
|870|6.000000|6.206274|16.663071|
|817|1.300000|3.649000|21.815831|
|935|4.350000|6.801762|23.444892|

All old/new discs, straight.150mm possible stub copper, its.175mm clearance envelope and conservative.300mm sweep are exterior to every existing ROI. New-disc cuts touch2930 only for813/817/935;870 touches2930 plus GND2968/2986. None is among the whole-record DDR-ledger pours. The nominal closest pair813/870 has.177919397mm land gap,.277919397mm bore gap and.227919397mm foreign-bore-to-land gap; process tolerances are not qualified.

**Projected straight GND813 and SYSBOOT5-870 centreline stubs cross at(−12.5193159,−17.6012523).** Such stubs would short if routed on the same layer. No actual stub/short is asserted: joint or different-layer routing and full actual connectivity/spacing checks are required. ROI exteriority cannot be presented as a route pass.

The sibling protected-lineage-review packet is independently executed on recovered957→held50:39changed pour records,437ROIs,zero new protected-region intrusions. Per-record comparison prevents overlapping same-net pours hiding a changed record. This is incremental evidence only. Both original historical guard failures remain explicitly unsuppressed; the older immutable model versus approved13876615-native reference mismatch is being investigated separately. No current-native gate or baseline is refreshed here. Actual50 is not promoted to a common release by this pour-only paper.

The cleanup receipt removes only this worker's hash-identical, completed old-v35 temporary raw copy after comparison with its retained gzip; source/base/delta/log/report/final artifacts remain. No fresh export batch was run under the low disk condition.
