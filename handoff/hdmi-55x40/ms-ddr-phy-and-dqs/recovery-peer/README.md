# Independent DQS result review

The reviewer verifies all13 original manifest entries, imports of the unchanged stock numerical module, printed/stored row equality, every pass predicate and the independently recomputed phase summary. The exact52-case coverage checker and all7 controls pass. Portable staging was exercised without a second solver run.

Forty-eight write and four read matched-template cases pass: worst settled threshold327ps(write),264ps(read); minimum modeled settled tails923ps and986ps. Each actual leg is a separately modeled geometrically matched symmetric pair. This is not a joint unequal-leg physical pair, paired DQ/DQS setup/hold, source-phase calibration, burst gating/turnaround or hardware PVT result. Source200/150ps ramps and CPU2.5pF load remain assumptions. The compiled initial phase ratios are independently arithmetically consistent, not calibrated absolute pad phase.
