# Native floating-point performance trial — not adopted

The reviewed chain retains its original floating-point mode. A process-only candidate restored upstream's default DAZ/FZ mode to test a performance hypothesis after reconnection. The paired 40k AIR run was only 4.86% faster in one trial (167.22s versus 175.77s), with probe differences up to 6.05e-7 of each probe's peak. This does not establish a useful performance improvement or universal error bound, so the candidate is not adopted for the next whole-board run. Paired field receipts are preserved separately by the SI owner. These files retain the source/build premise and small runtime for historical replay. No PCB, firmware, material/loss or current native runtime was changed.

Pinned Debian rules define `SSE_CORRECT_DENORMALS=0`; upstream uses `#ifndef`, so even numeric 0 excludes its normal per-engine/thread 0x8040 setup. This is verified build-policy behavior, not a claimed packaging defect. Disassembly of the checked executable/library contains no explicit MXCSR instructions. That limited observation does not survey every transitive library or all dynamic floating-point state.

`upstream-ftz.c` ORs only 0x8040 into the child main thread's MXCSR and logs the change. The isolated demonstrator confirms later pthread inheritance, zeroing of a subnormal test and an unchanged selected normal multiply. All four native Gaussian source arrays and two metadata records remain byte-identical. MXCSR is per-thread. The early constructor also affects other SSE operations/libraries in that process, earlier than upstream's engine setup; tiny input changes can be amplified by subsequent arithmetic. IEEE underflow thresholds alone do not bound a full FDTD result. Actual operator, source, probe/energy/time and calibration controls are needed to assess a trial.

The compressed candidate ELF is hash-pinned only for historical replay. Matching GPL-3.0-or-later source and compiler command are included. Original native binaries remain unchanged. Repeat the isolated control without a field solve:

```sh
gcc -O2 -fPIC -shared upstream-ftz.c -o libupstream_ftz.so
gcc -O2 check-ftz-mode.c -pthread -o check-ftz-mode
./check-ftz-mode
LD_PRELOAD="$(pwd)/libupstream_ftz.so" ./check-ftz-mode
```

These are child-scoped controls, not instructions to enable the library globally or a physical/HDMI pass. The source-waveform proposal and board identity retain their separate receipts.
