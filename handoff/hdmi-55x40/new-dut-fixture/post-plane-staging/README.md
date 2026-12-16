# Stage the admitted pilot inputs without a field solve

`stage.py` closes the missing-adjacent-loader gap in the pilot packet. Its SHA-pinned input list selects the exact three pure loaders, runner, small model/admission receipts, recipes and committed process contract. It requires two explicit external inputs: the original EP parent gzip and the admitted native operator. It copies only small files, links immutable large inputs, restores topology from gzip, and records every original/staged recipe hash. Only named path fields change. It never calls `load_deck`, imports the executing runner, rebuilds the169MB XML, or invokes a solver.

```sh
python3 handoff/hdmi-55x40/new-dut-fixture/post-plane-staging/stage.py \
  --parent-ep-gzip /absolute/deck.xml.gz \
  --operator /absolute/operator_dump.vtr \
  --output /absolute/new-stage
```

The EP gzip must have SHA339cc7def5aadf0f140b93128f9091ecb2aa39187bc2eefd47c31bead9238c8f; the admitted operator must have SHAe9aca56888ab7dfa009a5625a5864c8b5ea935b808942d572cace228395e7edf. Both remain external in this checkpoint. Neither is inferred from a filename or an arbitrary newly generated result. Preserve immutable references while the stage exists. A future independent edit must first make a verified private copy, rather than writing through a shared hardlink.

The resulting `tools` directory contains the import chain; `model` contains the restored small records and linked operator; `admission.json` preserves exact087ba1f6… bytes. The old peer path inside that admission is informational and is not dereferenced by the runner. A staged recipe's hash differs solely because of explicit path relocalization, not geometry/source changes. The runner still verifies reconstructed model bytes before any authorized execution. The stage test proves imports and identity bindings only, not a fresh XML/operator reconstruction.

The frozen runner also requires its pinned native openEMS/AABB installation at the documented `/workspace/hdmi-ms-em-runtime` and `/workspace/hdmi-ms-aabb-runtime` locations. This helper does not install runtime binaries or authorize running the staged pilot. For an independently authorized execution, Python needs NumPy and the pure loader imports need the standard library. The stored runner remains throughput-only, never a long or qualified capture.

## Exact parent provenance and remaining input preservation

The committed parent producer is `../common-whole-board/ep-return/build-common-dut-grounded-ep.py` (SHAbaad3d5c469cb166bf74cf2bd603f724100dc1f3a125551354fd48dc605cbb97). Its native input is4f2e744a… and its uncompressed ALL context digest is3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559. The context extractor, exact producer, plan, receipts and strict source-equivalence controls are committed. The actual context gzip and EP parent gzip are locally retained; no new Git-only, cross-version serialization proof is claimed. Geometry ordering/formatting may depend on the recorded NumPy/Shapely environment.

The minimal preservation candidate is the exact27,301,800-byte parent gzip once, rather than a fresh transient field or raw operator dump. Publication of that essential input is pending a source/content scan and coordinated post-pilot disk budget. The current stager fails closed until the explicit external input is available. `actual-stage-receipt.json` and `negative-controls.json` preserve the actual successful staging and three rejected controls; no EM or full XML reconstruction was performed.
