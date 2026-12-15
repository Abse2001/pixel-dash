"""Independent plotted-CAM primitive unions; no native pad helper is imported."""
import math,hashlib
from pathlib import Path
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import rotate
from shapely.ops import unary_union
IMPLEMENTATION_SHA256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
def polygon(o):
    if type(o).__name__=='Region':
        if any(v is not None for v in o.arc_centers):raise ValueError('Unexpected region arcs')
        return Polygon(o.outline)
    parts=[]
    for q in o.to_primitives():
        if not q.polarity_dark:raise ValueError('Unexpected clear primitive')
        kind=type(q).__name__
        if kind=='Circle':parts.append(Point(q.x,q.y).buffer(q.r,quad_segs=256))
        elif kind=='Line':parts.append(LineString([(q.x1,q.y1),(q.x2,q.y2)]).buffer(q.width/2,quad_segs=256))
        elif kind=='Rectangle':parts.append(rotate(box(q.x-q.w/2,q.y-q.h/2,q.x+q.w/2,q.y+q.h/2),q.rotation*180/math.pi,origin=(q.x,q.y)))
        elif kind=='ArcPoly':
            if any(v is not None for v in q.arc_centers):raise ValueError('Unexpected macro arcs')
            parts.append(Polygon(q.outline))
        else:raise ValueError('Unsupported actual primitive '+kind)
    return unary_union(parts)
