// Writes module/tsx/board-data.json: the checked board (plan.json, routes.json, pours.json, the DDR core route) as the
// data a plain tscircuit project needs (module/tsx/index.tsx), with every saved route starting and ending exactly on
// its pads as tscircuit places them (read from the rendered module/dist/module.circuit.json).
//   - netlist: the <trace> elements
//   - routes: complete saved routes of the signal nets (autoroutingphase pcbTracePaths)
//   - drops: saved escapes of the plane-net pads, pad to the via that takes it into its plane (fanout phase)
//   - vias: vias that no pad's path ends on (ground stitching, vias of a net beside its pads)
//   - pours: the inner-layer copper as outlines for <copperpour>
// Usage: bun module/tsx/gen.ts
const M = import.meta.dir + "/.."
const plan = await Bun.file(M + "/plan.json").json(), routes = await Bun.file(M + "/routes.json").json(), pours: any[] = await Bun.file(M + "/pours.json").json()
const ddr = await Bun.file(M + "/ddr/ddr-cpu-ram.routed.json").json(), names: Record<string, string> = await Bun.file(M + "/ddr/net-names.json").json()
const cj: any[] = await Bun.file(M + "/dist/module.circuit.json").json()
const E = plan.edge, CX = (E.x0 + E.x1) / 2, CY = (E.y0 + E.y1) / 2
type Pt = { x: number; y: number }
type Step = { route_type: "wire"; x: number; y: number; width: number; layer: string } | { route_type: "via"; x: number; y: number; from_layer: string; to_layer: string; via_diameter: number; via_hole_diameter: number }
// coordinates are carried at full precision: a rule met exactly on the checked board must stay met
const r5 = (v: number) => v, near = (a: Pt, b: Pt, tol = 1e-3) => Math.hypot(a.x - b.x, a.y - b.y) <= tol
const VIA = { via_diameter: 0.3, via_hole_diameter: 0.1 }
// ---------- pads as rendered ----------
const compName = new Map(cj.filter((e) => e.type === "source_component").map((e) => [e.source_component_id, e.name]))
const srcPort = new Map(cj.filter((e) => e.type === "source_port").map((e) => [e.source_port_id, e]))
const pcbPort = new Map(cj.filter((e) => e.type === "pcb_port").map((e) => [e.pcb_port_id, e]))
type Pad = { key: string; x: number; y: number; layer: string; hit: (p: Pt) => boolean }
const padByLabel = new Map<string, Pad>()
for (const s of cj.filter((e) => e.type === "pcb_smtpad" && e.pcb_port_id)) { const port = pcbPort.get(s.pcb_port_id), sp = srcPort.get(port.source_port_id), ref = compName.get(sp.source_component_id)
  const x = r5(port.x + CX), y = r5(port.y + CY)
  const hit = (p: Pt) => s.shape === "circle" ? Math.hypot(p.x - x, p.y - y) <= s.radius + 1e-6 : Math.abs(p.x - x) <= (s.width ?? 0) / 2 + 1e-6 && Math.abs(p.y - y) <= (s.height ?? 0) / 2 + 1e-6
  for (const h of [sp.name, ...(sp.port_hints ?? [])]) padByLabel.set(`${ref}.${h}`, { key: `${ref}.${sp.name}`, x, y, layer: s.layer, hit }) }
// ---------- nets of pads (as build.tsx) ----------
const padNet = new Map<string, string>()
for (const [k, net] of Object.entries(plan.ballNet as Record<string, string>)) padNet.set(k, net)
for (const p of plan.parts as any[]) for (const [pin, net] of Object.entries(p.nets as Record<string, string>)) padNet.set(`${p.name}.${pin}`, net)
for (const p of plan.pins as any[]) if (p.role !== "SIG") padNet.set(`${p.conn}.${p.pin}`, p.role)
for (const [net, r] of Object.entries(routes.nets) as any) padNet.set(`${r.conn}.${r.pin}`, net)
const padsOfNet = new Map<string, string[]>(); for (const [pad, net] of padNet) padsOfNet.set(net, [...(padsOfNet.get(net) ?? []), pad])
const sel = (pad: string) => { const [ref, pin] = pad.split("."); return `.${ref} > .${pin}` }
const pourNets = new Set(pours.map((p) => p.net))
const problems: string[] = []
const padOf = (label: string) => { const p = padByLabel.get(label); if (!p) problems.push(`no rendered pad for ${label}`); return p! }
// ---------- netlist ----------
// A plane net joins each of its pads to the named net. A signal net is the pad-to-pad links its saved routes follow
// (added below, one <trace> per route), which is what a saved path has to match.
const netlist: { name: string; from: string; to: string }[] = []
for (const [net, pads] of padsOfNet) if (pourNets.has(net)) pads.forEach((pad, k) => netlist.push({ name: `${net}__${k}`, from: sel(pad), to: `net.${net}` }))
// ---------- signal routes: one chain from pad to pad ----------
const wire = (p: Pt, layer: string, width: number): Step => ({ route_type: "wire", x: r5(p.x), y: r5(p.y), width, layer })
const via = (p: Pt, from: string, to: string): Step => ({ route_type: "via", x: r5(p.x), y: r5(p.y), from_layer: from, to_layer: to, ...VIA })
/** the chain with its two ends put exactly on the pads; reversed when it was drawn from `to` */
function ended(steps: Step[], a: Pad, b: Pad, net: string): Step[] | null {
  const layerAt = (s: Step, first: boolean) => s.route_type === "wire" ? s.layer : first ? s.from_layer : s.to_layer
  let chain = steps
  if (!a.hit(chain[0]) && a.hit(chain[chain.length - 1])) chain = [...chain].reverse().map((s) => s.route_type === "via" ? { ...s, from_layer: s.to_layer, to_layer: s.from_layer } : s)
  const first = chain[0], last = chain[chain.length - 1]
  if (!a.hit(first) || !b.hit(last) || layerAt(first, true) !== a.layer || layerAt(last, false) !== b.layer) { problems.push(`${net}: copper does not run from ${a.key} to ${b.key}`); return null }
  const w = (chain.find((s) => s.route_type === "wire") as any).width
  // tscircuit wants a path to start and end on its pads' centres as it placed them: a point there is added (a stub
  // inside the pad, under a micrometre where the copper already ends on the centre); no copper is moved
  const head = near(first, a, 1e-9) ? [] : [wire(a, a.layer, w)], tail = near(last, b, 1e-9) ? [] : [wire(b, b.layer, w)]
  const out = [...head, ...chain, ...tail]
  if (out[0].route_type !== "wire") out.unshift(wire(a, a.layer, w)); if (out[out.length - 1].route_type !== "wire") out.push(wire(b, b.layer, w))
  return out }
const routesOut: { net: string; link: string; connection: string; route: Step[] }[] = []
const viaTaken = new Set<string>(), vkey = (p: Pt) => `${p.x.toFixed(3)},${p.y.toFixed(3)}`
const addRoute = (net: string, from: string, to: string, steps: Step[]) => { const r = ended(steps, padOf(from), padOf(to), net); if (!r) return; const start = r[0], a = padOf(from)
  const startsAtFrom = near(start, a), b = padOf(to)
  const link = `${net}__${routesOut.filter((q) => q.net === net).length}`
  netlist.push({ name: link, from: sel(startsAtFrom ? a.key : b.key), to: sel(startsAtFrom ? b.key : a.key) })
  routesOut.push({ net, link, connection: sel(startsAtFrom ? a.key : b.key), route: r }); for (const s of r) if (s.route_type === "via") viaTaken.add(vkey(s)) }
const planVias = plan.vias as any[], viaByName = new Map(planVias.map((v) => [v.name, v]))
// DDR core
for (const t of ddr.traces) { if (!t.pcb_trace_id.startsWith("ddr_lane_")) continue; const net = names[t.connection_name], pads = padsOfNet.get(net)!
  addRoute(net, pads[0], pads[1], t.route.map((p: any) => p.route_type === "via" ? via(p, p.from_layer, p.to_layer) : wire(p, p.layer, 0.102))) }
// connector signals: layer runs that meet at a via are one chain
for (const [net, r] of Object.entries(routes.nets) as any) { const steps: Step[] = []; let broken = false
  for (const s of r.segs) { const last = steps[steps.length - 1] as any, first = s.pts[0]
    if (last && last.layer !== s.layer) { if (near(last, first) && r.vias.some((v: any) => near(v, first))) steps.push(via(first, last.layer, s.layer)); else broken = true }
    else if (last && !near(last, first)) broken = true
    for (const p of s.pts) steps.push(wire(p, s.layer, 0.1)) }
  if (broken) { problems.push(`${net}: its copper is not one chain`); continue }
  // an end that reaches its pad on another layer does so through the via in that pad
  const viaIn = (pad: Pad): Pt | undefined => [...r.vias, ...planVias.filter((v) => v.net === net)].find((v: any) => pad.hit(v))
  for (const label of [`U1.${r.ball}`, `${r.conn}.${r.pin}`]) { const pad = padOf(label)
    const first = steps[0] as any, last = steps[steps.length - 1] as any
    if (pad.hit(first) && first.layer !== pad.layer) { const v = viaIn(pad); if (v) steps.unshift(wire(v, pad.layer, 0.1), via(v, pad.layer, first.layer), wire(v, first.layer, 0.1)) }
    else if (pad.hit(last) && last.layer !== pad.layer) { const v = viaIn(pad); if (v) steps.push(wire(v, last.layer, 0.1), via(v, last.layer, pad.layer), wire(v, pad.layer, 0.1)) } }
  addRoute(net, `U1.${r.ball}`, `${r.conn}.${r.pin}`, steps) }
// the planner's local traces of nets without a plane
// two pad-to-via traces of a net without a plane that meet at one via (e.g. a pad on top and a capacitor on the bottom):
// one chain from the first pad through that via to the second
{ const byVia = new Map<string, any[]>(); for (const p of plan.paths as any[]) if (!pourNets.has(p.net) && String(p.to).startsWith("via:")) byVia.set(p.to, [...(byVia.get(p.to) ?? []), p])
  for (const [to, ps] of byVia) { const v = viaByName.get(to.slice(4)); if (ps.length !== 2 || !v) { problems.push(`${ps[0].net}: ${ps.length} traces end on ${to}`); continue }
    const [p, q] = ps, steps: Step[] = [...p.pts.map((r: Pt) => wire(r, p.layer, p.w)), wire(v, p.layer, p.w)]
    if (p.layer !== q.layer) steps.push(via(v, p.layer, q.layer))
    steps.push(wire(v, q.layer, q.w), ...[...q.pts].reverse().map((r: Pt) => wire(r, q.layer, q.w)))
    addRoute(p.net, p.from, q.from, steps) } }
// (one link drawn as several sections, one per layer, that meet at a via: one chain)
{ const links = new Map<string, any[]>()
  for (const p of plan.paths as any[]) { if (pourNets.has(p.net) || String(p.to).startsWith("via:")) continue; const k = `${p.net}|${p.from}|${p.to}`; links.set(k, [...(links.get(k) ?? []), p]) }
  for (const ps of links.values()) { const p0 = ps[0], steps: Step[] = []; let from = p0.from as string
    const v = viaByName.get(p0.from) // drawn from a ball's via: the chain starts on the ball and goes through that via
    if (v) { from = v.ball; const ball = padOf(from); steps.push(wire(ball, ball.layer, p0.w), wire(v, ball.layer, p0.w)); if (ball.layer !== p0.layer) steps.push(via(v, ball.layer, p0.layer)) }
    ps.forEach((p: any, i: number) => { if (i > 0 && ps[i - 1].layer !== p.layer) steps.push(via(p.pts[0], ps[i - 1].layer, p.layer)); for (const q of p.pts) steps.push(wire(q, p.layer, p.w)) })
    addRoute(p0.net, from, p0.to, steps) } }
// A saved path has to start on a pad that only its own link uses (tscircuit finds the link by that pad): a route
// that starts on a pad shared with another link of its net is turned round.
function orientRoutes() { const uses = new Map<string, number>()
  for (const t of netlist) if (!t.to.startsWith("net.")) for (const p of [t.from, t.to]) uses.set(p, (uses.get(p) ?? 0) + 1)
  for (const r of routesOut) { const link = netlist.find((t) => t.name === r.link)!
    if (uses.get(r.connection) === 1 || link.to.startsWith("net.")) continue
    const otherEnd = link.from === r.connection ? link.to : link.from
    if (uses.get(otherEnd) !== 1) { problems.push(`${r.net}: both ends of the link ${link.from} - ${link.to} are shared with other links`); continue }
    r.route = [...r.route].reverse().map((s) => s.route_type === "via" ? { ...s, from_layer: s.to_layer, to_layer: s.from_layer } : s); r.connection = otherEnd } }
// two pads on opposite sides joined by nothing but the via they share
{ const routed = new Set(routesOut.map((r) => r.connection))
  for (const [net, pads] of padsOfNet) { if (pourNets.has(net) || pads.some((p) => routed.has(sel(padOf(p).key)))) continue
    if (pads.length !== 2) { problems.push(`${net}: ${pads.length} pads and no copper`); continue }
    const [a, b] = pads.map(padOf), v = planVias.find((q) => q.net === net && a.hit(q) && b.hit(q))
    if (!v || a.layer === b.layer) { problems.push(`${net}: no copper between ${pads.join(" and ")}`); continue }
    addRoute(net, pads[0], pads[1], [wire(a, a.layer, 0.2), wire(v, a.layer, 0.2), via(v, a.layer, b.layer), wire(v, b.layer, 0.2), wire(b, b.layer, 0.2)]) } }
// a net whose links form a tree with a link between two inner pads (no end of it only its own) cannot be told apart by
// its routes' first pads: its pads join the named net instead, and each route starts on the pad farther from the tree's root
{ const uses = new Map<string, number>(); for (const t of netlist) if (!t.to.startsWith("net.")) for (const p of [t.from, t.to]) uses.set(p, (uses.get(p) ?? 0) + 1)
  const stuck = new Set(netlist.filter((t) => !t.to.startsWith("net.") && uses.get(t.from)! > 1 && uses.get(t.to)! > 1).map((t) => routesOut.find((r) => r.link === t.name)?.net).filter(Boolean) as string[])
  for (const net of stuck) { const rs = routesOut.filter((r) => r.net === net), ls = rs.map((r) => netlist.find((t) => t.name === r.link)!)
    const deg = new Map<string, number>(); for (const t of ls) for (const p of [t.from, t.to]) deg.set(p, (deg.get(p) ?? 0) + 1)
    const root = [...deg].sort((a, b) => b[1] - a[1])[0][0], depth = new Map([[root, 0]])
    for (let grew = true; grew; ) { grew = false; for (const t of ls) for (const [a, b] of [[t.from, t.to], [t.to, t.from]]) if (depth.has(a) && !depth.has(b)) { depth.set(b, depth.get(a)! + 1); grew = true } }
    rs.forEach((r, i) => { const t = ls[i], child = depth.get(t.from)! > depth.get(t.to)! ? t.from : t.to
      if (r.connection !== child) { r.route = [...r.route].reverse().map((s) => s.route_type === "via" ? { ...s, from_layer: s.to_layer, to_layer: s.from_layer } : s); r.connection = child } })
    const pads = [...deg.keys()]; for (const t of ls) netlist.splice(netlist.indexOf(t), 1)
    pads.forEach((pad, k) => netlist.push({ name: `${net}__n${k}`, from: pad, to: `net.${net}` }))
    for (const r of rs) r.link = netlist.find((t) => t.from === r.connection && t.to === `net.${net}`)!.name } }
orientRoutes()
// ---------- plane nets: every pad to the via that takes it into its plane ----------
const drops: { connection: string; route: Step[] }[] = []
const other = (layer: string) => (layer === "top" ? "bottom" : "top")
for (const [net, pads] of padsOfNet) { if (!pourNets.has(net)) continue
  for (const label of pads) { const pad = padOf(label); if (!pad) continue
    if (routesOut.some((r) => r.net === net && [r.route[0], r.route[r.route.length - 1]].some((q) => pad.hit(q)))) continue // reached by its saved route
    const inPad = planVias.filter((v) => v.net === net && pad.hit(v)).sort((a, b) => Math.hypot(a.x - pad.x, a.y - pad.y) - Math.hypot(b.x - pad.x, b.y - pad.y))
    const route: Step[] = [wire(pad, pad.layer, 0.2)]
    if (inPad.length) { const v = inPad[0]; route.push(wire(v, pad.layer, 0.2))
      const at = v // the via stays where it was placed
      if (!viaTaken.has(vkey(v))) { viaTaken.add(vkey(v)); route.push(via(at, pad.layer, other(pad.layer)), wire(at, other(pad.layer), 0.2)) }
    } else { // a local trace of the planner leads from the pad to a via of the net
      const path = (plan.paths as any[]).find((p) => p.net === net && (p.to === label || p.from === label))
      if (!path) { problems.push(`${net}: pad ${label} has no via and no trace`); continue }
      const pts = path.to === label ? [...path.pts].reverse() : path.pts
      for (const q of pts) route.push(wire(q, path.layer, path.w)) }
    drops.push({ connection: sel(pad.key), route }) } }
// ---------- vias no path ends on ----------
const vias = planVias.filter((v) => !viaTaken.has(vkey(v))).map((v) => ({ name: v.name, x: r5(v.x), y: r5(v.y), d: v.d, hole: v.hole, net: v.net, pad: v.ball && !pourNets.has(v.net) ? sel(v.ball) : undefined }))
for (const [net, r] of Object.entries(routes.nets) as any) for (const v of r.vias) if (!viaTaken.has(vkey(v))) problems.push(`${net}: via at (${v.x}, ${v.y}) is on no route`)
// ---------- pours: each shape with its holes as one outline ----------
// <copperpour> takes a single outline, so every hole is joined to the outside by a zero-width cut (a keyhole): the
// copper is the same, and tscircuit's own clearance step then has nothing left to remove.
const signedArea = (r: Pt[]) => { let a = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p.x * q.y - q.x * p.y } return a / 2 }
const orient = (r: Pt[], ccw: boolean) => (signedArea(r) > 0) === ccw ? [...r] : [...r].reverse()
const cross = (o: Pt, a: Pt, b: Pt) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)
/** whether segments ab and cd cross at a point that is not a shared end */
const crosses = (a: Pt, b: Pt, c: Pt, d: Pt) => { if (near(a, c, 1e-9) || near(a, d, 1e-9) || near(b, c, 1e-9) || near(b, d, 1e-9)) return false
  const d1 = cross(c, d, a), d2 = cross(c, d, b), d3 = cross(a, b, c), d4 = cross(a, b, d)
  return ((d1 > 0) !== (d2 > 0)) && ((d3 > 0) !== (d4 > 0)) && d1 !== 0 && d2 !== 0 && d3 !== 0 && d4 !== 0 }
// a cut never runs through a via: on a cut the via centre sits on the pour's boundary (seen by a point-in-polygon test as
// outside the copper), so every cut keeps 0.1 mm from every via centre
const cutVias: Pt[] = [...planVias, ...(Object.values(routes.nets) as any[]).flatMap((r) => r.vias)].map((v: any) => ({ x: v.x, y: v.y }))
const segDist = (p: Pt, a: Pt, b: Pt) => { const dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy, t = L ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L)) : 0; return Math.hypot(a.x + t * dx - p.x, a.y + t * dy - p.y) }
function keyhole(outer: Pt[], holes: Pt[][]): Pt[] {
  let ring = orient(outer, true)
  const rest = holes.map((h) => orient(h, false)).sort((a, b) => Math.max(...b.map((p) => p.x)) - Math.max(...a.map((p) => p.x)))
  while (rest.length) { const hole = rest.shift()!
    const m = hole.reduce((best, p, i) => (p.x > hole[best].x ? i : best), 0), M = hole[m]
    const edges: [Pt, Pt][] = []
    for (const r of [ring, hole, ...rest]) for (let i = 0; i < r.length; i++) edges.push([r[i], r[(i + 1) % r.length]])
    const order = ring.map((p, i) => ({ i, d: Math.hypot(p.x - M.x, p.y - M.y) })).sort((a, b) => a.d - b.d)
    const pick = order.find(({ i }) => !edges.some(([a, b]) => crosses(M, ring[i], a, b)) && !cutVias.some((v) => segDist(v, M, ring[i]) < 0.1))
    if (!pick) throw new Error("keyhole: no visible vertex for a hole")
    const P = ring[pick.i], loop = [...hole.slice(m), ...hole.slice(0, m), M]
    ring = [...ring.slice(0, pick.i + 1), ...loop, P, ...ring.slice(pick.i + 1)] }
  return ring }
// ---------- output ----------
// the layer each plane net is reached on, for tscircuit's fanout step: its largest pour
const pourMap: Record<string, string[]> = {}
for (const net of pourNets) { const best = pours.filter((p) => p.net === net).sort((a, b) => b.area - a.area)[0]; (pourMap[best.layer] ??= []).push(net) }
const data = { edge: E, pourMap, parts: plan.parts, holes: plan.holes, netlist, routes: routesOut.map(({ connection, route }) => ({ connection, route })), drops, vias,
  pours: [...pours].sort((a, b) => b.area - a.area).map((p) => ({ layer: p.layer, net: p.net, outline: keyhole(p.outer, p.holes).map((q: Pt) => ({ x: r5(q.x), y: r5(q.y) })) })) }
await Bun.write(import.meta.dir + "/board-data.json", JSON.stringify(data))
console.log(`netlist ${netlist.length} traces; saved routes ${routesOut.length}; plane-pad drops ${drops.length}; other vias ${vias.length} (${vias.filter((v) => v.pad).length} on a signal pad); pours ${data.pours.length}`)
console.log(problems.length ? `${problems.length} problems:\n  ` + problems.slice(0, 40).join("\n  ") : "no problems")
