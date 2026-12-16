#!/usr/bin/env python3
"""Independent finite operator-only readback using the installed VTK reader, no solver."""
import vtk,hashlib,json,sys
from pathlib import Path
from vtk.util.numpy_support import vtk_to_numpy
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(path):
 r=vtk.vtkXMLRectilinearGridReader();r.SetFileName(str(path));r.Update();g=r.GetOutput();assert g.GetNumberOfPoints()>0
 out={'extent':list(g.GetExtent()),'dimensions':list(g.GetDimensions()),'points':g.GetNumberOfPoints(),'arrays':{}}
 pd=g.GetPointData();assert pd.GetNumberOfArrays()==5
 assert {pd.GetArrayName(i)for i in range(5)}=={'exc_volt','vv','vi','iv','ii'}
 for name in ['exc_volt','vv','vi','iv','ii']:
  a=vtk_to_numpy(pd.GetArray(name));assert a.dtype.name=='float32' and a.shape==(g.GetNumberOfPoints(),3);b=a.tobytes();out['arrays'][name]={'type':a.dtype.name,'shape':list(a.shape),'bytes':len(b),'sha256':sha(b)}
 out['coordinates']={}
 for name,f in [('x',g.GetXCoordinates),('y',g.GetYCoordinates),('z',g.GetZCoordinates)]:
  a=vtk_to_numpy(f());assert a.dtype.name=='float64';out['coordinates'][name]={'type':a.dtype.name,'shape':list(a.shape),'sha256':sha(a.tobytes())}
 return out
p,q=map(Path,sys.argv[1:3]);a=read(p);b=read(q);assert a==b
print(json.dumps({'passed':True,'scope':'Every decoded native Float32 operator-array byte and Float64 coordinate byte; no EM/field result claim.','vtkVersion':vtk.vtkVersion.GetVTKVersion(),'files':{str(x):sha(x.read_bytes())for x in [p,q]},'allDecodedOperatorAndCoordinateBytesEqual':True,'operator':a},indent=2))
