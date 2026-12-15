# INCOMPLETE native VGA candidate — separate lineage

**Do not fabricate or treat this as a connected board.** This is actual native geometry and initial routing progress, not the completed alternative. Original native `957df71c…` is unchanged. Current compact delta produces SHA `a88455da85cf89ce6e508559c1e20568b0846301faea03e5669ee7d0079a3f17`.

Seven new components now have actual placed native footprints: ADV7513 top at (20,−8), AVC24 bottom at (−17.6,−13.5), and the five-component TLV758 power cluster bottom near (23,0). The matching electrical intent has 63 new components, 56 still unplaced. The earlier 61-component schematic is a preceding electrical checkpoint; `electrical-intent.json` here matches the current native source-component set exactly. No completed connectivity claim is inherited from it.

The ADC package uses published SW-64-2 pitch/body/EP dimensions. Its 0.3×1.5 mm gullwing lands at 5.75 mm offset are an explicit engineering land choice requiring toe/heel/stencil review, not a vendor-approved footprint. The AVC uses TI NMU0083A's actual 0.65 mm pitch and 0.25 mm round-land example; G3 is absent, and bottom coordinates mirror X. Thus 0.09 mm digital traces have room between lands. Interstitial through-via escape still needs a complete plan: a 0.65 mm hole lattice permits only 0.01 mm nominal margin for a 0.09 mm trace under the 0.20 mm foreign-hole rule. No via-in-pad fanout is assumed approved.

The initial west-side ADV placement (−8.7,−13.2) was rejected by 134 new-pad spacing/contact findings against immutable DDR_A14/VREF copper. `rejected-west-placement.json` preserves witnesses. The selected right-side location has no new-pad DDR conflicts in this screen. All 149 original DDR trace/via records and five outline/mount records remain byte-for-byte equal as objects. This is record preservation, not complete DDR return/coupling requalification.

Five short, real 0.15 mm ground connections were routed from AVC ground/grounded-unused-input pads to existing GND vias. They passed independent post-checks against foreign copper (0.10 mm) and foreign drill bores (0.20 mm), with an actual-signal-pad short negative control. No drills were added. The integrated power fragment adds its reviewed local wiring; full-board clearance is checked separately here and is **not** clean.

Current measured status: 820 newly generated native records pass the installed circuit-json schema; no internal new-pad spacing conflicts; **352 new-pad versus retained non-DDR copper/pad/via spacing findings**; 56 components unplaced; global connectivity and DRC not passed. Full findings are compressed in `clearance-findings.json.gz`. This pad screen does not replace all-track clearance, body/courtyard, drill, reference, connectivity or CAM checks. It conservatively boxes rounded-pill pads.

`original-components-disposition.csv` inventories every original component. All original MS transmitter power/control/bypass/filter parts, LCD termination/RC cohorts, SYSBOOT damping cohorts and unused GPIO1V8 feature are retired. Original sixteen boot-strap resistors remain, with their loading still part of the input contract. The old GPIO 3.3 V feed remains an explicitly unresolved retained interface; source headroom and AM3354 sequencing must be reviewed before changing its rail. No shunt removal is silently subtracted from the existing 250 mA bank stress model.

The TLV758 cluster input is CM4_3V3 and output ADV_1V8_RAW. Its exact reviewed fragment is preserved with SHA `4b2b3d50…41751`; source-net identities are joined to global GND/CM4 rails rather than left as duplicate logical islands. The local FB source-net record receives an empty member-source-group array for current schema compatibility; electrical geometry is unchanged. This merge does not establish carrier IR-drop, far-end voltage, thermal coupling, effective output capacitance or transient qualification. The earlier TPS regulator schematic is superseded for this current native increment.

Reconstruct the current native using the existing digest-checked delta tool (BASE_GZ is the recovered exact 957df native gzip):

```sh
python3 handoff/hdmi-55x40/compact-circuit-delta.py apply BASE_GZ \
 handoff/hdmi-55x40/adv7513-candidate/native-increment/candidate.delta.json.gz candidate.circuit.json.gz
```

For editable regeneration, run `stage-native-floorplan.py` on the exact native into a new directory, then `route-clear-ground.py` into another directory, then `merge-native-power.py` using the preserved fragment and placed-pad file. The latter tools accept `--base-native` for the exact original file. All three create new outputs and keep the base immutable. `audit-native-floorplan.py` and `check-new-native-records.mjs` are reproducible checks; the latter takes the installed circuit-json module path explicitly.

Hardware PG/brownout interlock and control/DDC/HPD power-off protection remain under design. No software GPIO enable qualifies these cases. Keep the BSP's diagnostic output disabled. Supply integration, placement of remaining parts, signal/power routing and repair of the measured findings are continuing work. Manufacturing hold remains.
