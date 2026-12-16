# Independent EP-return static review

This review reads the actual frozen EP XML (`8e8766ce…`), context (`3ef6c35a…`) and final native `4f2e744a…`. It launches no solver and writes no board or active model. The archived floating and SA-return drafts remain historical alternatives; their independent full XML replay was not performed.

The reviewer independently regenerates all 29,698 native planar primitives with the pinned pad helper, validates record hashes and every terminal row, and compares all 1,335 serialized layer/net copper unions. Sixteen actual signal-tab boxes and eight actual ground-post boxes are checked in XY **and Z**, including their serialized contact positions. All four source returns land on actual MS7210 E_PAD65, rather than a passive PCB-grounded signal pin. All sixteen lumped resistors are 50 Ω; virtual return boxes have no positive-volume intersection with their resistor boxes. The source/receiver ideal references are therefore differential100 Ω/common25 Ω **by geometry and declared circuit**, pending native operator resistance/PEC proof.

The 296×274×78 mesh contains 6,326,112 grid nodes and 6,201,195 interval boxes. The producer's `cells` field is the node product. All sixteen outward tab outer edges are not exact grid lines even though terminal centers/cap planes are pinned. Continuous copper preservation does **not** prove staircased thin-feature connectivity: fine RF target0.125mm can exceed a0.09mm trace width, and the off-RF maximum XY step is0.7mm. Actual maximum Z gap is0.2338mm, so the declared far-air0.15mm is a nominal step, not a strict global maximum. Actual PML inner limits are checked; boundary/mesh convergence remains open.

The nominal five dielectric layers, six copper-layer backgrounds, four NPTH air bores and PEC via wall model are separately read back. The assumed0.025mm wall is not a manufacturing guarantee. Curved native geometry is faceted with the pinned helper; geometric agreement is within stated floating-point tolerances, not an analytic zero-error RF claim.

Raised PEC returns (about4.5mm at source), reference/deembedding planes, finite conductivity/loss/mask/material corners, real driver/receiver/cable behavior and native meshed eight-port topology remain unqualified. The separately frozen strict sibling correctly rejects unsupported finite-global-conductivity, nonzero receiver Cdiff and nonzero-loss options; current PEC/zero-loss/zero-Cdiff deck is unchanged.

Generated full-report SHA values identify the particular run, not golden byte equality: unordered layer/net or polygon serialization can change byte order while independently checked geometry/counts remain equal. No field solve, S-parameter pass, manufacturing approval or hardware validation is inferred.

Reproduce with the printed script positional arguments; use the pinned final native gzip, regenerated whole context and frozen EP XML. These large reconstructible model files remain local, while exact builders and identities are preserved in the parent folder.

A separate actual XML port-frame readback also verifies every R box against its native terminal/star, all16 voltage/current probe coordinates and weights, and exactly two driven-leg boxes/vectors with the declared5GHz/5GHz Gaussian. Native H-current orientation/calibration is still an operator/waveform requirement.
