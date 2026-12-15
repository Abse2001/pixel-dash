# Final MS4f DDR analytical replay

The actual unmodified source/native-reference checker passes final native
`4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`.
It checks the routed-source/ledger hashes and eighteen approved native records.
Its scope is not complete DDR geometry or electrical qualification.

A fresh run of the unmodified stock analytical suite also completes with exit0
and `RESULT: PASS` on a separately staged exact-wire input for this final native.
All fifty routed nets' wire-segment multisets are matched to actual native
coordinates, including the inherited four-node DQS1 jog. The frozen source,
manifest and ledger are unchanged. Input SHA is
`1feea06015cd320fe32955e70a5880e8a7c3ee425aae9f98678f7fb4932821b9`.

The full default suite uses the JLC06101H-3313 preset, 100 control bits, 80 clock
bits and 120 data bits, with no net override and one BLAS/OpenMP thread. It took
300.273s. Complete output SHA
`679d0a292c83b78044fddb858763475c1c7da15d385b627dfce1abc135baaf75`
is byte-identical to the retained original exact-wire run, as expected from the
unchanged modeled geometry and inputs. Input/run receipts and full compressed
log are in `checks/final4f-ddr-exact-wire`.

The stock suite reports valid address/control model drive settings 40/48/60Ω;
maximum modeled flight skew is 47.5ps for address/control, 18.9ps for byte0 and
41.3ps for byte1. It selects its own worst-case victims, not fifty separate
transient victims. It uses ideal reference planes, constant 0.25pF nominal vias,
0.4mm line cells, fixed source ramps and simplified package/die loads. It does
not directly consume actual via lands/barrels or reference-plane apertures.

**This stock pass is not yet a test of the exact firmware impedance settings.**
The independent firmware audit identifies nominal processor address/write Ron
near the actual49.9Ω VTP resistor, while the stock choices are40/48/60Ω for
address and34/40/48Ω for write. Clock/DQS is nominal0.88×Rext; DRAMread drive
and dynamic/nominal ODT require their own decoded configuration binding.
Separately named actual-configuration cases are being prepared. No rounding of
49.9 to48, assumed interpolation, or firmware change is used to manufacture a
pass. The numeric source rise times are model assumptions, not guarantees from
the firmware's Slow selector.

Actual native via/return behavior, complete PVT and coupled-interface behavior,
physical DDR calibration, memory stress and hardware boot remain open. The
inherited broad-box rendered-freeze failures are not relabeled as passing.

Reproduce from the repository root in new directories:

```sh
python handoff/hdmi-55x40/ms7210-minimal-clearance/replay-ddr-reference.py \
  FINAL4F.circuit.json.gz source/pipeline/module reference-receipt.json
python handoff/hdmi-55x40/ms7210-minimal-clearance/stage-final-ddr-model.py \
  FINAL4F.circuit.json.gz NEW_ANALYSIS --repository .
python handoff/hdmi-55x40/ms7210-minimal-clearance/run-final-ddr-suite.py \
  NEW_ANALYSIS --repository .
```

The stage adapter and runner only extend the earlier exact-restoration adapters
to accept final4f/gzip and an explicit repository location. The numerical solver
files are copied unchanged and hash-checked before execution. A2GiB disk guard,
one-thread environment and one-hour cap are explicit run controls.
