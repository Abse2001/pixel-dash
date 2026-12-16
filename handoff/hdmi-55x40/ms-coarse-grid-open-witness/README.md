# Saved-operator localization of two coarse-grid opens

The rejected whole-board numerical model has two inner3 signal opens. This read-only analysis leaves the final4f native board unchanged; its separate206nets/0opens/0shorts evidence is not invalidated. No EM job was launched.

| Lane | Native trace segment | Centerline endpoints mm | Necessary mesh Y plane mm |
|---|---|---|---:|
| CLKP | source_trace_997_2 /15 |(-11.02885,-18.725)→(-10.41436,-18.725)|-18.725|
| TX0P | source_trace_999_2 /9 |(-14.32885,-19.475)→(-13.70834,-19.475)|-19.475|

Both native segments are0.12mm wide. The existing nearest Y lines are center−0.065mm and center+0.0600000000000058mm, outside the strict±0.06mm interior. Thus no X-directed Yee edge lies in either horizontal strip. The actual operator instead produces isolated Y-crossing PEC stubs, with distinct connected-component labels. The source root persists up to each segment, the receiver root resumes afterward, and the segment's stubs have intermediate isolated roots. The witnesses preserve the actual labels/edge coordinates rather than assuming native polygon connectivity transfers to the grid.

All four endpoint vias (m_via_776/778/801/803) already have full38Z-interval PEC columns, with source-side or receiver-side roots consistently represented at top/inner3/bottom. The actual deck's engineering via-wall assumption is0.025mm, read from its receipt; no plating guarantee is inferred. A missing whole barrel is therefore not the observed cause of these splits.

SI received the two necessary centerline planes, with optional strictly interior±0.03mm lines for a robustness screen. They are mesh constraints, not proposed copper edits. Adding them is not itself a topology pass: new operator readback must prove all eight signals connected and isolated, actual port resistors/ground returns valid, and no foreign-copper aliases. Other workers own the alias checks and revised mesh.

The graph decoder uses only the saved native operator's vv/vi PEC-edge relation and coordinates, plus connected-components analysis; its exact source prefix is pinned alongside the script. One-thread execution only. Native trace-row digests, operator/native hashes, every segment edge witness and via layer/column witnesses are retained. The centerline buffer is used only to locate the operator witnesses; this is not a replacement exact-native connectivity checker. `localize.py` replays on the named retained local operator/native paths and writes only its own analysis directory.
