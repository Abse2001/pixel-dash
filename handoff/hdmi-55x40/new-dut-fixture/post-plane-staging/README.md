# Stage the admitted pilot inputs without a field solve

`stage.py` closes the missing-adjacent-loader gap in the pilot packet. Its SHA-pinned input list selects the exact three pure loaders, runner, small model/admission receipts, recipes and committed process contract. It requires two explicit input paths: the preserved EP parent gzip (now included here) and the independently admitted native operator. It copies only small files, links immutable large inputs, restores topology from gzip, and records every original/staged recipe hash. Only named path fields change. It never calls `load_deck`, imports the executing runner, rebuilds the169MB XML, or invokes a solver.

```sh
python3 handoff/hdmi-55x40/new-dut-fixture/post-plane-staging/stage.py \
  --parent-ep-gzip handoff/hdmi-55x40/new-dut-fixture/post-plane-staging/essential-inputs/ep-parent.xml.gz \
  --operator /absolute/operator_dump.vtr \
  --output /absolute/new-stage
```

The EP gzip must have SHA339cc7def5aadf0f140b93128f9091ecb2aa39187bc2eefd47c31bead9238c8f; the admitted operator must have SHAe9aca56888ab7dfa009a5625a5864c8b5ea935b808942d572cace228395e7edf. The exact EP gzip is preserved in `essential-inputs/ep-parent.xml.gz`; the generated admitted operator remains external. Neither is inferred from a filename or an arbitrary newly generated result. Preserve immutable references while the stage exists. A future independent edit must first make a verified private copy, rather than writing through a shared hardlink.

The resulting `tools` directory contains the import chain; `model` contains the restored small records and linked operator; `admission.json` preserves exact087ba1f6… bytes. The old peer path inside that admission is informational and is not dereferenced by the runner. A staged recipe's hash differs solely because of explicit path relocalization, not geometry/source changes. The runner still verifies reconstructed model bytes before any authorized execution. The stage test proves imports and identity bindings only, not a fresh XML/operator reconstruction.

The frozen runner also requires its pinned native openEMS/AABB installation at the documented `/workspace/hdmi-ms-em-runtime` and `/workspace/hdmi-ms-aabb-runtime` locations. This helper does not install runtime binaries or authorize running the staged pilot. For an independently authorized execution, Python needs NumPy and the pure loader imports need the standard library. The stored runner remains throughput-only, never a long or qualified capture.

## Exact parent provenance and remaining input preservation

The committed parent producer is `../common-whole-board/ep-return/build-common-dut-grounded-ep.py` (SHAbaad3d5c469cb166bf74cf2bd603f724100dc1f3a125551354fd48dc605cbb97). Its native input is4f2e744a… and its uncompressed ALL context digest is3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559. The context extractor, exact producer, plan, receipts and strict source-equivalence controls are committed. The actual context gzip remains locally retained; the exact EP parent gzip is now preserved in this packet. No new Git-only, cross-version source-to-serialization proof is claimed. Geometry ordering/formatting may depend on the recorded NumPy/Shapely environment.

The exact27,301,800-byte parent gzip is preserved once, rather than a fresh transient field or raw operator dump. Its streaming numerical-XML/source scan, exact compressed/raw hashes, conservative disk budget and no-copy hardlink preservation are recorded in `essential-inputs/preservation-receipt.json`. The model stage can now consume the committed exact parent input. Native operator regeneration, runtime installation and cross-version source serialization remain separate; this is not an executable Git-only field-solver claim. `actual-stage-receipt.json` and `negative-controls.json` preserve the actual successful staging and three rejected controls; no EM or full XML reconstruction was performed.

## Bootstrap before an operator exists

`--model-only` breaks the existing-operator bootstrap cycle. It forbids `--operator`, omits the old operator/parity/topology/admission and pilot runner, and copies the exact frozen v3 no-march supervisor plus the strict decoder and topology auditor. Successful staging is not numerical admission. The actual model-only test imported only pure loaders; it did not execute the following native command.

```sh
python3 handoff/hdmi-55x40/new-dut-fixture/post-plane-staging/stage.py \
  --model-only \
  --parent-ep-gzip handoff/hdmi-55x40/new-dut-fixture/post-plane-staging/essential-inputs/ep-parent.xml.gz \
  --output /absolute/fresh-model-stage
```

The model-only stage intentionally has no `operator_dump.vtr`, `operator-parity.json`, `pec-topology.json`, admission or run receipt. The old successful operator receipt is not borrowed. All three recipe transformations retain exact non-path fields. The two modes cannot be combined; missing mode/operator arguments reject before output.

For a **separately authorized** bounded no-march run, after restoring the exact native runtime and confirming its resource guards, the actual frozen entry point is:

```sh
python3 /absolute/fresh-model-stage/tools/preprocess-post-plane-memfd-v3.py \
  /absolute/fresh-model-stage/model
```

This is real native operator generation; it was NOT executed by the staging test. It needs the runtime's native shared libraries, NumPy and the recorded AABB shim. Inspect its final receipt; an exit/log/size marker alone is insufficient. Then perform actual output audits (strict decoder requires VTK9.3.1/NumPy; topology auditor requires NumPy/SciPy):

```sh
python3 /absolute/fresh-model-stage/tools/decode-operator.py \
  /absolute/fresh-model-stage/model/operator_dump.vtr \
  --output /absolute/fresh-model-stage/model/strict-decode.json
python3 /absolute/fresh-model-stage/tools/audit-post-plane-topology.py \
  /absolute/fresh-model-stage/model
```

Compare all five vector and three coordinate payload hashes/shapes/dtypes/dimensions with the committed independent decode signatures, and all13 topology flags plus16 actual resistors/foreign samples with the admitted parent. Retain actual new full-file hashes as provenance; do not assume the whole VTK file is byte-identical merely because payloads match. Check final hash lifecycle and writer completeness independently. A failed/partial decode or topology result is not admission.

Only after those actual checks pass may a **new, separately reviewed operator-parity/admission record** bind the regenerated operator, its actual receipt/topology hashes and the numerical peer. The old frozen admission cannot be relabeled as that fresh result. Finally a separately authorized fresh-output pilot may consume those records through the pinned throughput runner. This helper does not fabricate a fresh admission, authorize a field job, or bypass that boundary. Existing-operator mode remains available only for the exact already admitted operator and its original records.
