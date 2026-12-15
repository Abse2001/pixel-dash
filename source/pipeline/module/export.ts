import { exportNative } from "./export-native"
import { assertDdrFreeze, assertRenderedDdrFreeze } from "./assert-ddr-freeze"
// Fabrication outputs for the module from module/dist/module.circuit.json and module/plan.json:
// Gerbers + drills (circuit-json-to-gerber), BOM and pick-and-place in JLCPCB's CSV layout.
import { convertCircuitJsonToGerberFiles } from "circuit-json-to-gerber"
import { mkdirSync, rmSync } from "node:fs"
import { POWER_INFO } from "./imports/power-parts"
if(process.env.NATIVE_EXPORT_MANIFEST){ await exportNative(process.env.NATIVE_EXPORT_MANIFEST);process.exit(0) }
assertDdrFreeze()
assertRenderedDdrFreeze()
const M = import.meta.dir, OUT = process.env.FAB_OUT || M + "/fab"
const gpioOption = process.env.GPIO_OPTION || "3.3"
if (!["3.3", "1.8"].includes(gpioOption)) throw Error("GPIO_OPTION must be 3.3 or 1.8")
const cj = await Bun.file(M + "/dist/module.circuit.json").json(), plan = await Bun.file(M + "/plan.json").json()
rmSync(OUT + "/gerbers", { recursive: true, force: true }); mkdirSync(OUT + "/gerbers", { recursive: true })
// Trace anchors are netlist metadata, not assembly or stencil features.
const sources = new Set(cj.filter((e: any) => e.type === "source_component" && e.name?.startsWith("TP_")).map((e: any) => e.source_component_id))
const anchors = new Set(cj.filter((e: any) => e.type === "pcb_component" && sources.has(e.source_component_id)).map((e: any) => e.pcb_component_id))
const isDnp=(p:any)=>p.name==="R_GPIO_3V3"?gpioOption!=="3.3":p.name==="R_GPIO_1V8"?gpioOption!=="1.8":!!p.dnp
const dnpNames=new Set(plan.parts.filter((p:any)=>isDnp(p)||p.part==="DNP_C0402"||p.part==="TESTPOINT").map((p:any)=>p.name))
const dnpSources=new Set(cj.filter((e:any)=>e.type==="source_component"&&dnpNames.has(e.name)).map((e:any)=>e.source_component_id))
const dnpComponents=new Set(cj.filter((e:any)=>e.type==="pcb_component"&&dnpSources.has(e.source_component_id)).map((e:any)=>e.pcb_component_id))
const manufacturing = cj.filter((e:any)=>!(e.type==="pcb_smtpad"&&anchors.has(e.pcb_component_id))&&!(e.type==="pcb_solder_paste"&&dnpComponents.has(e.pcb_component_id)))
// Clear-polarity pour holes must not erase annular pads or routed traces.
// Nested pour islands follow their enclosing outer rings, then fixed copper is flashed last.
const outerArea=(e:any)=>{const v=e.brep_shape?.outer_ring?.vertices??[];return Math.abs(v.reduce((a:number,p:any,i:number)=>{const q=v[(i+1)%v.length];return a+p.x*q.y-q.x*p.y},0))/2}
const rank=(e:any)=>e.type==="pcb_copper_pour"?1:["pcb_smtpad","pcb_trace","pcb_via","pcb_plated_hole","pcb_copper_text"].includes(e.type)?2:0
manufacturing.sort((a:any,b:any)=>rank(a)-rank(b)||(rank(a)===1?outerArea(b)-outerArea(a):0))
const files = convertCircuitJsonToGerberFiles(manufacturing)
for (const [name, text] of Object.entries(files)) await Bun.write(`${OUT}/gerbers/${name}`, text)
// the archive a fab quote takes, rebuilt from these files every time (an old one must never outlive them)
rmSync(OUT + "/module-gerbers.zip", { force: true })
{ const zip = Bun.spawnSync(["zip", "-j", "-X", "-q", OUT + "/module-gerbers.zip", ...Object.keys(files).map((n) => `${OUT}/gerbers/${n}`)])
  if (zip.exitCode !== 0) throw Error("zip failed: " + zip.stderr.toString()) }
console.log("gerber files:", Object.entries(files).map(([n, t]) => `${n} (${(t.length / 1024).toFixed(0)}k)`).join(", "))
const INFO: Record<string, [string, string, string]> = { // value, package, LCSC part
  C100N_0201: ["100nF", "0201", "C76939"], C100N_0402: ["100nF", "0402", "C1525"], C1U_0402: ["1uF", "0402", "C52923"], C10U_0603: ["10uF", "0603", "C19702"], C15P_0402: ["15pF", "0402", "C285151"],
  R240_0201: ["240R 1%", "0201", ""], R49R9_0402: ["49.9R 1%", "0402", ""], R1K_0402: ["1k 1%", "0402", ""], XTAL_24M: ["24MHz 10pF", "SMD3225-4P", ""], DF40_100: ["DF40C-100DP-0.4V(51)", "DF40C-100DP", "C531031"],
  // HDMI transmitter and its support parts (LCSC numbers from their JLCPCB imports)
  MS7210: ["MS7210 HDMI transmitter", "QFN-64 9x9", "C2914249"], TLV75512PDBVR: ["TLV75512PDBVR 1.2V LDO", "SOT-23-5", "C2877864"], TLV75512PDRVR: ["TLV75512PDRVR 1.2V LDO", "WSON-6 2x2", "C2866903"], PESD5V0S1UL: ["PESD5V0S1UL ESD", "SOD-323", "C85402"],
  TLV75533PDRVR: ["TLV75533PDRVR 3.3V LDO", "WSON-6 2x2", "C2861750"],
  RB751S40T1G: ["RB751S40T1G 40V Schottky", "SOD-523", "C232576"],
  R27K_0402: ["27k 1%", "0402", "C25771"], R5K6_0402: ["5.6k 1%", "0402", "C25908"] }
// the power tree's parts carry their own value / package / LCSC number
for (const [k, [v, pkg, lcsc]] of Object.entries(POWER_INFO)) INFO[k] = [v, pkg, lcsc]
// LCSC numbers of the parts imported earlier come from their import files
const imp: Record<string, string> = { R240_0201: "../am3354/imports/RC0201FR_07240RL.tsx", R49R9_0402: "../am3354/imports/A_0402WGF499JTCE.tsx", R1K_0402: "../imports/A_0402WGF1001TCE.tsx", XTAL_24M: "./imports/TXM24M0004322DBCDO00T.tsx", C100N_0201: "../am3354/imports/TMK063ABJ104KP_F.tsx", C10U_0603: "../imports/CL10A106KP8NNNC.tsx", C100N_0402: "../imports/CL05B104KO5NNNC.tsx", C15P_0402: "../imports/A_0402CG150F500NT.tsx" }
for (const [k, f] of Object.entries(imp)) { const m = (await Bun.file(`${M}/${f}`).text()).match(/jlcpcb"?\s*:\s*\[\s*"(C\d+)"/); if (m) INFO[k][2] = m[1] }
const E = plan.edge, CX = (E.x0 + E.x1) / 2, CY = (E.y0 + E.y1) / 2
const rows = [{ name: "U1", part: "CPU", x: -44.8, y: 15.15, rot: 0, layer: "top" }, { name: "U_DDR", part: "RAM", x: -70, y: 15.15, rot: 270, layer: "top" }, ...plan.parts.filter((p: any) => p.part !== "TESTPOINT" && p.part !== "DNP_C0402" && !isDnp(p))]
INFO.CPU = ["AM3354BZCZD80", "NFBGA-324 15x15 0.8mm", "C128768"]; INFO.RAM = ["MT41K512M16VRP-107 IT:P", "FBGA-96 9x14 0.8mm", "C2831669"]
const groups = new Map<string, string[]>(); for (const r of rows) groups.set(r.part, [...(groups.get(r.part) ?? []), r.name])
await Bun.write(OUT + "/bom.csv", "Comment,Designator,Footprint,LCSC Part #\n" + [...groups].map(([p, d]) => `"${INFO[p][0]}","${d.join(",")}","${INFO[p][1]}",${INFO[p][2]}`).join("\n") + "\n")
await Bun.write(OUT + "/cpl.csv", "Designator,Mid X,Mid Y,Layer,Rotation\n" + rows.map((r) => `${r.name},${(r.x - CX).toFixed(4)}mm,${(r.y - CY).toFixed(4)}mm,${r.layer === "top" ? "Top" : "Bottom"},${((r.rot % 360) + 360) % 360}`).join("\n") + "\n")
console.log(`bom: ${groups.size} lines, ${rows.length} parts (${rows.filter((r) => r.layer === "top").length} top, ${rows.filter((r) => r.layer !== "top").length} bottom)`); console.log([...groups].map(([p, d]) => `${INFO[p][0]} x${d.length} ${INFO[p][2] || "NO LCSC#"}`).join("; "))

// connector pin map (positions in board coordinates, origin at the board centre, seen from the top side); Pin is the
// connector's own pin, CM4 pin the CM4 datasheet number (J2 pin n = CM4 pin 100 + n)
const routes = await Bun.file(M + "/routes.json").json()
await Bun.write(OUT + "/pinmap.csv", "Connector,Pin,CM4 pin,Row,Net,CPU ball,X mm,Y mm,Trace mm\n" + (plan.pins as any[]).sort((a, b) => a.conn.localeCompare(b.conn) || +a.pin.slice(3) - +b.pin.slice(3)).map((p) => { const r = routes.nets[p.role]
  return `${p.conn},${p.pin.slice(3)},${+p.pin.slice(3) + (p.conn === "J2" ? 100 : 0)},${p.row},${p.role === "SIG" ? "NC" : p.role},${r ? r.ball : ""},${(p.x - CX).toFixed(2)},${(p.y - CY).toFixed(2)},${r ? r.length : ""}` }).join("\n") + "\n")
const used = (plan.pins as any[]).filter((p) => routes.nets[p.role]).length
console.log(`pinmap: ${plan.pins.length} pins, ${used} signals, ${(plan.pins as any[]).filter((p) => p.role === "GND").length} ground, ${(plan.pins as any[]).filter((p) => p.role === "SIG").length} not connected`)

await Bun.write(OUT + "/assembly-option.json", JSON.stringify({gpioVolts:gpioOption,populate:gpioOption==="3.3"?"R_GPIO_3V3":"R_GPIO_1V8",omit:gpioOption==="3.3"?"R_GPIO_1V8":"R_GPIO_3V3",carrier:gpioOption==="3.3"?"R5 fitted, R4 absent":"R4 fitted, R5 absent",note:"Set both selectors while unpowered. Never fit both module selectors or both carrier selectors."},null,2)+"\n")
// Factory orientation reference from the actual rendered lands, including BGA ball labels.
const componentNames=new Map(cj.filter((e:any)=>e.type==="source_component").map((e:any)=>[e.source_component_id,e.name]))
const sourcePorts=new Map(cj.filter((e:any)=>e.type==="source_port").map((e:any)=>[e.source_port_id,e]))
const pcbPorts=new Map(cj.filter((e:any)=>e.type==="pcb_port").map((e:any)=>[e.pcb_port_id,e]))
const populated=new Set(rows.map((p:any)=>p.name))
await Bun.write(OUT+"/assembly-pads.csv","Designator,Pad,Layer,X mm,Y mm,Populated\n"+cj.filter((e:any)=>e.type==="pcb_smtpad"&&e.pcb_port_id).map((e:any)=>{
 const pp:any=pcbPorts.get(e.pcb_port_id),sp:any=sourcePorts.get(pp.source_port_id),name=componentNames.get(sp.source_component_id)
 return [name,sp.name,e.layer,e.x.toFixed(6),e.y.toFixed(6),populated.has(name)?"yes":"no"].join(",")
}).filter((line:string)=>!line.startsWith("TP_")).join("\n")+"\n")
