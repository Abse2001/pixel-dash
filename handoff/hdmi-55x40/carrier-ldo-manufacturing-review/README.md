# Carrier LT3041 fragment manufacturing review — not adopted

This packet reviews the exact27-component/83-land carrier-power fragment9fce01a2…80cc6. It does not change any routed native board or approve sourcing, assembly, a stencil process, thermal performance or manufacture. The original957df71c MS7210 board remains unchanged. Power architecture, common-native copper, source/return connectivity and qualification remain the responsibility of their separate candidate lineages.

The independent LDO comparison uses the previously reviewed LT3041 TOP reference centered at(-5,0). All15 lands match after transforming to the candidate's TOP180° frame. Pin number, source function and port/land position match; pin15's explicit EPAD_GND versus EP_GND spelling is accepted as the same exposed-ground function. No other function alias is accepted. This is a land/pin/orientation review, not factory component rotation approval or hardware proof.

`add-manufacturing.py` hash-guards the exact input and both immutable reviewed reference coupons. It matches IC pads by pin plus local geometry, so repeated RPW power-terminal lands cannot silently swap. It transfers the existing RPW rounded/split polygons, DBV rounded apertures and LT3041 four-window EP candidate through the actual component transform. LT3041 EP coverage remains62.57%. The83 original copper pads, source records, net intent, ports and placements are preserved; only soldermask margins and82 new paste records are added. The two custom hand-solder wire lands receive no paste. The46 passive lands use explicitly unqualified1:1 rectangular paste and+25µm mask candidates. No passive solder-volume qualification is inferred from nominal land dimensions.

The actual circuit-json-to-gerber converter generated before/after artwork. Independent Gerbonara checks verify unchanged copper objects, every mask aperture's position/expansion, and all82 paste geometries against the earlier reviewed IC coupons plus the original passive lands. Both current schemas retain all165 pad/paste records and their manufacturing fields. Converter package0.0.125 still emits a0.0.124 header; hashes in toolchain.json bind the actual code rather than trusting that header. These results are fragment-only, not full-board CAM or global clearance results.

Six controls pass: LDO mirrored pin placement, wrong source function and shifted land are rejected; actual converter outputs with solid EP paste, a missing RPW window or added wire paste fail independent CAM. Negative trial artifacts remain outside the repository; negative-controls.json preserves their input hashes and actual outcomes. The normal before/after unit artwork is preserved here.

The process hold is explicit: RPW reference calls for0.100mm stencil versus the DBV/LT3041 engineering candidates at0.125mm; step stencil or separately qualified process is needed. LT3041 EP windowing, passive paste ratios, aperture release, mask webs, paste deposition and actual installed parts/side/orientation need process review. Square-corner native RPW copper remains unchanged, as in the earlier AUX coupon; no manufacturer-rounded-copper compliance is invented. Generic footprint body dimensions,1206 height, hot/aged effective capacitance, SET leakage and mounted thermal behavior are not closed by this packet.

Reproduce from this directory (TOOLS is a node_modules directory with the hash-pinned packages; PYTHON needs Shapely/Gerbonara):

```sh
python3 add-manufacturing.py ../carrier-ldo-candidate/replacement-power.fragment.json /tmp/carrier-manufacturing.json /tmp/carrier-fields.json
bun export-fragment.mjs ../carrier-ldo-candidate/replacement-power.fragment.json /tmp/carrier-before "$TOOLS/circuit-json-to-gerber/dist/index.js"
bun export-fragment.mjs /tmp/carrier-manufacturing.json /tmp/carrier-after "$TOOLS/circuit-json-to-gerber/dist/index.js"
bun validate-fragment.mjs /tmp/carrier-manufacturing.json "$TOOLS/circuit-json/dist/index.mjs" "$TOOLS/tscircuit/node_modules/circuit-json/dist/index.mjs"
"$PYTHON" check-cam.py ../carrier-ldo-candidate/replacement-power.fragment.json /tmp/carrier-manufacturing.json /tmp/carrier-before /tmp/carrier-after /tmp/carrier-cam.json
"$PYTHON" run-negative-controls.py "$TOOLS" /tmp/carrier-negative-controls
```

The power packet's local land, voltage-corner and control replays were independently reproduced byte-identically. Its earlier source-budget command initially failed because an archived load-hypothesis receipt was absent; this review does not silently treat that failed replay as a pass. Follow-up cecdf98 now preserves that compact archived input with a mandatory SHA guard. The standalone budget replay passes byte-identically and an actual tampered-dependency run is rejected. The result remains a historical load hypothesis, not current-native DC: the AVC VCCA source differs from the old assumed PMIC load and is being redesigned separately. See integration-review.json for the exact dependency/replay status at this checkpoint.
