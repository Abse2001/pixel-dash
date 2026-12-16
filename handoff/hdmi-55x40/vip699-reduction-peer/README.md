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

## Actual interrupted capture — separate diagnostic

Environment loss ended the live case without a surviving process, `run.json` or normal completion marker. The last log reports61,318steps; actual completed steps are unknown. SI owner froze the32probes and all surviving files in interruption receiptSHA d69beca9e4963f5af72d1860d70e038aef930ac154672dcf93d77adeeb88ffb1. Its partial archive was separately extracted and checked by its owner. `read-partial.py` verifies this exact receipt and all original frozen hashes before and after arithmetic. It does **not** create a normal-run receipt or call/modify the95934-step completed reader. The normal reader is byte-identical to758734e. Wrong-manifest negative rejects before output.

The surviving63samples/trace share support6.31888657841fs..0.77492297443ns. In `actual-interrupted32.json`,100%means100%of that **partial** support, never requested-run completion. At74.25MHz, TX2 differential outgoing response changes by absolute complex.0171148 between90%and100%; at10GHz it changes.0386822. The largest90→100all-mode change at74.25MHz is.205930 on receiverTX1common. Across all80/90/100 comparisons the maximum is.315766. Source-incident window changes at those two frequencies are only.000269/.000321 relative, so input renormalization alone does not explain the much larger response-window sensitivity.

Late undriven responses are particularly important: receiverTX1 P/N voltage ends at56.8%/42.0%of its own peak and carries69.6%/90.3%of its squared-trace integral in the final fifth. These are raw trace proxies, not calibrated port energy. The data do not establish settled broadband all-mode responses. The intended1.2ns full horizon would add evidence but cannot be assumed sufficient. Future same-model run selection should retain all32probes and evaluate actual source/response tails and complex-window sensitivity. There is no minimum-cycle,−50dB or generic5dB waiver. Physical/reference-plane/source-floor uncertainties remain separate, and no DUT or HDMI pass follows from this interrupted prefix.

Independent arithmetic comparison with the SI owner's explicitly interrupted reduction covers all960complex incoming/outgoing results and30incident integrals: maximum absolute complex difference6.7318e−16 and source-integral difference7.89e−31. The largest90→100change including the finite-DC row is.20629775; the.205930value above is specifically74.25MHz. No discrepancy or completion follows from numerical agreement.

Independent modal voltage tails use exact common-support clipping and interpolated80%boundary. SourceTX2 differential ends at5.160%ofpeak; receiverTX2 differential.7534%; receiverTX2common10.216%with14.509%last-fifthV²/Zproxy; receiverTX1common52.342%with81.980%last-fifthproxy. The owner's sampled-masktail gives13.78%for receiverTX2common because it omits the interpolated boundary slice; this is a declared quadrature difference, not a physical pass/fail discrepancy. Neither tail method calibrates Poynting energy.

Passive-leg checks retain absolute current-integral errors, expected magnitudes and source-normalized incoming residuals. A weak DCcrosstalk denominator gives9.7%relative current difference but only2.06e−20A·s absolute error; it must not be presented as9.7%physical channel error. The largest source-normalized leg incoming residual in this prefix is.001526(receiverTX2N at10GHz), with.004826relative H/V discrepancy there. These are nominal-fixture/raster diagnostics, not calibrated source/noise floors or HDMI limits.
