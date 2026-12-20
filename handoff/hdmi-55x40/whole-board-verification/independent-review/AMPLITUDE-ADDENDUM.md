# Amplitude clarification

The earlier peer's open-circuit-source wording must not be read as a loadedUSB1.6V assertion. It was too broad.

Independent ideal resistor-divider arithmetic confirms the existing genericUSB setup: each±0.8V incremental source, with45Ω source and45Ω load per leg, produces±0.4V loaded-leg changes. Differential change is0.8V; restoring a symmetric initial-state offset gives−0.4V to+0.4V differential. For un-terminatedDDR clock rails, physical complementary0/1.35V→1.35/0V gives−1.35V→+1.35V differential:2.7V incremental change is correct.

Therefore2×io.v is not inherently a modeling defect and should not be blanket-halved. Absolute/centered voltage and incremental change must be distinguished before applying any physical mask. Common-mode, actual driver characteristics and receiver behavior are not proved by this ideal control. No actualUSB result existed in the case directory at this read, so this addendum makes no false comparison with a numerical channel result.

`amplitude-addendum.py` and JSON preserve the control and source hashes separately. Frozen original review/manifest remain untouched. The DQS nominal43.912Ω configuration finding is unaffected.
