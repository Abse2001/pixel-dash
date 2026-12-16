Fresh final prototype SI regression on native4f2e744a.

All four exact geometry/timing screens and four small2D electrostatic slices at10/5um completed. Fresh numerical/geometry results equal the frozen prior same-algorithm results exactly. Original57 TMDS trace/via records match957df71c exactly.

At5um, representative nominal projected differential impedances are TX0 107.53,TX1 96.04,TX2 104.43,CLK107.45ohm. Trace-only skew at engineeringEr4.7 is .93/3.14/2.10/7.66ps, all below.57% of a742.5Mb/s dataUI. Each leg has two vias. These are favorable practical prototype indicators. Prior finer-grid samples are separate historical evidence; they were not rerun or silently substituted here.

The2D model is fixed+/-0.5V projected quasiTEM, not exact asymmetric mixed-mode eigenvalue. It omits foreignmetal/pads/vias/longitudinalvariations, uses nominal dielectric and a finite groundedfarbox. Coarse-to-finer shifts remain in result.json. No actualchip/PCLK/receiver/cable/eye/BER guarantee or manufactured controlled-impedance certification follows. No fullboardFDTD or PCB changes. Literal panel-copy CAM and same-package ordering-carrier change are reviewed independently by coordinator.

Original source paths and SHAs, with reversible path-only output adaptation, are in adaptation.json. Exact native binding is in exact-native-binding.json. Reproduce with screen.py then cross-section.py then verify-exact.py then summarize.py under the recorded environment; OPENBLAS_NUM_THREADS=1.
