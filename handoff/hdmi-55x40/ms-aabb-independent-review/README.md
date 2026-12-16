# Independent finite AABB operator comparison

PASS for the supplied representative control: a separate VTK9.3.1 reader decoded and hashed every Float32 byte in exc_volt/vv/vi/iv/ii (1,259,040 bytes each) and every Float64 x/y/z coordinate byte. All match original versus patched. VTR container hashes differ because array labels contain runtime addresses; container equality was not assumed. A real one-coefficient Float32 mutation written through VTK was rejected, and the temporary negative file was removed.

The supplied control actually exercised the shim:22 supported and2 fallback Update calls. Its12LinPolys include six concave all-axis/signed-height slabs, four separate ring rectangles retaining the hole, a6987-vertex native concavity and a nonidentity transformed fallback. This is stronger than the AIR input, whose0LinPolys cannot exercise the optimization.

The independent binding checker rehashed all actual run-receipt files, the current solver/CSXCAD/shim/launcher and shim source, plus the pinned source archive and its header receipts. The exact decks, excitation samples et/ht, four50-ohm resistor subtrees, eight probes and two excitation properties are unchanged. Ground-path and PEC-resistor proof contents also agree; the sole difference is their correct reference to each actual VTR container hash.

Both native jobs deliberately used --no-simulation, returned1, and exported complete operators without marching. Their logs and actual arrays establish preprocessing completion; exit1 is not presented as an EM pass. No additional solver, image build or EM job was launched for this independent review. This packet does not qualify a field solution, PCB or manufacturing release. Later paired field/pipeline controls remain SI-owned evidence.

Local replay: python check-bindings.py and python compare-vtk.py ORIGINAL.vtr PATCHED.vtr, with the pinned runtime/control paths from the receipt. This packet preserves compact readbacks and checks only; upstream runtime/source/control artifacts are owned by the SI packet.

## Saved20k marching-control follow-up

The paired representative short jobs both completed20000 iterations/104920cells with exit0 and no resource guard stop. Independent readback validates every run-file/runtime hash and proves the sole deck difference from the reviewed operator input is NumberOfTimesteps80000→20000. All eight integrated source/load probes have29time/value rows: numeric bytes agree exactly, as do coordinates/index/weight headers after excluding only the creation timestamp. Both et/ht excitation tables have20000rows and agree exactly. These are integrated probe signals, not spatial E/H field dumps (dumps were disabled). The logs reached the configured timestep cap; no convergence or new RF-calibration claim follows. `check-short-probes.py` reproduces this finite saved-output check.
