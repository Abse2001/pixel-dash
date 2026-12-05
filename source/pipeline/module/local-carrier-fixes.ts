// Add only carrier circuitry to the saved plan; existing placement/routing is retained.
import { patchGpio } from "./gpio-domain-patch"
import { B, plan, routes, pours, E } from "./layout-model"
import { FP, PARTS, padsOf } from "./layout-parts"
import { disc, rect, gap, seg } from "./geom"
import { guardedWrite } from "./assert-ddr-freeze"
const dir = import.meta.dir
const secondary = await Bun.file(dir+"/frozen-inputs/protected-secondary.json").json()
const referenceWindowNear=(w:any,x:number,y:number,m:number)=>{
  const b=w.box;if(x<b[0]-m-.03||x>b[2]+m+.03||y<b[1]-m-.03||y>b[3]+m+.03)return false
  return gap(disc(x,y,0),seg(w.a,w.b,0))<=w.radius/Math.cos(Math.PI/16)+m
}
const referenceNear=(x:number,y:number,m:number)=>secondary.windows.some((w:any)=>referenceWindowNear(w,x,y,m))
const precision: any = { R_CM4_3V3_FB1: "R1K15_0P1_0402", R_CM4_3V3_FB2: "R255_0P1_0402", R_CM4_1V8_FB1: "R2K_0P1_0402", R_CM4_1V8_FB2: "R1K_0P1_0402" }
for (const p of plan.parts) if (precision[p.name]) p.part = precision[p.name]
const reclassifiedVias: any[] = []
const oldSdPull = plan.parts.find((p:any)=>p.name==="R_PU_SD_PWR_ON")
const oldSdVias=plan.vias.filter((v:any)=>v.name.startsWith("V_R_PU_SD_PWR_ON_"))
plan.parts=plan.parts.filter((p:any)=>p.name!=="R_PU_SD_PWR_ON")
plan.vias=plan.vias.filter((v:any)=>!v.name.startsWith("V_R_PU_SD_PWR_ON_"))
for(const it of B.items) if(it.ref?.startsWith("R_PU_SD_PWR_ON.") || it.kind==="via"&&oldSdVias.some((v:any)=>Math.hypot(it.pts[0].x-v.x,it.pts[0].y-v.y)<1e-6))it.layers=[]
const baseParts = JSON.parse(JSON.stringify(plan.parts)), additions: any[] = [], innerLinks: any[] = []
const bodies: any[] = baseParts.map((p: any) => ({ ref: p.name, layer: p.layer, shape: rect(p.x, p.y, ...FP[PARTS[p.part].fp].body as [number, number], p.rot) }))
for(const [i,h] of plan.holes.entries()) for(const layer of ["top","bottom"]) bodies.push({ref:"MOUNT_"+i,layer,shape:disc(h.x,h.y,2.5)})
bodies.push({ ref: "U1", layer: "top", shape: rect(-44.8, 15.15, 15.3, 15.3) }, { ref: "U_DDR", layer: "top", shape: rect(-70, 15.15, 14.3, 9.3) })
const forbidden = (x: number, y: number, r = 0) => x <= -45.9501 + r && y >= 5.85 - r && y <= 31.4 + r
const insideRing = (x: number, y: number, ring: any[]) => {
  let yes = false
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[i], b = ring[j]
    if ((a.y > y) !== (b.y > y) && x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x) yes = !yes
  }
  return yes
}
const inCopper = (p: any, x: number, y: number) => insideRing(x, y, p.outer) && !p.holes.some((r: any[]) => insideRing(x, y, r))
const powerNets = new Set(["VIN_5V", "VSYS", "VDD_3V3", "VDD_1V8", "VDD_CORE", "VDD_MPU", "VDDS_DDR", "CM4_3V3", "CM4_1V8"])
const feedGrid = await Bun.file(dir + "/frozen-inputs/feed-grid.json").json()
const masks: any = Object.fromEntries(Object.entries(feedGrid.masks).map(([n, b]: any) => [n, Buffer.from(b, "base64")]))
function preservesFeeds(x: number, y: number, net: string) {
  const i = Math.round((x - feedGrid.edge.x0) / feedGrid.pitch), j = Math.round((y - feedGrid.edge.y0) / feedGrid.pitch), k = j * feedGrid.nx + i
  return !Object.entries(masks).some(([n, bits]: any) => n !== net && bits[k >> 3] & (1 << (7 - (k & 7))))
}
const ground = Buffer.from(feedGrid.ground,"base64")
const viaOK = (x: number, y: number, net: string, preserve = true, allowGroundStub = false) => {
  for(const [ref,b] of Object.entries(plan.ball) as any) if(ref.startsWith("U1.")) {const d=Math.hypot(x-b.x,y-b.y);if(d>.02 && d<.45-1e-7) return false}
  if(referenceNear(x,y,.275))return false
  if(plan.holes.some((h:any)=>Math.hypot(x-h.x,y-h.y)<h.d/2+.65)) return false
  if (forbidden(x, y, .3) || x < E.x0 + .5 || x > E.x1 - .5 || y < E.y0 + .5 || y > E.y1 - .5) return false
  if(net === "GND" && !allowGroundStub) { const k=Math.round((y-feedGrid.edge.y0)/feedGrid.pitch)*feedGrid.nx + Math.round((x-feedGrid.edge.x0)/feedGrid.pitch); if(!(ground[k>>3] & (1<<(7-(k&7))))) return false }
  if (preserve && !preservesFeeds(x, y, net)) return false
  if (B.hits(disc(x, y, .15), ["top", "bottom"], net, .1).length) return false
  return !B.near(disc(x, y, .4), .1).some((it: any) => it.kind === "via" && Math.hypot(it.pts[0].x - x, it.pts[0].y - y) < .4 - 1e-7)
}
function addVia(x: number, y: number, net: string, name: string) {
  const v = { x, y, net, name, d: .3, hole: .1 }; plan.vias.push(v); additions.push(v)
  B.add({ ...disc(x, y, .15), layers: ["top", "bottom"], net, kind: "via", ref: name }); return v
}
const originalPartNames=new Set(plan.parts.map((p:any)=>p.name))
function partBounds(p:any){const f=FP[PARTS[p.part].fp],r=rect(p.x,p.y,...f.body as [number,number],p.rot),ps=[...r.pts,...padsOf(p).flatMap(q=>q.shape.pts)];return [Math.min(...ps.map(p=>p.x)),Math.min(...ps.map(p=>p.y)),Math.max(...ps.map(p=>p.x)),Math.max(...ps.map(p=>p.y))]}
const outsideLock=(b:number[])=>b[2]<-80.05||b[0]>-44.9501||b[3]<4.85||b[1]>32.4
function thermalSites(p: any) {const c=Math.cos(p.rot*Math.PI/180),s=Math.sin(p.rot*Math.PI/180);return p.part==="LDO_GPIO_1V8" ? [-.25,.25].flatMap(dx=>[-.5,.5].map(dy=>({x:p.x+dx*c-dy*s,y:p.y+dx*s+dy*c}))) : []}
function place(name: string, part: string, near: { x: number; y: number }, nets: any, limit = 5) {
  if (plan.parts.some((p: any) => p.name === name)) throw Error(`Already added ${name}; use the saved result instead of reapplying the patch`)
  const cs: any[] = []
  const step=["LDO_GPIO_1V8","NFET_DMN2053UW","R1_0805","BUF_LVC1G07","INV_LVC1G04","R10K_0402","BUF_LVC1G07_DCK","INV_LVC1G04_DCK","C100N_0402","C1U_0402"].includes(part) ? .1 : .3, steps=Math.floor(limit/step)
  for (let ix=-steps;ix<=steps;ix++) for(let iy=-steps;iy<=steps;iy++) for(const rot of [0,90,180,270]) {
    const dx=ix*step,dy=iy*step
    const p = { name, part, x: +(near.x + dx).toFixed(4), y: +(near.y + dy).toFixed(4), rot, layer: "top", nets }
    if (p.x < -76 || p.x > -24 || p.y < -1.5 || p.y > 35.5) continue
    const bounds=partBounds(p);if(!outsideLock(bounds) || bounds[0]<E.x0+.2 || bounds[1]<E.y0+.2 || bounds[2]>E.x1-.2 || bounds[3]>E.y1-.2)continue
    cs.push({ p, cost: Math.hypot(dx, dy) })
  }
  const rejects={body:0,pads:0,vias:0,thermal:0}
  cs.sort((a, b) => a.cost - b.cost)
  for (const { p } of cs) {
    const [w, h] = FP[PARTS[part].fp].body, shape = rect(p.x, p.y, w, h, p.rot)
    if (bodies.some((b) => b.layer === p.layer && gap(shape, b.shape) < (b.ref === "U1" ? 1 : .2))) {rejects.body++;continue}
    const allPads = padsOf(p), pads = allPads.filter((q) => nets[q.pin])
    if (allPads.some((q) => plan.holes.some((h:any)=>gap(q.shape,disc(h.x,h.y,2.5))<.2) || B.hits(q.shape,["top"],nets[q.pin]??"NC:"+name+"."+q.pin,.18).length)) {rejects.pads++;continue}
    // Keep the FET drills wholly inside their existing lands while escaping the bottom header pads.
    const viaSites=pads.map(q=>{
      const offsets=["NFET_DMN2053UW","R1_0805","BUF_LVC1G07","INV_LVC1G04","R10K_0402","BUF_LVC1G07_DCK","INV_LVC1G04_DCK","C100N_0402","C1U_0402"].includes(part)?[0,.075,-.075,.1,-.1,.2,-.2,.3,-.3,.35,-.35]:[0]
      for(const dx of offsets)for(const dy of offsets){
        const x=q.x+dx,y=q.y+dy
        if(["NFET_DMN2053UW","R1_0805","BUF_LVC1G07","INV_LVC1G04","R10K_0402","BUF_LVC1G07_DCK","INV_LVC1G04_DCK","C100N_0402","C1U_0402"].includes(part) && ![[-.150001,-.150001],[.150001,-.150001],[.150001,.150001],[-.150001,.150001]].every(([a,b])=>insideRing(x+a,y+b,q.shape.pts)))continue
        if(viaOK(x,y,nets[q.pin],!["LDO_GPIO_1V8","NFET_DMN2053UW","R1_0805"].includes(part),part==="NFET_DMN2053UW"))return {...q,x,y}
      }
      return null
    })
    if(viaSites.some(q=>!q)){rejects.vias++;continue}
    if(thermalSites(p).some(q=>!viaOK(q.x,q.y,"GND",false))){rejects.thermal++;continue}
    plan.parts.push(p); bodies.push({ ref: name, layer: "top", shape })
    for(const q of allPads) B.add({...q.shape,layers:["top"],net:nets[q.pin]??"NC:"+name+"."+q.pin,kind:"pad",ref:name+"."+q.pin})
    for (const q of viaSites as any[]) addVia(q.x,q.y,nets[q.pin],`V_${name}_${q.pin}`)
    for(const [i,q] of thermalSites(p).entries())addVia(q.x,q.y,"GND",`V_${name}_THERMAL_${i}`)
    console.log("placed", name, p.x, p.y, p.rot); return p
  }
  throw Error(`No legal location for ${name}: ${JSON.stringify(rejects)}`)
}
const besideReference=(p:any)=>referenceNear(p.x,p.y,.275)
const trappedReference=(p:any)=>{
  const ls=new Set(secondary.windows.filter((w:any)=>referenceWindowNear(w,p.x,p.y,.225)).map((w:any)=>w.layer))
  return ls.has("inner1")&&ls.has("inner4")
}
function routedControlTap(net:string,gs:any[],name:string){
  const step=.1,nx=Math.round((E.x1-E.x0)/step)+1,ny=Math.round((E.y1-E.y0)/step)+1,N=nx*ny
  const costs=new Float64Array(2*N).fill(Infinity),prev=new Int32Array(2*N).fill(-1),origins=new Map<number,any>(),heap:[number,number][]=[]
  const point=(id:number)=>({x:E.x0+(id%N%nx)*step,y:E.y0+Math.floor(id%N/nx)*step}),layer=(id:number)=>id>=N?"bottom":"top"
  const push=(d:number,id:number)=>{let k=heap.length;heap.push([d,id]);while(k){const p=(k-1)>>1;if(heap[p][0]<=d)break;heap[k]=heap[p];k=p}heap[k]=[d,id]}
  const pop=()=>{const out=heap[0],last=heap.pop()!;if(heap.length){let k=0;while(2*k+1<heap.length){let c=2*k+1;if(c+1<heap.length&&heap[c+1][0]<heap[c][0])c++;if(heap[c][0]>=last[0])break;heap[k]=heap[c];k=c}heap[k]=last}return out}
  const allowed=(q:any)=>q.x>=E.x0+.2&&q.x<=E.x1-.2&&q.y>=E.y0+.2&&q.y<=E.y1-.2&&!forbidden(q.x,q.y,.15)&&plan.holes.every((h:any)=>Math.hypot(q.x-h.x,q.y-h.y)>=2.7)
  for(const g of gs)for(const a of g.pts){
    if(!allowed(a))continue
    const id=(g.layer==="bottom"?N:0)+Math.round((a.y-E.y0)/step)*nx+Math.round((a.x-E.x0)/step),q=point(id)
    if(!allowed(q)||B.hits(seg(a,q,.1),[g.layer],net,.1).length)continue
    costs[id]=0;origins.set(id,a);push(0,id)
  }
  const dirs=[[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,-1],[-1,1],[1,1]]
  let end=-1
  while(heap.length){
    const [d,id]=pop();if(d!==costs[id])continue
    const a=point(id),ly=layer(id)
    if(viaOK(a.x,a.y,net)){end=id;break}
    if(d>12)continue
    for(const [dx,dy] of dirs){
      const q={x:a.x+dx*step,y:a.y+dy*step};if(!allowed(q)||dx&&dy&&(forbidden(a.x,q.y,.15)||forbidden(q.x,a.y,.15)))continue
      const next=id+dy*nx+dx,nd=d+Math.hypot(dx,dy)*step
      if(nd>=costs[next]||B.hits(seg(a,q,.1),[ly],net,.1).length)continue
      costs[next]=nd;prev[next]=id;push(nd,next)
    }
  }
  if(end<0)return
  const ids=[end];while(prev[ids[ids.length-1]]>=0)ids.push(prev[ids[ids.length-1]])
  ids.reverse();const pts=[origins.get(ids[0]),...ids.map(point)],ly=layer(end),q=point(end)
  const v=addVia(q.x,q.y,net,name);plan.paths.push({net,layer:ly,w:.1,pts})
  for(let i=1;i<pts.length;i++)B.add({...seg(pts[i-1],pts[i],.1),layers:[ly],net,kind:"trace"})
  console.log("local surface escape",net,ly,costs[end].toFixed(2),"mm");return v
}
function controlTap(net:string,gs:any[],name:string){
  for(const g of gs)for(let i=1;i<g.pts.length;i++){
    const a=g.pts[i-1],b=g.pts[i],n=Math.max(1,Math.ceil(Math.hypot(b.x-a.x,b.y-a.y)/.05))
    for(let j=0;j<=n;j++){const q={x:a.x+(b.x-a.x)*j/n,y:a.y+(b.y-a.y)*j/n};if(viaOK(q.x,q.y,net))return addVia(q.x,q.y,net,name)}
  }
  const starts=gs.flatMap(g=>g.pts.map((p:any)=>({...p,layer:g.layer}))).filter(a=>!forbidden(a.x,a.y,.4))
  for(const a of starts)for(let d=.4;d<=3;d+=.1)for(let k=0;k<32;k++){
    const q={x:a.x+d*Math.cos(k*Math.PI/16),y:a.y+d*Math.sin(k*Math.PI/16)}
    if(!((a.x>-45.8&&q.x>-45.8)||(a.y>31.55&&q.y>31.55)||(a.y<5.7&&q.y<5.7)))continue
    if(!viaOK(q.x,q.y,net)||B.hits(seg(a,q,.1),[a.layer],net,.1).length)continue
    const v=addVia(q.x,q.y,net,name);plan.paths.push({net,layer:a.layer,w:.1,pts:[{x:a.x,y:a.y},q]});B.add({...seg(a,q,.1),layers:[a.layer],net,kind:"trace"});return v
  }
  return routedControlTap(net,gs,name)
}
if(process.env.GPIO_ENABLE === "1")place("C_CARRIER_HOLD","C22U_0805",{x:-40,y:27},{pin1:"CM4_3V3",pin2:"GND"},9)
// Reserve the discharge transistor before placing the smaller interface passives.
if(process.env.GPIO_ENABLE === "1")place("Q_CARRIER_DISCHARGE","NFET_DMN2053UW",{x:-24.9,y:11},{pin1:"CM4_DUMP_GATE",pin2:"GND",pin3:"CM4_DUMP_DRAIN"},3)
place("R_PU_SD_PWR_ON","R1K8_0402",{x:-38.5,y:-1.5},{pin1:"SD_PWR_ON",pin2:"VDD_3V3"},4)
if (plan.parts.some((p: any) => p.name === "U_EXTRST")) throw Error("The reset correction is already applied")
const u = place("U_EXTRST", "RESET_TPS3808", { x: -34.5, y: 29.5 }, { pin1: "NEXTRST_OUT", pin2: "GND", pin3: "NEXTRST", pin4: "EXTRST_CT", pin5: "RUN_PG", pin6: "CM4_3V3" })
place("C_EXTRST_CT", "C1U_0402", { x: u.x + 2.5, y: u.y }, { pin1: "EXTRST_CT", pin2: "GND" }, 3)
place("C_EXTRST", "C100N_0402", { x: u.x, y: u.y + 2.2 }, { pin1: "CM4_3V3", pin2: "GND" }, 3)
place("R_EXTRST_OUT", "R10K_0402", { x: u.x + 4, y: u.y + 3.3 }, { pin1: "NEXTRST_OUT", pin2: "CM4_3V3" }, 3)
const r = routes.nets.NEXTRST, tail = r.segs.at(-1), cut = tail.pts.findIndex((p: any) => p.y >= 31.9)
if (cut < 0) throw Error("No unprotected carrier reset escape")
const end = tail.pts[cut]; tail.pts = tail.pts.slice(0, cut + 1)
// Keep the saved CPU-to-header trace as a probe stub, avoiding another drill in the header power planes.
const tp = { name: "TP_WARM_RESET", part: "TESTPOINT", x: end.x, y: end.y, rot: 0, layer: "bottom", nets: { pin1: "NEXTRST" } }
plan.parts.push(tp)
for(const it of B.items)if(it.ref==="J1.pin100")it.net="NEXTRST_OUT"
const branch = r.vias.find((v: any) => !forbidden(v.x, v.y, .3)&&!besideReference(v)) ?? controlTap("NEXTRST",r.segs,"V_RAW_NEXTRST")
if (!branch) throw Error("No safe warm-reset escape outside timing references")
innerLinks.push({ net: "NEXTRST", fromPoint: branch, to: "V_U_EXTRST_pin3", branch: true })
r.internal = true; r.conn = "TP_WARM_RESET"; r.pin = "pin1"
plan.signals = plan.signals.filter((s: any) => s.name !== "NEXTRST")
const header = plan.pins.find((p: any) => p.conn === "J1" && p.pin === "pin100")!
header.role = "NEXTRST_OUT"
for (const it of B.items) {
  if (it.ref === "J1.pin100") it.net = "NEXTRST_OUT"
  if (it.net === "NEXTRST" && it.kind === "trace" && it.layers[0] === "bottom" && it.pts.every((p: any) => p.y >= 31.9)) it.layers = []
}
if (!viaOK(header.x, header.y, "NEXTRST_OUT", false)) throw Error("Reset connector via has insufficient clearance")
addVia(header.x, header.y, "NEXTRST_OUT", "V_J1_pin100")
plan.required.push("U_EXTRST", "C_EXTRST_CT", "C_EXTRST", "R_EXTRST_OUT")
// Fixed-voltage carrier controls cross the selectable CPU I/O domain through translators.
const tx = place("U_CARRIER_LEVEL", "LEVEL_TXU0104", { x: -33, y: 0 }, { pin1: "CM4_3V3", pin2: "PI_NLED_ACTIVITY", pin3: "PI_LED_NPWR", pin4: "CAMERA_GPIO", pin5: "SD_PWR_ON", pin7: "GND", pin8: "RUN_PG", pin10: "SD_PWR_ON_OUT", pin11: "CAMERA_GPIO_OUT", pin12: "PI_LED_NPWR_OUT", pin13: "PI_NLED_ACTIVITY_OUT", pin14: "CM4_3V3" }, 8)
const ic = place("U_CARRIER_I2C", "I2C_TCA9517", { x: -26, y: 6 }, { pin1: "CM4_3V3", pin2: "SCL0", pin3: "SDA0", pin4: "GND", pin5: "RUN_PG", pin6: "SDA0_OUT", pin7: "SCL0_OUT", pin8: "CM4_3V3" }, 8)
for (const [ref, p] of [["TX", tx], ["I2C", ic]] as any) {
  place("C_" + ref + "_A", "C100N_0402", { x: p.x - 2, y: p.y + 3 }, { pin1: "CM4_3V3", pin2: "GND" }, 4)
  place("C_" + ref + "_B", "C100N_0402", { x: p.x + 2, y: p.y + 3 }, { pin1: "CM4_3V3", pin2: "GND" }, 4)
}
place("R_SDA0_OUT", "R1K8_0402", { x: -28, y: 10 }, { pin1: "SDA0_OUT", pin2: "CM4_3V3" }, 5)
place("R_SCL0_OUT", "R1K8_0402", { x: -28, y: 12 }, { pin1: "SCL0_OUT", pin2: "CM4_3V3" }, 15)
place("R_SD_PWR_OUT", "R10K_0402", { x: -31, y: 11 }, { pin1: "SD_PWR_ON_OUT", pin2: "CM4_3V3" }, 15)
for (const [net, input] of [["PI_NLED_ACTIVITY","V_U_CARRIER_LEVEL_pin2"], ["PI_LED_NPWR","V_U_CARRIER_LEVEL_pin3"], ["CAMERA_GPIO","V_U_CARRIER_LEVEL_pin4"], ["SD_PWR_ON","V_U_CARRIER_LEVEL_pin5"], ["SCL0","V_U_CARRIER_I2C_pin2"], ["SDA0","V_U_CARRIER_I2C_pin3"]]) {
  const raw = routes.nets[net], oldConn = raw.conn, oldPin = raw.pin
  let si = -1, pi = -1
  for (let i = 0; i < raw.segs.length && si < 0; i++) for (let j = 0; j < raw.segs[i].pts.length; j++) if (raw.segs[i].pts[j].y >= 31.9) { si = i; pi = j; break }
  // Preserve the camera control's existing through via beside the SD reference area.
  // Split its bottom tail after that via instead of drilling a new escape beside SD.
  if(net==="CAMERA_GPIO"){
    const last=raw.vias[raw.vias.length-1]
    si=raw.segs.findIndex((g:any)=>g.layer==="bottom" && Math.hypot(g.pts[0].x-last.x,g.pts[0].y-last.y)<1e-6)
    pi=si<0?-1:raw.segs[si].pts.findIndex((q:any)=>Math.hypot(q.x-last.x,q.y-last.y)>=.3)
    if(pi<0)si=-1
  }
  if (si < 0) throw Error("No unprotected escape for " + net)
  const cutSeg = raw.segs[si], pt = cutSeg.pts[pi], tpName = "TP_RAW_" + net
  let oi = pi + 1
  while (oi < cutSeg.pts.length && Math.hypot(cutSeg.pts[oi].x - pt.x, cutSeg.pts[oi].y - pt.y) < .5) oi++
  if (oi >= cutSeg.pts.length) throw Error("Insufficient separation at " + net)
  const outSegs = [{ ...cutSeg, pts: cutSeg.pts.slice(oi) }, ...raw.segs.slice(si + 1)]
  const outPoints = outSegs.flatMap((g: any) => g.pts)
  const outVias = raw.vias.filter((v: any) => outPoints.some((p: any) => Math.hypot(p.x-v.x,p.y-v.y)<1e-6))
  reclassifiedVias.push(...outVias.map((v: any)=>({...v,net:net+"_OUT",oldNet:net})))
  raw.vias = raw.vias.filter((v: any) => !outVias.includes(v))
  raw.segs = [...raw.segs.slice(0, si), { ...cutSeg, pts: cutSeg.pts.slice(0, pi + 1) }]
  plan.parts.push({ name: tpName, part: "TESTPOINT", x: pt.x, y: pt.y, rot: 0, layer: cutSeg.layer, nets: { pin1: net } })
  raw.internal = true; raw.conn = tpName; raw.pin = "pin1"
  const out = net + "_OUT"
  for (const it of B.items) {
    if (it.ref === oldConn + "." + oldPin) it.net = out
    if (it.net === net && it.kind === "via" && outVias.some((v: any) => Math.hypot(v.x-it.pts[0].x,v.y-it.pts[0].y)<1e-6)) it.net=out
    if (it.net === net && it.kind === "trace" && it.pts.every((p: any) => p.y >= 31.9)) it.layers = []
  }
  // The collision model must include both retained tails at their actual new nets.
  for(const [n,gs] of [[net,raw.segs],[out,outSegs]] as any)for(const g of gs)for(let k=1;k<g.pts.length;k++)B.add({...seg(g.pts[k-1],g.pts[k],.1),layers:[g.layer],net:n,kind:"trace"})
  let branch = raw.vias.find((v:any)=>!forbidden(v.x,v.y,.3)&&!trappedReference(v)) ?? plan.vias.find((v:any)=>v.net===net&&v.name.startsWith("P_U1_")&&!forbidden(v.x,v.y,.3)&&!trappedReference(v))
  if(!branch)branch=controlTap(net,raw.segs,"V_RAW_"+net)
  if(!branch)throw Error("No safe raw control escape for "+net)
  innerLinks.push({ net, fromPoint: branch, to: input, branch: true })
  routes.nets[out] = { conn: oldConn, pin: oldPin, ball: null, segs: outSegs, vias: outVias, startPad: input.replace(/^V_/, "").replace(/_pin/, ".pin") }
  plan.signals = plan.signals.filter((s: any) => s.name !== net)
  const hdr = plan.pins.find((p: any) => p.conn === oldConn && p.pin === oldPin)!; hdr.role = out
  if (!outVias.length) {
    const candidate = [...outPoints].reverse().find((p: any) => viaOK(p.x,p.y,out,false))
    if(candidate)addVia(candidate.x,candidate.y,out,"V_CARRIER_"+net)
    else {
      let escaped=false
      const starts=outSegs.flatMap((g:any)=>g.pts.map((p:any)=>({...p,layer:g.layer}))).reverse()
      outer:for(const a of starts)for(let d=.4;d<=3;d+=.1)for(let k=0;k<32;k++){
        const q={x:a.x+d*Math.cos(k*Math.PI/16),y:a.y+d*Math.sin(k*Math.PI/16)}
        if(!viaOK(q.x,q.y,out,false)||B.hits(seg(a,q,.1),[a.layer],out,.1).length)continue
        addVia(q.x,q.y,out,"V_CARRIER_"+net)
        plan.paths.push({net:out,layer:a.layer,w:.1,pts:[{x:a.x,y:a.y},q]});B.add({...seg(a,q,.1),layers:[a.layer],net:out,kind:"trace"})
        escaped=true;break outer
      }
      if(!escaped)throw Error("No safe carrier escape for "+out)
    }
  }

}
const enPad=padsOf(plan.parts.find((p:any)=>p.name==="U_CM4_1V8")).find(q=>q.pin==="pin1")!
if(!viaOK(enPad.x,enPad.y,"CM4_EN1V8",false))throw Error("Carrier 1.8 V enable branch blocked")
addVia(enPad.x,enPad.y,"CM4_EN1V8","V_CARRIER_EN1V8_BRANCH")
const sdRaw=innerLinks.find((l:any)=>l.net==="SD_PWR_ON" && l.fromPoint)!.fromPoint
innerLinks.push({net:"SD_PWR_ON",fromPoint:sdRaw,to:"V_R_PU_SD_PWR_ON_pin1",branch:true})
// Supervisors use the early RTC rail so reset is asserted before either carrier output starts.
// Carrier 1.8 V must start after a valid 3.3 V rail; both rails gate CPU cold reset.
plan.parts.find((p: any) => p.name === "C_CM4_EN1V8").part = "DNP_C0402"
const pg3 = place("U_CM4_PG3", "RESET_TPS3808_G33", { x: -29, y: 29 }, { pin1: "CM4_EN1V8", pin2: "GND", pin3: "VDDS_RTC", pin5: "CM4_3V3", pin6: "VDDS_RTC" })
place("C_CM4_PG3", "C100N_0402", { x: pg3.x, y: pg3.y - 2.4 }, { pin1: "VDDS_RTC", pin2: "GND" }, 3)
innerLinks.push({net:"CM4_EN1V8",from:"V_CARRIER_EN1V8_BRANCH",to:"V_U_CM4_PG3_pin1",branch:true})
const pg1 = place("U_CM4_PG1", "RESET_TPS3808_G18", { x: -60, y: 2 }, { pin1: "RUN_PG", pin2: "GND", pin3: "VDDS_RTC", pin5: "CM4_1V8", pin6: "VDDS_RTC" })
place("C_CM4_PG1", "C100N_0402", { x: pg1.x, y: pg1.y - 2.4 }, { pin1: "VDDS_RTC", pin2: "GND" }, 3)
innerLinks.push({net:"CM4_1V8",from:"V_SRC_CM4_1V8",to:"V_U_CM4_PG1_pin5",branch:true})
plan.required.push("U_CM4_PG3", "U_CM4_PG1", "C_CM4_PG3", "C_CM4_PG1")
const gpio = process.env.GPIO_ENABLE === "1" ? patchGpio({plan,routes,B,place,addVia,viaOK,innerLinks,additions}) : null
// Short same-net top connections avoid needless detours through the inner planes.
const outerTies: any[] = []
for(let i=0;i<additions.length;i++) for(let j=i+1;j<additions.length;j++) {
  const a=additions[i],b=additions[j]
  if(a.net!==b.net || Math.hypot(a.x-b.x,a.y-b.y)>4 || B.hits(seg(a,b,.15),["top"],a.net,.1).length) continue
  plan.paths.push({net:a.net,layer:"top",w:.15,pts:[{x:a.x,y:a.y},{x:b.x,y:b.y}]})
  B.add({...seg(a,b,.15),layers:["top"],net:a.net,kind:"trace"});outerTies.push([a.name,b.name])
}
for(const p of plan.parts) if(!originalPartNames.has(p.name)&&p.part!=="TESTPOINT")p.ddrOutsideBounds=partBounds(p)
const expected = B.items.filter((it: any) => it.kind !== "pad" && it.kind !== "ball")
for (const [ref, b] of Object.entries(plan.ball) as any) expected.push({ ...disc(b.x, b.y, b.r), layers: ["top"], net: plan.ballNet[ref] ?? "NC:" + ref, kind: "ball", ref })
for (const p of plan.parts) for (const q of padsOf(p)) expected.push({ ...q.shape, layers: [p.layer], net: p.nets[q.pin] ?? "NC:" + p.name + "." + q.pin, kind: "pad", ref: p.name + "." + q.pin })
const transitionSites: any[] = []
for(let x=-77;x<-23.2;x+=.3) for(let y=-2.1;y<36.2;y+=.3) if(viaOK(x,y,"ROUTER_TRANSITION",false)) transitionSites.push({x:+x.toFixed(4),y:+y.toFixed(4)})
const pending = { plan, routes, additions, innerLinks, transitionSites, outerTies, gpio, reclassifiedVias, model: { items: expected, bodies: bodies.map((b) => ({ ref: b.ref, layer: b.layer, s: b.shape })) } }
await Bun.write(dir + "/local-carrier-pending.json", JSON.stringify(pending))
console.log("Local reset placement prepared; copper changes still require routing and checks.")
