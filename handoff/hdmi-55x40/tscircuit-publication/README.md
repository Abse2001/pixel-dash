# Successful current tscircuit publication —0.9.4-hdmi-order

Verified hosted page: https://abse--am3354-ddr3-module-v0-9-4-hdmi-order.tscircuit.app/ . Actual local-build release198bb42c-c2f8-4644-9dc6-224f9bc90ed6, build15596be0-ebe1-4b08-87c4-c67e801141e2. Official local-dist upload succeeded; parent browser verified four checked order downloads and the native project against their exact expected bytes. No generic fabrication-button parity or hardware operation is claimed.

The successful route was **local restore/build then official `tsci push --include-dist --no-compress`**, not a successful cloud regeneration. Actual command, from the local-publish directory:

```
TSCIRCUIT_CONFIG_DIR=/workspace/hdmi-ms-035-cli/.config /workspace/hdmi-ms-035-cli/node_modules/.bin/bun /workspace/hdmi-ms-035-cli/node_modules/.bin/tsci push --include-dist --no-compress
```

This documents the already executed operation, not a request to publish again. Credential/config contents are neither copied nor required for offline replay. Local dependency/tool paths describe the executed environment; use an installed official CLI/Bun in a fresh environment. The configured build command is `bun restore-full.ts && bun make-static.ts`.

## Compact reproducible sources

`source/` preserves the actual successful local source templates: restore-full,make-static,checked-downloadsJS,site HTML,package,config,README. `assets/` preserves the two hash-bound previews. `stage-publication.py` reconstructs the publication circuit from recovered original4f plus the checked qualified placement metadata; every physical/functional-net record is checked unchanged. It creates lossless transport fragments from that circuit and the immutable checked order ZIP. No second25MB fragment set or50MB native dump is duplicated here.

Offline staging (outside the repository, no upload):

```
python handoff/hdmi-55x40/tscircuit-publication/stage-publication.py --repo /path/to/pixel-dash --native /path/to/recovered-original4f.circuit.json.gz --destination /tmp/ms7210-publish
cd /tmp/ms7210-publish
bun restore-full.ts
bun make-static.ts
```

The exact recovered4f original and prototype-order inputs must be present at the pinned hashes. The first command emits28source files; restore-full validates SHA256 while restoring exact circuit/order bytes; make-static stages checked downloads and browser checksum reconstruction. `checked-output/` contains the verified large circuit/order intermediates excluded from upload. The actual upload tree has **28source +29dist =57files**, not57dist files. Total generated source bytes24,976,077;dist25,210,911. Large transport bytes are generated, not newly preserved in Git.

For an already staged successful tree, run `stage-publication.py` with the same arguments plus `--verify-against /workspace/hdmi-tscircuit-publish/local-publish`; it verifies all28generated source/chunk/manifest files byte-for-byte in memory without writing another transport copy. This replay passed. `reproduction-check.json` and `upload-source-manifest.json` contain exact hashes/counts. The original immutable checked order ZIP remains f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898. Published circuit8f109e8c3464fc70c18bbfe02a624396787449f35c7ff4a8c0892aee6e7ee9b3 is50,303,792bytes and retains physical4f geometry while carrying updated assembly metadata.

## Receipts and historical limits

- `final-release.json` / `final-build.json`: actual API receipts identify build_source=local and completed local user-code job with no error. Legacy cloud display fields still saypending; they are not evidence that a cloud build completed.
- `local-build-final.json`: actual0.9.4full restoration receipt. `local-static-full-receipt.json`: static checked-download staging receipt.
- `download-parity.json`: parent's actual browser UI downloads compared to checked GitHub31eff7 inputs, including native project; no new browser/network action was performed by this curation.
- `local-build-initial-v092.json`: historical local restoration test only.0.9.2 cloud attempt failed timeout;0.9.3 was stale. Neither is represented as successful.

The exact preserved uploaded `source/README.md` still contains a stale0.9.2link andcloud-build wording. This is acknowledged historical prose, not the current host or execution route; follow THIS page's verified0.9.4link. It is retained unchanged for uploaded-source parity, not silently rewritten into a different release. Corrected mainpage/download UI and browser parity are separately evidenced. No re-publication, order-package edit, commit or push was performed by this curation.
