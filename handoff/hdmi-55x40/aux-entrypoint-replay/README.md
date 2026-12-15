# Actual export entrypoint on the incomplete AUX/ADV native

The real `source/pipeline/module/export.ts` entrypoint was run on the corrected, orphan-cleaned native SHA-256 `14583095480c2639de6f678cf3bc1aab8a3b67183b62e164e8431db153205516`. It exited 1 at its first actual analytic native DFM stage after 37.25 seconds. That checker reports **655 findings**, with no uncovered wire/via hints. The first finding is a top-layer overlap between the retained PMIC pin25 land and new ADV pin58 / ISO_SYSBOOT1. The precise full report and compressed real invocation log are retained.

No Gerbers, BOM/CPL or fabrication ZIP were produced by this failed invocation. The later drill, connectivity, protected-land, body and CAM stages were not reached. The independent prior connectivity result on the geometry-equivalent pre-metadata-fix native remains a separate failed check; this packet does not convert it into a pass. The production analytic DFM rule counts differ from the earlier candidate spacing screen; comparing their raw counts as improvements would be invalid.

`receipt.json` binds the actual native, source-bound plan/routes, real export and native-export helper, DFM checker and invocation log. The staged plan/routes come from the orphan-cleaned native source-binding adapter; the following native delta changes only the inductor's ftype/inductance. They are archived compressed without replacing production defaults. `actual-manifest.json` records original workspace paths for provenance. `replay.py` constructs an isolated stage using a hash-checked repository and these inputs; it expects this precise rejection rather than silently treating an incomplete board as releasable.

```sh
/path/to/python-with-shapely replay.py /path/to/pixel-dash /path/to/native-floorplan.circuit.json.gz /path/to/node_modules /fresh/output/directory
```

Use the production exporter implementation hashes in the receipt. The native can be reconstructed from the candidate's separately preserved exact-base delta; no additional 49 MB raw native duplicate is committed here. That candidate remains an explicit redesign, not the original recovered layout. This failure is a routing/design task that can still be addressed in software; it is not an irreducible bench blocker. Manufacturing HOLD remains while native/CAM, sourcing, power, timing and physical gates are incomplete.
