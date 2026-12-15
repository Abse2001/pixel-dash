# Original MS7210 SI resumption — native runtime and new reference

Original exact957 remains unchanged and fully routed. ADV engineering is parked. User acceptance of historical TX2 **−44.76 dB global energy residual** persists; this is not HDMI signal loss. No arbitrary 5 dB electrical-spec waiver is applied.

## New evidence actually obtained

`reduce-parent-pilot.py` verifies sealed capture hashes and compares all four terminal traces. All 28 pilot samples per trace are numerically identical to the longer ade476 parent. The parent extends .337 to .562 ns: receiver end voltage is 2.493% of captured peak, final20% dissipation proxy is .1126%, and 40.575% of total captured dissipation occurs after the pilot cap. This is stronger existing settling evidence, not calibrated S21 or a post-fix qualification.

Native openEMS v0.0.35 was restored using small, pinned Debian packages locally extracted into `/workspace/hdmi-ms-em-runtime/root`. No system installation, Octave, or incompatible SONAME links. `bootstrap-runtime.py` reproduces package and every extracted-file hash; URLs and runtime receipt are included. Binary dependencies are different from unavailable historical runtime, so this is explicitly a NEW fixture/toolchain.

`new-tem-raw.tar.gz` preserves actual deck, input, raw terminal/field-point probes, log and run receipt for nine bounded one-thread cases. The first source placed directly on PMC boundary gives zero propagation and is REJECTED. The corrected inset source propagates. Matched100Ω reference at .25/.125/.0625 mm mesh;25/100/400Ω load standards; independent200Ω holdout;60mm second length; E/H-point case all ran. No PCB solver was launched.

`reduction.json`: three-standard one-port calibration gives maximum independent200Ω absolute reflection error .000549 at seven sampled frequencies .7425–10GHz. Raw matched reflection .016–.017 remains visible. E/H corrected for native timestamps, Yee Hx face offset, and forward/backward mixture yields 99.925–100.034Ω. Three-station recurrence separates propagation from load reflection: at1.485GHz phase-speed errors for .125mm40/60mm lines are .00054%/.01663%; simple two-station phase has a misleading2.23% error on60mm and is retained as a diagnostic. Finer-mesh finite-window result is .0724%; this requires matched-time comparison before a formal mesh-accuracy declaration. These are numerical reference checks, not routed-board compliance.

`run-bounded.py` enforces one solver, one thread, ≥2GiB free disk, no field-dump properties, ≤8MiB outputs and55s wall limit. It stages no board geometry. Its path currently points to the local runtime above. Fresh outputs only; no overwrite. Repeated larger caps are fresh deterministic solves, **not native state resume**. Any future actual native checkpoint requires independent format/solver support validation.

## Geometry/deck binding

Historical deck954455… and parentade476… bytes remain unavailable. Archived stage script imports absent `build_precision_tmds_setup_deck`, `build_precision_tmds_discrete_deck`, `stage_precision_final_tx1_tx2_copper`, extraction/mesh/preprocess inputs and native-operator receipts. No exact-deck reproduction is claimed. Existing metadata binds pilot to957, not a future postfix. This new independent fixture provides a way forward without inventing historical bytes.

Next board fixture must take coordinator's final **postfix native SHA**, retain actual all-layer signal/return/via/pad copper, named stackup/material assumptions and actual source/load terminals; bind extracted geometry and generator/tool/deck hashes. Reference generator/material/source/port conventions must match DUT, with known standards and independent holdout repeated for that fixture. A global idealTEM calibration does not automatically calibrate a displaced PCB source or receiver.

## Remaining matrix

| Check | Saved exact957 evidence | Required same-postfix evidence / external inputs |
|---|---|---|
| TX0 | Native logs/partial receive traces | Full four-terminal capture, known incident normalization, settling and de-embedded full path |
| TX1 | Four-terminal controlled capture; disk-aborted30,408steps/−8.47dB | Longer bounded run; calibrated incident/receive waves and return/boundary controls |
| TX2 | Accepted−44.76 pilot; identical-prefix longer parent and improved settling reduction | New fixture matched to postfix, displaced-source calibration, receiver load/reflection, late-window/mesh controls |
| CLK | Logs/contact evidence | Full terminal capture, same normalization/settling/return controls |
| All lanes | Geometric/native receipts, static reference survey | Source/receiver terminal realization, reflected standards, independent holdout, characterized thru/second length; late-window transforms, mesh/PML/crop sensitivity; material/layer/etch and load corners |
| External | None manufactured here | MS7210 guaranteed output/receiver models or defensible specified bounds, connector/cable/receiver model, actual stack/material tolerances; mounted PCLK and bench HDMI/eye evidence when required |

Numerical tolerances should follow measured calibration/holdout and successive-window/mesh error relative to actual electrical margins. The accepted global-energy criterion alone cannot replace these checks. No original metal changes are justified solely by residual energy. Full post-fix simulations and spec checks remain open.

## Reproducible native context preparation

`extract-native-channel.py` reads the actual source-key net identities, all pad/trace/pour/via copper, and reviewed radius-aware pad helper. It emits each lane's all-six-layer context with2mm collar, native record hashes, exact four physical endpoints, and native via land/hole rows. `native957-channel-context-receipt.json` binds the actual completed baseline957 extraction. Large27MB regenerable local payloads are not duplicated in Git. Both P/N legs connect U_HDMI top to J2 bottom; J2 pairs70/72,76/78,82/84,88/90 correspond TX2/TX1/TX0/CLK. `postfix-run-plan.json` enumerates exact next inputs, calibration/load/material gaps and conservative cell estimates. A uniform.025mmXY/180Z mesh would be43–50million cells per lane, so it is not launched blindly. Native17GB memory limit and tiny-fixture throughput do not justify an unbudgeted full run.

To regenerate on the final corrected MS board, pass that file and SHA to the extractor, an explicit new output directory, and the reviewed `native_pad_geometry.py` helper SHAab0420bd…. No PCB record is written. This is a context producer, **not yet a complete DUT deck**: source/load/finite-board dielectric/return termination, mesh/crop/PML and material/plating corners still require explicit staged inputs. The nominal supplier stack is1.0324mm including copper; native1.0mm metadata is preserved, not silently relabelled. Land outer diameter is not treated as barrel outer diameter.

## Actual native resistor realization

`check-native-loads.py` also ran four bounded **no-march** native preprocesses, captured small compressedVTK operators, decoded VV/VI and verified axes against exact XML mesh. For these uniform rectangularZ ports only, edge resistance VI/(1−VV) is reduced eight-series/32-parallel. Source100Ω and sink25/100/400/200Ω reduce to their XML values within1e−7 relative error. This verifies realized standards instead of trusting nominalR alone. No accepted source power is inferred from terminalH.

Native `--no-simulation` returns1 despite a complete operator; the reader admits0/1 only after requiring explicit preprocess-only log, no marching log and valid complete operator. Initial overly strict VV>0 check was corrected: sufficiently strong passive damping legitimately has negativeVV, so the physical condition is−1<VV<1,VI>0. Both rejected reader attempts and actual rawoperators remain archived. Raw matched reflection/numerical boundary/port bias is still reported; three-load correction cannot substitute for independent port/return validation on a different fixture.
