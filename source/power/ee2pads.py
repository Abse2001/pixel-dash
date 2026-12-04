# EasyEDA footprint (LCSC part) -> pad list in mm, part frame, y up. Usage: ee2pads.py ee.json out.json
import json, sys
d = json.load(open(sys.argv[1]))['result']['packageDetail']; ds = d['dataStr']; ox, oy = float(ds['head']['x']), float(ds['head']['y'])
U = 0.254
pads = []
for s in ds['shape']:
    if not s.startswith('PAD~'): continue
    f = s.split('~'); shape, x, y, w, h, num, rot = f[1], float(f[2]), float(f[3]), float(f[4]), float(f[5]), f[8], float(f[11] or 0)
    if rot % 180 == 90: w, h = h, w
    elif rot % 180 != 0: raise SystemExit(f"rotation {rot}")
    pads.append({"pin": "pin" + num, "x": round((x - ox) * U, 4), "y": round(-(y - oy) * U, 4), "w": round(w * U, 4), "h": round(h * U, 4), "shape": shape})
xs = [p['x'] for p in pads]; ys = [p['y'] for p in pads]
json.dump({"title": d['title'], "pads": pads}, open(sys.argv[2], 'w'), indent=1)
print(d['title'], len(pads), 'x', min(xs), max(xs), 'y', min(ys), max(ys), {p['shape'] for p in pads})
