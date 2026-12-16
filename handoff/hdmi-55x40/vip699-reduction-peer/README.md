# Independent VIP699 reduction peer — prepared, actual DUT capture pending

No solver or capture was launched. Actual model28a4d36e… binds native4f and the existing nominal699-capped/328-open manufacturing interpretation. `check-probe-contract.py` reconstructs the hash-checked deck in memory and checks all16resistor legs/32native probes: each leg50ohm, native voltage path from signal to raised center return, sorted-axis Weight, current contour normal and center within its resistor. The captured contract records every path and audited SI reducer/binding/auditor hash. No current native Cu, mesh, source or geometry is altered.

The actual native contour current H is positive OUT of the DUT. Thus Vd=Vp−Vn,Id=(−Hp+Hn)/2,Vc=(Vp+Vn)/2,Ic=−Hp−Hn. The two50ohm legs have100ohm differential and25ohm common references. Independent algebra checks modal real power equals the sum of leg real powers for complex voltages/currents. An active impressed source is not a passive V/R load; only passive ports may be checked that way. V/I integrals at these raised paths are not silently treated as package/die-plane waves or calibrated physical HDMI swing.

`check-air.py` independently parses completed grounded AIR25/100/400 differential standards and200holdout. Fourier quadrature uses each raw trace's native timestamps, explicitly constructed trapezoid weights and separate sine/cosine sums; it imports no SI reducer. At74.25MHz the raw source Γ values are approximately−.599987+j.003223,.0000059+j.001053,.599998−j.000360,and.333335+j.000174. These include fixture effects and need not equal ideal resistor Γ atallfrequencies. A closed-form three-standard inversion (25/100/400 only) predicts the independent200holdout with maximum absolute complex Γerror1.79115e−5 over the reported band. This AIR correction is **not transferred to the DUT**.

The completed100ohm differential AIR's load H/V consistency is7.15e−6 relative at74.25MHz. A separately completed common-mode AIR control gives passive incoming/outgoing amplitude1.10308e−5 with correct25ohm reference, versus.60000014 with wrong100ohm reference. Reversing current signs yields relative current error2.00000044. These meaningful controls establish normalization/sign handling, not DUT convergence or physical compliance. Actual U/H timestamps differ by~9fs in these AIR runs and are separately integrated; no blanket resampling/half-step assumption is made.

## Independent reader ready for normal DUT completion

Use only after the SI owner supplies normal completion and a complete hash receipt:

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python read-independent.py \
 /workspace/hdmi-ms-common4f-TX2-vip699-95934-t3 \
 /workspace/hdmi-ms-common4f-vip699 \
 --output /workspace/hdmi-ms-clock-fix/handoff/hdmi-55x40/vip699-reduction-peer/actual-completed32.json
```

The reader requires exit0/no guard stop/95934steps, the actual final solver marker, all32raw probe hashes, input/model/run recipe/native/deck coherence and the exact frozen28a4 model. Guarded/short/missing-proof negative controls reject before creating an output. It reports every differential/common outgoing response at80/90/100% of actual common support, all three pairwise absolute complex differences, response magnitude, incident integral magnitude/relative spectrum, source-incident window change and per-trace tail/sample-spacing diagnostics. There is no minimum-cycle gate,−50dB threshold or physical pass. The1e−30 denominator guard is division protection, not a calibrated source/noise floor.

Once the actual capture completes, compare these independently computed numbers with the frozen SI outputs. A window difference is a numerical diagnostic, not a rigorous bound on unrecorded future response. Report actual source/response tails and weak spectral input alongside any small outgoing value. Source floor, reference-plane effects, material/package/load corners and physical HDMI acceptance remain separate. **No actual DUT reduction result is claimed by this prepared packet.**
