# Actual export gates v2 — historical catalogue r1 batch

Current production body catalogue is [r2](../release-gate-v2-r2/README.md). The following r1 receipts remain pinned to their original tools/catalogue; they are not relabelled as current r2 results. Manufacturing HOLD.

The supported `source/pipeline/module/export.ts` native-manifest path now checks authored-source/physical completeness and all same-side body pairs before expensive DFM or artwork conversion. The production composite and standalone assembly exporter require these checks too. Existing protected CPU/DDR/connector/mount locks remain intact. These gates do not grant electrical, hardware, assembly or order approval.

The actual current v29 entrypoint replay exits1 at source completeness:291 source components,235 physical components,56 unplaced. It runs no DFM solver and generates no artwork. Its previous581 DFM findings came from the archived v1 exporter. Both results remain true for their own tool versions; a changed first failure is not a copper improvement. See [the current release matrix](CURRENT-RELEASE-MATRIX.md).

Ten actual `export.ts` rejection controls pass: unplaced source; missing electrical land; changed mechanical anchor; manifest-created virtual exception; unregistered land exemption; a digest-valid but unregistered review; body collision after every diagnostic marker is removed; unsupported body despite a tiny native box; inconsistent body-axis metadata; and incomplete v11. Additional real composite/BOM controls reject incomplete results, and two unchanged actual resistor footprints pass a unit body-pair check. No synthetic solver success is supplied. `actual-entrypoint-controls.json` binds all nine tested production tool/data hashes. The test initially exposed a runner environment error: resolving the venv Python symlink lost Shapely. The corrected runner preserves the venv invocation path; final controls match the live tools.

`check-native-source-completeness.py` requires exactly one physical component per authored physical source, coherent source/PCB ports, and physical terminal lands. Connectors remain physical parts. Only eight exact archived DF40 mechanical-pad identities and nine exact trace-anchor port identities receive their stated non-electrical treatment. The default independent review registry is empty: no caller can invent land or virtual-source exceptions. Individually registered simulation-only sources require exact source hashes and evidence; arbitrary chips/connectors cannot be made virtual.

Nonempty `reviewedLandChanges` now requires a separately registered per-native review record. Its digest must match the pinned registry, its evidence files must match their hashes, and each named change binds exact baseline/current pad projections. Protected references cannot be exempted. Future legitimate records require an explicit reviewed registry/tool revision; putting a JSON file beside a manifest is insufficient.

`audit-native-all-bodies.py` visits every placed component and every same-side pair, using exact-source or exact-MPN reviewed envelopes. Unknowns fail. Candidate `width`/`height` never supply a fallback. Hash-bound archived metadata/population exclusions are explicit. Known IC pin rows and two-terminal parts verify the body-axis direction against actual ports. This checks orientation, not exact land pitch, pin polarity or factory CPL zero angle. For example the old U_HDMI_1V2 row span is recorded as1.899666mm versus1.9mm nominal; this body check does not call it a qualified footprint. Reported courtyard diagnostics remain a separate historical/scoped check, not the all-part screen.

The catalog separates resin/body-plus-permitted-flash from lead envelopes. It incorporates reviewed TI, Hirose, processor, Samsung, Uniohm and Murata records, and the future exact DGKR package. Fresh manufacturer sheets and older manufacturer-authored mirrors retain their different provenance; mirror evidence does not become current specification, sourcing or electrical acceptance. The exact AM3354BZCZD80 limit is90°C junction, not an85°C ambient rating. Manufacturer-declared NRND and a larger suggested Samsung alternative are recorded without changing parts.

The original fitted MS variants also fail this stronger body screen:1.8V has22 unknown envelopes and12 conservative clearance findings;3.3V has23 unknowns and12 findings. Axis checks pass. These are maximum-envelope/project-gap failures, not measured physical collisions. Older v1 copper/CAM results are preserved, not relabeled as v2 completion. Height, lead/body interactions, actual mating, placement tolerance and factory process remain separate.

Reproduce with Shapely Python and the pinned inputs:

```sh
python3 build-body-catalog.py /path/to/repository /tmp/body-catalog.json
VENV_PYTHON REPO/source/pipeline/module/audit-native-all-bodies.py NATIVE_RAW_JSON REPORT --expected-native-sha256 SHA256
python3 test-actual-entrypoint.py REPO FITTED_3V3_RAW V11_GZIP V11_BOUND_PLAN NODE_MODULES VENV_PYTHON FRESH_WORK RECEIPT
```

The body checker, catalog and `native_gate_common.py` must be together. `build-body-catalog.py` verifies every reviewed fact input and recreates the exact catalog; `native_gate_common.py` pins its resulting hash. The actual-export replay helper now pins v2 tools and reports source/body failures separately from DFM. Use an older pinned checkout to reproduce archived v1 receipts. Generated test native copies are deleted after use; logs, diagnostics, source snapshots and SHA receipts remain. `transient-input-cleanup.json` records the earlier1.206GB reclaimed without deleting unique board evidence.

The latest PG source proposal corrects the invalid10k software pull-up hypothesis to2.2k, accounting for the actual reset pulldown;4.7k was also superseded because its voltage drop left the stated ΔICC fixture. This is not adopted hardware. The native shared OE and unplaced PG network remain open; firmware's omitted opt-in does not establish a physically disabled line.
