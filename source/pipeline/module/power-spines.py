"""Reserve continuous copper paths through the original power planes.

Skeletons retain plane connectivity; each original via is connected to the skeleton
through its own copper. Reserved widths are clipped to the original plane, so an
existing narrow neck is preserved in full. Final native and DC checks remain required.
"""
import numpy as np
import shapely
from shapely.geometry import Point
from scipy.ndimage import distance_transform_edt,label
from skimage.morphology import skeletonize
from skimage.graph import MCP_Geometric

def reserve(shapes,vias,layers,X,Y,pitch,edge):
 result={}
 for (ly,net),g in shapes.items():
  if ly not in layers:continue
  own=shapely.contains_xy(g,X,Y)
  if not own.any():continue
  skeleton=skeletonize(own)
  # MCP follows copper around holes rather than taking a straight line across voids.
  mcp=MCP_Geometric(np.where(own,1.,np.inf))
  costs,_=mcp.find_costs(np.argwhere(skeleton))
  for v in vias:
   if v['net']!=net:continue
   j=int((v['y']-edge['y0'])/pitch);i=int((v['x']-edge['x0'])/pitch)
   if not(0<=j<own.shape[0] and 0<=i<own.shape[1]):continue
   if not own[j,i]:
    # Annulus-only contacts may have their centre outside the pour.
    r=max(1,round(v['d']/2/pitch));js,is_=np.mgrid[max(0,j-r):min(own.shape[0],j+r+1),max(0,i-r):min(own.shape[1],i+r+1)]
    hit=own[js,is_] & ((X[js,is_]-v['x'])**2+(Y[js,is_]-v['y'])**2<(v['d']/2)**2)
    if not hit.any():continue
    pts=np.column_stack((js[hit],is_[hit]));j,i=pts[np.argmin(costs[js[hit],is_[hit]])]
   if np.isfinite(costs[j,i]):
    for a,b in mcp.traceback((int(j),int(i))):skeleton[a,b]=True
  width=1.0 if net in ('VIN_5V','VSYS','VDD_MPU') else .6 if net in ('VDD_CORE','VDDS_DDR') else .4
  keep=(distance_transform_edt(~skeleton)*pitch<=width/2)&own
  # Verify every connected source polygon retains a connected reserved path.
  old,n=label(own);new,_=label(keep)
  for k in range(1,n+1):
   ids=np.unique(new[(old==k)&keep]);ids=ids[ids!=0]
   if len(ids)>1:
    keep[old==k]=True
    print('preserving full narrow power component',net,ly,k,flush=True)
  result[(ly,net)]=keep
  print('reserved power copper',ly,net,'width',width,flush=True)
 return result
