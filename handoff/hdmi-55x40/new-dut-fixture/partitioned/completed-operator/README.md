# Actual full copper DUT operator completed

Same preliminary957 TX2 deckac016b59…: native NO-MARCH completes140.603s under600s budget, peakRSS586,022,912bytes.3,603,456cells; actualdt16.6697fs. No guard stop, no marching. Native exit1 is normalpreprocess-only; explicitcompletion log and completeoperator setup verified. CPU profile (~onecore), threads andfreeDisk snapshots preserved. No fielddump. Cap1 is deliberate preparation; et/ht are truncatedstagingwaveforms and NOTcalibrated/sourcecapture data.

This closes native operator construction for this draft, not finalboard meshaccuracy, source/receiver normalization, same-fixture deembedding or finalSHA simulation.45/120s historicalstops are resourcebudgetresults, not electrical failures.
