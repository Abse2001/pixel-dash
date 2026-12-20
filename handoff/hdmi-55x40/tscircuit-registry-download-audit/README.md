# Checked tscircuit.com order download — 0.9.7-hdmi-order

**Use [this order ZIP on tscircuit.com](https://tscircuit.com/abse/am3354-ddr3-module/blob/dist/order/MS7210-CM4-55x40-prototype-order.zip?version=0.9.7-hdmi-order). Click the file download icon beside `MS7210-CM4-55x40-prototype-order.zip`.** It is the official registry file under Files → dist → order, rather than an assistant-hosted attachment. Extract the outer ZIP and use its Gerber ZIP, BOM.csv and CPL.csv together.

The actual browser-downloaded 6,635,872-byte archive has SHA256 `f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898`. It is byte-identical to the [GitHub prototype order package](../prototype-order/single-board/), including each of those three production members. Root and an independent reviewer both checked the actual download. The same four GitHub files were fetched from actual remote commit `a4873245e9adfe336a4b94c8c90766b65ff65ce4` and SHA-verified; this commit does not alter them.

This publishes the original routed AM3354 + DDR3L + MS7210, one normal 55 × 40 mm unit. The seven supplier-reference TOP rotation fixes remain included, all 265 centers/sides and all physical geometry remain unchanged. Engineering prototype files are available; part/placement/handling acceptance remains an ordinary assembly-order check. Protected first-board HDMI, DDR/boot, power/current-sharing and thermal measurements remain open. No order/payment, contact, quote, merge or architecture change occurred in this publication.

## What was actually published and tested

- Official package `abse/am3354-ddr3-module`, version `0.9.7-hdmi-order`, release `9e387109-e730-4ee9-8d10-3dcb297669d6`, cloud build `2d57dc05-707e-40ed-a756-abd1c8b39110`. The real cloud job completed with no error; actual UI downloads prove usable output, independent of stale legacy display-status fields.
- Official source-only `tsci push --no-compress` uploaded all 26 lossless source files; configured `bun restore-full.ts` restores full `dist/index/circuit.json` and exact checked order artifacts. This resolves the missing default native artifact in the older local/static release. Source-only publication avoids client JSON body limits; earlier 0.9.5/0.9.6 local-dist attempts hit HTTP413 and are not usable release claims.
- Actual registry Download → Circuit JSON contains all 13,390 records, equal record for record to the 50,303,792-byte input SHA256 `8f109e8c3464fc70c18bbfe02a624396787449f35c7ff4a8c0892aee6e7ee9b3`. The UI pretty-prints JSON, so its serialized byte hash differs; complete array equality passed. Assembly-only metadata differs from original native `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`; physical and functional-net records do not.
- Actual registry file-page order ZIP and all its production files match GitHub byte for byte. [Root receipt](receipts/0.9.7-ui-checked-zip-verification.json), [independent receipt](peer/registry-checked-order-zip-parity.json), [actual remote GitHub hashes](receipts/github-order-byte-verification.json).
- The published README was corrected through the supported owner `package_files/create_or_update` README-only operation. This path is non-build-triggering; native/build/order artifacts were not replaced. Public README download is byte-equal to the retained source. Browser UI visibly showed the corrected checked-ZIP instructions.

## The two download commands are different

**The checked file-page ZIP passed exact parity.** The top-level **Download → Fabrication Files** button regenerates with the site's current converter versions. Its actual 30,918,204-byte download is not the checked packet: 61 centers are rounded to 3 decimal millimeters (maximum axis difference 0.0005 mm), 265 BOM Footprint labels are supplier codes instead of package labels, and two optional Fab drawings are added. All 265 MPNs, LCSC codes, sides and supplier rotations match, including all seven fixes and TPS65217DRSLT/C544571. No precision or metadata waiver is used to call it exact.

Eight production layers/drills were physically proved equivalent. Six copper layers have identical expanded polarity-bearing primitive multisets but changed draw order; order-independent equality alone is not proof for mixed dark/clear drawing. Top paste uses different primitive decomposition; full union equivalence was not pursued after the preserved byte-exact download passed. No copper/paste defect is demonstrated by these serialization changes. [Independent actual-result report](peer/ACTUAL-REGISTRY-RESULT.md), [strict comparison](peer/registry-0.9.7-parity.json), [bounded physical arbitration](peer/physical-arbitration.json). Use the checked file-page ZIP above for this revision.

Direct shell HTTP requests to the platform's usercontent artifact host returned 403/error1010; they are not claimed as successful remote byte checks. The actual official browser file download succeeded and is the evidence used here. No alternate hostname, credential or access-control workaround was used.

## Visible diagnostics

The UI's 135 errors are inherited `pcb_courtyard_overlap_error` records, all matching the archived actual-body review pair set. On the unchanged 265 placements that conditional review found zero body intersections, minimum 0.130 mm gap among reported pairs and a 0.100 mm all-body clearance screen. These remain courtyard-envelope findings; they are not suppressed, a new clean DRC claim, or proof of actual height/process qualification. Nine missing-MPN warnings are TP_* trace-anchor exclusions. All native diagnostic counts and scope are retained in the [independent diagnostic audit](contract/native-diagnostic-audit.json) and [interpretation](contract/DIAGNOSTICS-AND-EXACT-DOWNLOAD.md).

## Reproduce without uploading

From a repository checkout, using the exact recovered original4f gzip native and an installed Bun:

```
python handoff/hdmi-55x40/tscircuit-registry-download-audit/stage-publication.py \
  --repo /path/to/pixel-dash \
  --native /path/to/original4f.circuit.json.gz \
  --destination /tmp/ms7210-registry-097
cd /tmp/ms7210-registry-097
bun restore-full.ts
```

The producer derives the exact publication circuit from original4f plus checked qualified placement metadata and checks every physical/functional record unchanged. It emits 26 files from the retained source templates, checked ZIP and existing preview assets; transport fragments and another large native dump are deliberately not duplicated in Git. `restore-full.ts` verifies every bound hash before emitting the full native and exact Gerber/BOM/CPL packet; it never regenerates CAM or reroutes. `--verify-against /path/to/staged/source` compares all 26 expected files in memory. This replay passed against the actual published source tree, including the later README-only correction; [replay receipt](receipts/reproduction-check.json), [all source hashes](receipts/source-manifest.json).

The actual executed upload was `tsci push --no-compress` from that staged directory with the previously authorized CLI session. Credentials/config were neither preserved nor printed. `source/` and receipts contain only reviewed public engineering data. The cloud build restored the canonical order package; this publication does not rerun or claim new hardware/simulation results. Existing [whole-board simulation evidence](../simulation-walkthrough/README.md) and [prototype readiness](../prototype-order/README.md) retain their documented scope.
