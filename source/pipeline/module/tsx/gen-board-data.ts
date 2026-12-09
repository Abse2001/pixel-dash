// Writes board-data/ (repo root): the released board (index.circuit.json, 0.9.1) as data for index.tsx, so tscircuit
// builds the same board from TSX. Nothing is rerouted or moved: every trace point, via and pour vertex is copied as is.
//   parts:  placed parts (plan.json, the placement the release was rendered from; checked against the release pads)
//   ports:  each pad's net (one <trace> to net.X per pad)
//   traces: routed copper as <pcbtrace>, cut at each layer change into single-layer runs; the via of a layer change is
//           one of the <via> elements (a route's via point would make tscircuit add a second, partial-span via there)
//   vias:   every via, with its net
//   pours:  pours; holes joined to the outline by zero-width cuts (keyholes), since <copperpour> takes one outline;
//           stored as flat [x0, y0, x1, y1, ...] arrays
// Virtual route anchors (TP_*, no lands in the release) carry no copper and are left out of the TSX netlist.
// Usage: bun source/pipeline/module/tsx/gen-board-data.ts
const R = import.meta.dir + "/../../../.."
const cj: any[] = await Bun.file(R + "/index.circuit.json").json()
const plan = await Bun.file(R + "/source/pipeline/module/plan.json").json()
type Pt = { x: number; y: number }
const by = (t: string) => cj.filter((e) => e.type === t)
const compName = new Map(by("source_component").map((e) => [e.source_component_id, e.name]))
const srcPort = new Map(by("source_port").map((e) => [e.source_port_id, e]))
const netName = new Map(by("source_net").map((e) => [e.source_net_id, e.name]))
const isVirtual = (ref: string) => ref.startsWith("TP_")
// ---------- nets of pads ----------
// A net with a source_net carries its name; a two-pad net was declared as a pad-to-pad trace and is named by the copper
// on it (its pcb_traces, or the via in its pads where the two pads sit on opposite sides).
const copperName = new Map<string, Set<string>>()
for (const t of by("pcb_trace")) copperName.set(t.source_trace_id, (copperName.get(t.source_trace_id) ?? new Set()).add(t.net_name))
const pcbPortOf = new Map(by("pcb_port").map((e) => [e.source_port_id, e]))
const problems: string[] = []
const portNet = new Map<string, string>()
for (const t of by("source_trace")) {
  let name = (t.connected_source_net_ids ?? []).map((n: string) => netName.get(n))[0]
  if (!name) { const s = copperName.get(t.source_trace_id); if (s?.size === 1) name = [...s][0] }
  if (!name) { const ends = t.connected_source_port_ids.map((p: string) => pcbPortOf.get(p))
    const v = by("pcb_via").filter((v) => ends.every((e: any) => Math.hypot(v.x - e.x, v.y - e.y) < 0.2)); if (v.length === 1) name = v[0].net_name }
  if (!name) { problems.push(`no net name for ${t.display_name}`); continue }
  for (const p of t.connected_source_port_ids) { if (portNet.has(p) && portNet.get(p) !== name) problems.push(`port ${p} on ${portNet.get(p)} and ${name}`); portNet.set(p, name) } }
const ports: { sel: string; net: string }[] = []
for (const sp of by("source_port")) { const net = portNet.get(sp.source_port_id), ref = compName.get(sp.source_component_id)!
  if (net && !isVirtual(ref)) ports.push({ sel: `.${ref} > .${sp.name}`, net }) }
ports.sort((a, b) => a.net.localeCompare(b.net) || a.sel.localeCompare(b.sel, undefined, { numeric: true }))
// tscircuit numbers the source_traces of the <trace> elements in order (source_trace_<i> = ports[i]); a trace run
// names the source_trace of the pad it ends on, else the first one of its net
const traceOfSel = new Map(ports.map((p, i) => [p.sel, `source_trace_${i}`]))
const firstOfNet = new Map<string, string>(); ports.forEach((p, i) => { if (!firstOfNet.has(p.net)) firstOfNet.set(p.net, `source_trace_${i}`) })
const selOfPcbPort = new Map(by("pcb_port").map((e) => { const sp = srcPort.get(e.source_port_id); return [e.pcb_port_id, `.${compName.get(sp.source_component_id)} > .${sp.name}`] }))
// ---------- traces, cut at layer changes ----------
const traces: { net: string; st: string; route: any[] }[] = []
let singlePoints = 0
for (const t of by("pcb_trace")) {
  const net = t.net_name, ends = (t.connectsTo ?? []).map((id: string) => selOfPcbPort.get(id)).filter((s: string) => traceOfSel.has(s))
  const st = ends.length ? traceOfSel.get(ends[0])! : firstOfNet.get(net)
  if (!st) { problems.push(`trace ${t.pcb_trace_id}: net ${net} has no pad`); continue }
  let run: any[] = []
  // a single point between a pad and a via in it draws no copper (the release keeps it as a route end on the pad)
  const flush = () => { if (run.length > 1) traces.push({ net, st, route: run }); else if (run.length === 1) singlePoints++; run = [] }
  for (const p of t.route) {
    if (p.route_type === "via") { flush(); continue }
    if (p.route_type !== "wire") { problems.push(`trace ${t.pcb_trace_id}: route point ${p.route_type}`); continue }
    if (run.length && run[run.length - 1].layer !== p.layer) flush() // a layer change without a via point
    run.push({ route_type: "wire", x: p.x, y: p.y, width: p.width, layer: p.layer }) }
  flush() }
// ---------- vias ----------
const vias = by("pcb_via").map((v) => {
  if (v.layers.length !== 6) problems.push(`via ${v.pcb_via_id} spans ${v.layers.join(",")}`)
  return { x: v.x, y: v.y, d: v.outer_diameter, hole: v.hole_diameter, net: v.net_name } })
// ---------- pours (keyholes, as in the earlier gen.ts) ----------
const near = (a: Pt, b: Pt, t = 1e-9) => Math.hypot(a.x - b.x, a.y - b.y) <= t
const signedArea = (r: Pt[]) => { let a = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p.x * q.y - q.x * p.y } return a / 2 }
const orient = (r: Pt[], ccw: boolean) => (signedArea(r) > 0) === ccw ? [...r] : [...r].reverse()
const cross = (o: Pt, a: Pt, b: Pt) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)
const crosses = (a: Pt, b: Pt, c: Pt, d: Pt) => { if (near(a, c) || near(a, d) || near(b, c) || near(b, d)) return false
  const d1 = cross(c, d, a), d2 = cross(c, d, b), d3 = cross(a, b, c), d4 = cross(a, b, d)
  return ((d1 > 0) !== (d2 > 0)) && ((d3 > 0) !== (d4 > 0)) && d1 !== 0 && d2 !== 0 && d3 !== 0 && d4 !== 0 }
const segDist = (p: Pt, a: Pt, b: Pt) => { const dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy, t = L ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L)) : 0; return Math.hypot(a.x + t * dx - p.x, a.y + t * dy - p.y) }
const cutVias: Pt[] = by("pcb_via").map((v) => ({ x: v.x, y: v.y }))
function keyhole(outer: Pt[], holes: Pt[][]): Pt[] {
  let ring = orient(outer, true)
  const rest = holes.map((h) => orient(h, false)).sort((a, b) => Math.max(...b.map((p) => p.x)) - Math.max(...a.map((p) => p.x)))
  // edges near a hole are the only ones a short cut can cross: bucket edges by x range to keep this fast
  while (rest.length) { const hole = rest.shift()!
    const m = hole.reduce((best, p, i) => (p.x > hole[best].x ? i : best), 0), M = hole[m]
    const edges: [Pt, Pt][] = []
    for (const r of [ring, hole, ...rest]) for (let i = 0; i < r.length; i++) edges.push([r[i], r[(i + 1) % r.length]])
    const order = ring.map((p, i) => ({ i, d: Math.hypot(p.x - M.x, p.y - M.y) })).sort((a, b) => a.d - b.d)
    const ok = (i: number, viaFree: boolean) => { const P = ring[i], x0 = Math.min(M.x, P.x), x1 = Math.max(M.x, P.x), y0 = Math.min(M.y, P.y), y1 = Math.max(M.y, P.y)
      for (const [a, b] of edges) { if (Math.max(a.x, b.x) < x0 || Math.min(a.x, b.x) > x1 || Math.max(a.y, b.y) < y0 || Math.min(a.y, b.y) > y1) continue; if (crosses(M, P, a, b)) return false }
      return !viaFree || !cutVias.some((v) => segDist(v, M, P) < 0.1) }
    const pick = order.find(({ i }) => ok(i, true)) ?? order.find(({ i }) => ok(i, false))
    if (!pick) throw new Error("keyhole: no visible vertex for a hole")
    const P = ring[pick.i], loop = [...hole.slice(m), ...hole.slice(0, m), M]
    ring = [...ring.slice(0, pick.i + 1), ...loop, P, ...ring.slice(pick.i + 1)] }
  return ring }
// Floating pours (find-floating-pours.py: no pad, via or trace of their net reaches them) are kept on a net of their
// own, FLOAT_<net>: tscircuit deletes a pour its net's copper does not reach, and the copper is kept as released.
const floating = new Set((await Bun.file(import.meta.dir + "/floating-pours.json").json()).map((f: any) => f.id))
// Rings under 1e-8 mm2 (sub-micron slivers left by the planner's boolean steps; tscircuit's own minimum copper island,
// DEFAULT_MIN_ISLAND_AREA of @tscircuit/copper-pour-solver) are left out: such a hole stops tscircuit's DRC ("A ring
// must enclose a non-zero area", its limit is 1e-9 mm2) and such a pour is dropped by tscircuit's pour solver anyway.
const MIN_RING_AREA = 1e-8
let tinyHoles = 0, tinyHoleArea = 0, tinyPours = 0, tinyPourArea = 0
const realHoles = (rings: any[]) => rings.map((r) => r.vertices).filter((v: Pt[]) => { const a = Math.abs(signedArea(v)); if (a >= MIN_RING_AREA) return true; tinyHoles++; tinyHoleArea += a; return false })
const pours = by("pcb_copper_pour").filter((p) => { const a = Math.abs(signedArea(p.brep_shape.outer_ring.vertices)); if (a >= MIN_RING_AREA) return true; tinyPours++; tinyPourArea += a; return false }).map((p) => ({ layer: p.layer, net: floating.has(p.pcb_copper_pour_id) ? `FLOAT_${p.net_name}` : p.net_name,
  outline: keyhole(p.brep_shape.outer_ring.vertices, realHoles(p.brep_shape.inner_rings ?? [])).flatMap((q) => [q.x, q.y]) }))
// ---------- parts ----------
const parts = (plan.parts as any[]).filter((p) => !isVirtual(p.name)).map((p) => ({ name: p.name, part: p.part, x: p.x, y: p.y, rot: p.rot, layer: p.layer, ...(p.dnp ? { dnp: true } : {}) }))
const missing = [...traces, ...vias, ...pours].filter((e: any) => !e.net).length
// ---------- write: pieces of at most ~400 kB, each a .ts module holding one JSON string ----------
const { rmSync, mkdirSync } = await import("node:fs")
const BD = R + "/board-data"; rmSync(BD, { recursive: true, force: true }); mkdirSync(BD)
const files: Record<string, string[]> = { parts: [], ports: [], traces: [], vias: [], pours: [] }
for (const [key, arr] of Object.entries({ parts, ports, traces, vias, pours }) as [string, any[]][]) {
  let chunk: any[] = [], size = 0
  const flush = async () => { if (!chunk.length) return; const f = `${key}-${files[key].length}`; files[key].push(f)
    await Bun.write(`${BD}/${f}.ts`, `// Generated by source/pipeline/module/tsx/gen-board-data.ts\nexport default JSON.parse(${JSON.stringify(JSON.stringify(chunk))}) as any[]\n`); chunk = []; size = 0 }
  for (const x of arr) { const n = JSON.stringify(JSON.stringify(x)).length; if (n > 390_000) { // size as written (an escaped string) // one large pour: split its vertex list over several files
      if (key !== "pours") throw new Error(`${key} item of ${n} bytes`)
      await flush(); const xs = x.outline as number[], per = 2 * Math.floor(380_000 / 2 / (n / xs.length)), pieces: number[][] = []
      for (let i = 0; i < xs.length; i += per) pieces.push(xs.slice(i, i + per))
      for (let k = 0; k < pieces.length; k++) { chunk = [{ layer: x.layer, net: x.net, outline: pieces[k], cont: k > 0 }]; await flush() }
      continue }
    if (size + n > 390_000) await flush(); chunk.push(x); size += n }
  await flush() }
const all = Object.values(files).flat(), id = (f: string) => f.replace("-", "_")
await Bun.write(BD + "/index.ts", "// Generated by source/pipeline/module/tsx/gen-board-data.ts: the released board as data, in pieces.\n" +
  all.map((f) => `import ${id(f)} from "./${f}"`).join("\n") + "\n" +
  Object.entries(files).filter(([k]) => k !== "pours").map(([k, fs]) => `export const ${k}: any[] = [${fs.map((f) => `...${id(f)}`).join(", ")}]`).join("\n") + "\n" +
  "// a pour split over several files continues (cont) the outline of the one before it\n" +
  `export const pours: any[] = [${files.pours.map((f) => `...${id(f)}`).join(", ")}].reduce((out: any[], p: any) => { if (p.cont) out[out.length - 1].outline = out[out.length - 1].outline.concat(p.outline); else out.push({ ...p }); return out }, [])\n` +
  "export default { parts, ports, traces, vias, pours }\n")
console.log(`board-data files: ${all.length}; parts ${parts.length}, ports ${ports.length}, nets ${new Set(ports.map((p) => p.net)).size}, trace runs ${traces.length} (${singlePoints} single route points at a via in a pad left out), vias ${vias.length}, pours ${pours.length}; copper without a net: ${missing}; floating pours on FLOAT_ nets ${floating.size}; rings under 1e-8 mm2 left out: ${tinyHoles} holes (${tinyHoleArea.toExponential(2)} mm2), ${tinyPours} pours (${tinyPourArea.toExponential(2)} mm2)`)
console.log(problems.length ? `${problems.length} problems:\n  ` + problems.slice(0, 40).join("\n  ") : "no problems")
