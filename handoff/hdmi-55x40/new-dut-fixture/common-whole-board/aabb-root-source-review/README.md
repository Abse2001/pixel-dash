# Independent conservative-AABB source admission

This review permits controlled testing of a separate CSXCAD broad-phase cache optimization. It does not admit the new runtime for board qualification. The original runtime and current board geometry remain preserved.

The independently SHA-verified source archive contains 272 C++ source/header files. Its sole `IsInsideBox` caller retains all nonnegative candidates and subsequently uses the original point-in-polygon logic. The wrapper preserves the original update result and enables its existing cached AABB only for the explicitly proven, finite Cartesian cases; it leaves other cases on the old path. The exact source/binary and native geometry-probe identities are in `root-source-review.json`.

The native geometry probe covers 121,104 queries across all three axes, both extrusion signs and transformed/fallback cases. Its original point-predicate sequence hashes agree, and no sampled false exclusion occurred. This is finite geometry evidence, not a complete operator or field comparison.

Before using the optimization on the board, compare original/new native operator arrays, coordinates, source/load and representative short-field probes on controls that contain concave/cut LinPolys and actually activate the wrapper. AIR controls made entirely from boxes do not exercise that path. Full-board ground/port graph, mesh/window convergence and physical receiver/return qualification remain separate. No electrical tolerance, copper, mesh or solver update equation is changed by the proposed source operation.
