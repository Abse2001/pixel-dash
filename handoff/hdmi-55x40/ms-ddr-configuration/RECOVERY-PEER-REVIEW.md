# Independent final-MS DDR configuration peer

Recovery reran the real static decoder against the retained source, ARM board object, linked SPL ELF, bare binary, tested MLO and exact final4f native. The complete decoded JSON is byte-identical to `compiled-configuration.json` (`e59fe665…`). The source/native were unchanged. The final wire-stage entry point was also independently rerun: all50 wire-segment multisets match, the staged analytical input is byte-identical to the retained `1feea060…` input, and the retained full stock run log hashes to `679d0a29…`. Recovery did not duplicate either solver run.

Primary pages were visually checked and PDF hashes independently matched: TI SPRUH73Q1457, exact8Gb TwinDie table13, base Micron dynamic-ODT table196, and Uniohm ordering/TCR pages2/6. These support the declared compiled nominal49.9Ω/43.912Ω and60Ω/120Ω settings and low-frequency whole-package capacitance bounds. The resistor endpoints were independently calculated using Decimal initial-tolerance and TCR arithmetic; they are conditional resistor sensitivities, not guaranteed calibrated IO impedances.

The frozen adapter input snapshot is `reviewed-static-adapter/ddr_actual_ms.py`, SHA `c47a5af8f8f39e5f529f2acac5cd632ee55a7b18106e0d212f94d29293545a4e`; its case contract SHA is `bf0bd2ce…`. It is a reviewed input snapshot, not a completed-run result or an in-place production entry point. It expects separately staged route/name files and unchanged numerical helper dependencies. The worker's actual run and its eventual completeness/result validation remain separate receipts.

The independently executed `review-case-adapter.py` confirms15 function ASTs identical, the entire numerical prefix before the case dispatcher byte-identical, all three per-case acceptance predicates and clock threshold unchanged, and the actual `simulate`/`judge` call ASTs unchanged. New case values, float display, result instrumentation and stricter all-requested-settings aggregation are explicit. 49.9Ω is not rounded to a previously passing48Ω setting. All primary whole-ball endpoint loads match `Cdie + assumed0.5pF`; the unchanged1.5nH package partition remains an assumption.

Static peer ACK covers this exact adapter/contract. It does not assert a result for a run still in progress. Process exit0 alone cannot mean modelPASS: the stock script and this adapter can print `RESULT: FAIL` while returning0. Completion must separately validate one structured result marker, nonempty expected per-phase case counts, individual booleans, and agreement with the text result before reporting an analytical pass.

DQS0/1 only set stock DQ flight-time references; these cases do not simulate their analog waveform. The CPU read capacitance and numeric150/200/250ps ramps remain assumptions, not primary guarantees or a consequence of the Slow selector. Static60/120Ω cases omit ODT switching/turnaround. The TC25°C/100MHz capacitance table is not a hot fast-edge bound; its delta-C relationships are not modeled jointly with clock/strobe waveforms. Selected stock transient victims do not represent fifty transient victims or RESET. Actual via/reference-plane behavior, DDR calibration and physical memory tests remain separately scoped.

Replay the static peer without launching a solver:

```sh
python review-case-adapter.py --repository <repo> \
  --adapter reviewed-static-adapter/ddr_actual_ms.py \
  --case-contract reviewed-static-adapter/case-contract.json \
  --output NEW-PEER.json
```

No firmware, copper, native source, judgment threshold or frozen DDR manifest was changed by this review. Manufacturing approval remains false.
