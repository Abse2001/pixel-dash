import json
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon

import route
from model import CX, CY, ddr_keep_zone, p2b

layout_path, pours_path = map(Path, sys.argv[1:])
layout = json.loads(layout_path.read_text())
pours = json.loads(pours_path.read_text())
center = Point(-11.325, -17.225)
cut = center.buffer(.28, quad_segs=64)
assert any(
    item["kind"] == "via" and item["net"] == "HDMI0_CEC"
    and (item["x"], item["y"]) == (center.x, center.y)
    for item in layout["routed"]
)
assert cut.disjoint(ddr_keep_zone(route.edited_cache()["objs"]))
windows = json.loads(Path("../frozen-inputs/protected-secondary.json").read_text())["windows"]
for window in windows:
    if window["layer"] == "inner4":
        mask = Polygon([p2b(p["x"], p["y"]) for p in window["polygon"]])
        assert cut.disjoint(mask), window
for item in layout["fixed"] + layout["routed"]:
    if (item["kind"] == "trace" and item["layer"] == "inner3"
            and item["net"].startswith(("HDMI0_TX", "HDMI0_CLK_"))):
        assert cut.disjoint(LineString(item["pts"]).buffer(item["w"]/2 + .13))

def ring(points):
    return [(p["x"] - CX, p["y"] - CY) for p in points]

def output_ring(points):
    return [{"x": round(x + CX, 6), "y": round(y + CY, 6)} for x, y in list(points)[:-1]]

changed = 0
for pour in pours:
    if (pour["net"], pour["layer"]) != ("VDDS_RTC", "inner4"):
        continue
    original = Polygon(ring(pour["outer"]), [ring(h) for h in pour["holes"]])
    if original.disjoint(cut):
        continue
    replacement = original.difference(cut)
    assert replacement.geom_type == "Polygon" and replacement.is_valid
    assert 0 < original.area - replacement.area < .05
    print("VDDS_RTC copper removed (mm²)", round(original.area - replacement.area, 6))
    pour.update(
        area=replacement.area,
        outer=output_ring(replacement.exterior.coords),
        holes=[output_ring(h.coords) for h in replacement.interiors],
    )
    changed += 1
assert changed == 1
pours_path.write_text(json.dumps(pours) + "\n")
