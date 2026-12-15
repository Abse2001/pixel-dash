# First actual passive adoption: ADV7513 REXT

New held engineering v45 native SHA `9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7` starts from held v41. It is not a replacement for original957df and is not fabrication approved.

R_ADV_REXT is deliberately assigned exact887Ω Vishay TNPW0402887RBEED, with the primary manufacturer .55×.60mm lands at canonical±.475mm. Source ports remain unchanged. Final TOP center(12.85,−11.2), rotation270: pin1upper, pin2lower; explicit mask+.025 and1:1paste are still engineering process proposals. The source and two-land/paste orientation were independently reviewed by recovery. The exact new body/catalogue and manufacturing registry bindings remain pending; the all-body gate properly reports the new exactPN unknown.

Two actual .09mm single-layer routes connect pin1→ADV7513pin14 (.651247mm) and pin2→retained mainGND(1.743447mm). Actual rendered copper proves ADV_REXT is one group containing exactly those two terminal pads; the resistor ground group contains257pads/283vias including U1 ground pads. No new drills. Only a local GPIO_IO surface pour is cut; protected DDR planes and the frozen DDR route ledger are unchanged.

Real current radius-aware copper remains224nets/90disconnected nets/157contacts, with no new contact net pairs or worsened groups versus v41. Fifteen staged routes pass the independent .1mm foreign-copper/.2mm foreign-drill guard. The new resistor pads have no current clearance findings. Actual current circuit-json schema passes. Actual production r3 export reduces source failures168→165 and unplaced56→55; it still exits1 before artwork. Standalone body r3 remains12known findings/18unknown/zero axis failures. These are scoped engineering improvements, not full board or SI qualification.

Rejected trials remain reproducible:

* v42 first horizontal pose: GNDpad overlaps existing OE trace .054mm²; rejected, even though the package construction itself is valid.
* v43 vertical pose before rerouting: GNDpad intrudes GPIO_IO pour; not a finished connection.
* v44 largest-surface GND route: local clearance passes but the global replay catches SD_PWR_ON_OUT splitting1→2. Rejected. Its independent scoped source/route peer passes are not a global pass.
* v45 shorter nearest-existing route repairs the regression. Main CPU ground membership is independently extracted from the actual current copper report, not inferred from a net label.

Restore each compact delta against immutable957df with compact-circuit-delta.py. Place recipe: `place-reference-resistor.py OUT --center12.85 −11.2 --rotation270` (insert normal spaces around CLI arguments); v42 uses defaultcenter12.55,−10.75/rotation180. Route recipe uses `--reference R_ADV_REXT --goal-mode nearest-existing --existing-placement --refill-all-surface-pours` from v43, with explicit immutable v35 anchor and v16 saved-name hashes. Current2GiB pre-run guard remains enabled. Preserve all rejected receipts and do not copy whole pour deltas into sibling trials.
