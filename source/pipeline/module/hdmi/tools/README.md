# HDMI routing tools (run from `module/hdmi`)

- `pocket-escapes.py NET,NET,...`: exact-geometry grid search (0.025 mm) for the escapes out of the processor's
  south-west ball corner (SYSBOOT6/7/10 ball vias, balls U5, V5-V8): each net leaves on its own layer to an exit via
  south of the BGA; new traces keep 0.5 mm and vias 0.3 mm (exit vias 0.55 mm) from DDR copper, exit vias 0.65 mm
  apart. `NO_POCKET=1` hides the pinned escapes while searching. Output: `OUT` (json).
- `pocket-smooth.py`: straightens a search result where the straight segment keeps every clearance (`IN`, `OUTS`).
  The result is pinned in `route.py` (`POCKET`).
- `overlap-probe.py`, `spacing-probe.py`, `ddr-probe.py COPPER.json`: fast geometric checks of new copper against new
  copper (0.1 mm), against published copper and lands (0.1 mm, pours inside the DDR keep zone included), and against
  the measured DDR rule (check-ddr-measured.py rule 3).
- `mkdrop.py COPPER.json [extra-conflicts-json]`: DROP / ONLY_TASKS for an incremental `negotiate.py` repair (also
  drops kept nets that collide with the current fixed copper; `BOX=[x0,y0,x1,y1]` drops every signal net in a box).
- `repair-loop.py COPPER.json`: chained repair until the geometric checks are clean (`WORK` = run directory).
- `exact-repair.py IN.json OUT.json [NET,NET,...]`: exact-geometry repair of nets split by the pour cut-back (0.025 mm
  grid). Joins each cut-off piece to the rest of its net; if blocked, cuts a blocking signal trace out locally
  (1.0 / 2.5 mm disc), routes through and re-joins the cut trace (`DEPTH` levels). Env: `XCACHE` (directory for the
  carve cache, about 15 min to build per input), `USE=0,1,2,3,4,5` (layers; 2 = inner2, links there are rejected if
  they would split a supply plane), `ORDER` (net order), `POWERRIP` (supply nets whose repair links may be moved),
  `XDEBUG=1` (print what blocks). Writes `OUT.part` after every net.
- `inner2-plane-split.py COPPER.json [NET]`: pieces of an inner2 supply plane (default VDDS_DDR) with and without each
  new inner2 trace.
- `window-plot.py COPPER.json CUT.pkl X Y HALF OUT.png [NET,...]`: per-layer picture of a window (CUT.pkl = carve cache).
- `p2p-reroute.py COPPER.json NET OUT.json`: exact single-net reroute.
