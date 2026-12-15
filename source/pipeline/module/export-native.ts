/** Explicit native artwork export. File readiness is separate from physical/order approval. */
import {createHash} from 'node:crypto'
import {readFileSync,mkdirSync,writeFileSync,readdirSync,existsSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {gunzipSync} from 'node:zlib'
export async function exportNative(manifestPath:string){
 const m=JSON.parse(readFileSync(manifestPath,'utf8')),dir=import.meta.dir
 const raw=readFileSync(m.native),sha=createHash('sha256').update(raw).digest('hex')
 if(!/^[a-f0-9]{64}$/.test(m.nativeSha256)||sha!==m.nativeSha256)throw Error('Native digest mismatch')
 if(!['1.8','3.3'].includes(m.voltage))throw Error('Explicit voltage required')
 const cj=JSON.parse(raw.toString()),plan=JSON.parse(readFileSync(m.plan,'utf8'))
 if(createHash('sha256').update(readFileSync(m.plan)).digest('hex')!==createHash('sha256').update(readFileSync(join(dir,'plan.json'))).digest('hex'))throw Error('Export must use the staged checker plan')
 const out=resolve(m.output);if(existsSync(out)&&readdirSync(out).length)throw Error('Output must be empty');mkdirSync(out,{recursive:true})
 const run=(args:string[],env:any={})=>{const r=Bun.spawnSync(args,{env:{...process.env,...env}});if(r.exitCode!==0)throw Error(r.stdout.toString()+r.stderr.toString());return r.stdout.toString()}
 const python=process.env.PCB_PYTHON??'python3'
 const hash=(b:any)=>createHash('sha256').update(b).digest('hex')
 if(m.planSha256!==hash(readFileSync(m.plan)))throw Error('Explicit plan digest mismatch')
 console.log('Native export: source/physical completeness and registered land reviews')
 writeFileSync(join(out,'native-source-completeness.json'),run([python,join(dir,'check-native-source-completeness.py'),manifestPath,join(out,'native-source-completeness.json')]))
 console.log('Native export: all same-side reviewed body envelopes')
 writeFileSync(join(out,'native-all-bodies.json'),run([python,join(dir,'audit-native-all-bodies.py'),m.native,join(out,'native-all-bodies.json'),'--expected-native-sha256',sha]))
 console.log('Native export: actual DFM')
 // Actual geometry and connectivity entry points; no success receipt supplied by the caller.
 writeFileSync(join(out,'native-dfm.json'),run([python,join(dir,'audit-native-dfm.py'),m.native,dir,'--expected-native-sha256',sha]))
 console.log('Native export: actual drill policy')
 writeFileSync(join(out,'native-drills.json'),run([python,join(dir,'audit-native-drills.py'),m.native,'--expected-native-sha256',sha]))
 console.log('Native export: supplemental NPTH project screen')
 writeFileSync(join(out,'native-npth.json'),run([python,join(dir,'audit-npth-all-copper.py'),m.native,dir,'--expected-native-sha256',sha]))
 console.log('Native export: actual rendered connectivity')
 const connectivity=join(out,'native-connectivity.json')
 run([python,join(dir,'check-rendered-connectivity.py')],{FEASIBILITY_CIRCUIT:m.native,EXACT_REPORT:connectivity})
 const q=JSON.parse(readFileSync(connectivity,'utf8'));if(!q.pass_||q.circuitSha256!==sha)throw Error('Native connectivity failed')
 // Mechanical lands/board are compared with a separately archived baseline, never candidate-derived plan-items.
 const baselineRaw=gunzipSync(readFileSync(resolve(dir,'../../../handoff/hdmi-55x40/layout-118.circuit.json.gz')))
 if(hash(baselineRaw)!=='7a6b0ad2826a9003a0c292847b4cc77396616909fc3547a544e917f00fbb568b')throw Error('Independent mechanical baseline changed')
 const baseline=JSON.parse(baselineRaw.toString())
 const project=(data:any[])=>{const names=new Map(data.filter(x=>x.type==='source_component').map(x=>[x.source_component_id,x.name]));const comps=new Set(data.filter(x=>x.type==='pcb_component'&&['J1','J2','U1','U_DDR'].includes(names.get(x.source_component_id) as string)).map(x=>x.pcb_component_id));return data.filter(x=>['pcb_board','pcb_hole'].includes(x.type)||(x.type==='pcb_smtpad'&&comps.has(x.pcb_component_id)))}
 if(JSON.stringify(project(cj))!==JSON.stringify(project(baseline)))throw Error('Independent board/mount/connector/processor/memory land freeze failed')
 const baselineNames=new Map(baseline.filter((x:any)=>x.type==='source_component').map((x:any)=>[x.source_component_id,x.name]));const changed=new Set(m.reviewedLandChanges??[])
 if(['J1','J2','U1','U_DDR'].some(x=>changed.has(x)))throw Error('Protected mechanical refs cannot be exempted')
 const baselinePads=baseline.filter((x:any)=>x.type==='pcb_smtpad'&&!changed.has(baselineNames.get(baseline.find((c:any)=>c.type==='pcb_component'&&c.pcb_component_id===x.pcb_component_id)?.source_component_id) as string))
 const byId=new Map(cj.map((x:any)=>[x[x.type+'_id'],x]))
 for(const pad of baselinePads)if(JSON.stringify(byId.get(pad.pcb_smtpad_id))!==JSON.stringify(pad))throw Error('Independent retained land changed: '+pad.pcb_smtpad_id)
 const sourceReview=JSON.parse(readFileSync(join(out,'native-source-completeness.json'),'utf8')).reviewContract
 writeFileSync(join(out,'protected-lands.json'),JSON.stringify({nativeSha256:sha,baselineSha256:hash(baselineRaw),retainedPads:baselinePads.length,reviewedLandChanges:[...changed],reviewRecordSha256:sourceReview.recordSha256,reviewRegistrySha256:sourceReview.registrySha256,passed:true}))
 console.log('Native export: reported courtyard/body review')
 run([python,join(dir,'audit-native-body.py'),m.native,m.plan,join(dir,'check-courtyard-exceptions.py'),join(out,'native-body.json')])
 console.log('Native export: Gerber conversion')
 // Use the same manufacturing TP/DNP filtering and copper order as the supported legacy exporter.
 run([process.env.GERBER_JS_RUNTIME??'node',join(dir,'export-native-artwork.mjs'),m.native,m.plan,m.voltage,join(out,'gerbers')])
 run(['zip','-j','-X','-q',join(out,'module-gerbers.zip'),...Array.from(new Bun.Glob('*').scanSync(join(out,'gerbers'))).map(x=>join(out,'gerbers',x))])
 writeFileSync(join(out,'assembly-option.json'),JSON.stringify({gpioVolts:m.voltage,populate:m.voltage==='1.8'?'R_GPIO_1V8':'R_GPIO_3V3',omit:m.voltage==='1.8'?'R_GPIO_3V3':'R_GPIO_1V8'}))
 console.log('Native export: actual independent CAM audit')
 const adapter=resolve(dir,'../../../handoff/hdmi-55x40/exact-recovery/tools/audit-cam-lr.py')
 run([python,adapter,dir],{FAB_OUT:out,CAM_CIRCUIT:m.native,CAM_PLAN:m.plan,CAM_EXPECTED_PLAN_SHA256:m.planSha256,CAM_EXPECTED_CIRCUIT_SHA256:sha,CAM_ADAPTER_SHA256:hash(readFileSync(adapter))})
 console.log('Native export: approved connector stencil source and actual CAM area')
 const pasteHelper=resolve(dir,'../checks/ddr_cam.py')
 run([python,join(dir,'audit-connector-paste.py'),'--native',m.native,'--expected-native-sha256',sha,'--archive',join(out,'module-gerbers.zip'),'--cam-helper',pasteHelper,'--expected-helper-sha256',hash(readFileSync(pasteHelper)),'--output',join(out,'native-connector-paste.json')])
 console.log('Native export: engineering assembly and exact-MPN source proposals')
 run([python,join(dir,'export-native-assembly.py'),manifestPath])
 const sourcing=JSON.parse(readFileSync(join(out,'assembly-sourcing-review.json'),'utf8'));const missing=sourcing.missingExactSourceRefs
 const packageEnvelopeConditions=JSON.parse(readFileSync(join(out,'native-all-bodies.json'),'utf8')).conditionalPackageEnvelopeContracts
 if(!Array.isArray(packageEnvelopeConditions))throw new Error('Missing conditional package-envelope provenance')
 writeFileSync(join(out,'assembly-option.json'),JSON.stringify({gpioVolts:m.voltage,populate:m.voltage==='1.8'?'R_GPIO_1V8':'R_GPIO_3V3',omit:m.voltage==='1.8'?'R_GPIO_3V3':'R_GPIO_1V8'},null,2))
 writeFileSync(join(out,'export-readiness.json'),JSON.stringify({nativeSha256:sha,missingExactSourceRefs:missing,artworkGenerated:true,factoryFileReadiness:false,manufacturingApproval:false,conditionalPackageEnvelopeContracts:packageEnvelopeConditions,remaining:[...(packageEnvelopeConditions.length?['Incoming inspection of controlled package-occupied envelope limits']:[]),'Factory CPL orientation/zero-angle review',...(missing.length?['Resolve exact source provenance or reviewed consignment proposal']:[])],scope:'Actual native fabrication export; no electrical or order approval'},null,2))
 run([python,join(dir,'check-native-fabrication-files.py'),manifestPath,dir])
 console.log('Native artwork exported; factory and physical gates remain explicitly open')
}
