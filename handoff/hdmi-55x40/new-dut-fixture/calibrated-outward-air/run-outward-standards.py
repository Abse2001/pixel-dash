import pathlib,subprocess,os,resource,shutil,sys,json
p=pathlib.Path(__file__).parent;reader=(p/'read-outward-pec-network.py').read_text().replace("p=pathlib.Path('/workspace/hdmi-ms-dut-fixture/source-air100-outward-operator')","p=pathlib.Path(sys.argv[1])");(p/'read-pec-network-generic.py').write_text('import sys\n'+reader);done=[]
for R in [25,400,200]:
 case=p/('source-air'+str(R)+'-outward');op=p/(case.name+'-operator');assert not op.exists() and shutil.disk_usage(p).free>2**31;op.mkdir();(op/'deck.xml').write_bytes((case/'deck.xml').read_bytes())
 with (op/'solver.log').open('wb') as f:
  q=subprocess.run(['/workspace/hdmi-ms-em-runtime/root/usr/bin/openEMS','deck.xml','--no-simulation','--debug-operator','--disable-dumps','--engine=multithreaded','--numThreads=1'],cwd=op,env=dict(os.environ,LD_LIBRARY_PATH='/workspace/hdmi-ms-em-runtime/root/usr/lib/x86_64-linux-gnu',OMP_NUM_THREADS='1'),stdout=f,stderr=subprocess.STDOUT,timeout=30,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8*2**20,8*2**20)))
 assert q.returncode in [0,1];subprocess.run([sys.executable,str(p/'read-pec-network-generic.py'),str(op)],check=True,stdout=subprocess.DEVNULL);proof=json.loads((op/'pec-network-readback.json').read_bytes())
 for v in proof['reports']:assert abs(v['equivalentOhmIncludingAllNativePECEdgeUnions']/v['xmlRohm']-1)<1e-6 and v['resistorEdgesBypassedByNativePECPaths']==0
 with (p/(case.name+'.stdout.json')).open('w') as log:subprocess.run(['python3',str(p/'run-small120.py'),str(case)],check=True,stdout=log)
 done.append({'Rohm':R,'operatorProofPassed':True,'runReceipt':str(case/'run.json')});(p/'outward-standards-progress.json').write_text(json.dumps(done,indent=2)+'\n')
