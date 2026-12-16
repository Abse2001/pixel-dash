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

This is real native operator generation; it was NOT executed by the staging test. It needs the runtime's native shared libraries, NumPy and the recorded AABB shim. Inspect its final receipt; an exit/log/size marker alone is insufficient. Then perform actual output audits (strict decoder requires VTK9.3.1/NumPy; topology auditor requires NumPy/SciPy and Shapely2 with contains_xy):

```sh
python3 /absolute/fresh-model-stage/tools/decode-operator.py \
  /absolute/fresh-model-stage/model/operator_dump.vtr \
  --output /absolute/fresh-model-stage/model/strict-decode.json
# Check the uncompressed ALL context before the potentially expensive auditor.
python3 -c "import gzip,hashlib,sys; f=gzip.open(sys.argv[1],'rb'); assert hashlib.file_digest(f,'sha256').hexdigest()=='3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559'" /absolute/ALL.json.gz
python3 /absolute/fresh-model-stage/tools/audit-post-plane-topology.py \
  /absolute/fresh-model-stage/model /absolute/ALL.json.gz
```

Compare all five vector and three coordinate payload hashes/shapes/dtypes/dimensions with the committed independent decode signatures, and all13 topology flags plus16 actual resistors/foreign samples with the admitted parent. Retain actual new full-file hashes as provenance; do not assume the whole VTK file is byte-identical merely because payloads match. Check final hash lifecycle and writer completeness independently. A failed/partial decode or topology result is not admission.

Only after those actual checks pass may a **new, separately reviewed operator-parity/admission record** bind the regenerated operator, its actual receipt/topology hashes and the numerical peer. The old frozen admission cannot be relabeled as that fresh result. Finally a separately authorized fresh-output pilot may consume those records through the pinned throughput runner. This helper does not fabricate a fresh admission, authorize a field job, or bypass that boundary. Existing-operator mode remains available only for the exact already admitted operator and its original records.

### Required topology context

The topology auditor requires **two positional arguments**: the generated model directory and the ALL context gzip. Omitting the second argument would raise IndexError after decoding the operator. Its foreign-copper sampling uses Shapely2 `contains_xy`, so NumPy/SciPy alone are insufficient.

The exact local ALL gzip is41,069,830bytes and is NOT included in Git. Its required uncompressed digest is3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559. Regenerate it only in a separately coordinated quiet/resource window, using the committed producer below and exact native4f reconstructed via the current review kit. This producer launches no EM solver, but can write a substantial context; it was not run by this staging test.

```sh
python3 handoff/hdmi-55x40/new-dut-fixture/common-whole-board/extract-common-context.py \
  /absolute/native4f.circuit.json.gz /absolute/new-context \
  --expected-sha256 4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6 \
  --pad-helper source/pipeline/module/native_pad_geometry.py \
  --expected-helper-sha256 ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c \
  --whole-board
```

Verify the resulting uncompressed context digest before auditing. The actual pinned-environment regeneration now reproduces both expected digests and every original receipt field (see context-replay/). Cross-version reproduction remains unverified; do not silently substitute a different context or borrow the old foreign-alias result. Preserving the essential EP gzip closes the model-input availability gap, not this separate topology-context/runtime dependency.

## Guarded exact-context replay — quiet window only

`replay-context-guarded.py` freezes the actual post-pilot command and resource checks. It has now executed successfully under the recorded32MiB fallback; see the actual receipt below. After SI confirms no active EM and other large writes are frozen:

```sh
python3 handoff/hdmi-55x40/new-dut-fixture/post-plane-staging/replay-context-guarded.py \
  --repo /absolute/checkout \
  --native /absolute/exact-native4f.circuit.json.gz \
  --python /absolute/pinned-python-environment/bin/python \
  --output /absolute/fresh-context-replay \
  --reference-context /absolute/retained-ALL.json.gz
```

The optional reference is used only after successful actual generation and both expected digests match. It allows an atomic hardlink replacement of the new completed duplicate, keeping both paths and exact bytes. Omit it when no immutable retained reference is available. This does not read or rewrite a solver's active files.

Exact dependencies match the original scope: Python3.12.14, Shapely2.1.2/GEOS3.13.1 and NumPy2.5.5; zlib is recorded by the replay. The generator is c690e07bd71dd147b6209aca3e731aff3b5f0d4960d06751eb9b9fab3202c098. It writes only ALL.json.gz and a small receipt, not the221,910,238-byte raw JSON. Expected gzip is41,069,830bytes/SHA8e34e16f51760d969a92a33aa68233513a88689b74c6baa24ad7f2e0d9babd16; the uncompressed digest must independently equal3ef6c35a…. Neither hash is silently updated for a different library version or result.

The child is limited to one CPU,4GiB address space,3GiB observed RSS,300seconds,44MiB per-file output and no core dump. Default start requires2GiB+64MiB+44MiB+128KiB workspace free; runtime monitoring retains2GiB+64MiB. For this bounded replay only, the coordinator also authorized `--extra-reserve-mib 32` if the64MiB prebudget fails: start then requires2GiB+32MiB+44MiB+128KiB and runtime retains2GiB+32MiB. The helper refuses32MiB when the64MiB prebudget passes and records the selected policy. The physical2GiB floor is unchanged; this is an I/O policy, not a numerical or qualification waiver. These are computational guards, not electrical tolerances. The actual fresh replay peaked at1,697,738,752bytes RSS under these guards. Reusing an existing exact native gzip avoids another native-file copy; a completely fresh checkout must budget its native restoration separately. If an attempt is interrupted, inspect child identity and existing output/control directory before any retry; never infer success from disappearance or mix files.


## Actual fresh-context entry-point result

The frozen repository wrapper ad431510… executed the exact c690e07b… extractor with helper ab0420bd… and native4f in the recorded Python3.12.14/Shapely2.1.2/GEOS3.13.1/NumPy2.5.5/zlib1.3.2 environment. Exit0,76.624seconds, peak RSS1,697,738,752bytes; both uncompressed3ef6c35… and gzip8e34e16… digests reproduce exactly. Every original generator receipt field also matches. This closes the need for an independently supplied ALL context in that pinned regeneration path; the41MB context does not need a second Git archive. It does not promise cross-version byte identity or qualify a field solution.

The64MiB prebudget failed, so the explicitly approved bounded32MiB extra I/O reserve was used. Minimum free space2,208,751,616bytes stayed above2GiB+32MiB; the physical2GiB floor did not change. No raw JSON or EM was written/run. After both hashes passed, only the completed new duplicate was atomically hardlinked to the verified immutable retained context, releasing41,070,592allocated bytes while preserving both paths and contents. Small actual receipts/profile/stdout are preserved in `context-replay/`; no context archive or operator dump is copied here.
