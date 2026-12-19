# Published pick-and-place fix provenance

The actual npm `circuit-json-to-pnp-csv@0.0.23` package was downloaded and its registry SHA-1/SHA-512 verified. Tarball SHA-256: `d8211805e6cb27501c1bb447c82268b845caf7ea7027ed43641a76abf78e1c2d`. npm gitHead is [80d040650dfe2b84ad6540c9c9c52abe3bdcc3cc](https://github.com/tscircuit/circuit-json-to-pnp-csv/commit/80d040650dfe2b84ad6540c9c9c52abe3bdcc3cc). Both published source-map modules match that pinned upstream source exactly. Full raw metadata remains local; this curated receipt omits maintainers and irrelevant registry history.

The package retains `populatePartOrientationMetadata` and the explicit `requireSupplierRotation` option. Its attempted strict default was reverted before this release. Therefore the real board exporter explicitly sets `supplier: "jlcpcb", requireSupplierRotation: true`; installing the release without those options would still allow warning/fallback behavior.

`npm-release-receipt.json`, `fetch-receipts.json`, `published-source-map-proof.json`, `release-matrix.json` and compact `upstream-fix-history.json` preserve the version/integrity/fix identities. The small original published tarball is retained. MIT licensing remains in that package.

`verify-published.mjs` tests the actual installed published implementation after the pinned runtime installation described in the parent README. The original fixture results are retained in `published-runtime-verification.json`. The final board itself has separate strict export, full-pad metadata and independent readback tests; these package fixtures are not board qualification.

Public JLC/EasyEDA coordinate/rotation sources are recorded in `primary-rotation-doc-receipts.json`. The fix relates authored and supplier library frames; it does not fetch or prove the factory feeder/placement preview.
