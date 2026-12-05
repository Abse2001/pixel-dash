// Add only carrier circuitry to the saved plan; existing placement/routing is retained.
import { patchGpio } from "./gpio-domain-patch"
import { B, plan, routes, pours, E } from "./layout-model"
import { FP, PARTS, padsOf } from "./layout-parts"
import { disc, rect, gap, seg } from "./geom"
import { guardedWrite } from "./assert-ddr-freeze"
const dir = import.meta.dir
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
const viaOK = (x: number, y: number, net: string, preserve = true) => {
  for(const [ref,b] of Object.entries(plan.ball) as any) if(ref.startsWith("U1.")) {const d=Math.hypot(x-b.x,y-b.y);if(d>.02 && d<.45-1e-7) return false}
  if(plan.holes.some((h:any)=>Math.hypot(x-h.x,y-h.y)<h.d/2+.65)) return false
  if (forbidden(x, y, .3) || x < E.x0 + .5 || x > E.x1 - .5 || y < E.y0 + .5 || y > E.y1 - .5) return false
  if(net === "GND") { const k=Math.round((y-feedGrid.edge.y0)/feedGrid.pitch)*feedGrid.nx + Math.round((x-feedGrid.edge.x0)/feedGrid.pitch); if(!(ground[k>>3] & (1<<(7-(k&7))))) return false }
  if (preserve && !preservesFeeds(x, y, net)) return false
  if (B.hits(disc(x, y, .15), ["top", "bottom"], net, .1).length) return false
  return !B.near(disc(x, y, .4), .1).some((it: any) => it.kind === "via" && Math.hypot(it.pts[0].x - x, it.pts[0].y - y) < .4 - 1e-7)
}
function addVia(x: number, y: number, net: string, name: string) {
  const v = { x, y, net, name, d: .3, hole: .1 }; plan.vias.push(v); additions.push(v)
  B.add({ ...disc(x, y, .15), layers: ["top", "bottom"], net, kind: "via", ref: name }); return v
}
function thermalSites(p: any) {const c=Math.cos(p.rot*Math.PI/180),s=Math.sin(p.rot*Math.PI/180);return p.part==="LDO_GPIO_1V8" ? [-.25,.25].flatMap(dx=>[-.5,.5].map(dy=>({x:p.x+dx*c-dy*s,y:p.y+dx*s+dy*c}))) : []}
function place(name: string, part: string, near: { x: number; y: number }, nets: any, limit = 5) {
  if (plan.parts.some((p: any) => p.name === name)) throw Error(`Already added ${name}; use the saved result instead of reapplying the patch`)
  const cs: any[] = []
  for (let dx = -limit; dx <= limit; dx += .3) for (let dy = -limit; dy <= limit; dy += .3) for (const rot of [0, 90, 180, 270]) {
    const p = { name, part, x: +(near.x + dx).toFixed(4), y: +(near.y + dy).toFixed(4), rot, layer: "top", nets }
    if (p.x < -76 || (p.x < -42.8 && p.y >= 2.5 && p.y <= 34.5) || p.x > -24 || p.y < -1.5 || p.y > 35.5) continue
    cs.push({ p, cost: Math.hypot(dx, dy) })
  }
  const rejects={body:0,pads:0,vias:0,thermal:0}
  cs.sort((a, b) => a.cost - b.cost)
  for (const { p } of cs) {
    const [w, h] = FP[PARTS[part].fp].body, shape = rect(p.x, p.y, w, h, p.rot)
    if (bodies.some((b) => b.layer === p.layer && gap(shape, b.shape) < (b.ref === "U1" ? 1 : .2))) {rejects.body++;continue}
    const allPads = padsOf(p), pads = allPads.filter((q) => nets[q.pin])
    if (allPads.some((q) => plan.holes.some((h:any)=>gap(q.shape,disc(h.x,h.y,2.5))<.2) || B.hits(q.shape,["top"],nets[q.pin]??"NC:"+name+"."+q.pin,.18).length)) {rejects.pads++;continue}
    if(pads.some(q=>!viaOK(q.x,q.y,nets[q.pin]))){rejects.vias++;continue}
    if(thermalSites(p).some(q=>!viaOK(q.x,q.y,"GND"))){rejects.thermal++;continue}
    plan.parts.push(p); bodies.push({ ref: name, layer: "top", shape })
    for(const q of allPads) B.add({...q.shape,layers:["top"],net:nets[q.pin]??"NC:"+name+"."+q.pin,kind:"pad",ref:name+"."+q.pin})
    for (const q of pads) addVia(q.x,q.y,nets[q.pin],`V_${name}_${q.pin}`)
    for(const [i,q] of thermalSites(p).entries())addVia(q.x,q.y,"GND",`V_${name}_THERMAL_${i}`)
    console.log("placed", name, p.x, p.y, p.rot); return p
  }
  throw Error(`No legal location for ${name}: ${JSON.stringify(rejects)}`)
}

const p={part:"LDO_GPIO_1V8",x:-56,y:.05,rot:0,layer:"top"}
for(const q of padsOf(p as any)) {
 const net=({pin1:"GPIO_1V8",pin3:"GND",pin4:"VDD_3V3",pin6:"VDD_3V3",pin7:"GND"} as any)[q.pin];if(!net)continue
 const k=Math.round((q.y-feedGrid.edge.y0)/feedGrid.pitch)*feedGrid.nx+Math.round((q.x-feedGrid.edge.x0)/feedGrid.pitch)
 console.log(q.pin,q.x,q.y,net,"ok",viaOK(q.x,q.y,net),"GND",!!(ground[k>>3]&(1<<(7-(k&7)))) ,"feedBlocked",Object.entries(masks).filter(([n,bits]:any)=>n!==net&&bits[k>>3]&(1<<(7-(k&7)))).map(([n])=>n),"hits",B.hits(disc(q.x,q.y,.15),["top","bottom"],net,.1).map(i=>[i.net,i.ref]),"vias",B.near(disc(q.x,q.y,.4),.1).filter((i:any)=>i.kind==="via").map(i=>i.pts))
}
