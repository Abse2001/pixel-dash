# Frozen MS7210 evidence integrity inventory

Manufacturing HOLD. This inventory is scoped to MS957/fitted identities. See the [current release matrix](../release-gate-v2/CURRENT-RELEASE-MATRIX.md) for ADV and v2 gate status; this checker does not qualify those revisions.  This separately named checker leaves every legacy gate unchanged. Its fixed, digest-pinned contract identifies 32 reviewed artifacts and the exact base/fitted native IDs. Its BSP/image entries now bind the matching canonical 74.25 MHz MS7210 image and 103-check receipt; canonical source-file hashes are also checked against the live repository. The earlier 102-check and isolated ADV 112-check lineages remain separately preserved. It checks actual bytes, not a manifest's claimed pass labels. The supplied manifest cannot remove required artifact IDs or mandatory external evidence classes.

Run from the repository:

```sh
python3 handoff/hdmi-55x40/current-evidence/check-current-evidence.py handoff/hdmi-55x40/current-evidence/current-evidence.json
```

The saved actual result exits 1: all pinned artifact hashes match, but nine mandatory external evidence classes are missing. These cover guaranteed receiver limits; calibrated four-channel HDMI; both mounted PCLK and thermal variants; hardware boot/DDR stress; full native DDR electrical evidence; and final BOM/CPL assembly review. An external record requires a fixed typed schema, exact geometry identity, provenance/corner/uncertainty review, and actual source/raw file hashes. File existence alone is rejected. See the checker for required fields; do not fabricate records to satisfy them.

Even if every future schema and hash validates, the output always says manufacturingApproval=false and engineeringReviewRequired=true. It cannot establish that a measurement occurred, validate its physical conclusions, or authorize ordering. It is a reproducible integrity/completeness inventory, not an alternative approval path.

Five isolated controls pass: expected missing-evidence failure, stripped artifact ID, actual byte tampering, attempted removal of mandatory external classes, and an arbitrary physical-record file. Actual evidence is unchanged by the controls. Contract changes require a reviewed tool/contract revision; missing physical evidence cannot be closed by editing field lists.
