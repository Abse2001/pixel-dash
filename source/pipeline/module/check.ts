import { createHash } from "node:crypto"
// Whole-board check of module/dist/module.circuit.json, from the rendered geometry (not the planner's model):
// 1. every pad sits where the planner assumed, 2. copper of different nets keeps its clearance on every layer,
// 3. every net is one connected piece (outer copper, vias, inner pours), 4. nothing is left unconnected.
import { Board, disc, seg, rect, gap, type Item, type Layer } from "./geom"
const dir = import.meta.dir
const cj: any[] = await Bun.file(process.env.CJ ?? dir + "/dist/module.circuit.json").json(), plan = await Bun.file(dir + "/plan.json").json()
const routes = await Bun.file(dir + "/routes.json").json(), names: Record<string, string> = await Bun.file(dir + "/ddr/net-names.json").json()
const E = plan.edge, CX = (E.x0 + E.x1) / 2, CY = (E.y0 + E.y1) / 2, MIN = +(process.env.MIN ?? 0.09)
const out: string[] = []; let fail = 0; const bad = (m: string) => { out.push("FAIL  " + m); fail++ }, ok = (m: string) => out.push("PASS  " + m)
// ---------- nets of pads ----------
const sc = new Map(cj.filter((e) => e.type === "source_component").map((e) => [e.source_component_id, e.name])), pc = new Map(cj.filter((e) => e.type === "pcb_component").map((e) => [e.pcb_component_id, sc.get(e.source_component_id)]))
const sp = new Map(cj.filter((e) => e.type === "source_port").map((e) => [e.source_port_id, e])), pp = new Map(cj.filter((e) => e.type === "pcb_port").map((e) => [e.pcb_port_id, sp.get(e.source_port_id)]))
const padNet = new Map<string, string>() // "REF.pin" -> net
for (const [k, n] of Object.entries(plan.ballNet as Record<string, string>)) padNet.set(k, n)
for (const p of plan.parts) for (const [pin, n] of Object.entries(p.nets as Record<string, string>)) padNet.set(`${p.name}.${pin}`, n)
for (const p of plan.pins) if (p.role !== "SIG") padNet.set(`${p.conn}.${p.pin}`, p.role)
for (const [n, r] of Object.entries(routes.nets) as any) padNet.set(`${r.conn}.${r.pin}`, n)
const B = new Board(), LAY = ["top", "inner1", "inner2", "inner3", "inner4", "bottom"]
type It = Item & { id: number }; const all: It[] = []; const add = (s: any, layers: string[], net: string, kind: string, ref = "") => { const it = B.add({ ...s, layers: layers as Layer[], net, kind, ref }) as It; it.id = all.length; all.push(it); return it }
// pads
const labelOf = (port: any) => { const hints: string[] = port?.port_hints ?? []; return hints.find((h) => /^[A-Z]{1,2}\d+$/.test(h)) ?? hints.find((h) => /^pin\d+$/.test(h)) ?? port?.name }
let padCount = 0, open = 0
for (const p of cj.filter((e) => e.type === "pcb_smtpad")) { const ref = pc.get(p.pcb_component_id), port = pp.get(p.pcb_port_id), isBga = ref === "U1" || ref === "U_DDR", key = `${ref}.${isBga ? labelOf(port) : (port?.port_hints ?? []).find((h: string) => /^pin\d+$/.test(h)) ?? port?.name}`
  const net = padNet.get(key) ?? `open:${key}`; if (!padNet.has(key)) open++
  const x = p.x + CX, y = p.y + CY, s = p.shape === "circle" ? disc(x, y, p.radius) : rect(x, y, p.width, p.height, p.ccw_rotation ?? 0)
  add(s, [p.layer], net, "pad", key); padCount++ }
// planner's assumption about pad positions
{ let worst = 0; const items: Item[] = (await Bun.file(dir + "/plan-items.json").json()).items
  for (const it of all) { const m = items.find((q) => q.ref === it.ref && q.layers.length && (q.kind === "pad" || q.kind === "ball")); if (!m) continue; const c = (s: any) => ({ x: s.pts.reduce((a: number, p: any) => a + p.x, 0) / s.pts.length, y: s.pts.reduce((a: number, p: any) => a + p.y, 0) / s.pts.length }), a = c(it), b = c(m); worst = Math.max(worst, Math.hypot(a.x - b.x, a.y - b.y)); if (m.layers[0] !== it.layers[0]) bad(`pad ${it.ref} on ${it.layers[0]}, planned ${m.layers[0]}`) }
  const expectedCounts=new Map<string,number>(),actualCounts=new Map<string,number>()
  for(const q of items)if((q.kind==="pad"||q.kind==="ball")&&q.layers.length&&q.ref&&!q.ref.startsWith("TP_")){const ref=q.ref.split(".")[0];expectedCounts.set(ref,(expectedCounts.get(ref)??0)+1)}
  for(const q of all)if(q.kind==="pad"&&q.ref&&!q.ref.startsWith("TP_")){const ref=q.ref.split(".")[0];actualCounts.set(ref,(actualCounts.get(ref)??0)+1)}
  const absent=[...expectedCounts].filter(([ref,count])=>actualCounts.get(ref)!==count)
  ;(absent.length?bad:ok)(`all planned physical lands present (${expectedCounts.size} components${absent.length?"; mismatched: "+absent.map(([r,n])=>`${r} ${actualCounts.get(r)??0}/${n}`).join(", "):""})`)
  ;(worst < 0.002 ? ok : bad)(`rendered pads match the planned positions (${padCount} pads, worst offset ${worst.toFixed(4)} mm; ${open} pads without a net)`) }
// traces and vias
// The net of a copper record: its net_name, or (for copper tscircuit wrote itself) through its source links: the
// source_net of its source_trace, or the planned net of a pad that source_trace joins; a via through its trace, its
// source_net or its connectivity key.
const srcNetName = new Map(cj.filter((e) => e.type === "source_net").map((e) => [e.source_net_id, e.name as string]))
const netOfSourceTrace = new Map<string, string>(), netOfKey = new Map<string, string>()
for (const st of cj.filter((e) => e.type === "source_trace")) { let net = (st.connected_source_net_ids ?? []).map((i: string) => srcNetName.get(i)).find(Boolean)
  if (!net) for (const id of st.connected_source_port_ids ?? []) { const port = sp.get(id), ref = sc.get(port?.source_component_id); net = [port?.name, ...(port?.port_hints ?? [])].map((h) => padNet.get(`${ref}.${h}`)).find(Boolean); if (net) break }
  if (net) { netOfSourceTrace.set(st.source_trace_id, net); if (st.subcircuit_connectivity_map_key) netOfKey.set(st.subcircuit_connectivity_map_key, net) } }
for (const sn of cj.filter((e) => e.type === "source_net")) if (sn.subcircuit_connectivity_map_key) netOfKey.set(sn.subcircuit_connectivity_map_key, sn.name)
const traceNet = new Map<string, string>()
const netOf = (e: any): string | undefined => e.net_name ?? netOfSourceTrace.get(e.source_trace_id) ?? traceNet.get(e.pcb_trace_id) ?? srcNetName.get(e.source_net_id) ?? netOfKey.get(e.subcircuit_connectivity_map_key)
for (const t of cj.filter((e) => e.type === "pcb_trace")) { const net = netOf(t) ?? "?:" + t.pcb_trace_id; traceNet.set(t.pcb_trace_id, net)
  for (let i = 0; i < t.route.length; i++) { const a = t.route[i], b = t.route[i + 1]
    if (a.route_type === "via") continue // the barrel of a layer change is its pcb_via record (checked below to exist)
    if (b && b.route_type === "wire" && b.layer === a.layer) add(seg({ x: a.x + CX, y: a.y + CY }, { x: b.x + CX, y: b.y + CY }, a.width), [a.layer], net, "trace") } }
for (const v of cj.filter((e) => e.type === "pcb_via")) { let net = netOf(v)
  if (!net) { const near = all.find((i) => i.kind === "via" && Math.hypot(i.pts[0].x - v.x - CX, i.pts[0].y - v.y - CY) < 0.01); if (near) continue; net = "?:" + v.pcb_via_id }
  add(disc(v.x + CX, v.y + CY, v.outer_diameter / 2), LAY, net, "via") }
{ // nothing required may be missing, and no ball that needs a part may be left as a one-pad net
  const names = new Set([...pc.values()]), required = [...new Set(["U1","U_DDR",...plan.parts.filter((p:any)=>p.part!=="TESTPOINT").map((p:any)=>p.name)])], miss = required.filter((n: string) => !names.has(n))
  ;(miss.length ? bad : ok)(`required parts present (${required.length} checked)${miss.length ? ": MISSING " + miss.join(" ") : ""}`)
  const cnt = new Map<string, number>(); for (const it of all) if (it.kind === "pad") cnt.set(it.net, (cnt.get(it.net) ?? 0) + 1)
  // The two USB-ID stubs deliberately have one manufactured pad each.
  // Check the exact endpoints; never waive other single-pad nets.
  const expectedOpen = new Map([["USB0_ID", "U1.P16"], ["USB_ID_CARRIER", "J2.pin1"]])
  for (const [net, ref] of expectedOpen) {
    const lands = all.filter(it => it.kind === "pad" && it.net === net)
    ;(lands.length === 1 && lands[0].ref === ref ? ok : bad)(`deliberately isolated ${net}: only ${ref}`)
  }
  const lone = [...cnt].filter(([n, k]) => k === 1 && !n.startsWith("open:") && !n.startsWith("NC:") && !expectedOpen.has(n)).map(([n]) => n)
  ;(lone.length ? bad : ok)(`no unexpected single-pad net: ${lone.length ? lone.join(" ") : "none"}`) }
// ---------- clearance ----------
{ let min = 9, n = 0; const worst: string[] = []
  for (const a of all) for (const b of B.near(a, 0.2) as It[]) { if (b.id <= a.id || a.net === b.net || !a.layers.some((l) => b.layers.includes(l))) continue
    const g = gap(a, b); if (g < min) min = g; if (g < MIN - 1e-6) { n++; if (worst.length < 12) worst.push(`${g.toFixed(3)} ${a.net}(${a.kind}) / ${b.net}(${b.kind}) at (${a.pts[0].x.toFixed(2)}, ${a.pts[0].y.toFixed(2)})`) } }
  ;(n ? bad : ok)(`outer and via copper of different nets >= ${MIN} mm apart: ${n} below, minimum ${min.toFixed(3)} mm`); out.push(...worst.map((w) => "        " + w)) }
{ let min = 9, where = ""; const pads = all.filter((i) => i.kind === "pad") // assembly: pads of different parts on one side
  for (const a of pads) for (const b of B.near(a, 0.3) as It[]) { if (b.kind !== "pad" || b.id <= a.id || a.layers[0] !== b.layers[0] || a.ref!.split(".")[0] === b.ref!.split(".")[0]) continue; const g = gap(a, b); if (process.env.PADLIST && g < 0.18) console.log(`  pad gap ${g.toFixed(3)} ${a.ref} / ${b.ref}`); if (g < min) { min = g; where = `${a.ref} / ${b.ref}` } }
  ;(min < 0.18 - 1e-6 ? bad : ok)(`pads of different parts on the same side >= 0.18 mm apart (JLCPCB 0402-0402 spacing; 0.15 mm pad rule): minimum ${min.toFixed(3)} mm (${where})`) }
{ const hs = all.filter((i) => i.kind === "via"); let min = 9, n = 0, where = "" // drill hits: none doubled, none closer than 0.2 mm wall to wall
  for (const a of hs) for (const b of B.near(a, 0.3) as It[]) { if (b.kind !== "via" || b.id <= a.id) continue; const dd = Math.hypot(a.pts[0].x - b.pts[0].x, a.pts[0].y - b.pts[0].y) - 0.1; if (dd < min) { min = dd; where = `(${(a.pts[0].x - CX).toFixed(2)}, ${(a.pts[0].y - CY).toFixed(2)}) ${a.net}/${b.net}` } if (dd < 0.3 - 1e-6) n++ }
  ;(n ? bad : ok)(`drill holes >= 0.30 mm wall to wall: ${n} pairs closer, minimum ${min.toFixed(3)} mm at ${where} (${hs.length} holes)`) }
{ const vs = cj.filter((e) => e.type === "pcb_via"), part = vs.filter((v) => (v.layers ?? []).length !== 6).length /* a through via spans every layer, whichever two its trace uses */, at = new Set(vs.map((v) => `${v.x.toFixed(3)},${v.y.toFixed(3)}`)), inTrace = cj.filter((e) => e.type === "pcb_trace").flatMap((t) => t.route).filter((p: any) => p.route_type === "via" && !at.has(`${p.x.toFixed(3)},${p.y.toFixed(3)}`)).length
  ;(part || inTrace ? bad : ok)(`through vias only (no blind or buried vias): ${vs.length} vias, ${part} that do not span top to bottom, ${inTrace} layer changes of a trace without a via record`) }
{ let min = 9, n = 0, where = "" // JLCPCB: via hole to other copper >= 0.2 mm (holes are 0.1 mm)
  for (const v of all.filter((i) => i.kind === "via")) { const hole = disc(v.pts[0].x, v.pts[0].y, 0.05); for (const o of B.near(hole, 0.25) as It[]) { if (o.net === v.net) continue; const g = gap(hole, o); if (g < min) { min = g; where = `(${(v.pts[0].x - CX).toFixed(2)}, ${(v.pts[0].y - CY).toFixed(2)}) ${v.net} / ${o.net} ${o.kind}` } if (g < 0.2 - 1e-6) { n++; if (process.env.LIST) console.log(`  hole ${g.toFixed(5)} (${(v.pts[0].x - CX).toFixed(3)}, ${(v.pts[0].y - CY).toFixed(3)}) ${v.net} / ${o.net} ${o.kind}`) } } }
  ;(n ? bad : ok)(`via hole wall to copper of other nets >= 0.20 mm (outer layers and via pads): ${n} below, minimum ${min.toFixed(3)} mm at ${where}`) }
{ let min = 9, where = "" // JLCPCB assembly: other parts on the BGA side stay 1 mm from the BGA bodies
  const bga = [rect(-44.8, 15.15, 15, 15), rect(-70, 15.15, 14, 9)]
  for (const a of all.filter((i) => i.kind === "pad" && i.layers[0] === "top" && !/^U(1|_DDR)\./.test(i.ref!))) for (const b of bga) { const g = gap(a, b); if (g < min) { min = g; where = a.ref! } }
  ;(min < 1.0 - 1e-6 ? bad : ok)(`top-side parts >= 1.0 mm from the BGA bodies: minimum ${min.toFixed(2)} mm (${where})`) }
// Mounting screws and spacers need physical clearance, in addition to electrical DRC.
{ let min=Infinity,where="",badVias=0
  for(const h of plan.holes) for(const it of all) {
    if(it.kind === "pad") {const d=gap(it,disc(h.x,h.y,2.5));if(d<min){min=d;where=it.ref!}}
    if(it.kind === "via" && gap(it,disc(h.x,h.y,h.d/2))<.5-1e-6)badVias++
  }
  ;(min < -1e-6 ? bad : ok)(`component pads clear 5 mm mounting-screw keepouts: minimum ${min.toFixed(3)} mm at ${where}`)
  ;(badVias ? bad : ok)(`via copper >= 0.50 mm from mounting-hole walls: ${badVias} violations`)
}
// ---------- pours ----------
const pours = cj.filter((e) => e.type === "pcb_copper_pour").map((p) => ({ layer: p.layer, net: netOf(p), outer: p.brep_shape.outer_ring.vertices.map((v: any) => ({ x: v.x + CX, y: v.y + CY })), holes: p.brep_shape.inner_rings.map((r: any) => r.vertices.map((v: any) => ({ x: v.x + CX, y: v.y + CY }))) }))
const pip = (q: any, poly: any[]) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) if ((poly[i].y > q.y) !== (poly[j].y > q.y) && q.x < ((poly[j].x - poly[i].x) * (q.y - poly[i].y)) / (poly[j].y - poly[i].y) + poly[i].x) c = !c; return c }
const pb = pours.map((p) => ({ x0: Math.min(...p.outer.map((v: any) => v.x)), x1: Math.max(...p.outer.map((v: any) => v.x)), y0: Math.min(...p.outer.map((v: any) => v.y)), y1: Math.max(...p.outer.map((v: any) => v.y)) }))
const inPour = (q: any, k: number) => q.x > pb[k].x0 && q.x < pb[k].x1 && q.y > pb[k].y0 && q.y < pb[k].y1 && pip(q, pours[k].outer) && !pours[k].holes.some((h: any[]) => pip(q, h))
{ let n = 0; const ex: string[] = []
  for (const v of all.filter((i) => i.kind === "via")) for (let k = 0; k < pours.length; k++) { if (pours[k].net === v.net) continue; const c = v.pts[0], R = v.r + 0.1
    if (c.x < pb[k].x0 - R || c.x > pb[k].x1 + R || c.y < pb[k].y0 - R || c.y > pb[k].y1 + R) continue
    for (let a = 0; a < 16; a++) if (inPour({ x: c.x + R * Math.cos(a * Math.PI / 8), y: c.y + R * Math.sin(a * Math.PI / 8) }, k)) { n++; if (ex.length < 6) ex.push(`${v.net} via at (${c.x.toFixed(2)}, ${c.y.toFixed(2)}) vs ${pours[k].net} on ${pours[k].layer}`); break } }
  ;(n ? bad : ok)(`inner copper keeps >= 0.10 mm from the via pads of other nets: ${n} violations (${pours.length} copper shapes)`); out.push(...ex.map((w) => "        " + w)) }
{ let n = 0; const ex: string[] = [] // inner-layer signal traces against the plane copper
  for (const t of all.filter((i) => i.kind === "trace" && i.layers[0].startsWith("inner"))) for (let k = 0; k < pours.length; k++) { if (pours[k].layer !== t.layers[0] || pours[k].net === t.net) continue
    const [a, b] = t.pts, L = Math.hypot(b.x - a.x, b.y - a.y) || 1, ux = (b.x - a.x) / L, uy = (b.y - a.y) / L, R = t.r + 0.1; let hit = false
    for (let s = 0; s <= L && !hit; s += 0.05) for (const sg of [-1, 1]) if (inPour({ x: a.x + ux * s - uy * R * sg, y: a.y + uy * s + ux * R * sg }, k)) hit = true
    if (hit) { n++; if (ex.length < 6) ex.push(`${t.net} at (${a.x.toFixed(2)}, ${a.y.toFixed(2)}) vs ${pours[k].net} on ${pours[k].layer}`) } }
  ;(n ? bad : ok)(`inner-layer signal traces keep >= 0.10 mm from plane copper: ${n} violations`); out.push(...ex.map((w) => "        " + w)) }
// ---------- connectivity ----------
{
  // A via annulus can touch a plane while its centre is outside it. Repair traces can
  // also enter planes directly. Use full rendered metal, rather than centre-only tests.
  const exactPath=process.env.EXACT_REPORT ?? dir+"/dist/exact-native-connectivity.json"
  if(await Bun.file(exactPath).exists())await Bun.file(exactPath).delete()
  const circuitPath=process.env.CJ ?? dir+"/dist/module.circuit.json"
  const result=Bun.spawnSync([process.env.PCB_PYTHON ?? "python3",dir+"/check-rendered-connectivity.py"],{env:{...process.env,FEASIBILITY_CIRCUIT:circuitPath}})
  if(!await Bun.file(exactPath).exists())throw Error("Exact copper checker failed: "+result.stdout.toString()+result.stderr.toString())
  const exact=await Bun.file(exactPath).json()
  const hash=createHash("sha256").update(await Bun.file(circuitPath).text()).digest("hex")
  if(exact.circuitSha256!==hash)throw Error("Exact copper report is stale")
  if(![0,1].includes(result.exitCode))throw Error("Exact copper checker failed: "+result.stderr.toString())
  await Bun.write(process.env.NATIVE_REPORT ?? dir+"/dist/native-connectivity.json",JSON.stringify(exact.components))
  const split=Object.entries(exact.disconnectedNets) as [string,number][]
  if(process.env.SPLIT)for(const [net,count] of split)console.log("  disconnected",net,count,"pieces")
  ;(exact.shorts.length?bad:ok)(`no copper of different nets touches (${exact.shorts.length} contacts)`)
  ;(split.length?bad:ok)(`every net is one connected piece: ${exact.netCount-split.length}/${exact.netCount} nets${split.length?"; split: "+split.map(([n,c])=>`${n}(${c})`).join(" "):""}`)
  const present=new Set(exact.components.map((q:any)=>q.net)),want=new Set(Object.values(plan.ballNet) as string[])
  const missing=[...want].filter(n=>!present.has(n));if(missing.length)bad("nets without copper: "+missing.join(" "))
  const noPin=(plan.signals as any[]).filter(s=>!routes.nets[s.name]).map(s=>s.name)
  ;(noPin.length?bad:ok)(`all ${plan.signals.length} CM4 connector signals reach their pin${noPin.length?" - missing: "+noPin.join(" "):""}`)
}
// ---------- CM4 form factor, from the rendered board against Raspberry Pi's own data ----------
// Reference: the CM4 footprint of the CM4IO carrier (cm4/cm4io-receptacle.json, from CM4IO-KiCAD) and the pin table of
// the CM4 datasheet (cm4/cm4-pins.json, Table 6). The carrier's footprint is seen from the carrier's top, which is
// also the view from the module's top when the module sits on it (same viewing direction, no mirror). Turned so J1
// lies along the north edge: X = west edge + 3.5 - y_kicad, Y = north edge - 3.5 - x_kicad.
{ const ref = await Bun.file(dir + "/cm4/cm4io-receptacle.json").json(), map = (await Bun.file(dir + "/cm4/cm4-map.json").json()).pins
  const cm4Name: Record<string, string> = Object.fromEntries(((await Bun.file(dir + "/cm4/cm4-pins.json").json()) as any[]).map((r) => [String(r.pin), r.cm4]))
  const board = cj.find((e) => e.type === "pcb_board")
  const out = (board?.outline ?? []) as { x: number; y: number }[]
  const close = (actual: number, expected: number) => Math.abs(actual - expected) < 1e-6
  const corners = [[-27.5, 20], [27.5, 20], [27.5, -20], [-27.5, -20]]
  const rectangular = out.length === 0 || (
    out.length === 4 &&
    corners.every(([x, y]) => out.some((p) => close(p.x, x) && close(p.y, y))) &&
    out.every((p, i) => {
      const next = out[(i + 1) % out.length]
      return close(p.x, next.x) || close(p.y, next.y)
    })
  )
  const outlineOk = board && close(board.width, 55) && close(board.height, 40) &&
    close(board.center.x, 0) && close(board.center.y, 0) && rectangular
  ;(outlineOk ? ok : bad)(`CM4 outline 55 x 40 mm (datasheet 3.1): rendered ${board?.width} x ${board?.height} mm`)
  const X0 = E.x0, Y1 = E.y1
  const toBoard = (kx: number, ky: number) => ({ x: X0 + 3.5 - ky, y: Y1 - 3.5 - kx })
  const holes = cj.filter((e) => e.type === "pcb_hole").map((e) => ({ x: e.x + CX, y: e.y + CY, d: e.hole_diameter }))
  const holeMiss = (ref.holes as number[][]).map(([kx, ky]) => toBoard(kx, ky)).filter((q) => !holes.some((o) => Math.hypot(o.x - q.x, o.y - q.y) < 0.01 && Math.abs(o.d - ref.drill) < 1e-6))
  ;(holes.length === 4 && !holeMiss.length ? ok : bad)(`4 mounting holes, ${ref.drill} mm, at the CM4IO footprint's positions (3.5 mm inset): ${holes.length} holes, ${holeMiss.length} missing`)
  // every header pad n over receptacle land n: same position along the row, same side of the connector centre line,
  // and the two connector centre lines equal (header rows +-1.355 mm, receptacle rows -2.00 / +1.08 from x_kicad = -0.46)
  const conn = new Map(cj.filter((e) => e.type === "pcb_component").map((e) => [e.pcb_component_id, e]))
  let worst = 0, side = 0, n = 0, layerBad = 0
  for (const p of cj.filter((e) => e.type === "pcb_smtpad")) { const ref0 = pc.get(p.pcb_component_id); if (ref0 !== "J1" && ref0 !== "J2") continue
    const pin = ((pp.get(p.pcb_port_id)?.port_hints ?? []) as string[]).find((s) => /^pin\d+$/.test(s)); if (!pin) continue
    const cm = +pin.slice(3) + (ref0 === "J2" ? 100 : 0), [kx, ky] = ref.pads[String(cm)], q = toBoard(kx, ky), cRow = ref0 === "J1" ? toBoard(-0.46, 0).y : toBoard(33.46, 0).y
    const c = conn.get(p.pcb_component_id); if (p.layer !== "bottom" || c.layer !== "bottom") layerBad++
    const x = p.x + CX, y = p.y + CY; worst = Math.max(worst, Math.abs(x - q.x), Math.abs(Math.abs(y - cRow) - 1.355)); if (Math.sign(y - cRow) !== Math.sign(q.y - cRow)) side++; n++ }
  ;(n === 200 && worst < 0.005 && !side && !layerBad ? ok : bad)(`CM4 connectors: ${n} header pads on the bottom side over their CM4IO receptacle lands (worst offset ${worst.toFixed(4)} mm, ${side} on the wrong row, ${layerBad} not on the bottom)`)
  // the net on every connector pin against the CM4 pin map, and the pin map against the datasheet table and the CM4IO carrier
  let wrong: string[] = []
  for (let cm = 1; cm <= 200; cm++) { const key = `${cm > 100 ? "J2" : "J1"}.pin${cm > 100 ? cm - 100 : cm}`, want = map[String(cm)].net, got = padNet.get(key) ?? null
    if ((want ?? null) !== got) wrong.push(`${cm}: ${got} (map ${want})`)
    if (map[String(cm)].cm4 !== cm4Name[String(cm)]) wrong.push(`${cm}: map name ${map[String(cm)].cm4} != datasheet ${cm4Name[String(cm)]}`)
    const carrier = ref.carrierNets[String(cm)], dsGnd = cm4Name[String(cm)] === "GND", ds5 = cm4Name[String(cm)].startsWith("+5V")
    if ((carrier === "GND") !== dsGnd || /\+5v$/i.test(carrier) !== ds5) wrong.push(`${cm}: datasheet ${cm4Name[String(cm)]} / CM4IO net ${carrier}`)
    if (dsGnd !== (want === "GND") || ds5 !== (want === "VIN_5V")) wrong.push(`${cm}: ${cm4Name[String(cm)]} carries ${want}`) }
  ;(wrong.length ? bad : ok)(`CM4 pin nets: all 200 pins as the pin map (cm4/cm4-map.json); GND and +5 V pins as the datasheet and the CM4IO carrier${wrong.length ? " - " + wrong.slice(0, 10).join("; ") : ""}`)
  // routed signals end on the pin the map gives them
  const mis = Object.entries(routes.nets as Record<string, any>).filter(([net, r]) => { if (r.internal) return false; const cm = +r.pin.slice(3) + (r.conn === "J2" ? 100 : 0); return map[String(cm)].net !== net }).map(([n]) => n)
  ;(mis.length ? bad : ok)(`every routed signal ends on its CM4 pin${mis.length ? ": " + mis.join(" ") : ""}`) }
console.log(out.join("\n")); console.log(fail ? `MODULE RESULT: FAIL (${fail})` : "MODULE RESULT: PASS")

const boardCheckPath = process.env.BOARD_CHECK_REPORT ?? dir + (process.env.CJ ? "/dist/package-native-check.json" : "/dist/native-check.json")
const sha = async (path: string) => createHash("sha256").update(await Bun.file(path).text()).digest("hex")
await Bun.write(boardCheckPath, JSON.stringify({ passed: fail === 0, failures: fail, checks: out,
  circuitSha256: await sha(process.env.CJ ?? dir + "/dist/module.circuit.json"),
  checkerSha256: await sha(dir + "/check.ts"),
  inputsSha256: Object.fromEntries(await Promise.all(["plan", "routes", "pours"].map(async k => [k, await sha(dir + "/" + k + ".json")]))) }, null, 2) + "\n")
process.exitCode = fail ? 1 : 0
