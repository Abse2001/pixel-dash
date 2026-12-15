# Independent ADV/AUX component consistency audit

This is a source/component audit, not routed-board approval. The original recovered MS7210 geometry and verified103-check cap-matched image remain unchanged. The actual136a candidate fails two checks: selected TFM201610ALM-R47MTAA is recorded as simple_chip without its0.47uH inductance. Power producer205d58c and SI1e1ba9e correct that single source record; actual14583095480c2639de6f678cf3bc1aab8a3b67183b62e164e8431db153205516 passes all1,660 checks from the same audit. Complete orderable BOM and manufacturing approval remain false.

The audit verifies the live native SHA, all preserved contract hashes, and full291-component source-intent fidelity. That exported full intent is self-derived and provides data fidelity, not independent electrical validation. Independent contract comparisons cover current63 ADV parts, the23 AUX fragment parts and5 dedicated TLV parts: exact selected MPN fields, nominal capacitance/resistance/inductance, numeric/function/net pin sets and actual placed package-envelope dimensions. Contract matching does not independently prove orderability, stock, solderability or vendor guarantees. Primary-source review hashes and outstanding qualifications remain in the retained power contracts.

The generic builder input has61parts. Its TPS regulator and old C_ADV_IN/OUT are explicitly superseded:61-3+5 reviewed TLV parts yields the newer63-part intent. The three superseded references are not silently treated as current failures. All56 surviving generic ADV passive values and pin sets match their declared contracts, but all56 lack exact MPNs and placed footprints/packages. The four declared10uH filters still need actual manufacturer parts plus DCR/current/saturation and frequency-response qualification. No generic ferrite can substitute for a power inductor or be assigned an H value from impedance alone. J_AUX_WIRE is an explicit custom hand-solder termination, not an orderable factory part or qualified harness. Hot/bias/aging capacitance remains unqualified.

The producer's generic capacitance/inductance defaults were fixed in coordinated SI source. Decimal-based explicit F/H/ohm parsing preserves all56 current native nominal values exactly.1uF parses as1uF; missing units, wrong units and malformed suffixes reject. The committed producer verifier exercises those cases. The independent audit also has no nominal defaults. Seven component-only synthetic controls cover the corrected source semantics, wrong CFF, feedback resistance, exact MPN, limiter enable net, ferrite substitution and unknown units. Their routing/pour geometry is omitted deliberately; no synthetic fixture is a full-native pass. Actual136a failures are retained beside the actual14583095 pass.

Reconstruct the desired native from the pinned compact deltas in the sibling adv7513-candidate packets, then run:

```sh
python3 handoff/hdmi-55x40/component-consistency/audit-components.py NATIVE.json.gz \
 --expected-native-sha256 14583095480c2639de6f678cf3bc1aab8a3b67183b62e164e8431db153205516 \
 --native-intent handoff/hdmi-55x40/component-consistency/14583095-source-intent.json \
 --output component-audit.json
```

The original136a failure run uses its explicit native hash and sibling aux-native-increment/integration/electrical-intent.json. Run test-component-consistency.py on136a with --output CONTROLS.json to reproduce the isolated controls. No actual candidate is modified. independent-source-only.json independently confirms that14583095 differs fromd694 only in the inductor source record; all physical and other records remain equal. Prior global copper failures are not closed by that source correction.

The independent AUX package/coupon packet is preserved separately in aux-footprint-review. Integration verified all47 artifact hashes, reran73package checks and actual converter-artwork parsing, and rejected the unsplit paste variant. Those tests are fragment-only. Square-corner native copper versus rounded manufacturer lands, step-stencil/process requirements (RPW0.100mm versus DMQ/DBV0.125mm), full-board mask/CAM, routing and physical validation stay open. Full manufacturer PDFs, extracted text and page renders are not republished.
