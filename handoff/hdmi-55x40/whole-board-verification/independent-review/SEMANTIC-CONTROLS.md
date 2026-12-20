# Meaningful semantic gate controls

`test-semantic-gate.py` uses actual SD_CLK andUSB netlists, plus tiny local mutations and a small resistiveDC control. It does not run the channel solver.

- Actual connectedSD_CLK passes source/probe and all-node reachability with nonzero response. Ideal unloadedDC reference3.300000V versus saved late3.298357V differs0.0498%. The0.5% comparison is a numerical screen tied to the producer's settling proxy, not a device voltage guarantee. Idealwire collapse is scoped to this unloaded clock control.
- OldSYSBOOT1 exact-zero model fails conductor-path, all-node and nonzero gates despite its finite data and successful process exit.
- Breaking the actualSD source route, preserving every original ground capacitor/source/receiver, fails the receiver path.
- Flipping the negativeUSB source to the same sign fails the intended opposite-pulse contract even when both conductor paths remain connected.
- Adding a disconnected capacitor load spur fails all-modeled-node admission even with a valid nonzero receiver response.

The complete old528 netlist audit finds87 cases with modeled nodes outside all intended source conductor components:66 zero-receiver cases plus21 additional nonzero-receiver cases. The latter are SYSBOOT5/10, LCD_DE andGPIO2/3 header directions across their corners. Thus nonzero source-to-receiver response alone is insufficient. Only441 satisfy this necessary model-semantic screen; no operating/protocol pass follows.

SI must bind every modeled same-net pad, resistor/capacitor branch and conductor junction to actual native geometry. Do not fix these by joining arbitrary nearest/same-label nodes. If native geometry deliberately contains an isolated unloaded metal island, document and model/exclude it explicitly rather than pretending it is a connected load; the all-node finding requires arbitration, not an automatic copper repair. Original206-net PCB connectivity remains a separate result.

`semantic-negative-controls.json` and `all-model-branch-admission.json` preserve actual evidence; `semantic-controls-manifest.json` binds this update. Frozen528 integrity receipt remains available but cannot support528 valid electrical-channel claims.
