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
 // Actual geometry and connectivity entry points; no success receipt supplied by the caller.
 writeFileSync(join(out,'native-dfm.json'),run([python,join(dir,'audit-native-dfm.py'),m.native,dir,'--expected-native-sha256',sha]))
 const connectivity=join(out,'native-connectivity.json')
 run([python,join(dir,'check-rendered-connectivity.py')],{FEASIBILITY_CIRCUIT:m.native,EXACT_REPORT:connectivity})
 const q=JSON.parse(readFileSync(connectivity,'utf8'));if(!q.pass_||q.circuitSha256!==sha)throw Error('Native connectivity failed')
 // Mechanical lands/board are compared with a separately archived baseline, never candidate-derived plan-items.
 const baseline=JSON.parse(gunzipSync(readFileSync(resolve(dir,'../../../handoff/hdmi-55x40/layout-118.circuit.json.gz'))).toString())
 const project=(data:any[])=>{const names=new Map(data.filter(x=>x.type==='source_component').map(x=>[x.source_component_id,x.name]));const comps=new Set(data.filter(x=>x.type==='pcb_component'&&['J1','J2','U1','U_DDR'].includes(names.get(x.source_component_id) as string)).map(x=>x.pcb_component_id));return data.filter(x=>['pcb_board','pcb_hole'].includes(x.type)||(x.type==='pcb_smtpad'&&comps.has(x.pcb_component_id)))}
 if(JSON.stringify(project(cj))!==JSON.stringify(project(baseline)))throw Error('Independent board/mount/connector/processor/memory land freeze failed')
 // Use the same manufacturing TP/DNP filtering and copper order as the supported legacy exporter.
 run([process.execPath,join(dir,'export-native-artwork.mjs'),m.native,m.plan,m.voltage,join(out,'gerbers')])
 run(['zip','-j','-X','-q',join(out,'module-gerbers.zip'),...Array.from(new Bun.Glob('*').scanSync(join(out,'gerbers'))).map(x=>join(out,'gerbers',x))])
 const sources=new Map(cj.filter(x=>x.type==='source_component').map(x=>[x.source_component_id,x]));const recipes=new Map(plan.parts.map((x:any)=>[x.name,x]));const missing:string[]=[],bom:string[]=['Designator,Manufacturer Part,LCSC Part #'],cpl:string[]=['Designator,Mid X,Mid Y,Layer,Rotation']
 for(const pc of cj.filter(x=>x.type==='pcb_component')){const s:any=sources.get(pc.source_component_id),p:any=recipes.get(s.name)??{};const excluded=s.name.startsWith('TP_')||p.part==='TESTPOINT'||p.part==='DNP_C0402'||s.manufacturer_part_number==='DNP'||pc.do_not_place||(p.dnp&&!['R_GPIO_1V8','R_GPIO_3V3'].includes(s.name))||(s.name==='R_GPIO_1V8'&&m.voltage!=='1.8')||(s.name==='R_GPIO_3V3'&&m.voltage!=='3.3');if(excluded)continue
  const override=m.supplierMappings?.[s.manufacturer_part_number];if(override&&(!/^C\d+$/.test(override.lcsc)||!override.sourceUrl?.startsWith('https://www.lcsc.com/')))throw Error('Unreviewable supplier mapping')
  const code=s.supplier_part_numbers?.jlcpcb?.[0]??override?.lcsc??'';if(!s.manufacturer_part_number||!code)missing.push(s.name)
  const quote=(v:any)=>'"'+String(v??'').replaceAll('"','""')+'"';bom.push([s.name,s.manufacturer_part_number,code].map(quote).join(','));cpl.push([s.name,pc.center.x,pc.center.y,pc.layer,pc.rotation??0].map(quote).join(','))
 }
 writeFileSync(join(out,'bom.csv'),bom.join('\n')+'\n');writeFileSync(join(out,'cpl-native-orientation-review.csv'),cpl.join('\n')+'\n')
 writeFileSync(join(out,'assembly-option.json'),JSON.stringify({gpioVolts:m.voltage,populate:m.voltage==='1.8'?'R_GPIO_1V8':'R_GPIO_3V3',omit:m.voltage==='1.8'?'R_GPIO_3V3':'R_GPIO_1V8'},null,2))
 writeFileSync(join(out,'export-readiness.json'),JSON.stringify({nativeSha256:sha,missingSupplierRefs:missing,artworkGenerated:true,factoryFileReadiness:false,manufacturingApproval:false,remaining:['Independent final CAM audit of these generated files','Factory CPL orientation/zero-angle review',...(missing.length?['Resolve exact supplier codes']:[])],scope:'Actual native fabrication export; no electrical or order approval'},null,2))
 console.log('Native artwork exported; factory and physical gates remain explicitly open')
}
