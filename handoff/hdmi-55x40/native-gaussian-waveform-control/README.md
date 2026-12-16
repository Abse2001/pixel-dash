# Native Gaussian waveform control — source proposal only

An actual caller of the unmodified installed `libopenEMS.so.0.0.35` verifies both built-in Gaussian choices at the existing12.63777315682fs timestep. No FDTD field solver is invoked by this packet.

| Native waveform parameter | Existing5/5GHz | Proposed0/10GHz baseband |
|---|---:|---:|
| Maximum source frequency |10GHz|10GHz|
| Native Nyquist step count |3956|3956|
| Native source-array length |45337|22669|
| Source center |286.479ps|143.239ps|
| Minimum reported0..10GHz Fourier magnitude / band maximum |0.105423|0.105422|

All four native float32 voltage/current excitation arrays equal the independently evaluated exact source formula after float32 conversion. Current excitation uses the native half-timestep offset; these are excitation arrays, not measured physical port voltages/currents. Source and runtime hashes, actual compiler/caller commands and numerical Fourier values are retained. Raw arrays are reproduced rather than duplicated into Git.

Halving the source duration advances its center only143.239ps, roughly11,334timesteps (about12.56minutes at the previous0.0665s/step). This is an input-history comparison, not a new runtime or settling prediction. Absolute spectral weights differ: nearDC the candidate is4.74times the old amplitude, at5GHz about0.57times, at10GHz nearlyequal. Equal worst band-relative coverage does not imply equal excitation or faster common-mode decay. Normalize each response using its own actual incident wave.

The interrupted board capture remains an interrupted diagnostic. This candidate changes source waveform parameters only; no board, mesh, material, resistor, return geometry or loss is changed by this control. Native AIR and actual field/probe/window tests are still required before using a new waveform in board interpretation. No calibration gain, semiconductor/receiver model, hardware result or HDMI pass follows.

## Reproduce without a field solve

Use the exact source tar SHA72dced308943e121c4a9e111656f28871049d98260ceddc6ffd1bebecd8ec885 and matching native runtime. Its public Debian source is `https://deb.debian.org/debian/pool/main/o/openems/openems_0.0.35+git20190103.6a75e98+dfsg.1.orig.tar.bz2`; the checked package metadata is preserved in [native-stop-proof](../new-dut-fixture/native-stop-proof/). Header/constants are extracted without modification and retain their GPL notices in the fresh output. This packet's helper is GPL-3.0-or-later.

```sh
python3 handoff/hdmi-55x40/native-gaussian-waveform-control/reproduce.py \
  --source-tar /absolute/pinned-source.tar.bz2 \
  --runtime-library-directory /absolute/runtime/usr/lib/x86_64-linux-gnu \
  --output /absolute/new-native-waveform-proof
```

Requiresg++ and Python/NumPy. It verifies the exact native library hash and extracts only the pinned headers, compiles the small caller, checks both full arrays and writes source spectra/identity receipts. It never starts a PCB simulation or edits the installed library.
