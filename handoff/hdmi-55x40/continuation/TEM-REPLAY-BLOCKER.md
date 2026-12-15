# Native TEM reference replay availability

The native matched-line fixture cannot be replayed faithfully from this checkout. The handoff's only `native-tem-reference-v2` reference is an old absolute link to `/workspace/scratch/rail64-independent/native-tem-reference-v2/receipt.json`; it reports ~99.8 Ω, maximum reflected/incident magnitude 0.01004 and propagation error 0.000217 through 10 GHz. Those numbers remain historical claims here, not reproduced results.

Availability check: searched tracked handoff files, member names of every handoff `.tar.gz`, Git history paths matching `*native-tem*` and `*tmds_incident_wave_reference*`, and workspace files within four directory levels matching the reference/helper names. No exact TEM fixture producer, deck, receipt, native field/operator input, or raw reference traces were found. Neither `openEMS` nor `octave` was on this worker's PATH. Existing archived channel scripts import `tmds_incident_wave_reference`, but the helper is also absent. No tooling installation or new solve was attempted: installing a binary would not restore the fixture definition.

Minimum recovery to reproduce the earlier result:

1. Transfer `native-tem-reference-v2/` with its original receipt, deck (or exact producer and all transitive inputs), raw E/H terminal traces at both stations, solver log and hashes. Preserve bytes before modification.
2. Include the producer's actual mesh, cross-section and material parameters, conductor and load definitions, source excitation, boundary conditions, solver cap/residual settings and source/probe coordinates. An exact deck can supply these; prose impedance alone cannot.
3. Include reduction code, including the missing `tmds_incident_wave_reference` helper, plus actual analytic propagation reference parameters, station separation and orientation/time-stagger conventions. Retain the native software versions/build identifiers and operator/source calibration receipts needed to bind gain and polarity.
4. Once these are recovered, verify all receipt hashes and a byte-identical deck reconstruction before any rerun. Use one thread and the sole coordinated solver slot, disk reserve, bounded run and raw-trace-first preservation contract already provided.

A newly designed TEM coupon could be useful as a new independent solver check, but would have different geometry and probe definitions. It would not reproduce the reported archived calibration or validate any routed board. This route is stopped pending the exact inputs above.
