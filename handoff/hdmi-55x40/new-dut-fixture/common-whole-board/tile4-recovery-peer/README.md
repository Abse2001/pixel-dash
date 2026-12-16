# Independent finite tile4 representation review

Frozen EP parent XML `8e8766ce…` and tiled XML `1bc7ee5a…` both bind final native4f. This reviewer reads/hashes their actual XML without running openEMS or changing an active input/output.

All1,335 copper layer/net unions agree within1e−8mm². All copper property Metal/type/ID and primitive priority/Z/thickness attributes match. Every non-copper property is byte-identical, including dielectrics, via barrels/air bores, all fixtures, resistors/probes/excitations. Mesh and FDTD boundary/excitation configuration are byte-identical.

Area equality alone can hide zero-area seams. The independent STRtree test therefore evaluates OR-of-actual-serialized-polygons occupancy at each actual XY grid node and both XY-staggered edge-midpoint families, on all six copper layers. It checks **both** boundary-inclusive `covered_by` and strict-interior `within` predicates, rather than first merging away tile seams. The242,742 XY samples per layer yield2,912,904 layer/predicate evaluations: **zero differences for either predicate**. Actual primitive-count/projection and per-family occupied counts are retained in the report.

This finite GEOS/Shapely point comparison is not the openEMS point-in-poly implementation, all3D Yee edges, every possible boundary point, or an operator resistance/PEC connectivity proof. It does not establish native operator graph equality, discretization/material/window convergence, fixture deembedding or board qualification. The active native no-march run remains separate and untouched.

Reproduce using `review-tile4.py PARENT_MODEL_DIR TILE4_MODEL_DIR OUTPUT_JSON` with the frozen gzip XML/receipts. Use one CPU. Large reconstructible XML files remain local; original/frozen producer identities are in the exact parent/tiled receipts. No new native geometry, export or physics solve is claimed.
