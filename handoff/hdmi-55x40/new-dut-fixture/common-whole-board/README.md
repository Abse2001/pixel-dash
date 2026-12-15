This is whole-board model staging, not board qualification.

The final 4f native 55 × 40 mm board, all 29,698 layer conductor primitives, 1,027 vias, four lanes and eight terminal pairs are retained. The grounded model has 6,464,640 nodes and sixteen 50 Ω legs, giving engineering references of 100 Ω differential and 25 Ω common mode. Raised PEC returns connect to actual native GND pads on the same face. This reference does not establish the device supply, driver, receiver, cable or decoupling impedances. The separate floating 100 Ω sensitivity model has 5,064,150 nodes.

The static audit verifies every serialized native layer/net copper projection and the 16 signal and eight GND post footprints against native pads, with zero foreign surface-copper intersection. It does not prove finite Yee-grid topology or resistor realization. Native operator, calibration, mesh, boundary and time-window convergence checks remain pending.

The graded mesh uses a nominal 0.125 mm target in the RF region, 0.7 mm away from it, and a maximum adjacent grading ratio of 2.01. Contact and cap planes are pinned. Remote under-resolved metal can change discrete topology; there is no all-board topology claim. PML inner margins are recorded, but boundary convergence is unproved.

The lossless PEC control comes first. The existing `--tan-delta` implementation maps its value at 3 GHz to constant positive conductivity. That is a causal, passive Ohmic model, not constant broadband loss tangent or a manufacturer guarantee. No nonzero-loss board run is accepted, and no loss is fitted to force convergence.

Reproduce the exact context and grounded deck from this directory's producers:

```bash
/workspace/hdmi-exact/venv/bin/python extract-common-context.py \
  /workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz \
  /workspace/NEW-COMMON-CONTEXT \
  --expected-sha256 4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6 \
  --pad-helper /workspace/hdmi-baseline/source/pipeline/module/native_pad_geometry.py \
  --expected-helper-sha256 ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c \
  --whole-board

/workspace/hdmi-exact/venv/bin/python build-common-dut-grounded.py \
  /workspace/NEW-COMMON-CONTEXT/ALL.json.gz \
  /workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz \
  /workspace/NEW-COMMON-GROUNDED \
  --expected-native-sha256 4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6 \
  --expected-context-sha256 3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559 \
  --via-wall-mm .025 --tan-delta 0 \
  --max-cells 8000000 --max-model-bytes 268435456
```

Output directories must not already exist. Producers check a 2 GiB disk reserve and never launch a solver. Full hashes and library versions are in the receipts and `scope.json`. Compressed decks (27 MB) and context (41 MB) remain in the workspace; deterministic producers and receipts are preserved here instead of redundant raw dumps.
