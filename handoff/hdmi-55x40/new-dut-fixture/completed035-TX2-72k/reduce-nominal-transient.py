import pathlib,json,hashlib,re,io,numpy as np
p=pathlib.Path('/workspace/hdmi-ms-dut035-TX2-nominal72k-t3');r=json.loads((p/'run.json').read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest()
for n,h in r['filesSha256'].items():assert sha((p/n).read_bytes())==h,n
log=(p/'solver.log').read_text();dt=float(re.search(r'FDTD timestep is:\s*([\deE+.-]+)',log)[1]);steps=int(re.search(r'Time for (\d+) iterations',log)[1]);db=float(re.findall(r'Energy:.*?\(-\s*([\d.]+)dB\)',log)[-1]);et=np.loadtxt(p/'et',comments='%');traces={n:np.loadtxt(p/n,comments='%') for n in ['source_ut','source_it','receiver_ut','receiver_it']};lo=max(v[0,0] for v in traces.values());hi=min(v[-1,0] for v in traces.values());assert all(np.isfinite(v).all() and np.all(np.diff(v[:,0])>0) for v in traces.values())
def cut(a,start,end):
 t=np.r_[start,a[(a[:,0]>start)&(a[:,0]<end),0],end];return t,np.interp(t,a[:,0],a[:,1])
def ft(a,f,end):
 t,v=cut(a,lo,end);return np.trapezoid(v*np.exp(-2j*np.pi*f*t),t)
ports={}
for port in ['source','receiver']:
 v=traces[port+'_ut'];h=traces[port+'_it'];t,V=cut(v,lo,hi);H=np.interp(t,h[:,0],h[:,1]);power=V*V/100;total=np.trapezoid(power,t);mask=t>=lo+.8*(hi-lo);late=np.trapezoid(power[mask],t[mask]);current=-H if port=='source' else H
 ports[port]={'capturedPeakAbsVoltage':float(max(abs(V))),'peakTimeSeconds':float(t[np.argmax(abs(V))]),'endVoltageOverPeak':float(abs(V[-1])/max(abs(V))),'last20PctDissipationProxyFraction':float(late/total),'signedWorkProxyJ':float(np.trapezoid(V*current,t)),'resistorDissipationProxyJ':float(total),'loadHVsVOver100RmsDiagnostic':float(np.linalg.norm(H-V/100)/np.linalg.norm(V/100)) if port=='receiver' else None}
rows=[]
for f in [74.25e6,371.25e6,.7425e9,1.485e9,2.97e9,4e9,5e9,8e9,10e9]:
 windows=[]
 for frac in [.8,.9,1.]:
  end=lo+frac*(hi-lo);Vs=ft(traces['source_ut'],f,end);Is=-ft(traces['source_it'],f,end);Vr=ft(traces['receiver_ut'],f,end);Ir=-ft(traces['receiver_it'],f,end);a=(Vs+100*Is)/20;b=(Vs-100*Is)/20;ar=(Vr+100*Ir)/20;br=(Vr-100*Ir)/20
  windows.append({'windowFraction':frac,'loadedReflectedRatioRealImag':[float((b/a).real),float((b/a).imag)],'loadedReceivedRatioRealImag':[float((br/a).real),float((br/a).imag)],'unexcitedReceiverIncidentOverOutgoing':float(abs(ar/br)),'sourceVoltageIntegralAbsVs':float(abs(Vs))})
 full=complex(*windows[-1]['loadedReceivedRatioRealImag']);prefix=complex(*windows[1]['loadedReceivedRatioRealImag']);rows.append({'frequencyHz':f,'windows':windows,'receivedLoadedRatio90ToFullRelativeComplexDifference':float(abs(prefix-full)/abs(full))})
result={'actualRunNativeSha256':r['nativeSha256'],'finalAssemblyNativeSha256':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','finalAssemblyModeledPhysicsIdentityProof':'/workspace/hdmi-ms-final-rebind/modeled-physics-identity.json','inputDeckSha256':r['pilotDeckSha256'],'scope':'COMPLETED isolatedTX2/croppedbareCu nominal diagnostic. Neighborsnotterminated, no loss/actualdriver/receiver/cable model; AIRcalnotapplied, no completeSparameters/qualification.','nativeSteps':steps,'nativeDtSecondsPrintedPrecision':dt,'nativeHorizonSecondsApprox':steps*dt,'terminalCommonWindowSeconds':[lo,hi],'fullPlannedStepCapReached':steps==72000,'fullSourceWaveformIncluded':bool(hi>=et[-1,0]),'lastReportedGlobalEnergyResidualDb':-db,'historicalPilotAcceptedResidualDb':-44.76,'globalEnergyIsNotHDMILoss':True,'ports':ports,'frequencyDiagnostics':rows,'electricalQualified':False,'remaining':['loadedCOMMONall4ports/source+receiver/return/CM controls','longerwindow/mesh/boundaryconvergence ifportmetricsunstable','material/copper/receiver/cable/driverbounds','allotherlanes+clock']};(p/'reduction.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='frequencyDiagnostics'},indent=2))
