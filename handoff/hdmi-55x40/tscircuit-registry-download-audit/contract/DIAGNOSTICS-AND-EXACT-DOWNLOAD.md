# Native135diagnostics and exact registry artifact download

Current published-input SHA256: `8f109e8c3464fc70c18bbfe02a624396787449f35c7ff4a8c0892aee6e7ee9b3`,13,390elements. Read-only audit script and receipt: audit-native-diagnostics.py / native-diagnostic-audit.json. No diagnostics were deleted, no board or platform modified, no new solver/CAM run claimed.

All135native error records are **pcb_courtyard_overlap_error**. Their135unique named component-pairs exactly equal the135pairs in the archived actual4f native-body review. Current265component center coordinates and sides independently match the bound placement contract. The publication manifest binds these current bytes to metadata-only changes from4f with physical/functional records unchanged; this audit did not independently rerun the entire physical-record equivalence check.

The archived review found zero positive body intersections for these135pairs, with minimum conservative body gap0.130mm. The separate global body screen covered265known bodies and17,664same-side pairs, minimum0.100mm within its numeric tolerance. **The generic courtyard overlap findings still exist**: they are inherited, reviewed courtyard-envelope rule conflicts, not135new shorts or evidence of135physical body collisions. They must not be labeled erased, newly recomputed clean DRC, or universally waived. Body-envelope conclusions remain conditional on exact incoming package dimensions; height and assembly-process qualification is explicitly false in that receipt. Hardware/factory release holds are independent.

The saved4f composite artwork gate passes19scoped checks including source completeness, body coverage, connectivity, drills, protected lands, CAM round trip and connector paste; that scope does not approve generic converter output, all assembly processes or physical operation.

Warnings remain distinct:123unnamed-trace,103missing-courtyard,34underspecified-pin,31missing-ground-role,28missing-power-role,18reference-designator convention,9missing-MPN and2connector-facing warnings. All9missing-MPN references are TP_* records explicitly excluded in the existing body review as hash-bound archived trace anchors; they are not9new unselected production components. Missing courtyard and pin-role definitions remain metadata coverage limitations; do not infer absent electrical power/ground from role flags alone. Connector warnings are inferred orientation metadata and still require the relevant connector access/mating evidence; this audit does not waive them.

## Exact checked archive through the registry UI

The pinned official frontend's PackageFileView loads metadata for the selected release/file, then its Download icon requests `/package_files/download?package_file_id=...` with blob response and saves the original filename. It does **not** regenerate Gerber/BOM/CPL. The file route builder uses `/{author}/{package}/blob/{encoded/file/path}`; version or package_release_id pins release identity.

For the existing artifact path established by restore-full.ts:

`https://tscircuit.com/abse/am3354-ddr3-module/blob/dist/order/MS7210-CM4-55x40-prototype-order.zip?version=0.9.7-hdmi-order`

This is the exact-archive route, separate from the generic Fabrication Files command which regenerates data with its current converters. Parent reported the live browser ZIP download succeeded and matched the GitHub checked archive and three inner deliverables; that browser verification was performed by root, not this audit. A shell403error1010 does not invalidate a separately observed browser download and must not trigger access-control workarounds.

Source: https://github.com/tscircuit/tscircuit.com/blob/f7dd9d905aab62a683c67573d2184734bbf7d252/src/components/ViewPackagePage/components/tab-views/package-file-view.tsx (handleDownload); src/lib/package-file-routes.ts.

## README update without a new version

Official registry-api create_or_update is an owner-session POST using handlePackageFileUpload. Body: `{package_release_id:VERIFIED_CURRENT_ID,file_path:"README.md",content_text:FULL_CORRECTED_README}`. It upserts the normalized existing path. `.md`/`.txt` files explicitly do not trigger build reset; updating README leaves the native/artifacts intact and only updates package modification time. Use the normal CLI-auth context, verify the response and actual README retrieval, and keep credentials out of logs.

Official CLI authentication reads TSCIRCUIT_TOKEN or Conf(projectName:"tscircuit",cwd:TSCIRCUIT_CONFIG_DIR||undefined).sessionToken; uses Authorization `Bearer TOKEN`; base is configured registryApiUrl or `https://registry-api.tscircuit.com`. Prefer the existing getRegistryApiKy helper when available. The audit read public helper source only, never credentials.

Sources pinned in large-upload/: registry-api654d6b8 routes/package_files/create_or_update.ts and lib/package_files/handle-package-file-upload.ts; CLI111f46d lib/cli-config/index.ts and lib/registry-api/get-ky.ts. No API write was performed here.
