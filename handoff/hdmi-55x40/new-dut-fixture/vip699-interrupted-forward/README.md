This is an interrupted partial capture, not the requested 95,934-step result. The environment disconnected; after reconnection neither solver nor watcher survived. No normal `run.json` exists. The last log reports 61,318 steps; exact engine progress after that is unknown. All 32 surviving traces are frozen with their original timestamps, input/model recipes, profile and log. Archive extraction reproduces every recorded input hash.

Actual common trace support ends at 0.774923 ns. Separate partial arithmetic agrees with the independent reader across all 960 complex values to 6.74e-16. Neither reader weakens the normal-completion guard.

| Frequency | TX2 differential 90→100% absolute response change | Largest of 16 outgoing-mode changes |
|---|---:|---:|
| Finite-window DC integral | 0.01715 | 0.20630 |
| 74.25 MHz | 0.01711 | 0.20593 |
| 371.25 MHz | 0.01642 | 0.19750 |
| 742.5 MHz | 0.01459 | 0.17526 |
| 5 GHz | 0.00420 | 0.03708 |
| 10 GHz | 0.03868 | 0.20460 |

These dimensionless changes concern raw raised-fixture responses normalized to driven incident wave. They are not HDMI insertion loss or compliance errors, and missing future tails are not bounded by these differences. Source incident 90→100% complex changes are only 0.0269% at 74.25 MHz and 0.0321% at 10 GHz; the latter input Fourier amplitude is 10.54% of the reported-band peak. There is no calibrated noise floor. A full sinusoid cycle is not required to estimate a settled broadband impulse transfer.

Source differential voltage ends at 5.16% of its peak. Receiver TX2 differential ends at 0.753%, but receiver common mode ends at 10.22% and contributes 14.509% of its sampled V²/R proxy in the last 20% of support. Other victim/common responses are still developing. This does not establish settling, nor guarantee that the previously planned 1.2 ns would suffice. The largest passive-leg frequency current mismatch, sqrt(50)|H−V/50|/|a_source|, is 0.003052; native resistor topology and AIR calibration retain their separate scope.

The initial sampled-mask tail estimate omitted the interval between the exact 80% boundary and the next sample. The final reducer clips and interpolates at that boundary; normal-capture audit sidecars use the same correction. Voltage-squared and signed modal work remain proxies, not independently calibrated Poynting power.

Reproduce with the hash-frozen raw archive extracted into a separate directory, the final model recipe chain, and `PYTHONPATH=../vip699-process-model` for the committed loaders:

```
python reduce-interrupted-forward.py RAW_DIRECTORY MODEL_DIRECTORY interruption.json OUTPUT.json
```

The native PCB remains final MS revision 4f2e744a; conditional 699 VIP/328 open manufacturing interpretation, PEC/lossless stack and virtual EP return assumptions remain explicit. AIR error boxes were not transferred. No PCB modification or new EM run occurred during this reduction. Port traces do not contain sufficient E/H state to resume an interrupted native FDTD march.
