# Correction: finite output is not an excited channel

The earlier528-case admission proves identity, finite data, hashes and retained time windows only. It must not be summarized as528 electrically valid channel models.

Independent conductor-graph inspection finds66 exact-zero numerical responses and exactly the same66 cases with source and receiver in disconnected extracted netlist components. SYSBOOT1-video-typ, for example, drives n0_29 through Rdrv0; its27-node conductive component does not reach the n0_2 receiver, which has conductors in a different component. Capacitors to ground do not repair the galvanic path. The source exists and is nonzero; this is not successful transmission or evidence of a zero-gain physical channel.

This is an extracted-model admission failure, not proof of a PCB open: the original native206-net connectivity remains separately established. SI owns investigating/repairing extraction. Preserve the66 failed model results and withhold their valid-channel/eye status until a fresh model has an actual source-to-probe path and nonzero transfer. The remaining462 satisfy these two necessary checks only; no electrical/protocol pass follows.

Future admission must require all intended legs connected through the extracted signal conductor graph without using ground as a bridge, a nonzero observed signal for these direct galvanic paths, and a plausible low-frequency transfer consistent with actual source/termination/shunt resistors. A legitimate AC-coupled path requires a separately declared transfer model; a zero step cannot support an eye calculation. Boolean settling on identically zero data is not meaningful settling.

`check-source-probe-paths.py` and `source-probe-semantic-admission.json` are read-only static/netlist-result checks; no numerical channel solver, native edit or active-output write was made. This correction supplements rather than alters the frozen integrity receipt.
