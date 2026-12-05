import { guardedWrite } from "./assert-ddr-freeze"
// Placement planner for the compute module. Loads the fixed, verified DDR block and adds everything else the
// processor and the memory need on the 6-layer board. Output: module/plan.json (+ plan-items.json for plots/checks).
// Frame: the DDR block's coordinates (mm).
import { Board, disc, seg, rect, gap, type Item, type Layer, type Pt } from "./geom"
import { df40HeaderPads } from "./imports/DF40C_100DP_0_4V_51_"
import { POWER_FP, POWER_INFO } from "./imports/power-parts"
const DDR = process.env.DDR ?? import.meta.dir + "/ddr/ddr-cpu-ram.routed.json"
const srj = await Bun.file(DDR).json(), names: Record<string, string> = await Bun.file(import.meta.dir + "/ddr/net-names.json").json()
const powerBalls: { chip: string; ball: string; net: string; x: number; y: number }[] = await Bun.file(import.meta.dir + "/power-balls.json").json()
// CM4 pin map (cm4/cm4map.py): every connector pin's net, and the processor balls that reach the connectors
const cm4map: { pins: Record<string, { cm4: string; net: string | null; ball: string | null }>; signals: { name: string; ball: string }[] } = await Bun.file(import.meta.dir + "/cm4/cm4-map.json").json()

// Raspberry Pi CM4 outline, 55 x 40 mm (CM4 datasheet 3.1, Figure 4), seen from the top, in the frame of the DDR block.
// The DDR block keeps its coordinates; the outline, the connectors and the holes are placed around it.
export const EDGE = { x0: -77.7, x1: -22.7, y0: -3.0, y1: 37.0 }
// CM4 Figure 4 (viewed from the top): both connectors along the 55 mm edges, centred 25 mm from the west edge (21.5 mm
// from the west hole centres), J1 (pins 1-100) on the north edge, J2 (101-200) on the south edge, pin 1/101 at the east
// end, odd pins on the north row. Row centre 3.04 mm from the edge: the CM4 footprint of the CM4IO carrier design
// (CM4IO-KiCAD, Raspberry-Pi-4-Compute-Module.kicad_mod: receptacle rows at -2.00 / +1.08 from the edge-side hole line
// x = 0, edge at -3.5; the datasheet rounds this to 3).
export const CONN = { x: EDGE.x0 + 25, j1y: EDGE.y1 - 3.04, j2y: EDGE.y0 + 3.04 }
const BOTH: Layer[] = ["top", "bottom"]
const B = new Board()
const bodies: { layer: Layer; s: ReturnType<typeof rect>; ref: string }[] = []
const r3 = (v: number) => +v.toFixed(4)

// ---------- balls ----------
const ball: Record<string, Pt & { r: number }> = {}
for (const o of srj.obstacles) { const m = o.circuitJsonMetadata; ball[`${m.source_component_name}.${m.source_port_name}`] = { x: o.center.x, y: o.center.y, r: o.width / 2 } }
const ballNet: Record<string, string> = {}
for (const c of srj.connections) for (const p of c.pointsToConnect) if (p.port_selector && names[c.name]) ballNet[p.port_selector] = names[c.name]
for (const t of srj.traces) if (t.pcb_trace_id.startsWith("ddr_lane_")) { const n = names[t.connection_name]; for (const e of [t.route[0], t.route.at(-1)]) { const k = Object.keys(ball).find((b) => Math.hypot(ball[b].x - e.x, ball[b].y - e.y) < 0.01); if (k) ballNet[k] = n } }
// supplies: the merged rails of the reference design, with the RTC domain on the processor's internal LDO
const RENAME: Record<string, string> = { VDD_LDO1_1V8: "VDD_1V8", VDD_IO_3V3_SEQ: "VDD_3V3", VDDS_DDR_CPU: "VDDS_DDR", VDDS_RTC_1V8: "VDDS_RTC", VDD_RTC_CORE_1V0: "CAP_VDD_RTC" }
for (const p of powerBalls) ballNet[`${p.chip}.${p.ball}`] = RENAME[p.net] ?? p.net
Object.assign(ballNet, {
  "U1.B4": "GND", // RTC_KALDO_ENn low: internal RTC LDO on, CAP_VDD_RTC only needs its capacitor
  "U1.B9": "VDD_1V8", "U1.A9": "GND", // VREFP / VREFN of the unused ADC
  "U1.C10": "CAP_VBB_MPU", "U1.D9": "CAP_VDD_SRAM_CORE", "U1.D11": "CAP_VDD_SRAM_MPU",
  "U1.V10": "OSC0_IN", "U1.U11": "OSC0_OUT", "U1.J4": "DDR_VREF", "U1.J3": "DDR_VTP",
  "U_DDR.H1": "DDR_VREF", "U_DDR.M8": "DDR_VREF", "U_DDR.L8": "DDR_ZQ",
  // PMIC interface (TPS65217 datasheet Figure 60, SLVU551 Figure 5)
  "U1.C6": "PMIC_POWER_EN", "U1.B5": "RTC_PWRONRST_N", "U1.C5": "EXT_WAKEUP", "U1.B18": "NMI_N",
})
// SYSBOOT[15:0] on LCD_DATA[15:0] (ZCZ balls, SPRS717L Table 4-2), latched at the rising edge of PWRONRSTn (AM335x TRM
// Table 26-7): [4:0] = 10111b boot order MMC0 (the carrier's SD card), SPI0, UART0, USB0; [5] = 0 CLKOUT1 off;
// [13:12] = 00b as required; [15:14] = 01b 24 MHz crystal; the rest 0. 10 kOhm to VDD_3V3 or GND on every one.
export const SYSBOOT_BALLS = ["R1", "R2", "R3", "R4", "T1", "T2", "T3", "T4", "U1", "U2", "U3", "U4", "V2", "V3", "V4", "T5"], SYSBOOT_VALUE = 0b0100000000010111
SYSBOOT_BALLS.forEach((b, i) => { ballNet["U1." + b] = `SYSBOOT${i}` })
// signals that cross to the CM4 carrier
// signals that reach the CM4 connectors (VIN_5V: the USB0_VBUS comparator input on the 5 V input pins)
const signals: { name: string; ball: string }[] = cm4map.signals
for (const s of signals) { if (ballNet["U1." + s.ball]) throw Error(`ball ${s.ball} used twice: ${s.name} / ${ballNet["U1." + s.ball]}`); ballNet["U1." + s.ball] = s.name }
const PLANE = new Set(["GND", "VDDS_DDR", "VDD_CORE", "VDD_MPU", "VDD_3V3", "VDD_1V8", "VDDS_RTC", "DDR_VREF"])
// connector pins reached through an inner layer: a via in the pad as for the plane nets (planes.ts gives them copper)
const PINVIA = new Set(["VIN_5V", "CM4_3V3", "CM4_1V8", "GLOBAL_EN"])

// copper on layer 4 (DDR sections moved there, later the routed layer-4 signals): no new via through it
const innerSegs: Item[] = [], ddrInner: { net: string; a: Pt; b: Pt }[] = []
// ---------- existing copper ----------
for (const [k, b] of Object.entries(ball)) B.add({ ...disc(b.x, b.y, b.r), layers: ["top"], net: ballNet[k] ?? "NC:" + k, kind: "ball", ref: k })
type Via = { name: string; x: number; y: number; net: string; d: number; hole: number; ball?: string }
const vias: Via[] = []
const addVia = (v: Via) => { const same = vias.find((o) => o.net === v.net && Math.hypot(o.x - v.x, o.y - v.y) <= 0.02); if (same) return same; vias.push(v); B.add({ ...disc(v.x, v.y, v.d / 2), layers: BOTH, net: v.net, kind: "via", ref: v.name }); return v }
for (const t of srj.traces) {
  if (t.pcb_trace_id.startsWith("ddr_lane_")) { const net = names[t.connection_name]
    for (let i = 0; i < t.route.length; i++) { const a = t.route[i], b = t.route[i + 1]
      if (a.route_type === "via") { B.add({ ...disc(a.x, a.y, (a.via_diameter ?? 0.3) / 2), layers: BOTH, net, kind: "ddrvia" }); continue }
      if (b && b.route_type === "wire" && b.layer === a.layer) { if (a.layer === "top" || a.layer === "bottom") B.add({ ...seg(a, b, a.width ?? 0.102), layers: [a.layer], net, kind: "ddr" }); else { innerSegs.push({ ...seg(a, b, 0.102), layers: [], net, kind: "ddr" }); ddrInner.push({ net, a: { x: a.x, y: a.y }, b: { x: b.x, y: b.y } }) } } }
  } else { const v = t.route.find((p: any) => p.route_type === "via"), k = Object.keys(ball).find((b) => Math.hypot(ball[b].x - v.x, ball[b].y - v.y) < 0.01)!
    addVia({ name: "P_" + k.replace(".", "_"), x: v.x, y: v.y, net: ballNet[k], d: 0.3, hole: 0.1, ball: k }) } }
type Part = { name: string; part: string; x: number; y: number; rot: number; layer: Layer; nets: Record<string, string>; dnp?: boolean }
const parts: Part[] = []
const paths: { net: string; layer: Layer; pts: Pt[]; w: number; from: string; to: string }[] = []
const links: { net: string; layer: Layer; a: Pt; b: Pt; w: number; from: string; to: string }[] = []
// footprints: pad offsets for the part's own frame (pin1 first)
const FP: Record<string, { pads: { pin: string; x: number; y: number; w: number; h: number }[]; body: [number, number] }> = {
  C0201: { pads: [{ pin: "pin1", x: -0.27432, y: 0, w: 0.368427, h: 0.324 }, { pin: "pin2", x: 0.27432, y: 0, w: 0.368427, h: 0.324 }], body: [0.95, 0.36] },
  R0201: { pads: [{ pin: "pin1", x: -0.241554, y: 0, w: 0.3031, h: 0.324 }, { pin: "pin2", x: 0.241554, y: 0, w: 0.3031, h: 0.324 }], body: [0.82, 0.36] },
  C0402: { pads: [{ pin: "pin1", x: -0.420116, y: 0, w: 0.5, h: 0.54 }, { pin: "pin2", x: 0.420116, y: 0, w: 0.5, h: 0.54 }], body: [1.36, 0.56] },
  R0402: { pads: [{ pin: "pin1", x: -0.432816, y: 0, w: 0.565658, h: 0.54 }, { pin: "pin2", x: 0.432816, y: 0, w: 0.565658, h: 0.54 }], body: [1.45, 0.56] },
  C0603: { pads: [{ pin: "pin1", x: -0.700024, y: 0, w: 0.8, h: 0.9 }, { pin: "pin2", x: 0.700024, y: 0, w: 0.8, h: 0.9 }], body: [2.24, 0.94] },
  XTAL3225: { pads: [{ pin: "pin1", x: -1.100074, y: -0.850011, w: 1.4, h: 1.2 }, { pin: "pin2", x: 1.100074, y: -0.850011, w: 1.4, h: 1.2 }, { pin: "pin3", x: 1.100074, y: 0.850011, w: 1.4, h: 1.2 }, { pin: "pin4", x: -1.100074, y: 0.850011, w: 1.4, h: 1.2 }], body: [3.7, 3.0] },
}
// Hirose DF40C-100DP-0.4V(51) header in CM4 numbering (imports/DF40C_100DP_0_4V_51_.tsx), body 21.52 x 3.37 mm over the lands
FP.DF40 = { pads: df40HeaderPads, body: [21.6, 3.4] }
Object.assign(FP, POWER_FP)
export const PARTS: Record<string, { fp: string; comp: string; file: string }> = {
  C100N_0201: { fp: "C0201", comp: "TMK063ABJ104KP_F", file: "../am3354/imports/TMK063ABJ104KP_F" },
  C100N_0402: { fp: "C0402", comp: "CL05B104KO5NNNC", file: "../imports/CL05B104KO5NNNC" },
  C1U_0402: { fp: "C0402", comp: "CL05A105KA5NQNC", file: "./imports/CL05A105KA5NQNC" },
  C10U_0603: { fp: "C0603", comp: "CL10A106KP8NNNC", file: "../imports/CL10A106KP8NNNC" },
  C15P_0402: { fp: "C0402", comp: "A_0402CG150F500NT", file: "../imports/A_0402CG150F500NT" },
  R240_0201: { fp: "R0201", comp: "RC0201FR_07240RL", file: "../am3354/imports/RC0201FR_07240RL" },
  R49R9_0402: { fp: "R0402", comp: "A_0402WGF499JTCE", file: "../am3354/imports/A_0402WGF499JTCE" },
  R1K_0402: { fp: "R0402", comp: "A_0402WGF1001TCE", file: "../imports/A_0402WGF1001TCE" },
  XTAL_24M: { fp: "XTAL3225", comp: "TXM24M0004322DBCDO00T", file: "./imports/TXM24M0004322DBCDO00T" },
  DF40_100: { fp: "DF40", comp: "DF40C_100DP_0_4V_51_", file: "./imports/DF40C_100DP_0_4V_51_" }, // CM4 module-side header (LCSC C531031), Hirose land pattern
}
// power tree parts (imports/power-parts.tsx): ICs and the inductor with their own land patterns, passives on the ones above
for (const [k, [, , , land]] of Object.entries(POWER_INFO)) PARTS[k] = { fp: land ?? k, comp: k, file: "./imports/power-parts" }
/** world pads of a part (bottom side parts are mirrored, as tscircuit renders them) */
export const padsOf = (p: { part: string; x: number; y: number; rot: number; layer: Layer }) => { const f = FP[PARTS[p.part].fp], c = Math.cos(p.rot * Math.PI / 180), s = Math.sin(p.rot * Math.PI / 180), m = p.layer === "bottom" ? -1 : 1
  return f.pads.map((q) => ({ pin: q.pin, x: p.x + m * q.x * c - q.y * s, y: p.y + m * q.x * s + q.y * c, shape: rect(p.x + m * q.x * c - q.y * s, p.y + m * q.x * s + q.y * c, q.w, q.h, p.rot) })) }
const bodyOf = (p: { part: string; x: number; y: number; rot: number }) => { const [w, h] = FP[PARTS[p.part].fp].body; return rect(p.x, p.y, w, h, p.rot) }
const CLR = (it: Item) => it.kind === "ddr" || it.kind === "ddrvia" || it.kind === "pad" ? 0.18 : 0.1 // clearance of new static copper (JLCPCB: 0.15 mm between pads of different nets, 0.18 mm between 0402 parts)
/** can this part sit here? returns the reason it cannot */
function partBlocked(p: Omit<Part, "name">, bodyGap = 0.1): string | null {
  const body = bodyOf(p); for (const q of body.pts) if (q.x < EDGE.x0 + 0.4 || q.x > EDGE.x1 - 0.4 || q.y < EDGE.y0 + 0.4 || q.y > EDGE.y1 - 0.4) return "edge"
  for (const o of bodies) if (o.layer === p.layer && gap(body, o.s) < (o.ref === "U1" || o.ref === "U_DDR" ? 0.9 : bodyGap)) return "body " + o.ref // JLCPCB: 1 mm from a BGA on the same side
  for (const q of padsOf(p)) { const h = B.hits(q.shape, [p.layer], p.nets[q.pin] ?? "?", CLR); if (h.length) return `pad ${q.pin} vs ${h[0].net} ${h[0].kind}`
    for (const o of B.near(q.shape, 0.2) as any[]) if (o.kind === "pad" && o.layers.includes(p.layer) && gap(q.shape, o) < 0.18) return `pad ${q.pin} spacing ${o.ref}` } // JLCPCB assembly: 0.18 mm between the pads of two parts, same net or not
  return null }
function commitPart(p: Part) { parts.push(p); bodies.push({ layer: p.layer, s: bodyOf(p), ref: p.name }); for (const q of padsOf(p)) B.add({ ...q.shape, layers: [p.layer], net: p.nets[q.pin] ?? "NC:" + p.name + "." + q.pin, kind: "pad", ref: p.name + "." + q.pin }); return p }
const viaBlocked = (x: number, y: number, net: string, d = 0.3) => { if (innerSegs.some((s) => s.net !== net && gap(disc(x, y, d / 2), s) < 0.13)) return "inner trace"; if (B.near(disc(x, y, 0.45), 0).some((it) => it.layers.length === 2 && it.net === net && Math.hypot(it.pts[0].x - x, it.pts[0].y - y) > 0.02 && Math.hypot(it.pts[0].x - x, it.pts[0].y - y) < 0.45)) return "own via too close"; if (x < EDGE.x0 + 0.45 || x > EDGE.x1 - 0.45 || y < EDGE.y0 + 0.45 || y > EDGE.y1 - 0.45) return "edge"; const h = B.hits(disc(x, y, d / 2), BOTH, net, CLR); return h.length ? `${h[0].net} ${h[0].kind}` : null }
const viaAt = (x: number, y: number, net: string, tol = 0.02) => vias.find((v) => v.net === net && Math.hypot(v.x - x, v.y - y) <= tol)
// chip bodies
bodies.push({ layer: "top", s: rect(-44.8, 15.15, 15.3, 15.3), ref: "U1" }, { layer: "top", s: rect(-70, 15.15, 14.3, 9.3), ref: "U_DDR" })
// ---------- connectors (bottom side, via-in-pad at every used pin) ----------
type Pin = { conn: string; pin: string; x: number; y: number; row: "inner" | "outer"; col: number; role: string }
const pins: Pin[] = []
function connector(name: string, x: number, y: number, rot: number, innerSign: number, roleOf: (row: "inner" | "outer", col: number) => string) {
  const p = commitPart({ name, part: "DF40_100", x, y, rot, layer: "bottom", nets: {} })
  for (const q of padsOf(p)) { if (!/^pin\d+$/.test(q.pin)) continue; const row = Math.sign(q.y - y) === innerSign ? "inner" : "outer", col = Math.round((q.x - (x - 9.8)) / 0.4); pins.push({ conn: name, pin: q.pin, x: r3(q.x), y: r3(q.y), row, col, role: roleOf(row, col) }) } }
// the role of a pin: its net from the CM4 pin map; "SIG" = not connected
const cm4Role = (conn: string, pin: string) => { const n = +pin.slice(3) + (conn === "J2" ? 100 : 0), m = cm4map.pins[String(n)]; if (!m) throw Error(`no CM4 pin ${n}`); return m.net ?? "SIG" }
connector("J1", CONN.x, CONN.j1y, 0, -1, () => "")
connector("J2", CONN.x, CONN.j2y, 0, 1, () => "")
for (const p of pins) p.role = cm4Role(p.conn, p.pin)
// CM4 Figure 4: pin 1 at the east end, odd row north (J1 on the edge side, J2 on the inner side)
{ const at = (c: string, n: number) => pins.find((p) => p.conn === c && p.pin === "pin" + n)!
  for (const c of ["J1", "J2"]) { const p1 = at(c, 1), p2 = at(c, 2), p99 = at(c, 99)
    if (!(p1.x > p99.x && Math.abs(p1.x - p99.x - 19.6) < 1e-6 && p1.y > p2.y && Math.abs(p1.y - p2.y - 2.71) < 1e-6 && Math.abs(p1.x - (EDGE.x0 + 34.8)) < 1e-6)) throw Error(`${c}: pin 1 not where CM4 Figure 4 puts it`) } }
// re-label connector pads with their fixed nets and drop a via into each plane-net pad (staggered along the 0.66 mm pad)
for (const p of pins) { if (p.role === "SIG") continue
  const it = B.items.find((i) => i.ref === `${p.conn}.${p.pin}`)!; it.net = p.role
  if (!PLANE.has(p.role) && !PINVIA.has(p.role)) continue
  const dy = (p.col % 2 ? 0.18 : -0.18) * (p.row === "inner" ? 1 : -1)
  addVia({ name: `V_${p.conn}_${p.pin}`, x: p.x, y: r3(p.y + dy), net: p.role, d: 0.3, hole: 0.1 }) }
// the six +5 V input pins (J1 77-87, one run of the odd row) joined along the row on the bottom side: one straight
// 0.2 mm link from each of them to pin 77 (a star, so every saved path starts on a pad of its own)
{ const v5 = pins.filter((p) => p.role === "VIN_5V").sort((a, b) => a.x - b.x), hub = v5.find((p) => p.pin === "pin77")!
  if (v5.length !== 6 || v5.some((p, i) => Math.abs(p.y - hub.y) > 1e-6 || (i && Math.abs(p.x - v5[i - 1].x - 0.4) > 1e-6))) throw Error("VIN_5V pins are not one run of a row")
  for (const b of v5) { if (b === hub) continue; const a = hub, s = seg(b, a, 0.2)
    const h = B.hits(s, ["bottom"], "VIN_5V", 0.1); if (h.length) throw Error(`VIN_5V link hits ${h[0].net} ${h[0].kind}`)
    B.add({ ...s, layers: ["bottom"], net: "VIN_5V", kind: "trace" }); paths.push({ net: "VIN_5V", layer: "bottom", pts: [{ x: b.x, y: b.y }, { x: a.x, y: a.y }], w: 0.2, from: `${b.conn}.${b.pin}`, to: `${a.conn}.${a.pin}` }) } }
for (const v of vias.filter((v) => /^V_J/.test(v.name))) { const h = B.hits(disc(v.x, v.y, v.d / 2), BOTH, v.net, 0.1); if (h.length) throw Error(`connector via ${v.name} hits ${h[0].net} ${h[0].kind} ${h[0].ref}`) }

// ---------- helpers ----------
const report: string[] = []
const stamped = new Set<string>() // a net is stamped once: the top-up pass meets the DDR-core signals again in routes.json
// the connector signals routed together with the DDR core (module/ddr/import-handheld.py): fixed copper from the first pass on
{ const taken = Bun.file(import.meta.dir + "/ddr/handheld-routes.json")
  if (await taken.exists()) report.push(`connector signals routed with the DDR core: ${Object.keys((await taken.json()).nets).length} nets, ${stampRoutes((await taken.json()).nets)} segments kept as fixed copper`) }
const T0 = performance.now(), tick = (m: string) => console.error(`[${((performance.now() - T0) / 1e3).toFixed(1)}s] ${m}`)
const U1 = (b: string) => ball["U1." + b], RAMB = (b: string) => ball["U_DDR." + b]
const underPart = (x: number, y: number, r: number) => bodies.some((b) => b.ref !== "U1" && b.ref !== "U_DDR" && !b.ref.startsWith("J") && gap(disc(x, y, r), b.s) < 0.05)
/** where the connector signals leave the processor: the outer ball rows on the non-DDR sides and a strip outside them. No new via or free part goes here. */
const escapeZone = (x: number, y: number) => (x > -49.0 && x < -36.3 && y > 19.95 && y < 23.9) || (x > -40.85 && x < -36.3 && y > 6.4 && y < 23.9) || (x > -52.5 && x < -36.3 && y > 6.4 && y < 11.2)
  // CM4: the signal funnel between the processor's north rows and J1 stays free of parts
  || (x > -52.0 && x < -36.3 && y >= 23.9 && y < 31.6)
/** small two-layer maze router for the handful of local nets (calibration resistors, regulator capacitors, VREF escapes) */
function maze(net: string, start: Pt & { layer: Layer }, goal: (x: number, y: number, l: Layer) => boolean, w: number, o: { clr?: number; win?: number; viaCost?: number; from: string; to: string; layers?: Layer[]; startVia?: boolean; quiet?: boolean }) {
  const P = 0.05, win = o.win ?? 5, N = Math.round(2 * win / P) + 1, clr = o.clr ?? 0.1, L: Layer[] = ["top", "bottom"], allowed = o.layers ?? L
  const X = (i: number) => start.x - win + i * P, Y = (j: number) => start.y - win + j * P
  const okc = new Map<number, boolean>(), ok = (i: number, j: number, l: number) => { const k = (l * N + j) * N + i; let v = okc.get(k); if (v === undefined) { v = i >= 0 && j >= 0 && i < N && j < N && X(i) > EDGE.x0 + 0.3 && X(i) < EDGE.x1 - 0.3 && Y(j) > EDGE.y0 + 0.3 && Y(j) < EDGE.y1 - 0.3 && !B.hits(disc(X(i), Y(j), w / 2), [L[l]], net, clr + 0.012).length; okc.set(k, v) } return v }
  const s0 = (L.indexOf(start.layer) * N + Math.round(win / P)) * N + Math.round(win / P), dist = new Map<number, number>([[s0, 0]]), prev = new Map<number, number>(), open: [number, number][] = [[0, s0]]
  const sOther = ((1 - L.indexOf(start.layer)) * N + Math.round(win / P)) * N + Math.round(win / P); if (o.startVia && allowed.length > 1) { dist.set(sOther, 0); open.push([0, sOther]) }
  let end = -1
  const hpush = (e: [number, number]) => { open.push(e); let i = open.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (open[p][0] <= open[i][0]) break; [open[p], open[i]] = [open[i], open[p]]; i = p } }
  const hpop = () => { const top = open[0], last = open.pop()!; if (open.length) { open[0] = last; let i = 0; for (;;) { const a = 2 * i + 1, b = a + 1; let m = i; if (a < open.length && open[a][0] < open[m][0]) m = a; if (b < open.length && open[b][0] < open[m][0]) m = b; if (m === i) break; [open[m], open[i]] = [open[i], open[m]]; i = m } } return top }
  while (open.length) { const [d, k] = hpop(); if (d > (dist.get(k) ?? 1e9)) continue
    const i = k % N, j = Math.floor(k / N) % N, l = Math.floor(k / N / N)
    if (goal(X(i), Y(j), L[l])) { end = k; break }
    const push = (k2: number, c: number) => { if (d + c < (dist.get(k2) ?? 1e9)) { dist.set(k2, d + c); prev.set(k2, k); hpush([d + c, k2]) } }
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) if (allowed.includes(L[l]) && ok(i + di, j + dj, l)) push((l * N + j + dj) * N + i + di, Math.hypot(di, dj) * P)
    if (allowed.length > 1 && (k === s0 || k === sOther ? false : (!viaBlocked(X(i), Y(j), net) && !underPart(X(i), Y(j), 0.15) && !escapeZone(X(i), Y(j)))) && ok(i, j, 1 - l)) push(((1 - l) * N + j) * N + i, o.viaCost ?? 1.5) }
  if (end < 0) { if (!o.quiet) report.push(`!! maze ${net} ${o.from} -> ${o.to}: no path`); return null }
  const nodes: number[] = []; for (let k = end; k !== undefined; k = prev.get(k)!) { nodes.unshift(k); if (k === s0 || (o.startVia && k === sOther)) break }
  // split into single-layer polylines with vias between them
  let cur: Pt[] = [], curL = Math.floor(nodes[0] / N / N); const flush = () => { if (cur.length > 1) { const pts = cur.filter((p, i) => i === 0 || i === cur.length - 1 || Math.abs((cur[i].x - cur[i - 1].x) * (cur[i + 1].y - cur[i].y) - (cur[i].y - cur[i - 1].y) * (cur[i + 1].x - cur[i].x)) > 1e-9)
      for (let i = 0; i + 1 < pts.length; i++) B.add({ ...seg(pts[i], pts[i + 1], w), layers: [L[curL]], net, kind: "trace" }); paths.push({ net, layer: L[curL], pts, w, from: o.from, to: o.to }) } cur = [] }
  for (const k of nodes) { const i = k % N, j = Math.floor(k / N) % N, l = Math.floor(k / N / N), p = { x: r3(X(i)), y: r3(Y(j)) }
    if (l !== curL) { flush(); if (!viaAt(p.x, p.y, net)) addVia({ name: `V_${net}_${vias.length}`, x: p.x, y: p.y, net, d: 0.3, hole: 0.1 }); curL = l }
    cur.push(p) }
  flush(); return { x: r3(X(end % N)), y: r3(Y(Math.floor(end / N) % N)), layer: L[Math.floor(end / N / N)] } }
/** via for a ball: in the pad when the other side is free, otherwise a short top-layer escape to the nearest legal via site */
function ballVia(k: string): Via | null { const b = ball[k], net = ballNet[k]; const have = vias.find((v) => v.ball === k); if (have) return have
  // a via centred in its own ball pad is smaller than the pad, so only the far side decides
  if (!viaBlocked(b.x, b.y, net) || (!B.hits(disc(b.x, b.y, 0.15), ["bottom"], net, 0.1).length && !B.near(disc(b.x, b.y, 0.5), 0).some((it) => it.layers.length === 2 && Math.hypot(it.pts[0].x - b.x, it.pts[0].y - b.y) < 0.45))) return addVia({ name: "P_" + k.replace(".", "_"), x: b.x, y: b.y, net, d: 0.3, hole: 0.1, ball: k })
  if (process.env.DBG) console.error(`   ${k}: centred via blocked by ${viaBlocked(b.x, b.y, net)}`)
  // the other side is occupied under the ball centre: an off-centre via-in-pad (filled and capped), centre still on the pad
  for (const [d, need] of [[0.3, 0.1], [0.25, 0.09]] as const) { let best = { g: -9, x: 0, y: 0 }
    for (let dx = -0.2; dx <= 0.2001; dx += 0.01) for (let dy = -0.2; dy <= 0.2001; dy += 0.01) { if (Math.hypot(dx, dy) > b.r) continue
      const s = disc(b.x + dx, b.y + dy, d / 2); let g = 9; for (const it of B.near(s, 0.3)) if (it.net !== net) g = Math.min(g, gap(s, it)); if (g > best.g) best = { g, x: r3(b.x + dx), y: r3(b.y + dy) } }
    if (best.g >= need) { report.push(`${k} (${net}): via-in-pad ${Math.hypot(best.x - b.x, best.y - b.y).toFixed(2)} mm off centre, pad ${d} mm, ${best.g.toFixed(3)} mm to the nearest other copper`); return addVia({ name: "P_" + k.replace(".", "_"), x: best.x, y: best.y, net, d, hole: 0.1, ball: k }) } }
  report.push(`!! ${k} (${net}): no via possible`); return null }
/** two-pad part straight across two vias (pin1 on a, pin2 on b) */
function pairPart(name: string, part: string, a: Pt, b: Pt, net1: string, net2: string, layer: Layer): Part | null {
  const ang = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI, rot = (((layer === "bottom" ? ang + 180 : ang) % 360) + 360) % 360
  const p: Part = { name, part, x: r3((a.x + b.x) / 2), y: r3((a.y + b.y) / 2), rot: r3(rot), layer, nets: { pin1: net1, pin2: net2 } }
  const why = partBlocked(p, 0.18); if (why && process.env.DBG) console.error(`   pair ${name} L=${Math.hypot(b.x - a.x, b.y - a.y).toFixed(2)}: ${why}`); return why ? null : p }
const reach = (part: string) => { const f = FP[PARTS[part].fp], off = Math.abs(f.pads[0].x), m = f.pads[0].w / 2 - 0.04; return [Math.max(2 * (off - m), 0.45), 2 * (off + m)] }
/** a two-pad part with pin1 on an existing via; pin2 on an existing via of net2 in reach, else on a new via */
function anchored(name: string, part: string, at: Pt, net1: string, net2: string, layer: Layer = "bottom", existingOnly = false): Part | null {
  const [lo, hi] = reach(part), ideal = 2 * Math.abs(FP[PARTS[part].fp].pads[0].x); let best: { p: Part; nv: Pt | null; cost: number } | null = null
  for (const v of vias) { const L = Math.hypot(v.x - at.x, v.y - at.y); if (v.net !== net2 || L < lo || L > hi) continue
    const p = pairPart(name, part, at, v, net1, net2, layer); if (p && (!best || Math.abs(L - ideal) < best.cost)) best = { p, nv: null, cost: Math.abs(L - ideal) } }
  if (!best && !existingOnly) for (let dx = -hi; dx <= hi + 1e-9; dx += 0.05) for (let dy = -hi; dy <= hi + 1e-9; dy += 0.05) { const L = Math.hypot(dx, dy); if (L < lo || L > hi) continue
    const nv = { x: r3(at.x + dx), y: r3(at.y + dy) }, cost = 1 + Math.abs(L - ideal) + (escapeZone(nv.x, nv.y) ? 50 : 0); if (best && cost >= best.cost) continue
    if (viaBlocked(nv.x, nv.y, net2) || underPart(nv.x, nv.y, 0.15)) continue
    const p = pairPart(name, part, at, nv, net1, net2, layer); if (p) best = { p, nv, cost } }
  if (!best) return null
  commitPart(best.p); if (best.nv) addVia({ name: `V_${name}_2`, x: best.nv.x, y: best.nv.y, net: net2, d: 0.3, hole: 0.1 }); return best.p }
/** a two-pad part anywhere near a point, with its own via(s) inside the pads listed in `viaPins` */
function free(name: string, part: string, near: Pt, net1: string, net2: string, o: { layers?: Layer[]; maxDist?: number; viasPerPad?: number; step?: number; score?: (p: Part) => number; viaPins?: string[]; ok?: (p: Part) => boolean; anywhere?: boolean } = {}): Part | null {
  const n = o.viasPerPad ?? 1, R = o.maxDist ?? 6, st = o.step ?? 0.1, ls = o.layers ?? (["bottom", "top"] as Layer[]), cands: { p: Part; cost: number }[] = []
  for (const layer of ls) for (let dx = -R; dx <= R + 1e-9; dx += st) for (let dy = -R; dy <= R + 1e-9; dy += st) { const d = Math.hypot(dx, dy); if (d > R) continue
    for (const rot of [0, 90]) { const p: Part = { name, part, x: r3(near.x + dx), y: r3(near.y + dy), rot, layer, nets: { pin1: net1, pin2: net2 } }
      if ((o.ok && !o.ok(p)) || (!o.anywhere && [[0, 0], [0.9, 0], [-0.9, 0], [0, 0.9], [0, -0.9]].some(([ax, ay]) => escapeZone(p.x + ax, p.y + ay)))) continue
      cands.push({ p, cost: (o.score ? o.score(p) : d) + (layer === ls[0] ? 0 : 0.5) }) } }
  cands.sort((a, b) => a.cost - b.cost); tick(`${name}: ${cands.length} candidates`)
  for (const { p } of cands) { if (partBlocked(p, 0.2)) continue
    const vs: (Pt & { net: string })[] = []; let ok = true
    for (const q of padsOf(p)) { if (o.viaPins && !o.viaPins.includes(q.pin)) continue; const net = p.nets[q.pin]
      for (let i = 0; i < n && ok; i++) { const t = n === 1 ? 0 : (i - (n - 1) / 2) * 0.5, v = { x: r3(q.x + (p.rot === 0 ? 0 : t)), y: r3(q.y + (p.rot === 0 ? t : 0)), net }; if (viaBlocked(v.x, v.y, net)) ok = false; else vs.push(v) } if (!ok) break }
    if (!ok) continue
    commitPart(p); vs.forEach((v, i) => addVia({ name: `V_${name}_${i + 1}`, x: v.x, y: v.y, net: v.net, d: 0.3, hole: 0.1 })); return p }
  report.push(`!! ${name}: no free site within ${R} mm of (${near.x.toFixed(2)}, ${near.y.toFixed(2)})`); return null }
/** part on a ball's via if it fits there, otherwise close by with a routed link */
const innerNets: string[] = []
const todo: { name: string; part: string; k: string; net2: string }[] = []
const attach = (name: string, part: string, k: string, net2: string) => todo.push({ name, part, k, net2 })
function uncommit(name: string) { const i = parts.findIndex((p) => p.name === name); if (i >= 0) parts.splice(i, 1)
  for (let j = bodies.length - 1; j >= 0; j--) if (bodies[j].ref === name) bodies.splice(j, 1)
  for (const it of B.items) if (it.ref?.startsWith(name + ".") || it.ref?.startsWith(`V_${name}_`)) it.layers = []
  for (let j = vias.length - 1; j >= 0; j--) if (vias[j].name.startsWith(`V_${name}_`)) vias.splice(j, 1) }
function attachAll() {
  const open = todo.filter((t) => { const v = ballVia(t.k); if (!v) { report.push(`!! ${t.name}: ${t.k} has no via`); return false } return !anchored(t.name, t.part, v, ballNet[t.k], t.net2, "bottom", true) }) // first the ones that fit across two existing vias
  for (const t of open) { tick(t.name); const v = ballVia(t.k)!, net = ballNet[t.k]
    if (anchored(t.name, t.part, v, net, t.net2)) continue
    const tried = new Set<string>(); let done = false
    for (let n = 0; n < 8 && !done; n++) {
      const p = free(t.name, t.part, v, net, t.net2, { layers: ["bottom", "top"], maxDist: 8, viaPins: ["pin2"], ok: (q) => ![...tried].some((k) => { const [x, y, l] = k.split(","); return l === q.layer && Math.hypot(+x - q.x, +y - q.y) < 0.7 }) }); if (!p) break
      const pad = padsOf(p).find((q) => q.pin === "pin1")!
      const e = maze(net, { x: v.x, y: v.y, layer: "bottom" }, (x, y, l) => l === p.layer && gap(disc(x, y, 0.001), pad.shape) < -0.06, 0.102, { startVia: true, from: v.name, to: `${t.name}.pin1`, win: 9, quiet: true, clr: 0.1 })
      if (e) { done = true; report.push(`${t.name}: not on the via of ${t.k}; ${Math.hypot(p.x - v.x, p.y - v.y).toFixed(2)} mm away on the ${p.layer} side, linked by a routed trace (site ${n + 1})`) } else { tried.add(`${p.x},${p.y},${p.layer}`); uncommit(t.name) } }
    if (done) continue
    // boxed in by the DDR copper on both outer layers: the part gets a via in each pad and the net runs on an inner layer
    const p = free(t.name, t.part, v, net, t.net2, { layers: ["bottom", "top"], maxDist: 8 }) ?? free(t.name, t.part, v, net, t.net2, { layers: ["bottom", "top"], maxDist: 15, step: 0.15 }) ?? free(t.name, t.part, v, net, t.net2, { layers: ["bottom", "top"], maxDist: 15, step: 0.15, anywhere: true })
    if (p) { innerNets.push(net); report.push(`${t.name}: ${t.k} cannot be reached on the outer layers; part ${Math.hypot(p.x - v.x, p.y - v.y).toFixed(2)} mm away on the ${p.layer} side, net ${net} runs on an inner layer`) } else report.push(`!! ${t.name}: could not be linked to ${t.k}`) } }

// ---------- ball vias, regulator capacitors, calibration ----------
for (const k of ["U1.B9", "U1.A9", "U1.J4", "U_DDR.H1", "U_DDR.M8"]) ballVia(k)
// balls the DDR copper boxes in on both outer layers: via-in-pad now (the DDR route keeps the spot free), routed on layer 4 later
const innerBall = (b: string) => /^[RTUV][1-6]$/.test(b) || ["B5", "C5", "C6"].includes(b)
for (const s of signals) if (innerBall(s.ball)) { const v = ballVia("U1." + s.ball), b = ball["U1." + s.ball]; if (!v || Math.hypot(v.x - b.x, v.y - b.y) > 1e-3) report.push(`!! ${s.name} (${s.ball}): no centred via-in-pad`) }
// ---------- crystal (top side, below the processor) ----------
{ const Y = commitPart({ name: "Y_OSC0", part: "XTAL_24M", x: -43.55, y: 4.8, rot: 90, layer: "top", nets: { pin3: "OSC0_IN", pin1: "OSC0_OUT", pin2: "GND", pin4: "GND" } })
  const yp = Object.fromEntries(padsOf(Y).map((q) => [q.pin, q]))
  for (const g of ["pin2", "pin4"]) addVia({ name: `V_Y_OSC0_${g}`, x: r3(yp[g].x), y: r3(yp[g].y), net: "GND", d: 0.3, hole: 0.1 })
  const cin = commitPart({ name: "C_OSC0_IN", part: "C15P_0402", x: -45.95, y: 5.9, rot: 0, layer: "top", nets: { pin2: "OSC0_IN", pin1: "GND" } })
  const cout = commitPart({ name: "C_OSC0_OUT", part: "C15P_0402", x: -41.4, y: 3.7, rot: 90, layer: "top", nets: { pin2: "OSC0_OUT", pin1: "GND" } })
  const ci = Object.fromEntries(padsOf(cin).map((q) => [q.pin, q])), co = Object.fromEntries(padsOf(cout).map((q) => [q.pin, q]))
  addVia({ name: "V_C_OSC0_IN_1", x: r3(ci.pin1.x), y: r3(ci.pin1.y), net: "GND", d: 0.3, hole: 0.1 }); addVia({ name: "V_C_OSC0_OUT_1", x: r3(co.pin1.x), y: r3(co.pin1.y), net: "GND", d: 0.3, hole: 0.1 })
  const tr = (net: string, pts: Pt[], w: number, from: string, to: string) => { for (let i = 0; i + 1 < pts.length; i++) { const s = seg(pts[i], pts[i + 1], w), h = B.hits(s, ["top"], net, 0.1); if (h.length) report.push(`crystal trace ${net} hits ${h[0].net} ${h[0].kind} ${h[0].ref ?? ""}`); B.add({ ...s, layers: ["top"], net, kind: "trace" }) }; paths.push({ net, layer: "top", pts, w, from, to }) }
  tr("OSC0_IN", [U1("V10"), { x: U1("V10").x, y: 6.3 }], 0.15, "U1.V10", "Y_OSC0.pin3")
  tr("OSC0_IN", [{ x: ci.pin2.x, y: ci.pin2.y }, { x: yp.pin3.x - 0.3, y: yp.pin3.y }], 0.3, "C_OSC0_IN.pin2", "Y_OSC0.pin3")
  tr("OSC0_OUT", [U1("U11"), { x: -43.2, y: 8.75 }, { x: -43.2, y: 7.95 }, { x: -42.85, y: 7.6 }, { x: -41.75, y: 7.6 }, { x: co.pin2.x, y: 7.25 }, { x: co.pin2.x, y: co.pin2.y }], 0.15, "U1.U11", "C_OSC0_OUT.pin2")
  tr("OSC0_OUT", [{ x: co.pin2.x, y: co.pin2.y }, { x: yp.pin1.x + 0.3, y: co.pin2.y }], 0.3, "C_OSC0_OUT.pin2", "Y_OSC0.pin1") }

// ---------- power tree (top side, east of the processor and in the north-west corner) ----------
// +5 V (VIN_5V, CM4 pins 77-87) -> TPS22918 load switch (ON = GLOBAL_EN) -> TPS65217D PMIC: DCDC1 1.35 V VDDS_DDR,
// DCDC2 1.1 V VDD_MPU, DCDC3 1.1 V VDD_CORE, LDO1 1.8 V VDDS_RTC (+ VIO), LS1/LDO3 1.8 V VDD_1V8, LS2/LDO4 3.3 V VDD_3V3,
// LDO2 unused; 5 V without a battery as TPS65217 datasheet 9.2.2.2 case 2 / Figure 61 (AC and USB on the 5 V input,
// BAT + BAT_SENSE tied and floating, TS floating). Wiring to the AM335x per datasheet Figure 60 / SLVU551 Figure 5.
// The CM4 3.3 V / 1.8 V outputs (pins 84/86, 88/90) have their own TLV62569 bucks from +5 V.
// Every local connection is a short top-layer trace from pad to pad; rails reach the inner layers through the vias named
// V_SRC_<net> (planes.ts: feed-width check from these), GND through a via in each ground pad.
const POWER: string[] = [] // names of the power-tree parts
{ const snap = () => ({ it: B.items.length, pa: paths.length, vi: vias.length, pr: parts.length, bo: bodies.length })
  const rollback = (s: ReturnType<typeof snap>) => { for (let i = s.it; i < B.items.length; i++) B.items[i].layers = []; paths.length = s.pa; vias.length = s.vi; parts.length = s.pr; bodies.length = s.bo }
  const padAt = (ref: string) => { const i = ref.lastIndexOf("."), p = parts.find((q) => q.name === ref.slice(0, i)); if (!p) throw Error("no part " + ref); const q = padsOf(p).find((q) => q.pin === ref.slice(i + 1)); if (!q) throw Error("no pad " + ref); return { ...q, layer: p.layer } }
  const viaRef = (name: string) => vias.find((v) => v.name === name)
  /** top-layer trace from a pad to a pad (or to a via of this net, "via:<name>") */
  const link = (net: string, from: string, to: string, w = 0.25): boolean => { const a = padAt(from), v = to.startsWith("via:") ? viaRef(to.slice(4)) : null, b = v ? null : padAt(to)
    const goal = v ? (x: number, y: number) => Math.hypot(x - v.x, y - v.y) < 0.06 : (x: number, y: number) => gap(disc(x, y, 0.001), b!.shape) < -0.06
    const d = Math.hypot((v ?? b!).x - a.x, (v ?? b!).y - a.y)
    return !!maze(net, { x: a.x, y: a.y, layer: a.layer }, (x, y, l) => l === a.layer && goal(x, y), w, { layers: [a.layer], win: Math.min(9, d + 3), from, to, quiet: true, clr: 0.1 }) }
  const must = (ok: boolean, what: string) => { if (!ok) report.push(`!! power: ${what}`); return ok }
  const link0 = link; const linkSafe = (net: string, from: string, to: string, w?: number) => { try { return link0(net, from, to, w) } catch (e) { report.push(`!! power: ${from} -> ${to}: ${(e as Error).message}`); return false } }
  type PL = { part: string; at: Pt; nets: Record<string, string>; links?: [string, string, number?][]; vias?: [string, string?][]; R?: number; layer?: Layer; rots?: number[]; viaOk?: Record<string, (x: number, y: number) => boolean>; gapBody?: number }
  /** a part as close as it fits to `at`, scored by the length of its links; its links routed and its vias set, or the next site */
  function place(name: string, o: PL): Part | null { const layer = o.layer ?? "top", R = o.R ?? 3.5, cands: { p: Part; cost: number }[] = []
    const lost = (o.links ?? []).map(([, to]) => to).filter((to) => to.startsWith("via:") ? !viaRef(to.slice(4)) : !parts.some((q) => q.name === to.slice(0, to.lastIndexOf("."))))
    if (lost.length) { report.push(`!! power: ${name} not placed: ${lost.join(" ")} missing`); return null }
    const why: Record<string, number> = {}
    for (let dx = -R; dx <= R + 1e-9; dx += 0.1) for (let dy = -R; dy <= R + 1e-9; dy += 0.1) for (const rot of o.rots ?? [0, 90, 180, 270]) {
      const p: Part = { name, part: o.part, x: r3(o.at.x + dx), y: r3(o.at.y + dy), rot, layer, nets: o.nets }, pads = padsOf(p); let cost = 0.3 * Math.hypot(dx, dy)
      for (const [pin, to] of o.links ?? []) { const a = pads.find((q) => q.pin === pin)!, b = to.startsWith("via:") ? viaRef(to.slice(4))! : padAt(to); cost += Math.hypot(a.x - b.x, a.y - b.y) }
      cands.push({ p, cost }) }
    cands.sort((a, b) => a.cost - b.cost); let tries = 0
    for (const { p } of cands) { const pb = partBlocked(p, o.gapBody ?? 0.12) ?? (escapeZone(p.x, p.y) ? "escape" : null); if (pb) { const k = pb.split(" ").slice(0, 2).join(" "); why[k] = (why[k] ?? 0) + 1; continue }
      const pads = padsOf(p); let bad = false
      for (const [pin] of o.vias ?? []) { const q = pads.find((q) => q.pin === pin)!; const vb = viaBlocked(q.x, q.y, p.nets[pin]) ?? (escapeZone(q.x, q.y) ? "escape" : null) ?? (o.viaOk?.[pin] && !o.viaOk[pin](q.x, q.y) ? "region" : null); if (vb) { why["via " + pin + " " + vb.split(" ")[0]] = (why["via " + pin + " " + vb.split(" ")[0]] ?? 0) + 1; bad = true } }
      if (bad) continue
      if (++tries > 60) break
      const s = snap(); commitPart(p)
      for (const [pin, nm] of o.vias ?? []) { const q = pads.find((q) => q.pin === pin)!; addVia({ name: nm ?? `V_${name}_${pin}`, x: r3(q.x), y: r3(q.y), net: p.nets[pin], d: 0.3, hole: 0.1 }) }
      if ((o.links ?? []).every(([pin, to, w]) => { const r = link(p.nets[pin], `${name}.${pin}`, to, w ?? 0.25); if (!r && process.env.DBGP === name) console.error(`  ${name} at (${p.x}, ${p.y}) r${p.rot}: link ${pin} -> ${to} failed`); return r })) { POWER.push(name); return p }
      rollback(s) }
    report.push(`!! power: ${name} (${o.part}) not placed near (${o.at.x}, ${o.at.y}); ${tries} sites tried for links, rejected: ${JSON.stringify(Object.entries(why).sort((a, b) => b[1] - a[1]).slice(0, 5))}`); return null }
  /** a via of the pad's net near the pad (outside every part body), joined to it on top */
  function stub(net: string, pad: string, name: string, ok?: (x: number, y: number) => boolean, R = 2.2, w = 0.2): boolean { if (!parts.some((q) => q.name === pad.split(".")[0])) return false; const a = padAt(pad), cs: Pt[] = []
    for (let dx = -R; dx <= R + 1e-9; dx += 0.05) for (let dy = -R; dy <= R + 1e-9; dy += 0.05) { const d = Math.hypot(dx, dy); if (d < 0.45 || d > R) continue; cs.push({ x: r3(a.x + dx), y: r3(a.y + dy) }) }
    cs.sort((p, q) => Math.hypot(p.x - a.x, p.y - a.y) - Math.hypot(q.x - a.x, q.y - a.y)); let tries = 0
    for (const c of cs) { if (viaBlocked(c.x, c.y, net) || underPart(c.x, c.y, 0.17) || escapeZone(c.x, c.y) || (ok && !ok(c.x, c.y))) continue
      if (++tries > 40) break
      const s = snap(); addVia({ name, x: c.x, y: c.y, net, d: 0.3, hole: 0.1 }); if (link(net, pad, "via:" + name, w)) return true; rollback(s) }
    report.push(`!! power: no via for ${pad} (${net})`); return false }
  const G = "GND"
  // regions of the inner layers (planes.ts has the same): a feed via has to land in its rail's copper
  const inVsys3 = (x: number, y: number) => x > -33.3 && x < -24.9 && y > 13.1 && y < 23.2 // layer 3 island under the PMIC
  const inDdr3 = (x: number, y: number) => y > 19.6 && x < -33.9 && x > -36.3 // layer 3, VDDS_DDR north band
  const inMpu4 = (x: number, y: number) => x > -36.3 && x < -33.4 && y > 10.2 && y < 21.2 // layer 4, VDD_MPU strip west of the PMIC
  const in1v8_4 = (x: number, y: number) => x > -26.3 && y < 22.1 // layer 4, VDD_1V8 east column
  const in3v3_3 = (x: number, y: number) => x > -24.6 || y < 12.8 // layer 3, VDD_3V3 outside the VSYS island
  const inCore4 = (x: number, y: number) => x < -26.9 && x > -33.6 && y > 9.4 && y < 14.0 // layer 4, VDD_CORE south of the PMIC
  const inVin4 = (x: number, y: number) => (x > -33.3 && y > 24.4) || y > 33.4 || (x < -63.2 && y > 23.9) // layer 4, VIN_5V
  // TPS65217D at (-28.6, 18.0), turned 270 degrees: DCDC1/DCDC2 face the processor (west), DCDC3 south, LDO3/LDO4 east, inputs north
  const PM = commitPart({ name: "U_PMIC", part: "PMIC_TPS65217D", x: -28.6, y: 18.0, rot: 270, layer: "top", nets: {
    pin1: "PMIC_LDO2", pin2: "VSYS", pin3: "VDDS_RTC", pin4: "PMIC_BAT", pin5: "PMIC_BAT", pin6: "PMIC_BAT", pin7: "VSYS", pin8: "VSYS", pin9: "PMIC_POWER_EN", pin10: "PMIC_AC", pin12: "PMIC_AC",
    pin13: "EXT_WAKEUP", pin18: "VDDS_RTC", pin19: "VDDS_DDR", pin20: "PMIC_SW1", pin21: "VSYS", pin22: "VSYS", pin23: "PMIC_SW2", pin24: "VDD_MPU",
    pin26: "PMIC_PGOOD", pin27: "ID_SD", pin28: "ID_SC", pin29: "VDD_CORE", pin30: G, pin31: "PMIC_SW3", pin32: "VSYS",
    pin39: "VSYS", pin40: "VDD_1V8", pin41: G, pin42: "VSYS", pin43: "VDD_3V3", pin45: "NMI_N", pin46: "RTC_PWRONRST_N", pin47: "PMIC_BYPASS", pin48: "PMIC_INTLDO", pin49: G } })
  POWER.push("U_PMIC")
  for (const dx of [-1.1, 0, 1.1]) for (const dy of [-1.2, 0, 1.2]) addVia({ name: `V_PMIC_EP_${vias.length}`, x: r3(PM.x + dx), y: r3(PM.y + dy), net: G, d: 0.3, hole: 0.1 }) // thermal pad
  const P = (n: number) => `U_PMIC.pin${n}`
  must(linkSafe("PMIC_BAT", P(4), P(5), 0.2) && linkSafe("PMIC_BAT", P(5), P(6), 0.2), "BAT/BAT_SENSE tie")
  must(linkSafe("VSYS", P(7), P(8), 0.2), "SYS pins")
  must(linkSafe(G, P(30), P(49), 0.2) && linkSafe(G, P(41), P(49), 0.2), "PGND/AGND to the thermal pad")
  B.add({ ...rect(PM.x, PM.y, 4.8, 4.8), layers: ["top"], net: "KEEPOUT", kind: "keepout", ref: "U_PMIC.keepout" }) // no trace between the pad ring and the thermal pad
  // vias next to the pins that leave the block on an inner layer, before the capacitors take the room:
  // LS1_IN / LS2_IN to the VSYS island, the control lines to the processor (PWR_EN, LDO_PGOOD, nWAKEUP, nINT, I2C0), VIO on LDO1
  must(stub("VSYS", P(39), "V_PMIC_LS1IN", inVsys3), "LS1_IN"); must(stub("VSYS", P(42), "V_PMIC_LS2IN", inVsys3), "LS2_IN")
  must(stub("PMIC_POWER_EN", P(9), "V_PMIC_PWREN", (x, y) => y > 24.0, 3.5), "PWR_EN"); must(stub("RTC_PWRONRST_N", P(46), "V_PMIC_LDOPG"), "LDO_PGOOD")
  must(stub("EXT_WAKEUP", P(13), "V_PMIC_WAKE"), "nWAKEUP"); must(stub("NMI_N", P(45), "V_PMIC_INT"), "nINT")
  // DCDC1 / DCDC3 output sense on the rail's inner-layer copper next to the pin (the switch-node traces leave no room for a top-layer line)
  must(stub("ID_SD", P(27), "V_PMIC_SDA"), "SDA"); must(stub("ID_SC", P(28), "V_PMIC_SCL"), "SCL")
  must(stub("VDDS_RTC", P(18), "V_PMIC_VIO", (x, y) => y > 18.95 && x < -31.95, 2.5, 0.15), "VIO")
  must(stub("VDDS_DDR", P(19), "V_PMIC_FB1", (x, y) => y > 18.3), "DCDC1 sense"); must(stub("VDD_CORE", P(29), "V_PMIC_FB3", (x, y) => x < -29.3 && y > 13.9), "DCDC3 sense")
  // DCDC1 / DCDC2 (west, 4.3 mm between the PMIC pads and the BGA keep-out): one 10 uF across VIN_DCDC1 + VIN_DCDC2 with a
  // second one under it on the bottom side on the same vias, L1 north-west, L2 south-west, each output capacitor beyond
  // its inductor (VDDS_DDR via into the layer-3 north band, VDD_MPU via into the layer-4 MPU strip), sense lines to them
  const fixed = (name: string, part: string, x: number, y: number, rot: number, nets: Record<string, string>, links: [string, string, number][] = [], vs: [string, string?][] = [], layer: Layer = "top") => {
    const p: Part = { name, part, x, y, rot, layer, nets }, why = partBlocked(p, 0.12); if (why) report.push(`!! power: ${name} at (${x}, ${y}): ${why}`)
    commitPart(p); POWER.push(name); const pads = padsOf(p)
    for (const [pin, nm] of vs) { const q = pads.find((q) => q.pin === pin)!, vb = viaBlocked(q.x, q.y, nets[pin]); if (vb && !viaAt(r3(q.x), r3(q.y), nets[pin])) report.push(`!! power: via ${name}.${pin}: ${vb}`); addVia({ name: nm ?? `V_${name}_${pin}`, x: r3(q.x), y: r3(q.y), net: nets[pin], d: 0.3, hole: 0.1 }) }
    for (const [pin, to, w] of links) must(linkSafe(nets[pin], `${name}.${pin}`, to, w), `${name}.${pin} -> ${to}`)
    return p }
  fixed("C_PMIC_IN1", "C10U_0603", -33.3, 16.8, 180, { pin1: "VSYS", pin2: G }, [["pin1", P(21), 0.2], ["pin1", P(22), 0.2]], [["pin1"], ["pin2"]])
  fixed("C_PMIC_IN2", "C10U_0603", -33.3, 16.8, 0, { pin1: "VSYS", pin2: G }, [], [["pin1"], ["pin2"]], "bottom")
  fixed("L_PMIC1", "L2U2_1008", -34.5, 20.0, 90, { pin1: "PMIC_SW1", pin2: "VDDS_DDR" }, [["pin1", P(20), 0.25]])
  fixed("C_PMIC_OUT1", "C10U_0603", -34.5, 23.45, 90, { pin1: "VDDS_DDR", pin2: G }, [["pin1", "L_PMIC1.pin2", 0.5]], [["pin1", "V_SRC_VDDS_DDR"], ["pin2"]])
  fixed("L_PMIC2", "L2U2_1008", -34.5, 13.6, 270, { pin1: "PMIC_SW2", pin2: "VDD_MPU" }, [["pin1", P(23), 0.25]])
  fixed("C_PMIC_OUT2", "C10U_0603", -34.5, 10.0, 270, { pin1: "VDD_MPU", pin2: G }, [["pin1", "L_PMIC2.pin2", 0.5]], [["pin1", "V_SRC_VDD_MPU"], ["pin2"]])
  must(linkSafe("VDD_MPU", P(24), "C_PMIC_OUT2.pin1", 0.15), "DCDC2 sense")
  // DCDC3 (south)
  fixed("C_PMIC_IN3", "C10U_0603", -26.3, 13.4, 270, { pin1: "VSYS", pin2: G }, [["pin1", P(32), 0.2]], [["pin1"], ["pin2"]])
  place("L_PMIC3", { part: "L2U2_1008", at: { x: -28.2, y: 11.4 }, nets: { pin1: "PMIC_SW3", pin2: "VDD_CORE" }, links: [["pin1", P(31), 0.2]] })
  place("C_PMIC_OUT3", { part: "C10U_0603", at: { x: -29.4, y: 9.4 }, nets: { pin1: "VDD_CORE", pin2: G }, links: [["pin1", "L_PMIC3.pin2", 0.5]], vias: [["pin1", "V_SRC_VDD_CORE"], ["pin2"]], viaOk: { pin1: inCore4 } })
  // inputs (north): SYS 2 x 10 uF (Figure 61: 22 uF), VINLDO 10 uF, AC/USB 2 x 10 uF, LDO1 / LDO2 2.2 uF
  fixed("C_PMIC_AC1", "C10U_0603", -30.6, 22.6, 90, { pin1: "PMIC_AC", pin2: G }, [["pin1", P(12), 0.2], ["pin1", P(10), 0.2]], [["pin2"]])
  fixed("C_PMIC_SYS1", "C10U_0603", -28.95, 22.6, 90, { pin1: "VSYS", pin2: G }, [["pin1", P(7), 0.2], ["pin1", P(8), 0.2]], [["pin1"], ["pin2"]])
  fixed("C_PMIC_SYS2", "C10U_0603", -28.95, 22.6, 270, { pin1: "VSYS", pin2: G }, [], [["pin1"], ["pin2"]], "bottom")
  fixed("C_PMIC_LDO1", "C2U2_0402", -27.2, 22.1, 90, { pin1: "VDDS_RTC", pin2: G }, [["pin1", P(3), 0.2]], [["pin2"]])
  must(stub("VDDS_RTC", P(3), "V_PMIC_LDO1", (x, y) => y < 23.8, 2.5, 0.15), "LDO1 via") // LDO1 out (pin 3) to VIO (pin 18) and the processor: through the inner layers
  fixed("C_PMIC_LDOIN", "C10U_0603", -26.0, 23.0, 90, { pin1: "VSYS", pin2: G }, [["pin1", P(2), 0.2]], [["pin1"], ["pin2"]])
  // load switch: +5 V in, GLOBAL_EN on ON (100 k to +5 V as on the CM4), CT 1 nF (about 2 ms rise, TPS22918 table 6.6), QOD on VOUT
  place("U_LS", { part: "LS_TPS22918", at: { x: -29.6, y: 26.6 }, nets: { pin1: "VIN_5V", pin2: G, pin3: "GLOBAL_EN", pin4: "PMIC_LSCT", pin5: "PMIC_AC", pin6: "PMIC_AC" }, links: [["pin6", "C_PMIC_AC1.pin1", 0.5]], vias: [["pin1", "V_SRC_VIN_5V"], ["pin2"], ["pin3"]], viaOk: { pin1: inVin4 } })
  must(linkSafe("PMIC_AC", "U_LS.pin5", "U_LS.pin6", 0.25), "TPS22918 QOD to VOUT")
  place("C_PMIC_AC2", { part: "C10U_0603", at: { x: -31.6, y: 24.6 }, nets: { pin1: "PMIC_AC", pin2: G }, links: [["pin1", "C_PMIC_AC1.pin1", 0.4]], vias: [["pin2"]] })
  place("C_LS_IN", { part: "C10U_0603", at: { x: -27.0, y: 27.6 }, nets: { pin1: "VIN_5V", pin2: G }, links: [["pin1", "U_LS.pin1", 0.4]], vias: [["pin1"], ["pin2"]], viaOk: { pin1: inVin4 } })
  place("C_LS_CT", { part: "C1N_0402", at: { x: -31.0, y: 27.6 }, nets: { pin1: "PMIC_LSCT", pin2: G }, links: [["pin1", "U_LS.pin4", 0.2]], vias: [["pin2"]] })
  place("R_GLOBAL_EN", { part: "R100K_0402", at: { x: -31.0, y: 28.6 }, R: 5, nets: { pin1: "GLOBAL_EN", pin2: "VIN_5V" }, links: [["pin1", "U_LS.pin3", 0.2]], vias: [["pin2"]], viaOk: { pin2: inVin4 } })
  // LDO3 / LDO4 outputs (east), bias capacitors
  fixed("C_PMIC_LS1", "C10U_0603", -24.0, 16.0, 270, { pin1: "VDD_1V8", pin2: G }, [["pin1", P(40), 0.25]], [["pin1", "V_SRC_VDD_1V8"], ["pin2"]])
  fixed("C_PMIC_LS2", "C10U_0603", -24.0, 18.9, 90, { pin1: "VDD_3V3", pin2: G }, [["pin1", P(43), 0.25]], [["pin1", "V_SRC_VDD_3V3"], ["pin2"]])
  fixed("C_PMIC_BYP", "C10U_0603", -24.0, 21.5, 90, { pin1: "PMIC_BYPASS", pin2: G }, [["pin1", P(47), 0.2]], [["pin2"]])
  place("C_PMIC_INT", { part: "C100N_0402", at: { x: -25.0, y: 22.2 }, R: 5, nets: { pin1: "PMIC_INTLDO", pin2: G }, links: [["pin1", P(48), 0.2]], vias: [["pin2"]] })
  must(stub("PMIC_LDO2", P(1), "V_PMIC_LDO2", undefined, 3.0), "LDO2 via") && place("C_PMIC_LDO2", { part: "C2U2_0402", at: viaRef("V_PMIC_LDO2")!, R: 3, layer: "bottom", nets: { pin1: "PMIC_LDO2", pin2: G }, links: [["pin1", "via:V_PMIC_LDO2", 0.2]], vias: [["pin2"]] })
  // PGOOD -> open-drain buffer (VCC = LDO1 1.8 V, up first) -> RUN_PG = PWRONRSTn, 10 k to VDD_3V3 at the ball
  place("U_RUNPG", { part: "BUF_LVC1G07", at: { x: -32.8, y: 11.0 }, R: 5, nets: { pin2: "PMIC_PGOOD", pin3: G, pin4: "RUN_PG", pin5: "VDDS_RTC" }, links: [["pin2", P(26), 0.2]], vias: [["pin3"], ["pin4"], ["pin5"]] })
  place("C_RUNPG", { part: "C100N_0402", at: { x: -33.0, y: 9.0 }, R: 5, nets: { pin1: "VDDS_RTC", pin2: G }, links: [["pin1", "U_RUNPG.pin5", 0.2]], vias: [["pin2"]] })
  // CM4_3V3 / CM4_1V8 bucks, north-west corner: TLV62569 datasheet Figure 5 / Table 4 (2.2 uH, 10 uF), 4.7 uF input
  // feedback 0.6 V x (1 + R1/R2): 3V3 100k/22k = 3.327 V, 1V8 20k/10k = 1.800 V; EN of the 3V3 buck on VDD_3V3 (off with
  // GLOBAL_EN), EN of the 1V8 buck from CM4_3V3 through 100k/100nF (RC delay, 1.8 V after 3.3 V)
  const inCm1v8 = (x: number, y: number) => x < -60.3 && y > 31.6, inCm3v3 = (x: number, y: number) => x < -52.5 && y > 23.9 && !(x < -59.7 && y > 31.0)
  for (const [tag, at, fb1, fb2, en, outOk] of [["3V3", { x: -67.5, y: 28.6 }, "R100K_0402", "R22K_0402", "VDD_3V3", inCm3v3], ["1V8", { x: -68.7, y: 33.8 }, "R20K_0402", "R10K_0402", "CM4_EN1V8", inCm1v8]] as const) {
    const out = "CM4_" + tag, sw = "CM4_SW" + tag.slice(0, 1), fb = "CM4_FB" + tag.slice(0, 1), U = "U_CM4_" + tag
    fixed(U, "BUCK_TLV62569", at.x, at.y, 0, { pin1: en, pin2: G, pin3: sw, pin4: "VIN_5V", pin5: fb }, [], tag === "3V3" ? [["pin2"], ["pin1"]] : [["pin2"]])
    if (tag === "3V3") { fixed("L_CM4_3V3", "L2U2_1008", -63.4, 29.6, 0, { pin1: sw, pin2: out }, [["pin1", `${U}.pin3`, 0.4]]); fixed("C_CM4_3V3_OUT", "C10U_0603", -63.4, 27.8, 180, { pin1: out, pin2: G }, [["pin1", "L_CM4_3V3.pin2", 0.5]], [["pin1", "V_SRC_CM4_3V3"], ["pin2"]]) }
    else fixed("L_CM4_1V8", "L2U2_1008", -64.9, 34.4, 90, { pin1: sw, pin2: out }, [["pin1", `${U}.pin3`, 0.4]])
    if (tag === "1V8") { place("R_CM4_EN1V8", { part: "R100K_0402", at, nets: { pin1: "CM4_3V3", pin2: "CM4_EN1V8" }, links: [["pin2", "U_CM4_1V8.pin1", 0.2]], vias: [["pin1"]], viaOk: { pin1: inCm3v3 }, R: 5 })
      place("C_CM4_EN1V8", { part: "C100N_0402", at, nets: { pin1: "CM4_EN1V8", pin2: G }, links: [["pin1", "U_CM4_1V8.pin1", 0.2]], vias: [["pin2"]], R: 5, gapBody: 0.25 }) }
    place(`C_CM4_${tag}_IN`, { part: "C4U7_0402", at, nets: { pin1: "VIN_5V", pin2: G }, links: [["pin1", `${U}.pin4`, 0.4]], vias: [["pin1"], ["pin2"]], viaOk: { pin1: inVin4 } })
    if (false) place(`L_CM4_${tag}`, { part: "L2U2_1008", at, nets: { pin1: sw, pin2: out }, links: [["pin1", `${U}.pin3`, 0.4]] })
    if (tag === "1V8") place(`C_CM4_${tag}_OUT`, { part: "C10U_0603", at: { x: -66.5, y: 36.0 }, R: 5, nets: { pin1: out, pin2: G }, links: [["pin1", `L_CM4_${tag}.pin2`, 0.5]], vias: [["pin1", "V_SRC_" + out], ["pin2"]], viaOk: { pin1: outOk } })
    place(`R_CM4_${tag}_FB1`, { part: fb1, at, R: 5, nets: { pin1: out, pin2: fb }, links: [["pin2", `${U}.pin5`, 0.2]], vias: [["pin1"]], viaOk: { pin1: outOk } })
    place(`R_CM4_${tag}_FB2`, { part: fb2, at, R: 5, nets: { pin1: fb, pin2: G }, links: [["pin1", `R_CM4_${tag}_FB1.pin2`, 0.2]], vias: [["pin2"]], gapBody: 0.25 }) }
  // pull-ups of the PMIC control lines and I2C0 beside their PMIC / buffer pin; the rest (and the fallback): top side in the free north-east corner, each pin on a via, the
  // signal end joined to its ball (and the PMIC pin) on an inner layer, so nothing sits in the processor's signal escape;
  // spaced 0.75 mm apart so each via has a way out on the inner layers
  const v3v3 = (x: number, y: number) => x > -33.6 && y > 23.6 && y < 33.0 // layer-3 3V3 north of the VSYS island
  for (const [name, part, b, to] of [["R_PU_RUN_PG", "R10K_0402", "B15", "VDD_3V3"], ["R_PU_NMI", "R10K_0402", "B18", "VDD_3V3"], ["R_PU_ID_SD", "R4K7_0402", "C17", "VDD_3V3"], ["R_PU_ID_SC", "R4K7_0402", "C16", "VDD_3V3"],
    ["R_PU_WAKE", "R100K_0402", "C5", "VDDS_RTC"], ["R_PU_GPIO2", "R1K8_0402", "E18", "VDD_3V3"], ["R_PU_GPIO3", "R1K8_0402", "E17", "VDD_3V3"], ["R_PU_SDA0", "R1K8_0402", "D18", "VDD_3V3"],
    ["R_PU_SCL0", "R1K8_0402", "D17", "VDD_3V3"], ["R_PU_SD_PWR_ON", "R10K_0402", "J18", "VDD_3V3"]] as const) {
    const net = ballNet["U1." + b]; if (!ballVia("U1." + b)) { report.push(`!! power: ${name}: U1.${b} has no via`); continue }
    // the PMIC-side lines first try a spot beside their PMIC / buffer pin, joined on the top layer: no extra inner-layer run
    const local: Record<string, [Pt, [string, string, number?][], [string, string?][], Record<string, (x: number, y: number) => boolean>]> = {
      R_PU_ID_SD: [{ x: -30.0, y: 12.5 }, [["pin1", "via:V_PMIC_SDA", 0.15]], [["pin2"]], { pin2: in3v3_3 }],
      R_PU_ID_SC: [{ x: -29.0, y: 12.5 }, [["pin1", "via:V_PMIC_SCL", 0.15]], [["pin2"]], { pin2: in3v3_3 }],
      R_PU_RUN_PG: [{ x: -33.5, y: 8.5 }, [["pin1", "U_RUNPG.pin4", 0.15]], [["pin2"]], { pin2: in3v3_3 }],
      R_PU_NMI: [{ x: -23.6, y: 13.5 }, [["pin1", "via:V_PMIC_INT", 0.15]], [["pin2"]], { pin2: in3v3_3 }],
      R_PU_WAKE: [{ x: -33.0, y: 19.6 }, [["pin1", "via:V_PMIC_WAKE", 0.15], ["pin2", "via:V_PMIC_VIO", 0.15]], [], {}] }
    const lc = local[name]
    if (lc && place(name, { part, at: lc[0], R: 4, nets: { pin1: net, pin2: to }, links: lc[1], vias: lc[2], viaOk: lc[3] })) continue
    if (place(name, { part, at: { x: -30.5, y: 30.0 }, R: 7, gapBody: 0.75, nets: { pin1: net, pin2: to }, vias: [["pin1"], ["pin2"]], viaOk: { pin1: (x, y) => y > 23.6 && y < 33.0 && x > -36.3, pin2: to === "VDD_3V3" ? v3v3 : (x, y) => y > 23.6 && y < 33.0 && x > -36.3 } })) innerNets.push(net) }
}
for (const b of ["C6", "B5", "C5", "B18", "C16", "C17", "B15", ...SYSBOOT_BALLS, "E18", "E17", "D18", "D17", "J18"]) if (!ballVia("U1." + b)) report.push(`!! U1.${b}: no via`)
innerNets.push("PMIC_POWER_EN", "RTC_PWRONRST_N", "EXT_WAKEUP", "NMI_N", "ID_SD", "ID_SC", "RUN_PG", "GLOBAL_EN")
if (process.env.POWERONLY) { console.log(report.join("\n")); await Bun.write(import.meta.dir + "/plan-items.json", JSON.stringify({ items: B.items, bodies })); process.exit(0) }

attach("C_CAP_RTC", "C1U_0402", "U1.D6", "GND"); attach("C_VBB_MPU", "C1U_0402", "U1.C10", "GND"); attach("C_SRAM_CORE", "C1U_0402", "U1.D9", "GND"); attach("C_SRAM_MPU", "C1U_0402", "U1.D11", "GND")
attach("R_ZQ", "R240_0201", "U_DDR.L8", "GND"); attach("R_VTP", "R49R9_0402", "U1.J3", "GND"); attach("C_VDDS_RTC", "C100N_0402", "U1.D7", "GND")
attachAll()
// DDR_VREF: a via per ball into the layer-4 VREF copper, and a 100 nF bypass next to each device connection
for (const [k, nm] of [["U1.J4", "C_VREF_CPU"], ["U_DDR.H1", "C_VREF_DQ"], ["U_DDR.M8", "C_VREF_CA"]] as const) { const v = ballVia(k); if (!v) continue
  if (!anchored(nm, "C100N_0201", v, "DDR_VREF", "GND")) { const p = free(nm, "C100N_0402", v, "DDR_VREF", "GND", { maxDist: 8 }); if (p) report.push(`${nm}: ${Math.hypot(p.x - v.x, p.y - v.y).toFixed(2)} mm from the VREF via of ${k} (own vias into the VREF copper)`) } }

// ---------- decoupling straight across supply/ground ball vias (100 nF 0402) ----------
function onBallVias(prefix: string, chip: string, nets: Record<string, number>, first: string[] = [], part = "C100N_0402", got: Record<string, number> = {}) { tick(prefix)
  const vs = vias.filter((v) => v.ball?.startsWith(chip + ".") && nets[v.net]).sort((a, b) => (first.indexOf(a.ball!.split(".")[1]) + 100) % 100 - (first.indexOf(b.ball!.split(".")[1]) + 100) % 100)
  for (const want of [0.8, 1.14]) for (let pass = 0; pass < 2; pass++) for (const v of vs) { const bn = v.ball!.split(".")[1], name = `${prefix}_${bn}`
    if ((got[v.net] ?? 0) >= nets[v.net] || (pass === 0 && !first.includes(bn)) || parts.some((p) => p.name === name)) continue
    for (const w of vias.filter((w) => w.net === "GND" && w.ball?.startsWith(chip + ".") && Math.abs(Math.hypot(w.x - v.x, w.y - v.y) - want) < 0.02)) { const p = pairPart(name, part, v, w, v.net, "GND", "bottom"); if (!p) continue
      commitPart(p); got[v.net] = (got[v.net] ?? 0) + 1; break } }
  return got }
report.push("processor decoupling on ball vias: " + JSON.stringify(onBallVias("C", "U1", { VDD_CORE: 10, VDD_MPU: 5, VDD_3V3: 8, VDD_1V8: 9 }, ["E7", "R10", "R11", "H15", "D8", "N16", "E9", "D10", "R16", "N15", "R15"])))
for (const b of ["D10", "R10", "R11", "H15", "N16", "E7", "D8", "E9"]) if (!parts.some((p) => p.name === "C_" + b)) { const v = viaAt(U1(b).x, U1(b).y, ballNet["U1." + b])!; if (!anchored("C_" + b, "C100N_0402", v, v.net, "GND")) report.push(`C_${b}: no site at the ball via (${v.net})`) }
// DDR high-speed bypass (Table 7-65): processor 20 within 400 mil, memory 12 within 150 mil
const ballsOf = new Map<string, Pt[]>()
const nearestBall = (chip: string, net: string, p: Pt) => { const key = chip + "/" + net; let a = ballsOf.get(key); if (!a) ballsOf.set(key, (a = Object.keys(ball).filter((k) => k.startsWith(chip + ".") && ballNet[k] === net).map((k) => ball[k]))); let m = 1e9; for (const b of a) { const d = Math.hypot(b.x - p.x, b.y - p.y); if (d < m) m = d } return m }
for (const [chip, tag, need, limit, c] of [["U_DDR", "RAM", 12, 3.81, { x: -70, y: 15.15 }], ["U1", "CPU", 20, 10.16, { x: -48.4, y: 15.55 }]] as const) {
  const hs = () => parts.filter((p) => p.name.startsWith("C_HS_" + tag)), dist = (p: Pt) => Math.max(nearestBall(chip, "VDDS_DDR", p), nearestBall(chip, "GND", p))
  // (a) on the opposite side, straight across a VDDS_DDR ball via and a ground ball via (via sharing allowed there: Table 7-65 note 7)
  const g0 = onBallVias("C_HS_" + tag, chip, { VDDS_DDR: need }), onVias = onBallVias("C_HS_" + tag, chip, { VDDS_DDR: need }, [], "C100N_0201", g0).VDDS_DDR ?? 0
  // (b) under the device: one end on a ground ball via, the other on a new VDDS_DDR via between the balls
  let under = 0
  for (const g of vias.filter((v) => v.ball?.startsWith(chip + ".") && v.net === "GND").sort((p, q) => nearestBall(chip, "VDDS_DDR", p) - nearestBall(chip, "VDDS_DDR", q))) { if (hs().length >= need) break
    if (nearestBall(chip, "VDDS_DDR", g) > (chip === "U1" ? 3.3 : 2.5)) break
    if (anchored(`C_HS_${tag}_U${under + 1}`, "C100N_0201", g, "GND", "VDDS_DDR")) under++ }
  // (c) anywhere else inside the distance limit, two vias of its own
  for (let n = hs().length; n < need; n++) if (!free(`C_HS_${tag}_X${n + 1}`, "C100N_0402", c, "VDDS_DDR", "GND", { maxDist: 9.5, step: 0.15, ok: (p) => dist(p) <= limit - 0.4 && !hs().some((o) => Math.hypot(o.x - p.x, o.y - p.y) < 1.0), score: dist })) break
  report.push(`DDR high-speed bypass ${tag}: ${hs().length}/${need} (${onVias} across ball vias, ${under} under the device on a ground ball via); worst distance to a supply/ground ball ${Math.max(...hs().map(dist)).toFixed(2)} mm (limit ${limit})`) }

// ---------- bulk capacitors (10 uF 0603, two vias in each pad) ----------
for (const [name, net, near, layers] of [
  ["C_BULK_DDR_CPU1", "VDDS_DDR", { x: -50.5, y: 24.5 }, ["bottom", "top"]], ["C_BULK_DDR_CPU2", "VDDS_DDR", { x: -50.5, y: 6.0 }, ["bottom", "top"]],
  ["C_BULK_DDR_RAM1", "VDDS_DDR", { x: -70, y: 21.5 }, ["bottom", "top"]], ["C_BULK_DDR_RAM2", "VDDS_DDR", { x: -70, y: 8.8 }, ["bottom", "top"]],
  // the other rails: east of the processor, clear of the signal escape from its north-east corner to J1
  ["C_BULK_CORE1", "VDD_CORE", { x: -34.0, y: 26.5 }, ["top", "bottom"]], ["C_BULK_CORE2", "VDD_CORE", { x: -34.0, y: 23.5 }, ["top", "bottom"]], ["C_BULK_MPU", "VDD_MPU", { x: -34.0, y: 20.5 }, ["top", "bottom"]],
  ["C_BULK_3V3", "VDD_3V3", { x: -36.2, y: 4.2 }, ["top", "bottom"]], ["C_BULK_1V8", "VDD_1V8", { x: -34.4, y: 6.0 }, ["top", "bottom"]],
] as const) free(name, "C10U_0603", near, net, "GND", { layers: [...layers], maxDist: 7, viasPerPad: 2, step: 0.1 })
// VREF divider: 1 k / 1 k from VDDS_DDR, with its own bypass, between the two chips
free("R_VREF_TOP", "R1K_0402", { x: -58, y: 5.5 }, "VDDS_DDR", "DDR_VREF", { maxDist: 8 })
{ const rt = parts.find((p) => p.name === "R_VREF_TOP"); if (rt) { free("R_VREF_BOT", "R1K_0402", rt, "DDR_VREF", "GND", { maxDist: 3, layers: [rt.layer] }); free("C_VREF_DIV", "C100N_0402", rt, "DDR_VREF", "GND", { maxDist: 3, layers: [rt.layer] }) } }

// ---------- ground stitching next to DDR layer changes ----------
{ let added = 0, far = 0; const sv = B.items.filter((i, n, a) => i.kind === "ddrvia" && a.findIndex((j) => j.kind === "ddrvia" && Math.hypot(j.pts[0].x - i.pts[0].x, j.pts[0].y - i.pts[0].y) < 0.01) === n)
  for (const s of sv) { const c = s.pts[0]; if (vias.some((v) => v.net === "GND" && Math.hypot(v.x - c.x, v.y - c.y) <= 1.5)) continue
    let best: Pt | null = null, bd = 1e9
    for (let dx = -1.5; dx <= 1.5; dx += 0.1) for (let dy = -1.5; dy <= 1.5; dy += 0.1) { const d = Math.hypot(dx, dy); if (d > 1.5 || d < 0.5 || d >= bd) continue
      const p = { x: r3(c.x + dx), y: r3(c.y + dy) }; if (B.hits(disc(p.x, p.y, 0.15), BOTH, "GND", 0.13).length || viaBlocked(p.x, p.y, "GND")) continue
      if (underPart(p.x, p.y, 0.15) || escapeZone(p.x, p.y)) continue
      best = p; bd = d }
    if (best) { addVia({ name: `V_STITCH_${++added}`, x: best.x, y: best.y, net: "GND", d: 0.3, hole: 0.1 }) } else far++ }
  report.push(`ground stitching: ${added} vias added; ${far} DDR vias still have no ground via within 1.5 mm`) }

/** routed connector signals as existing copper, their connector pins taken */
function stampRoutes(nets: Record<string, any>) { let nseg = 0
  for (const [name, r] of Object.entries(nets) as any) { if (stamped.has(name)) continue; stamped.add(name); for (const g of r.segs) for (let i = 0; i + 1 < g.pts.length; i++) { if (g.layer === "top" || g.layer === "bottom") B.add({ ...seg(g.pts[i], g.pts[i + 1], 0.1), layers: [g.layer], net: name, kind: "trace" }); else innerSegs.push({ ...seg(g.pts[i], g.pts[i + 1], 0.1), layers: [], net: name, kind: "trace" }); nseg++ }
    for (const v of r.vias) B.add({ ...disc(v.x, v.y, v.d / 2), layers: BOTH, net: name, kind: "via" })
    const pin = pins.find((p) => p.conn === r.conn && p.pin === r.pin)!; B.items.find((i) => i.ref === `${r.conn}.${r.pin}`)!.net = name; pin.role = name }
  return nseg }
// ---------- top-up after the connector signals are routed (TOPUP=1): what did not fit clear of the signal escape goes into the space the routes left ----------
if (process.env.TOPUP) { const routes = await Bun.file(import.meta.dir + "/routes.json").json(); let nseg = stampRoutes(routes.nets)
  // a high-speed DDR bypass capacitor must sit over solid VDDS_DDR copper (layer 3 west of the split, not the 3V3 corner of row P),
  // or its VDDS_DDR via reaches the processor's column-5 VDDS_DDR balls only through thin links around the other supplies
  // the capacitor's VDDS_DDR via must land in VDDS_DDR copper on layer 3 (same regions as planes.ts, 0.35 mm inside them)
  const inVdds = (x: number, y: number, m = 0.35) => (x < -46.4 - m && !(x > -49.1 - m && y > 10.9 - m && y < 12.0 + m)) || (x < -37.6 - m && (y > 19.25 + m || y < 10.15 - m)) || (x < -41.6 - m && y > 12.0 + m && y < 18.35 - m)
  const onDdrPlane = (p: Part | Pt) => "nets" in p ? padsOf(p as Part).filter((q) => (p as Part).nets[q.pin] === "VDDS_DDR").every((q) => inVdds(q.x, q.y)) : inVdds(p.x, p.y)
  const dist = (p: Pt) => Math.max(nearestBall("U1", "VDDS_DDR", p), nearestBall("U1", "GND", p)), hs = () => parts.filter((p) => p.name.startsWith("C_HS_CPU"))
  { // under the processor: 0201 from a ground ball via to a new VDDS_DDR via between the balls, inside the layer-3 VDDS_DDR interior
    let u = hs().filter((p) => p.name.startsWith("C_HS_CPU_U")).length
    const inner = (v: Pt) => inVdds(v.x, v.y)
    for (const g of vias.filter((v) => v.ball?.startsWith("U1.") && v.net === "GND" && inner(v)).sort((a, b) => nearestBall("U1", "VDDS_DDR", a) - nearestBall("U1", "VDDS_DDR", b))) { if (hs().length >= 20) break
      const name = `C_HS_CPU_U${u + 1}`, q = anchored(name, "C100N_0201", g, "GND", "VDDS_DDR"); if (!q) continue
      const nv = vias.find((v) => v.name === `V_${name}_2`), ok = dist(q) <= 10.16 - 0.4 && (!nv || inner(nv))
      if (ok) u++; else uncommit(name) }
    report.push(`top-up: ${u} high-speed DDR bypass capacitors under the processor on ground ball vias`) }
  for (let n = hs().length; n < 20; n++) if (!free(`C_HS_CPU_T${n + 1}`, "C100N_0402", { x: -48.4, y: 15.55 }, "VDDS_DDR", "GND", { anywhere: true, maxDist: 12.5, step: 0.1, ok: (p) => dist(p) <= 10.16 - 0.4 && onDdrPlane(p), score: dist })) break
  for (let n = hs().length; n < 20; n++) if (!free(`C_HS_CPU_T${n + 1}`, "C100N_0201", { x: -48.4, y: 15.55 }, "VDDS_DDR", "GND", { anywhere: true, maxDist: 12.5, step: 0.05, ok: (p) => dist(p) <= 10.16 - 0.4 && onDdrPlane(p), score: dist })) break
  { // TI Table 7-65 note 7: an additional HS bypass capacitor may share a capacitor's two connection vias when it sits on the
    // opposite side; top-side parts stay >= 1.0 mm (+ half their length) from both BGA bodies (JLCPCB assembly)
    const clearOfBga = (x: number, y: number) => [[-51.3, -38.3, 8.65, 21.65], [-77.1, -62.9, 10.65, 19.65]].every(([x0, x1, y0, y1]) => Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(y0 - y, 0, y - y1)) >= 1.0 + 0.6)
    let k = 0
    for (const h of hs().filter((h) => h.layer === "bottom").sort((a, b) => dist(a) - dist(b))) { if (hs().length >= 20) break
      const vv = vias.filter((v) => v.name.startsWith(`V_${h.name}_`) && v.net === "VDDS_DDR"); if (!vv.length || !clearOfBga(h.x, h.y) || !onDdrPlane(h)) continue
      for (const part of ["C100N_0201", "C100N_0402"]) { const q = anchored(`C_HS_CPU_S${++k}`, part, vv[0], "VDDS_DDR", "GND", "top", true); if (q) { report.push(`top-up: ${q.name} on top, sharing the vias of ${h.name} (note 7)`); break } } } }
  report.push(`top-up: DDR high-speed bypass CPU now ${hs().length}/20, worst distance ${Math.max(...hs().map(dist)).toFixed(2)} mm (limit 10.16)`)
  if (!parts.some((p) => p.name === "C_VREF_CPU")) { const v = vias.find((v) => v.ball === "U1.J4")!, p = free("C_VREF_CPU", "C100N_0201", v, "DDR_VREF", "GND", { anywhere: true, maxDist: 14, step: 0.05 }) ?? free("C_VREF_CPU", "C100N_0402", v, "DDR_VREF", "GND", { anywhere: true, maxDist: 14, step: 0.15 }); if (p) report.push(`top-up: C_VREF_CPU ${Math.hypot(p.x - v.x, p.y - v.y).toFixed(2)} mm from the VREF via of U1.J4`) }
  { const p = free("C_BULK_1V8_2", "C10U_0603", U1("D10"), "VDD_1V8", "GND", { anywhere: true, maxDist: 8, viasPerPad: 2, step: 0.15 }) ?? free("C_BULK_1V8_2", "C10U_0603", U1("D10"), "VDD_1V8", "GND", { anywhere: true, maxDist: 14, viasPerPad: 2, step: 0.15 })
    if (p) report.push(`top-up: C_BULK_1V8_2 ${Math.hypot(p.x - U1("D10").x, p.y - U1("D10").y).toFixed(2)} mm from D10`) }
  for (const [net, near, n] of [["VDD_MPU", U1("G13"), 2], ["VDD_1V8", U1("H15"), 2], ["VDD_1V8", U1("R11"), 1], ["VDD_3V3", U1("P12"), 2], ["VDD_3V3", U1("E12"), 1]] as const) for (let i = 0; i < n; i++) { const name = `C_X_${net.slice(4)}_${parts.filter((p) => p.name.startsWith("C_X_" + net.slice(4))).length + 1}`
    const p = free(name, "C100N_0402", near, net, "GND", { anywhere: true, maxDist: 6, step: 0.15 }) ?? free(name, "C100N_0402", near, net, "GND", { anywhere: true, maxDist: 10, step: 0.15 }); if (p) report.push(`top-up: ${name} (${net}) ${Math.hypot(p.x - near.x, p.y - near.y).toFixed(2)} mm from its ball`) } }

// ---------- return-path capacitors at DDR layer changes ----------
// A DDR signal that changes layer between an outer layer (referenced to GND) and layer 4 (referenced to the VDDS_DDR
// plane above it and the GND plane below) moves its return current from one plane net to the other: a VDDS_DDR-GND
// capacitor within reach carries it across. One capacitor serves up to RP.signalViasPerCap layer changes (the DDR
// block's return-path rules, bus-lanes-solver tests/fixtures/am3354-core/options.json). Every existing VDDS_DDR-GND
// part counts; layer changes left without one get a 0201 placed where it serves the most of them.
{ const RP = { references: { top: ["GND"], inner3: ["VDDS_DDR", "GND"], bottom: ["GND"] } as Record<string, string[]>, signalViasPerCap: 4, capReachMm: 5 }
  const demands: Pt[] = []
  for (const t of srj.traces) if (t.pcb_trace_id.startsWith("ddr_lane_")) for (const v of t.route) { if (v.route_type !== "via") continue
    const from = RP.references[v.from_layer] ?? [], to = RP.references[v.to_layer] ?? []
    for (const [side, other] of [[from, to], [to, from]]) for (const n of side) if (!other.includes(n)) demands.push({ x: v.x, y: v.y }) }
  const caps = () => parts.filter((p) => Object.values(p.nets).includes("VDDS_DDR") && Object.values(p.nets).includes("GND") && Object.keys(p.nets).length === 2)
  const centre = (p: Part) => { const q = padsOf(p); return { x: (q[0].x + q[1].x) / 2, y: (q[0].y + q[1].y) / 2 } }
  /** layer changes left without a capacitor: greedy, fewest options first, each to its least loaded capacitor */
  const uncovered = () => { const cs = caps().map(centre), load = cs.map(() => 0), open: Pt[] = []
    const opts = demands.map((d) => cs.map((c, k) => [k, Math.hypot(c.x - d.x, c.y - d.y)] as const).filter(([, r]) => r <= RP.capReachMm).map(([k]) => k))
    for (const i of demands.map((_, i) => i).sort((a, b) => opts[a].length - opts[b].length)) {
      const free = opts[i].filter((k) => load[k] < RP.signalViasPerCap).sort((a, b) => load[a] - load[b])
      if (free.length) load[free[0]]++; else open.push(demands[i]) }
    return open }
  let added = 0
  for (let open = uncovered(); open.length; open = uncovered()) { const d = open[0], serial = ++added
    const served = (p: Part) => { const c = centre(p); return open.filter((o) => Math.hypot(o.x - c.x, o.y - c.y) <= RP.capReachMm - 0.05).length }
    const p = free(`C_RETURN_DDR_${serial}`, "C100N_0201", d, "VDDS_DDR", "GND", { maxDist: RP.capReachMm - 0.1, step: 0.1, anywhere: true,
      ok: (p) => { const c = centre(p); return Math.hypot(c.x - d.x, c.y - d.y) <= RP.capReachMm - 0.05 },
      score: (p) => -100 * Math.min(served(p), RP.signalViasPerCap) + Math.hypot(p.x - d.x, p.y - d.y) })
    if (!p) { report.push(`!! return path: no room for a VDDS_DDR-GND capacitor near the layer change at (${d.x.toFixed(2)}, ${d.y.toFixed(2)})`); break } }
  report.push(`return-path capacitors: ${demands.length} DDR layer changes between GND and VDDS_DDR references, ${added} capacitors added, ${uncovered().length} left without one`) }

// ---------- straps and pull-ups ----------
todo.length = 0
// SYSBOOT straps (10 k 0201 on each LCD_DATA ball), placed after the decoupling and DDR bypass so they only take the sites left
SYSBOOT_BALLS.forEach((b, i) => attach(`R_SYSBOOT${i}`, "R10K_0201", "U1." + b, (SYSBOOT_VALUE >> i) & 1 ? "VDD_3V3" : "GND"))
attachAll()

// ---------- checks and output ----------
// 4 x M2.5 mounting holes inset 3.5 mm from the edges (CM4 datasheet 3.1 item 1, Figure 4), 2.7 mm non-plated as in the
// CM4IO footprint (Raspberry-Pi-4-Compute-Module.kicad_mod: np_thru_hole, drill 2.7)
const holes = [[EDGE.x0 + 3.5, EDGE.y0 + 3.5], [EDGE.x1 - 3.5, EDGE.y0 + 3.5], [EDGE.x0 + 3.5, EDGE.y1 - 3.5], [EDGE.x1 - 3.5, EDGE.y1 - 3.5]].map(([x, y]) => ({ x, y, d: 2.7 }))
for (const h of holes) { const hit = B.hits(disc(h.x, h.y, h.d / 2), BOTH, "-", 0.4); if (hit.length) report.push(`mounting hole at (${h.x}, ${h.y}) hits ${hit[0].net} ${hit[0].kind}`) }
const unassigned = Object.keys(ball).filter((k) => !ballNet[k])
report.push(`balls without a net (left open): U1 ${unassigned.filter((k) => k.startsWith("U1.")).length}, U_DDR ${unassigned.filter((k) => k.startsWith("U_DDR.")).map((k) => k.slice(6)).join(" ")}`)
for (const [k, n] of Object.entries(ballNet)) if (PLANE.has(n) && !vias.some((v) => v.ball === k)) report.push(`!! ${k} (${n}) has no via`)
const REQUIRED = ["R_VTP", "R_ZQ", "R_VREF_TOP", "R_VREF_BOT", "C_VREF_DIV", "C_VREF_DQ", "C_VREF_CA", "C_VBB_MPU", "C_SRAM_CORE", "C_SRAM_MPU", "C_CAP_RTC", "C_VDDS_RTC", "Y_OSC0", "C_OSC0_IN", "C_OSC0_OUT", "J1", "J2", "C_BULK_DDR_CPU1", "C_BULK_DDR_CPU2", "C_BULK_DDR_RAM1", "C_BULK_DDR_RAM2", ...(process.env.TOPUP ? ["C_VREF_CPU"] : [])]
const missing = REQUIRED.filter((n) => !parts.some((p) => p.name === n)); if (missing.length) report.push("!! REQUIRED PARTS NOT PLACED: " + missing.join(" "))
console.log(report.join("\n")); console.log(`${parts.length} parts, ${vias.length} vias, ${signals.length} signals, pins: ${pins.filter((p) => p.role === "SIG").length} free signal pins, ${pins.filter((p) => p.role === "GND").length} ground pins`)
await guardedWrite(import.meta.dir + "/plan.json", JSON.stringify({ edge: EDGE, holes, required: REQUIRED, ddrInner, innerNets, planeNets: [...PLANE], ballNet, ball, signals, parts, vias, links, paths, pins, unassigned }, null, 1), "plan")
await Bun.write(import.meta.dir + "/plan-items.json", JSON.stringify({ items: B.items, bodies }))
if (missing.length) process.exit(1)
