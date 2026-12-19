"""Native SMT copper primitives matching the converter's corner_radius field.

Clearance uses exact convex-core distance minus radii. Polygon consumers use an
inscribed arc approximation; they must not substitute an outer rectangular box
for a rounded pad when deciding electrical connectivity.
"""
import hashlib,math
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate

IMPLEMENTATION_SHA256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

def number(value,field):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError('Nonfinite/nonnumeric SMT '+field)
    return float(value)

def smtpad_core_radius(pad,offset=(0.,0.)):
    """Return convex core + round dilation radius, in mm, before polygonization."""
    x=number(pad['x'],'x')+number(offset[0],'offsetX');y=number(pad['y'],'y')+number(offset[1],'offsetY')
    shape=pad['shape']
    # The installed converter does not use rect_border_radius for SMT copper.
    # Reject a misleading nonzero alias rather than silently treating it as Cu.
    if 'rect_border_radius' in pad and number(pad['rect_border_radius'],'rect_border_radius')!=0:
        raise ValueError('SMT rect_border_radius is ignored by converter; use corner_radius')
    if shape=='circle':
        r=number(pad['radius'],'radius')
        if r<=0:raise ValueError('SMT circle radius must be positive')
        if number(pad.get('corner_radius',0),'corner_radius')!=0:raise ValueError('Circle corner_radius is not supported')
        return Point(x,y),r
    w=number(pad['width'],'width');h=number(pad['height'],'height')
    if min(w,h)<=0:raise ValueError('SMT dimensions must be positive')
    if shape in ('rect','rotated_rect'):
        r=number(pad.get('corner_radius',0),'corner_radius')
        if not 0<=r<=min(w,h)/2:raise ValueError('SMT corner_radius outside physical bounds')
        if shape=='rect' and number(pad.get('ccw_rotation',0),'ccw_rotation')!=0:raise ValueError('Unrotated rect carries ignored rotation')
        angle=number(pad.get('ccw_rotation',0),'ccw_rotation') if shape=='rotated_rect' else 0.
        cw,ch=w-2*r,h-2*r
        if cw==ch==0:core=Point(x,y)
        elif cw==0:core=LineString([(x,y-ch/2),(x,y+ch/2)])
        elif ch==0:core=LineString([(x-cw/2,y),(x+cw/2,y)])
        else:core=box(x-cw/2,y-ch/2,x+cw/2,y+ch/2)
    elif shape in ('pill','rotated_pill'):
        r=min(w,h)/2
        if not math.isclose(number(pad['radius'],'radius'),r,rel_tol=0,abs_tol=1e-9):raise ValueError('SMT pill must be a capsule')
        if number(pad.get('corner_radius',0),'corner_radius')!=0:raise ValueError('Pill corner_radius is not supported')
        d=abs(w-h)/2
        core=Point(x,y) if d==0 else LineString([(x-d,y),(x+d,y)]) if w>=h else LineString([(x,y-d),(x,y+d)])
        angle=number(pad.get('ccw_rotation',0),'ccw_rotation') if shape=='rotated_pill' else 0.
    else:raise ValueError('Unsupported native SMT shape: '+str(shape))
    return rotate(core,angle,origin=(x,y)) if angle else core,r

def smtpad_polygon(pad,offset=(0.,0.),quad_segs=32):
    core,r=smtpad_core_radius(pad,offset)
    if not isinstance(quad_segs,int) or isinstance(quad_segs,bool) or quad_segs<8:raise ValueError('At least eight arc segments per quadrant required')
    return core.buffer(r,quad_segs=quad_segs) if r else core

def arc_inward_error_mm(radius,quad_segs=32):
    return radius*(1-math.cos(math.pi/(4*quad_segs)))
