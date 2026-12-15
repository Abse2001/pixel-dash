#!/usr/bin/env python3
"""Synthetic control: coarse circle polygons can hide a real sub-rule clearance."""
import json,math
from shapely.geometry import Point
radius=.75;gap=.0899;angle=math.pi/128;spacing=2*radius+gap
x=Point(0,0);y=Point(spacing*math.cos(angle),spacing*math.sin(angle))
analytic=x.distance(y)-2*radius
faceted=x.buffer(radius,quad_segs=32).distance(y.buffer(radius,quad_segs=32))
assert analytic<.09 and faceted>.09
print(json.dumps(dict(control='Synthetic two-disc clearance below0.09mm',analyticGapMm=analytic,facetedGapMm=faceted,analyticRejects=True,coarsePolygonWouldPass=True,manufacturingApproval=False,scope=__doc__),indent=2))
