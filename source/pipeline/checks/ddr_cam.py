"""Reconstruct finished copper from the manufacturing archive, preserving artwork polarity."""
from itertools import groupby
from zipfile import ZipFile

from gerbonara import GerberFile
from gerbonara.graphic_primitives import Circle, Line
from gerbonara.utils import MM
from shapely.geometry import GeometryCollection, LineString, Point, Polygon
from shapely.ops import unary_union
from shapely import STRtree, make_valid

NORMALIZED_REGIONS = []

def filled_region(shape):
    """Interpret zero-width cut-ins/self-touches without changing filled area.

    A proper crossing or a change in filled area remains an error. Zero-area
    line remnants are contour representation, not finite-width copper.
    """
    if shape.is_valid:
        return shape
    ring = list(shape.exterior.coords)
    edges = [LineString([a, b]) for a, b in zip(ring, ring[1:]) if a != b]
    if edges:
        crossing = STRtree(edges).query(edges, predicate="crosses")
        if crossing.shape[1]:
            raise ValueError("Gerber region has a proper contour crossing")
    valid = make_valid(shape)
    def polygons(g):
        if g.geom_type == "Polygon":
            return [g]
        return [p for child in getattr(g, "geoms", []) for p in polygons(child)]
    filled = unary_union(polygons(valid))
    if abs(filled.area - shape.area) > max(1e-10, abs(shape.area) * 1e-12):
        raise ValueError("Gerber region normalization would change filled area")
    return filled


def artwork(archive, member):
    with ZipFile(archive) as files:
        gerber = GerberFile.from_string(files.read(member).decode())
    image = GeometryCollection()
    primitives = (primitive for obj in gerber.objects for primitive in obj.to_primitives(unit=MM))
    for dark, group in groupby(primitives, lambda primitive: primitive.polarity_dark):
        shapes = []
        for primitive in group:
            if isinstance(primitive, Circle):
                shape = Point(primitive.x, primitive.y).buffer(primitive.r, quad_segs=96)
            elif isinstance(primitive, Line):
                shape = LineString([(primitive.x1, primitive.y1), (primitive.x2, primitive.y2)]).buffer(
                    primitive.width / 2, quad_segs=96)
            else:
                polygon = primitive.to_arc_poly()
                outline = polygon.approximate_arcs(max_error=0.000005).outline if any(polygon.arc_centers) else polygon.outline
                shape = Polygon(outline)
            if not shape.is_valid:
                before = shape.area
                shape = filled_region(shape)
                NORMALIZED_REGIONS.append(dict(member=member, areaBeforeMm2=before, areaAfterMm2=shape.area))
            shapes.append(shape)
        mask = unary_union(shapes)
        image = image.union(mask) if dark else image.difference(mask)
    return image


def reference(archive, member, seed):
    image = artwork(archive, member)
    pieces = image.geoms if image.geom_type == "MultiPolygon" else [image]
    matches = [piece for piece in pieces if piece.covers(seed)]
    if len(matches) != 1:
        raise ValueError(f"{member} lacks a unique connected reference at ({seed.x:.5f}, {seed.y:.5f}) mm")
    return matches[0]
