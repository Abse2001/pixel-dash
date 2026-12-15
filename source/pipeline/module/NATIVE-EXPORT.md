# Real native-input export mode

The real `export.ts` entry point accepts `NATIVE_EXPORT_MANIFEST=/absolute/file.json`. The legacy planner route remains unchanged. Native mode is an explicit engineering fabrication workflow, not an electrical/order approval.

Manifest fields: native (uncompressed circuit JSON), nativeSha256, plan (source-bound staged module plan), planSha256 (explicit expected digest), voltage (`1.8` or `3.3`), output (empty directory). Run in an isolated checkout staged with that exact plan and the repository routes/frozen input files. Set PCB_PYTHON to the interpreter with the repository geometry dependencies; use the pinned circuit-json-to-gerber dependency.

Before emitting artwork, native mode runs the actual analytic native DFM, scoped via-drill, supplemental project NPTH all-copper and rendered connectivity entry points and independently compares board/mounting/connector/processor/memory lands against archived118. No candidate-derived plan-items or supplied success receipt is accepted. New geometry must supply its explicit expected digest; the original exact native stays preserved. The production analytic checker has a format-checked explicit SHA argument; the frozen handoff checker and receipts are unchanged.

The manufacturing filter and polarity ordering match the legacy exporter. Engineering BOM data comes from actual native MPN/supplier fields, with explicit exact-MPN catalog overlays allowed. CPL native positions/rotations are written under a review filename; factory library zero-angle is not assumed. Missing codes remain visible. Output readiness remains false until final independent CAM, sourcing and orientation review are complete. No physical qualification is inferred from file generation.

This mode repairs the stale planner's inability to export the native-only termination cohort. It does not fabricate the missing planner model, weaken legacy frozen guards, or pretend the bottom-stub TMDS model qualifies multilayer routes. Production gate integration is being advanced separately, with actual artifacts retained at each stage.
