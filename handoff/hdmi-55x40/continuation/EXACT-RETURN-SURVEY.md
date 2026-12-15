# Exact TMDS projected reference survey

This new static survey uses the restored native SHA `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`. It samples all four pairs' individual authored wire centerlines at segment midpoints with no more than 0.1 mm spacing, and projects each onto adjacent stack layers' actual BREP pours, excluding their hole rings. It separately checks three lateral points at −0.25, 0 and +0.25 mm perpendicular to each segment. The 0.25 mm offset is an exploratory sensitivity distance, not a qualified return-current width or design rule. Traces, vias and pads are not treated as reference pours.

The survey contains 1,526 sample locations. `exact-tmds-reference-survey.json` gives length-weighted summaries; `exact-tmds-reference-samples.json.gz` preserves exact sample coordinates and net hits for subsequent extraction and inspection. Reproduce the full JSON via:

```sh
python3 handoff/hdmi-55x40/continuation/survey-exact-tmds-reference.py /workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json
```

For TX1 and TX2 on inner1, none of the sampled leg center points has top-layer reference pour. Most inner2 center projections land in VDDS_DDR, but the three-point collar has materially lower same-net coverage, especially TX2 P:

| Leg | Authored length (mm) | Inner2 VDDS_DDR center coverage (weighted mm) | Three-point VDDS_DDR common coverage (weighted mm) |
| --- | ---: | ---: | ---: |
| TX1 P | 15.903889 | 15.198491 | 13.989580 |
| TX1 N | 15.469052 | 14.741899 | 12.091438 |
| TX2 P | 18.323562 | 17.371819 | 10.011255 |
| TX2 N | 18.032763 | 17.301245 | 12.307530 |

These are sample-weighted geometric coverage estimates, not exact covered path lengths, continuous collars, impedance values or calibrated return impedances. Boundary points have no clearance guarantee. Nonuniform short routing segments contribute extra samples, so raw sample counts should not be interpreted as length fractions. The sum of weighted samples agrees with independently inventoried authored centerline sums within floating-point precision.

The coordinates now support focused full-path extraction around gaps and collar changes on the exact revision. A continuous ideal inner2 plane model cannot establish the real return network's transfer through power-plane decoupling and transitions. Native fixtures, local reference connections, actual power/ground return and receiver loading still require electrical validation. No layout changes or solver runs were made; manufacturing hold remains.
