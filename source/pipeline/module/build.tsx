import { assertDdrFreeze, assertRenderedDdrFreeze } from "./assert-ddr-freeze"
// Assembles the module: tscircuit renders the board, the two BGAs, the fixed DDR traces and every placed part;
// the planner's vias and local traces, the routed connector signals and the inner-layer copper are then added to the
// circuit JSON as plain PCB elements. Output: module/dist/module.circuit.json
import { Circuit } from "@tscircuit/core"
import { AM3354BZCZD80 } from "../am3354/imports/AM3354BZCZD80"
import { MT41K512M16VRP_107_IT_P } from "../am3354/imports/MT41K512M16VRP_107_IT_P"
import { TMK063ABJ104KP_F } from "../am3354/imports/TMK063ABJ104KP_F"
import { RC0201FR_07240RL } from "../am3354/imports/RC0201FR_07240RL"
import { A_0402WGF499JTCE } from "../am3354/imports/A_0402WGF499JTCE"
import { CL05B104KO5NNNC } from "../imports/CL05B104KO5NNNC"
import { CL10A106KP8NNNC } from "../imports/CL10A106KP8NNNC"
import { A_0402CG150F500NT } from "../imports/A_0402CG150F500NT"
import { A_0402WGF1001TCE } from "../imports/A_0402WGF1001TCE"
import { TXM24M0004322DBCDO00T } from "./imports/TXM24M0004322DBCDO00T"
import { CL05A105KA5NQNC } from "./imports/CL05A105KA5NQNC"
import { DF40C_100DP_0_4V_51_ } from "./imports/DF40C_100DP_0_4V_51_"
import { POWER_COMP } from "./imports/power-parts"
// HDMI block, imported from the JLCPCB/EasyEDA library (tsci import --jlcpcb --use-exact-footprint)
import { MS7210 } from "./imports/MS7210"
import { TLV75512PDBVR } from "./imports/TLV75512PDBVR"
import { TLV75512PDRVR } from "./imports/TLV75512PDRVR"
import { PESD5V0S1UL_315 } from "./imports/PESD5V0S1UL_315"
import { A_0402WGF2702TCE } from "./imports/A_0402WGF2702TCE"
import { A_0402WGF5601TCE } from "./imports/A_0402WGF5601TCE"
import { RB751S40T1G } from "./imports/RB751S40T1G"
import plan from "./plan.json"
assertDdrFreeze()
const TLV75533PDRVR = (props: any) => <TLV75512PDRVR {...props} manufacturerPartNumber="TLV75533PDRVR" supplierPartNumbers={{jlcpcb: ["C2861750"]}} />
const COMP: Record<string, any> = { TLV75533PDRVR, RB751S40T1G, MS7210, TLV75512PDBVR, TLV75512PDRVR, PESD5V0S1UL_315, A_0402WGF2702TCE, A_0402WGF5601TCE, TMK063ABJ104KP_F, RC0201FR_07240RL, A_0402WGF499JTCE, CL05B104KO5NNNC, CL10A106KP8NNNC, A_0402CG150F500NT, A_0402WGF1001TCE, TXM24M0004322DBCDO00T, CL05A105KA5NQNC, DF40C_100DP_0_4V_51_ }
const PART: Record<string, string> = { TLV75533PDRVR: "TLV75533PDRVR", RB751S40T1G: "RB751S40T1G", MS7210: "MS7210", TLV75512PDBVR: "TLV75512PDBVR", TLV75512PDRVR: "TLV75512PDRVR", PESD5V0S1UL: "PESD5V0S1UL_315", R27K_0402: "A_0402WGF2702TCE", R5K6_0402: "A_0402WGF5601TCE", C100N_0201: "TMK063ABJ104KP_F", C100N_0402: "CL05B104KO5NNNC", C1U_0402: "CL05A105KA5NQNC", C10U_0603: "CL10A106KP8NNNC", C15P_0402: "A_0402CG150F500NT", R240_0201: "RC0201FR_07240RL", R49R9_0402: "A_0402WGF499JTCE", R1K_0402: "A_0402WGF1001TCE", XTAL_24M: "TXM24M0004322DBCDO00T", DF40_100: "DF40C_100DP_0_4V_51_" }
const dir = import.meta.dir, E = plan.edge, CX = (E.x0 + E.x1) / 2, CY = (E.y0 + E.y1) / 2
const routes = (await Bun.file(dir + "/routes.json").exists()) ? await Bun.file(dir + "/routes.json").json() : { nets: {} }
const pours: any[] = (await Bun.file(dir + "/pours.json").exists()) ? await Bun.file(dir + "/pours.json").json() : []
// ---------- the netlist, declared to tscircuit ----------
// Every pad's net is stated as <trace> elements, so core writes the same source_net / source_trace records and
// connectivity keys it writes for a board it routes itself. A net of two pads is one pad-to-pad trace, any other net
// joins each pad to a named net. Routing stays off: the copper comes from the planner and the DDR core route below.
const padNet = new Map<string, string>() // "REF.pin" -> net, as in check.ts
for (const [k, net] of Object.entries(plan.ballNet as Record<string, string>)) padNet.set(k, net)
for (const p of plan.parts as any[]) for (const [pin, net] of Object.entries(p.nets as Record<string, string>)) padNet.set(`${p.name}.${pin}`, net)
for (const p of plan.pins as any[]) if (p.role !== "SIG") padNet.set(`${p.conn}.${p.pin}`, p.role)
for (const [net, r] of Object.entries(routes.nets) as any) padNet.set(`${r.conn}.${r.pin}`, net)
const padsOfNet = new Map<string, string[]>(); for (const [pad, net] of padNet) padsOfNet.set(net, [...(padsOfNet.get(net) ?? []), pad])
const sel = (pad: string) => { const [ref, pin] = pad.split("."); return `.${ref} > .${pin}` }
const netlist: { key: string; from: string; to: string }[] = []
const pourNets = new Set(pours.map((p) => p.net))
for (const [net, pads] of padsOfNet) { if (pads.length === 2 && !pourNets.has(net)) netlist.push({ key: net, from: sel(pads[0]), to: sel(pads[1]) }); else for (const pad of pads) netlist.push({ key: `${net}:${pad}`, from: sel(pad), to: `net.${net}` }) }
for(const p of plan.parts as any[]) if(!(COMP[PART[p.part]] ?? POWER_COMP[p.part])) throw Error("Missing component renderer: "+p.name+" / "+p.part)
const t0 = performance.now(), circuit = new Circuit()
circuit.schematicDisabled = true
circuit.add(
  <board {...((plan as any).outline ? { outline: (plan as any).outline.map((p: any) => ({ x: p.x - CX, y: p.y - CY })) } : { width: E.x1 - E.x0, height: E.y1 - E.y0 })} layers={6} thickness={1.0} routingDisabled schAutoLayoutEnabled={false} minTraceWidth={0.09} minTraceToPadEdgeClearance={0.1} minViaHoleDiameter={0.1} minViaPadDiameter={0.25} isViaInPadAllowed={true} title="AM3354 DDR3L compute module">
    <group pcbX={-CX} pcbY={-CY}>
      <AM3354BZCZD80 name="U1" pcbX={-44.8} pcbY={15.15} />
      <MT41K512M16VRP_107_IT_P name="U_DDR" pcbX={-70} pcbY={15.15} pcbRotation={270} />
      {(plan.parts as any[]).map((p) => { const C = COMP[PART[p.part]] ?? POWER_COMP[p.part]; return <C key={p.name} name={p.name} pcbX={p.x} pcbY={p.y} pcbRotation={p.rot} layer={p.layer} {...(p.dnp ? { dnp: true } : {})} {...(p.part === "XTAL_24M" ? { loadCapacitance: "12pF" } : {})} /> })}
      {(plan.holes as any[]).map((h, i) => <hole key={i} name={"H" + (i + 1)} pcbX={h.x} pcbY={h.y} diameter={h.d} />)}
      {netlist.map((t) => <trace key={t.key} from={t.from} to={t.to} />)}
    </group>
  </board>,
)
await circuit.renderUntilSettled()
const cj: any[] = circuit.getCircuitJson().filter((e: any) => e.type !== "pcb_silkscreen_text" || ["U1", "U_DDR"].includes(e.text)) // 0402 designators do not fit; the assembly data carries them
const errs = cj.filter((e) => e.type.includes("error")); const kinds: Record<string, number> = {}; for (const e of errs) kinds[e.type] = (kinds[e.type] ?? 0) + 1
// ---------- add the planned copper ----------
const ALL = ["top", "inner1", "inner2", "inner3", "inner4", "bottom"]; let n = 0
const VIA_HOLE = 0.1 // JLCPCB: 0.1 / 0.2 mm vias allowed for boards <= 1.0 mm thick with ENIG or OSP (this board: 1.0 mm, ENIG)
const via = (v: any, net: string) => cj.push({ type: "pcb_via", pcb_via_id: `m_via_${n++}`, x: v.x - CX, y: v.y - CY, hole_diameter: VIA_HOLE, outer_diameter: v.d, layers: ALL, from_layer: "top", to_layer: "bottom", net_name: net })
/** one pcb_trace through its layer changes, as core writes a routed trace: wire points and, between two layers, a via point */
const routed = (pts: { x: number; y: number; layer?: string; via?: boolean; from?: string; to?: string }[], w: number, net: string) => cj.push({ type: "pcb_trace", pcb_trace_id: `m_trace_${n++}`, net_name: net,
  route: pts.map((p) => p.via ? { route_type: "via", x: p.x - CX, y: p.y - CY, from_layer: p.from, to_layer: p.to } : { route_type: "wire", x: p.x - CX, y: p.y - CY, width: w, layer: p.layer }) })
const trace = (pts: any[], layer: string, w: number, net: string) => cj.push({ type: "pcb_trace", pcb_trace_id: `m_trace_${n++}`, net_name: net, route: pts.map((p) => ({ route_type: "wire", x: p.x - CX, y: p.y - CY, width: w, layer })) })
// the DDR block exactly as routed and verified (ddr-route/out/module6)
{ const ddr = await Bun.file(process.env.DDR ?? import.meta.dir + "/ddr/ddr-cpu-ram.routed.json").json(), names: Record<string, string> = await Bun.file(import.meta.dir + "/ddr/net-names.json").json()
  for (const t of ddr.traces) { if (!t.pcb_trace_id.startsWith("ddr_lane_")) continue; const net = names[t.connection_name]
    routed(t.route.map((p: any) => p.route_type === "via" ? { via: true, x: p.x, y: p.y, from: p.from_layer, to: p.to_layer } : { x: p.x, y: p.y, layer: p.layer }), 0.102, net)
    for (const p of t.route) if (p.route_type === "via") via({ x: p.x, y: p.y, d: p.via_diameter ?? 0.3 }, net) } }
for (const v of plan.vias as any[]) via(v, v.net)
for (const p of plan.paths as any[]) trace(p.pts, p.layer, p.w, p.net)
for (const [name, r] of Object.entries(routes.nets) as any) { // layer runs that meet at a via are one trace
  let run: any[] = []
  const flush = () => { if (run.length > 1) routed(run, 0.1, name); run = [] }
  for (const s of r.segs) { const last = run[run.length - 1], first = s.pts[0]
    if (last && last.layer !== s.layer && Math.hypot(last.x - first.x, last.y - first.y) < 1e-3 && [...r.vias, ...plan.vias].some((v: any) => Math.hypot(v.x - first.x, v.y - first.y) < 1e-3)) run.push({ via: true, x: first.x, y: first.y, from: last.layer, to: s.layer })
    else flush()
    run.push(...s.pts.map((p: any) => ({ x: p.x, y: p.y, layer: s.layer }))) }
  flush(); for (const v of r.vias) via(v, name) }
// big shapes first: a Gerber consumer draws each shape dark and then clears its holes, which would wipe a small shape drawn earlier inside such a hole
for (const p of [...pours].sort((a, b) => b.area - a.area)) cj.push({ type: "pcb_copper_pour", pcb_copper_pour_id: `m_pour_${n++}`, shape: "brep", layer: p.layer, net_name: p.net, covered_with_solder_mask: true,
  brep_shape: { outer_ring: { vertices: p.outer.map((q: any) => ({ x: q.x - CX, y: q.y - CY })) }, inner_rings: p.holes.map((h: any[]) => ({ vertices: h.map((q) => ({ x: q.x - CX, y: q.y - CY })) })) } })
// ---------- the planned copper joined to the netlist records ----------
// In the shape core gives copper it routes: a pcb_trace names its connection (the source_net, or the source_trace of a
// two-pad net), its source_trace, the pcb_ports it ends on (also on the route's end points) and its subcircuit; a via
// names a pcb_trace it sits on and carries the net's connectivity key; a pour names its source_net.
{ const compName = new Map(cj.filter((e) => e.type === "source_component").map((e) => [e.source_component_id, e.name]))
  const portOf = new Map<string, any>() // "REF.label" -> source_port, under every name the port goes by
  for (const p of cj.filter((e) => e.type === "source_port")) for (const h of [p.name, ...(p.port_hints ?? [])]) portOf.set(`${compName.get(p.source_component_id)}.${h}`, p)
  const pcbPort = new Map(cj.filter((e) => e.type === "pcb_port").map((e) => [e.source_port_id, e.pcb_port_id]))
  const srcNet = new Map(cj.filter((e) => e.type === "source_net").map((e) => [e.name, e])), srcTraces = cj.filter((e) => e.type === "source_trace")
  type Link = { connection: string; key?: string; sub?: string; netId?: string; traceOfPort: Map<string, string>; first: string }
  const links = new Map<string, Link>(); let unlinked: string[] = []
  for (const [net, pads] of padsOfNet) { const ports = pads.map((p) => portOf.get(p)).filter(Boolean); const ids = new Set(ports.map((p) => p.source_port_id))
    const sn = srcNet.get(net)
    const mine = sn ? srcTraces.filter((t) => (t.connected_source_net_ids ?? []).includes(sn.source_net_id)) : srcTraces.filter((t) => t.connected_source_port_ids.length === ids.size && t.connected_source_port_ids.every((i: string) => ids.has(i)))
    if (!mine.length) { unlinked.push(net); continue }
    links.set(net, { connection: sn ? sn.source_net_id : mine[0].source_trace_id, key: (sn ?? mine[0]).subcircuit_connectivity_map_key, sub: (sn ?? mine[0]).subcircuit_id, netId: sn?.source_net_id,
      traceOfPort: new Map(mine.flatMap((t) => t.connected_source_port_ids.map((i: string) => [pcbPort.get(i)!, t.source_trace_id] as [string, string]))), first: mine[0].source_trace_id }) }
  // the pad a trace end sits on, on its layer
  const pads = cj.filter((e) => e.type === "pcb_smtpad" && e.pcb_port_id)
  const padAt = (x: number, y: number, layer: string) => pads.find((p) => p.layer === layer && (p.shape === "circle" ? Math.hypot(p.x - x, p.y - y) <= p.radius + 1e-6 : Math.abs(p.x - x) <= (p.width ?? 0) / 2 + 1e-6 && Math.abs(p.y - y) <= (p.height ?? 0) / 2 + 1e-6))?.pcb_port_id
  const serial = new Map<string, number>(), at = new Map<string, string>(), key = (net: string, x: number, y: number) => `${net}|${x.toFixed(3)}|${y.toFixed(3)}`
  let ended = 0, onTrace = 0
  for (const t of cj) { if (t.type !== "pcb_trace" || !t.net_name) continue; const link = links.get(t.net_name); if (!link) continue
    const k = serial.get(link.connection) ?? 0; serial.set(link.connection, k + 1); t.pcb_trace_id = `${link.connection}_${k}`; t.connection_name = link.connection; t.subcircuit_id = link.sub
    const wires = t.route.filter((p: any) => p.route_type === "wire"), first = wires[0], last = wires[wires.length - 1], a = padAt(first.x, first.y, first.layer), b = padAt(last.x, last.y, last.layer)
    if (a) first.start_pcb_port_id = a; if (b) last.end_pcb_port_id = b
    t.connectsTo = [...new Set([a, b].filter(Boolean))]; if (t.connectsTo.length) ended++
    t.source_trace_id = (a && link.traceOfPort.get(a)) ?? (b && link.traceOfPort.get(b)) ?? link.first
    for (const p of t.route) at.set(key(t.net_name, p.x, p.y), t.pcb_trace_id) }
  for (const v of cj) { if (v.type !== "pcb_via" || !v.net_name) continue; const link = links.get(v.net_name); if (!link) continue
    v.subcircuit_id = link.sub; v.subcircuit_connectivity_map_key = link.key; const t = at.get(key(v.net_name, v.x, v.y)); if (t) { v.pcb_trace_id = t; onTrace++ } }
  for (const p of cj) { if (p.type !== "pcb_copper_pour") continue; const link = links.get(p.net_name); if (link) { p.subcircuit_id = link.sub; if (link.netId) p.source_net_id = link.netId } }
  console.log(`netlist: ${padsOfNet.size} nets (${srcNet.size} source_net, ${srcTraces.length} source_trace), ${ended} traces ending on a pad, ${onTrace} vias on a trace` + (unlinked.length ? `; NOT linked: ${unlinked.join(", ")}` : "")) }
// Virtual route anchors carry netlist endpoints; they have no manufactured lands or stencil openings.
const virtualSources=new Set(cj.filter(e=>e.type==="source_component"&&e.name?.startsWith("TP_")).map(e=>e.source_component_id))
const virtualComponents=new Set(cj.filter(e=>e.type==="pcb_component"&&virtualSources.has(e.source_component_id)).map(e=>e.pcb_component_id))
for(let i=cj.length-1;i>=0;i--)if(["pcb_smtpad","pcb_solder_paste"].includes(cj[i].type)&&virtualComponents.has(cj[i].pcb_component_id))cj.splice(i,1)
await Bun.write(dir + "/dist/module.circuit.json", JSON.stringify(cj))
assertRenderedDdrFreeze()
const count = (t: string) => cj.filter((e) => e.type === t).length
console.log(`rendered in ${((performance.now() - t0) / 1e3).toFixed(0)}s: components ${count("pcb_component")}, pads ${count("pcb_smtpad")}, traces ${count("pcb_trace")}, vias ${count("pcb_via")}, pours ${count("pcb_copper_pour")}; errors ${JSON.stringify(kinds)}`)
for (const e of errs.slice(0, 5)) console.log("  ", (e.message ?? "").slice(0, 200))
