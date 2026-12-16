#!/usr/bin/env python3
"""Read one completed VTR, validate exact expected operator structure and hash payloads."""
from pathlib import Path
import argparse,json,hashlib,math,re
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
capture=vtk.vtkStringOutputWindow();vtk.vtkOutputWindow.SetInstance(capture);events=[]
reader=vtk.vtkXMLRectilinearGridReader();reader.AddObserver(vtk.vtkCommand.ErrorEvent,lambda obj,event:events.append(event));reader.SetFileName(str(a.input));reader.Update();assert not events and not re.search(r'(?m)^(?:ERROR|Error):',capture.GetOutput()),'VTK emitted error';assert reader.GetErrorCode()==0,'VTK error code';g=reader.GetOutput();dims=list(g.GetDimensions());assert all(v>1 for v in dims),'Missing rectilinear dimensions';expected=math.prod(dims);pd=g.GetPointData();assert pd.GetNumberOfArrays()==5,'Expected exactly5vectors';want=['exc_volt','vv','vi','iv','ii'];assert {pd.GetArrayName(i)for i in range(5)}==set(want)
rows=[]
for n in want:
 v=pd.GetArray(n);arr=vtk_to_numpy(v);assert v.GetNumberOfComponents()==3 and v.GetNumberOfTuples()==expected and arr.dtype==np.dtype('float32')and arr.shape==(expected,3)and np.isfinite(arr).all();assert arr.flags.c_contiguous
 rows.append(dict(name=n,kind='vector',dtype=str(arr.dtype),shape=list(arr.shape),bytes=arr.nbytes,sha256=hashlib.sha256(memoryview(arr)).hexdigest()))
for k,v in enumerate([g.GetXCoordinates(),g.GetYCoordinates(),g.GetZCoordinates()]):
 arr=vtk_to_numpy(v);assert arr.dtype==np.dtype('float64')and arr.shape==(dims[k],)and np.isfinite(arr).all()and np.all(np.diff(arr)>0)
 rows.append(dict(name='XYZ'[k],kind='coordinate',dtype=str(arr.dtype),shape=list(arr.shape),bytes=arr.nbytes,sha256=hashlib.sha256(memoryview(arr)).hexdigest()))
result=dict(fileSha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),dimensions=dims,points=expected,arrays=rows,vtkVersion=vtk.vtkVersion.GetVTKVersion(),strictStructureFiniteAndMonotonicPassed=True,errorEvents=[],diagnosticOutputSha256=hashlib.sha256(capture.GetOutput().encode()).hexdigest(),scope='Completedoperatorpayload decode only, not fieldmarch/calibration/boardqualification',qualified=False)
a.output.write_text(json.dumps(result,indent=2)+'\n');print('PASS independent strict8-array payload decode')
