# Actual ongoing DUT full-excitation check

Read-only check of actual `et`/`ht` in `/workspace/hdmi-ms-post-forward-TX2-95934-t3`, source native PID8381/session8380. No active output is written, no new solver/benchmark is launched, and no run completion is inferred. The model is original4f/fdc59/defaultFP+AABB with requested95934steps; actual input/recipe/immutable pre-march log prefix and native identity are bound in the receipt. The active log's hash is deliberately not called final; only its pre-march prefix is pinned. The run deck hash is checked for agreement between existing input/recipe, not regenerated in this finite source-only check.

Actual files each contain **22669** samples, stable across repeated reads. Every voltage time token equals `n*dt`; every H time token equals `n*dt+.5*dt`, with dt1.263777315682e−14s. Every amplitude equals the pinned native law `float32(exp(-(2π*10GHz*t/3−3)^2))`, with f0=0. Verification compares every actual ASCII token to six-significant-digit serialization, the fresh C++ofstream default used by the pinned DumpVoltage/CurrentExcite functions. There is no arbitrary numeric-error tolerance. This establishes consistency at the files' declared ASCII precision, not reconstruction of unprinted internal double-precision time digits.

Native CPP SHA d118a0d909f44a5228447011983d16a164417eaf6828befa503aea0f9685e60c, library ab9981423700d01568c94f05319d38c42b133d74cbfcecdd7ed6e0f656c53292 and exact measurement recipee0b9 are checked. Earlier pinned native waveform/archive peers establish the source-law provenance; no native recompile or new waveform generator is required here. The actual pre-march log identifies22669excitation samples,95934requested maximum steps,296×281×78 grid and rounded timestep1.26378e−14s.

- et SHA256 **9be1340659475f32336abaf0d6ca41e933a601793aae98bd4b16f4be7e4dccd8**
- ht SHA256 **10e62d05a85c3e1003eae252e2b306c5ec199e3d4cdbd719db1d8be7fe16f604**

Wrongly evaluating H on integer rather than half steps mismatches22655of22669 amplitude tokens. A1000sample truncated source cannot satisfy the exact length guard. These are source-law/length controls, not tail-energy or DUT-response tests. Stored excitation is normalized native waveform input; no source-to-DUT transfer, physical voltage/current, channel loss or HDMI qualification follows. The future normal-completion reader must check these hashes again with all88response files and the actual final run receipt.

Replay: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python check-source.py <actual-run> --output <separate-own-output.json>`.
