# Incremental protected-pour lineage

All39 changed pour records between the exact recovered native957df71c and held
bulk-capacitor candidate50 have zero changed filled area inside the historical
DDR rectangle or any of the436 secondary windows, on every applicable layer.
This is a per-record comparison, so overlapping same-net pours cannot hide a
changed record. No reference, guard or native input was edited.

Run `python compare-native-pours.py RECOVERED_NATIVE V50_GZIP REPO OUTPUT_JSON`.
The recovered input, reference files and contour-normalization helper are
hash-pinned. The output binds the candidate's actual decompressed bytes,
producer, every changed pour, whole changed area and native bounding box.
The legacy-to-native translation is(+50.2,-17)mm, from the actual board centre.
Finite changed area above1e-10mm² inside a protected region is a failure;
no approximate polygon buffer is used for this difference measurement.

This result does not claim the older frozen-model guard passes. The SI worker
ran `check-package-copper-freeze.py` unchanged on both recovered957 and held50;
both fail against the older immutable model. That model names commit
dbfda3aaafb15c3a81eec5155486564b805d5aa0. The separate approved native-reference
ledger names predecessor13876615 and authenticates18 specific revised records,
including three planes. The historical mismatch requires reconciliation across
the actual approved revisions; merely observing an older model is insufficient
to waive its failure. The first12 printed failures also truncate a longer list;
their differing order does not prove a new candidate regression.

The zero incremental result only establishes that these39 pour edits did not
introduce a new protected-region copper difference relative to recovered957.
It does not validate inherited differences, signal timing, traces/drills,
connectivity, regulator behaviour, CAM or mounted hardware. Manufacturing HOLD.
