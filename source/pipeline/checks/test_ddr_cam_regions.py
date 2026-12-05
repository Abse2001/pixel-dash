"""CAM contour regressions: accept zero-area cut-ins and reject actual crossings."""
from shapely.geometry import Polygon
from ddr_cam import filled_region

plain = Polygon([(0, 0), (4, 0), (4, 4), (0, 4)])
spur = Polygon([(0, 0), (4, 0), (4, 4), (2, 4), (2, 5), (2, 4), (0, 4)])
assert filled_region(spur).equals(plain), 'Zero-width spur changed filled copper'
assert filled_region(plain).equals(plain)
crossing = Polygon([(0, 0), (2, 2), (0, 2), (2, 0)])
try:
    filled_region(crossing)
except ValueError:
    pass
else:
    raise AssertionError('Properly crossing Gerber contour was accepted')
print('PASS CAM zero-area contour normalization and crossing rejection')
