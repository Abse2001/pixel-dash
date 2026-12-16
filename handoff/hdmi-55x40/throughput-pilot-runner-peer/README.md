# Bounded throughput pilot runner: independent source peer

Final source c3001bcac783b34a45d2cd2cd9753919a147474d8a81608d37a65bef144977e7 and normalized admission087ba1f6… bind the independently decoded8-array/13-topology/R setup, native4f, admitted fdc59a model and actual operator e9aca568…. Root authorized only a1000-step,3-thread,600-second-native-wall throughput pilot. No runner, loader, solver, compile or XML rebuild was invoked by this peer.

The code changes only the admitted model's time cap, requires the actual native1000-iteration completion marker and native exit0 without a guard, and validates all88expected fresh two-column finite monotonic trace files with at least two samples. The source waveform is deliberately truncated: this pilot measures early-update throughput/I/O only. It does not establish the complete Gaussian, settling, a response spectrum, deembedding, source floor or HDMI performance. Actual native march time is separately parsed from preprocessing/whole-job wall time.

The reviewed narrow fixes check requestedStop after memory staging/before launch, reject preexisting expected probes, and recheck stop after final hashing before creating a normal receipt. The final stop branch sets both the receipt and local exit-status flag false. Atomic run ownership, PID/startticks/boot/session identity,2GiB workspace floor,4GiB childRSS,13GiB cgroup,8MiB per-file cap and no debug-operator output limit the pilot. Only the original pinned AABB shim is configured; the proposed FTZ mode is not adopted. Internal hashes exclude own live stdout and are collected before final receipt creation.

Validation assertions fail closed and cannot create a false normal-performance receipt, but may leave no final receipt if a trace is malformed. Such a case must be recovered as failed/incomplete, never inferred successful from process disappearance. No additional tests or launch delay were requested after the narrow code fixes; the already completed tiny truncated-VTK negative belongs to the separate output-admission packet.

## Actual three-thread pilot and proposed one-thread pair

`read-pilot.py` independently reads the completed3Treceipt, native1000-iteration/grid marker, all88finite monotonic two-column traces and every saved hash. Actual et/ht each contain1000finite source samples and are hash-bound separately. Native gridpoints6,487,728 are distinguished from6,360,200interval cells. The source is deliberately cut at1000steps; common port observation spans only about12.5ps and cannot establish settling or an electrical transfer.

Measured native marching is197.64s; native-pipeline wall482.2873s. At the same early rate,95,934steps would take18,960.3958s marching; twice that plus the measured nonmarch remainder is38,205.4388s, above the allowed26,000s ceiling. These are arithmetic forecasts, not guaranteed later-time rates. No long3Tcase is admitted from this result.

Root separately authorized one1000-step1T/1200s performance comparison. Static peer verifies the55c16dff…runner differs from c300 only in the thread constant, native thread argument and OMP3→1 plus wall600→1200/label. Source, model, mesh, FP mode, AABB, trace/provenance/cancellation guards and affinity remain unchanged. No performance advantage is assumed; actual paired traces/timing are required. This peer did not launch either case.
