# Independent panel code review

Read-only review of root's `prototype-order/build-panel.py`, `check-panel.py`, generated BOM/CPL/profile/geometry, and existing process packet. No canonical changes, solver, exporter, ordering or contact. Parent's full Gerbonara inverse-copy check is already running; this peer does not duplicate it.

## Material defect found in initial panel construction

Initial `frame=outer.difference(box(10,10,122,92))` touches units whose outer bounds are exactly x10/x122/y10/y92. Their outer55/40mm edges therefore join the frame continuously; the nominal6mm tab boxes on those edges lie inside already-solid frame. This is not the described routed-channel/6mm-tab geometry. `material.covers(unit)` alone cannot detect it. Parent notified promptly.

Minimal correction retaining132×102outline,unit transforms and fiducials: frame inner box8,8,124,94. This produces2mm channels around the outer unit edges, an8mm solid outer rail (above published5mmminimum), and real6mm bridges from the existing tab boxes. Describe10mm *unit-to-panel margin* versus8mm actual solid rail, rather than claiming10mm solid rail. Alternatively enlarge the panel by4mm in each dimension to preserve10mm solid rails plus2mm outer channels. No unit-board copper alteration required. Update profile cutout count/checker intentionally if topology changes.

The corrected-profile check must explicitly test a point/interval in each intended outer channel away from tabs, actual minimum channel/tool clearance, preserved original unit material, connected sacrificial material and the generated Edge_Cuts profile—not just builder JSON. All slot endpoints must be machinable with the stated≤1.6mm tool; existing rounding is outside unit material. Controlled supported final milling removes tabs/corner fillets flush to original55×40. Do not hand-snap6mm solid tabs beside fine-pitch/BGA parts. Check cutter/support access in the actual two-sided assembly process. No V-score or mouse-bite holes should be introduced.

## Other reviewed code behavior

- Gerber body translated by exact integer coordinate offsets and RS274X2×2repeat; original definitions/apertures precede image commands. No rotation/scaling, wrong layer mirroring or copper resizing appears in producer. Additional fiducial declarations are outside repeat and reset LR0/LPD. The real independent Gerbonara primitive comparison remains the authoritative four-copy readback.
- Original0.15mm plated drills and2.7mmNPTH use one original tool each; repeated coordinates retain source tools. Three added2mmNPTH tooling holes are selected only after original holes. No plating change for those holes.
- Fiducials:3locations on each outer copper/mask face,1mmCu/2mmmask, no paste; distinct from3tooling holes. Positions are in rail material and spacing is explicit. No fiducial component is spuriously added to assembly BOM.
- Both original DNP components are absent from canonical BOM/CPL, and producer asserts their4paste flashes were already omitted by the real source exporter. It does not blindly remove paste by matching source labels or alter other unit apertures.
- Panel BOM/CPL has1060unique aliases, four copies of265populated refs; per-unit translation preserves side/raw angle.8decimal coordinate output and bare-number units must be declared millimetres at import. `Top`/`Bottom` mapping and usual MidX/MidY/Rotation columns are coherent. Alias map supplies the native references for inspection. Raw angles still require ordinary online placement-preview/library mapping, not arbitrary global rotation changes.
- Actual generated DMN2053UW-7 footprint saysSOT-323 and TPS3808G01DBVR saysSOT-23-6: no recurrence of earlier distributor-package confusion. PMIC DRSLR→DRSLT carrier-only substitution is explicit and must retain its separate reviewed same-device proof; this peer does not independently requalify that procurement work.
- No sign of actual electrical/unit-layout change is introduced by these transformations. Extra railfiducial copper is unconnected and outside unit keepouts.

## Decision at initial review

Fix the full-edge/frame attachment discrepancy and complete existing physical Gerbonara/profile readback before calling these particular generated panel files ready. This is a small, remotely fixable panel-preparation correction—not a need to redesign the module, restart simulation or contact the vendor. All other limitations remain protected-prototype qualification/normal order-preview items. Parent owns final builder/readback hashes and adoption.
