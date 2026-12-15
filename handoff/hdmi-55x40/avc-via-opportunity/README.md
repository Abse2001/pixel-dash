# AVC83 placement and via opportunities — held diagnostic inputs

This is a finite, read-only search on exact native v45 and its incomplete v46
TOP translator projection. No source, native layout, via, trace, plane, protected
reference or guard was edited. These results do not promote v46 over the stable
candidate, establish routing or return paths, or authorize manufacture.

The v45 native SHA-256 is
`9f4cbaf9c92c8c3ee85f7e16fa26d9869d01c21a3f542b0f31513f80625af1a7`;
v46 is
`2313b69d38fb1d6b4c27abb1f7e63547a96b0afcb4192247eb0d480312783788`.
Both are gzipped inputs, authenticated after decompression. The radius-aware
geometry helper is pinned to
`ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c`.
The optional body catalogue is the frozen r3 input, SHA
`24ef27ed4afacd580464f7a8e7dc16d62ea08fdc31bef3f78fc79703b0f8b39e`.
The scripts assert unchanged non-translator source/trace/via/pour rows before
searching. Actual ball coordinates and IDs are used; no guessed pin map.

## Result and limits

The original horizontal TOP90 centre(-16,-15.5) conflicts with five retained
holes. Fine centre(-15.95,-15.45) clears m_via_826 without moving it, leaving
four. `four-fine-result.json` records every fixed-metal-clear, pour-rework site
in a ±1.6mm axis window at .05mm steps. Every pose retains all other original
holes. `select-joint-four.py` additionally checks every selected new pair:

| Via | Proposed centre, native mm | Foreign pours requiring antipads |
| --- | --- | --- |
| m_via_813, GND | (-13.325,-18.4999) | VDDS_DDR m_pour_2930 |
| m_via_817, GND | (-18.55,-12.75) | VDDS_DDR m_pour_2930 |
| m_via_935, GND | (-19.85,-16.05) | VDDS_DDR m_pour_2930 |
| m_via_870, SYSBOOT5 | (-13.75,-18.45) | VDDS_DDR m_pour_2930; GND m_pour_2968/m_pour_2986 |

The nearest pair,813/870, has .177919mm land-to-land and .277919mm
hole-wall clearance. All candidates individually pass conservative .2mm
hole-to-all-SMT-pad, .2mm hole-to-foreign-Cu, .1mm land-to-foreign-Cu,
.2mm hole wall, .5mm projected DDR pad/track/via guard and .2mm board-edge
screens. Pours are explicitly reported as blockers requiring rework. There is
no fully copper-clear site in these finite searches. A candidate centre does
not prove the old attachments can be routed to it. Existing same-net contact
witnesses are intersections, not electrical extraction or return-path proof.

The vertical TOP0 opportunity at(-17.2,-13.2) would move only holes818/923,
but their old/new sites lie inside the historical protected DDR rectangle;
it is rejected. Its narrow pad/track/via guard result cannot override the full
protected windows. Northward horizontal searches also do not improve on four
holes. Known-r3-body/mount screens have explicit unknown bodies and do not
replace the current production gate. The final four-site opportunity requires
independent ROI/swept-envelope review, actual reconnecting routes, minimal
subtractive antipads outside every protected window, unchanged guards, full
native extraction, source/body/drill/CAM checks, and relevant SI qualification.

## Replay

Use Python3.12 with Shapely and NumPy. Supply the exact v45/v46 gzip paths,
the repository `source/pipeline/module` helper directory and, when needed,
`release-gate-v2-r4/inputs/catalogue-r3.json`. Every program has positional
arguments and records its own script/input hashes in its result:

```sh
python search.py V45_GZ V46_GZ HELPER_DIR result.json
python search-centers.py V45_GZ HELPER_DIR center-result.json
python search-centers-north.py V45_GZ HELPER_DIR R3_CATALOGUE north-center-result.json
python search-centers-vertical.py V45_GZ HELPER_DIR R3_CATALOGUE vertical-center-result.json
python search-two-vertical.py V45_GZ V46_GZ HELPER_DIR two-vertical-result.json
python probe-two-vertical.py V45_GZ V46_GZ HELPER_DIR probe-two-result.json
python search-four-fine-center.py V45_GZ V46_GZ HELPER_DIR four-fine-result.json
python select-joint-four.py four-fine-result.json joint-four-sites.json
```

`probe-two-result.json` preserves actual HDMI_HOTPLUG/SDA/SYSBOOT12
fixed-track blockers encountered by the rejected vertical trial. No site
deletes a via as an assumed orphan. The supplied search scripts are diagnostic
tools, not an export entry point or a release checker. Manufacturing HOLD.
