# Unterminated ADDR/CTRL and CK: analysis for TI's Figure 7-48 topology

SPRS717L section 7.7.2.3.3.9 allows one DDR3 device without VTT termination (Figure 7-48, the topology of this
module) and asks for an analysis with the actual board. Two levels of analysis are here.

## Trace impedance (`zo_fd.py`, `zo_results.txt`)

2D finite-difference field solution of the outer DDR trace as routed: 0.102 mm wide, 35 um copper, 15 um solder mask,
over the layer-2 ground. These prepreg cases bracket the early design analysis:

| L1-L2 prepreg | Z0 single | CK pair (0.1 mm gap) Zdiff |
|---|---|---|
| 1080, 0.0764 mm, er 3.91 | 56.1 ohm | 91 ohm |
| 3313, 0.0994 mm, er 4.10 | 63.3 ohm | 97 ohm |
| 2116, 0.1194 mm, er 4.16 | 69.1 ohm | 101 ohm |
| 7628, 0.2104 mm, er 4.40 | 88.8 ohm (outside TI's 50-75) | 109 ohm |

**Order note: the L1-L2 and L5-L6 prepreg must be 1080 or 3313 (2116 acceptable), not 7628.**

## Coupled-line simulation (`addr_si2.py`, `results2.txt`)

- worst net (A1): 42.31 mm, of which 18.07 mm at the 0.1 mm minimum gap between two aggressors (the 1250-mil
  allowance), the rest at 4w; L and C matrices from the field solver for each prepreg;
- lossy lines (skin effect at 400 MHz; dielectric loss left out, which under-damps: conservative), the two through
  vias per net, processor ball/package capacitance, memory package (1.5 nH, 0.5 pF) and die input (1.5 or 3.0 pF);
- DDR3-800, PRBS7 on the victim, aggressors switching against it, with it, and independently;
- judged at the memory ball against JESD79-3-1A DDR3L address/command levels: AC135 reached with setup time to
  spare, DC90 held, overshoot/undershoot <= 0.4 V; CK/CKn against VIHdiff(AC) 0.27 V.

Result: every case passes with the processor's ADDR/CTRL/CK output impedance at 40 ohm or weaker, on 1080, 3313
and 2116. 34 ohm also passes on 1080 and 3313; on 2116 it overshoots to 0.45 V. Worst valid time 0.42 ns of the
2.5 ns bit; levels never ring back through DC90. **Bring-up setting: DDR command/address drive 40 ohm or weaker.**

`addr_si.py` / `results.txt` is the earlier first-order version (single lossless line).
Limits: no IBIS models (the driver is a ramped source behind its output impedance, which is how TI specifies the
AM335x DDR drive settings). It supports the topology; it does not replace a measurement on the first boards.

## The three-signal-layer route (`ddr_si3.py`, `results3.txt`)

The DDR block now runs on the top layer, layer 4 and the bottom layer. `ddr_si3.py` repeats the coupled-line
simulation on the routed copper itself: each simulated net follows its own route cell by cell (outer microstrip,
layer-4 stripline between the VDDS_DDR plane on layer 3 and the ground on layer 5, the measured gap to its nearest
DDR neighbour rounded down, a via at each layer change) and is judged at the memory ball in the bit window the clock's
arrival sets. Five address/control nets are simulated: the two with the most close-coupled length, the one with the
most layer-4 length, the one most evenly split between layers and the one with the most outer-layer length.

Layer 4 (`zo_fd.solve_strip`): The baseline analysis uses two estimated inner builds. A 0.102 mm trace is 54.7 ohm with a 0.25 mm core below and 0.109 mm prepreg above, 65.9 ohm with a 0.2 mm
core and 0.27 mm prepreg (TI: 50-75), and runs at 6.93-6.99 ps/mm against 5.79-5.87 ps/mm on the outer layers.

Result:

- Levels: every simulated net passes AC135, DC90 and the 0.4 V overshoot limit with the processor's drive at 40, 48
  or 60 ohm on all six builds. At 34 ohm the overshoot reaches 0.41-0.45 V on four of the six. CK/CKn passes at 34,
  40 and 48 ohm. The bring-up note stands: 40 ohm or weaker.
- Timing: AC135 is reached at most 478 ps into the 2.5 ns bit, counted from the clock's arrival.
- Flight time, each layer at its own velocity and each via by its barrel and capacitance: address/control arrive up
  to 49 ps from the clock, byte 0 up to 22 ps from DQS0, byte 1 up to 42 ps from DQS1. The lengths meet TI's
  tables (25 mil inside every class); the differences come from layer 4 being about 19 % slower than the outer layers
  and from six nets (CK/CKn, DQS1/DQSn1, A14, D14) changing layer not at all while the rest change twice. TI states
  its rules in length, and the processor's DDR timing budget is not published, so these figures are given as they
  are, not judged. The two-layer route of 0.4.x had all nets on the outer layers with two vias each.


## Supplier six-layer preset

JLCPCB’s public impedance calculator lists `JLC06101H-3313` for nominal 1.0 mm FR-4 with 1 oz outer copper and
0.5 oz inner copper. It specifies a finished thickness of 1.03 mm ±10%. The copper thicknesses used in the
cross-section are 0.035 mm outer and 0.0152 mm inner. [JLCPCB impedance calculator](https://jlcpcb.com/pcb-impedance-calculator)

| Dielectric interval | Material | Thickness (mm) | Relative permittivity |
|---|---|---:|---:|
| L1–L2 | 3313 prepreg | 0.0994 | 4.10 |
| L2–L3 | Core | 0.2500 | 4.23 |
| L3–L4 | 7628 prepreg | 0.2028 | 4.40 |
| L4–L5 | Core | 0.2500 | 4.23 |
| L5–L6 | 3313 prepreg | 0.0994 | 4.10 |

Run the DDR model with this cross-section using `DDR_STACKUP=JLC06101H-3313 python3 ddr_si3.py`.
The model uses a layer-4 depth of 0.6077 mm and a layer-6 depth of 0.9974 mm from the L1 copper centre.

The named-preset DDR3-800 run passes the simulated address and control, clock, and data cases at the
drive settings reported in the run. Worst estimated skew to the relevant clock or strobe is 47.5 ps for
address and control, 18.9 ps for byte 0, and 41.3 ps for byte 1. Hardware bring-up still requires DDR
calibration. [Simulation output](jlc06101h-3313-ddr-results.txt)
