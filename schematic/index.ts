// Schematic of the module: which sheet each part is drawn on, where, and how its pins are arranged.
// The netlist is the one index.tsx declares (board-data/ports): every pad is joined to a named net, and tscircuit
// draws those connections as net labels (and as short wires between nearby pins of one net).
// Sheets are A4 tscircuit <schematicsheet>s. Coordinates are schematic units on each sheet.
import data from "../board-data"
import { ICS, type IcDef } from "./ics"

export const SHEETS = [
  { name: "cpu", displayName: "1 AM3354 processor", index: 0 },
  { name: "clock_boot_reset", displayName: "2 Clock, boot straps, reset", index: 1 },
  { name: "ddr", displayName: "3 DDR3L memory", index: 2 },
  { name: "power", displayName: "4 Power tree: TPS65217D PMIC, load switch, GPIO bank LDO", index: 3 },
  { name: "cm4_power", displayName: "5 CM4 3.3 V / 1.8 V outputs, supervisors, discharge", index: 4 },
  { name: "carrier_if", displayName: "6 Carrier interface: level shifting, I2C buffer, reset", index: 5 },
  { name: "cm4_connectors", displayName: "7 CM4 connectors J1 / J2", index: 6 },
  { name: "decoupling", displayName: "8 Decoupling", index: 7 },
] as const
type SheetName = (typeof SHEETS)[number]["name"]

// ---------- the netlist by part and pin ----------
const PART = new Map<string, string>((data.parts as any[]).map((p) => [p.name, p.part]))
PART.set("U1", "AM3354BZCZD80")
PART.set("U_DDR", "MT41K512M16VRP")
const NETS = new Map<string, Record<string, string>>() // ref -> pin label -> net
for (const p of data.ports as any[]) {
  const [ref, pin] = (p.sel as string).split(" > ").map((s) => s.slice(1))
  NETS.set(ref, { ...(NETS.get(ref) ?? {}), [pin]: p.net })
}
const DNP = new Set((data.parts as any[]).filter((p) => p.dnp || p.part === "DNP_C0402").map((p) => p.name))
const PASSIVE = { isPassive: true, requiresPower: false, requiresGround: false }
export const netsOf = (ref: string) => NETS.get(ref) ?? {}

/** supply rails (drawn on top of a two-pin part, a chip's supply pins require power) */
export const RAILS = new Set([
  "VDD_CORE", "VDD_MPU", "VDD_1V8", "VDD_3V3", "VDDS_DDR", "VDDS_RTC", "GPIO_IO", "GPIO_1V8", "PMIC_LDO2",
  "VIN_5V", "VSYS", "PMIC_AC", "PMIC_BAT", "CM4_3V3", "CM4_1V8", "PMIC_INTLDO", "PMIC_BYPASS", "DDR_VREF",
])
/** nets tscircuit draws as a power or ground symbol with level text (its POWER_NET_REGEX / GROUND_NET_REGEX) */
const drawnAsRail = (net: string) => /(?:^|_)(?:GND|AGND|DGND|PGND|VSS)/i.test(net) || /(?:^|_)(?:V(?!SS)|\d+(?:[_.]\d+)?V)/i.test(net)
const rank = (net: string | undefined) => (net === "GND" ? 0 : net && RAILS.has(net) ? 2 : 1)

// ---------- sheet of each part ----------
const SHEET_RULES: [SheetName, RegExp][] = [
  ["cpu", /^(U1|C_VBB_MPU|C_CAP_RTC|C_SRAM_CORE|C_SRAM_MPU|R_VTP)$/],
  ["clock_boot_reset", /^(Y_OSC0|C_OSC0_.*|R_SYSBOOT\d+|U_CPU_COLD|C_CPU_COLD|R_CPU_PORZ|U_CPU_WARM|C_CPU_WARM|R_WARM_.*|R_PU_NMI|R_PU_WAKE|U_RUNPG|C_RUNPG|R_PU_RUN_PG)$/],
  ["ddr", /^(U_DDR|R_ZQ|R_VREF_.*|C_VREF_.*)$/],
  ["power", /^(U_PMIC|L_PMIC\d|C_PMIC_.*|U_LS|C_LS_.*|R_GLOBAL_EN|U_GPIO_1V8|C_GPIO_LDO_.*|R_GPIO_1V8|R_GPIO_3V3|C_VDDS_RTC|C_BANK2_BULK)$/],
  ["cm4_power", /^(U_CM4_3V3|U_CM4_1V8|L_CM4_.*|R_CM4_.*|C_CM4_.*|U_CM4_PG\d|Q_CARRIER_DISCHARGE|U_CARRIER_DISCHARGE|R_DUMP_GATE|R_CARRIER_DUMP|C_CARRIER_.*)$/],
  ["carrier_if", /^(U_CARRIER_LEVEL|U_CARRIER_I2C|U_EXTRST|C_EXTRST.*|R_EXTRST_OUT|R_SCL0_OUT|R_SDA0_OUT|R_SD_PWR_OUT|R_PU_.*|C_I2C_.*|C_TX_.*)$/],
  ["cm4_connectors", /^J[12]$/],
  ["decoupling", /^C_/],
]
const sheetOf = (ref: string): SheetName => {
  for (const [sheet, re] of SHEET_RULES) if (re.test(ref)) return sheet
  throw new Error(`schematic: no sheet for ${ref}`)
}

// ---------- placement ----------
type Place = { sheet: SheetName; x: number; y: number; rot?: number }
const PLACE = new Map<string, Place>()
const twoPin = (ref: string) => !ICS[PART.get(ref)!] && !["U1", "U_DDR", "J1", "J2", "Y_OSC0"].includes(ref)
/** a two-pin part stands upright with its higher-ranked net (rail over signal over ground) on top */
const uprightRotation = (ref: string) => {
  const n = netsOf(ref)
  return rank(n.pin2) > rank(n.pin1) ? 90 : 270 // 270: pin1 on top, 90: pin2 on top
}
/** text width of a part's designator, in schematic units (as drawn next to the symbol) */
const nameWidth = (ref: string) => 0.11 * ref.length
/**
 * Lays two-pin parts out in rows from (x0, y0) to the right, wrapping at `width`; each column is as wide as the
 * part's designator needs, each row as tall as its longest vertical net label. A group of parts on one rail starts a
 * new row when it does not fit in the rest of the current one. Returns the y below the last row.
 */
function rows(sheet: SheetName, refs: string[], x0: number, y0: number, width: number, groupOf: (ref: string) => string = railOf): number {
  const label = (net: string | undefined) => (!net ? 0 : drawnAsRail(net) ? 0.6 : 0.1 * net.length + 0.3)
  const colWidth = (ref: string) => {
    const n = netsOf(ref), railText = Math.max(...[n.pin1, n.pin2].map((x) => (x && drawnAsRail(x) ? 0.1 * x.length : 0)))
    return Math.max(1.0, nameWidth(ref) + 0.45, railText + 0.3) + (DNP.has(ref) ? 0.8 : 0) // an unfitted footprint is a chip box
  }
  let x = x0, y = y0, rowTop = 0, rowBottom = 0, row: string[] = []
  const flush = () => {
    if (!row.length) return
    const h = 0.6 + rowTop + rowBottom + 0.8
    for (const ref of row) { const p = PLACE.get(ref)!; p.y = y - rowTop - 0.3 }
    y -= h; x = x0; rowTop = rowBottom = 0; row = []
  }
  refs.forEach((ref, i) => {
    const w = colWidth(ref)
    if (i > 0 && groupOf(ref) !== groupOf(refs[i - 1])) { // a new group: keep it on one row when it fits on one
      const group = refs.slice(i).filter((r, j, all) => all.slice(0, j + 1).every((q) => groupOf(q) === groupOf(ref)))
      const gw = group.reduce((t, r) => t + colWidth(r), 0)
      if (gw <= width && x + gw > x0 + width) flush()
    }
    if (x + w > x0 + width && row.length) flush()
    const n = netsOf(ref), rot = uprightRotation(ref)
    const [top, bottom] = rot === 270 ? [n.pin1, n.pin2] : [n.pin2, n.pin1]
    rowTop = Math.max(rowTop, label(top)); rowBottom = Math.max(rowBottom, label(bottom))
    PLACE.set(ref, { sheet, x: x + 0.3, y: 0, rot })
    row.push(ref); x += w
  })
  flush()
  return y
}
const at = (ref: string, sheet: SheetName, x: number, y: number, rot?: number) => PLACE.set(ref, { sheet, x, y, ...(rot !== undefined ? { rot } : {}) })
const allRefs = [...PART.keys()]
const refsOn = (sheet: SheetName, pred: (ref: string) => boolean = () => true) =>
  allRefs.filter((r) => sheetOf(r) === sheet && pred(r) && !PLACE.has(r)).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }))
function railOf(ref: string) { const n = netsOf(ref); return [n.pin1, n.pin2].sort((a, b) => rank(b) - rank(a))[0] ?? "" }
const byRail = (refs: string[]) => [...refs].sort((a, b) => railOf(a).localeCompare(railOf(b)) || a.localeCompare(b, undefined, { numeric: true }))
const same = () => "" // one group

/** a capacitor from a supply to ground: drawn in its sheet's decoupling block, grouped by supply */
const decoupling = (ref: string) => { const n = netsOf(ref); return ref.startsWith("C_") && twoPin(ref) && !DNP.has(ref) && [n.pin1, n.pin2].includes("GND") && [n.pin1, n.pin2].some((x) => x && x !== "GND" && (RAILS.has(x) || drawnAsRail(x))) }
const block = (sheet: SheetName, x0: number, y0: number, width: number) => rows(sheet, byRail(refsOn(sheet, decoupling)), x0, y0, width)

// sheet 1: the processor, its four internal-regulator capacitors and the VTP resistor
at("U1", "cpu", 0, 0)
rows("cpu", refsOn("cpu", twoPin), 12.5, -2, 6, same)
// sheet 2: 24 MHz oscillator between its load capacitors, SYSBOOT straps, reset buffers with their parts
rows("clock_boot_reset", ["C_OSC0_OUT"], -14, 8, 2)
at("Y_OSC0", "clock_boot_reset", -11.9, 7.3)
rows("clock_boot_reset", ["C_OSC0_IN"], -10.3, 8, 2)
rows("clock_boot_reset", byRail(refsOn("clock_boot_reset", (r) => r.startsWith("R_SYSBOOT"))), -6, 9, 20)
at("U_CPU_COLD", "clock_boot_reset", -12, -3)
rows("clock_boot_reset", ["R_CPU_PORZ"], -14.5, -5, 2, same)
at("U_CPU_WARM", "clock_boot_reset", -5, -3)
rows("clock_boot_reset", ["R_WARM_RAW", "R_WARM_MR"], -7.5, -5, 4, same)
at("U_RUNPG", "clock_boot_reset", 2, -3)
rows("clock_boot_reset", ["R_PU_RUN_PG", "R_PU_NMI", "R_PU_WAKE"], -0.5, -5, 6, same)
block("clock_boot_reset", 7, -2.5, 7)
// sheet 3: DDR3L device, ZQ resistor, the VREF divider and its capacitors
at("U_DDR", "ddr", -3, 0)
rows("ddr", ["R_VREF_TOP", "R_VREF_BOT"], 6, 4, 7, same)
rows("ddr", ["R_ZQ"], 4.2, -3, 2, same)
block("ddr", 6, 0, 7)
// sheet 4: PMIC with its inductors on the right and the capacitors by supply below them; the load switch and the
// GPIO-bank LDO on the left with their parts
at("U_PMIC", "power", -1, 2)
for (const [i, l] of ["L_PMIC1", "L_PMIC2", "L_PMIC3"].entries()) at(l, "power", -3.5 + 2.6 * i, 7.5, uprightRotation(l))
block("power", 3.8, 3, 12)
at("U_LS", "power", -12, 7)
rows("power", refsOn("power", (r) => twoPin(r) && /^(C_LS|R_GLOBAL)/.test(r)), -15, 5, 5, same)
at("U_GPIO_1V8", "power", -12, -2)
rows("power", refsOn("power", twoPin), -15, -4.5, 6, same)
// sheet 5: CM4 3.3 V and 1.8 V bucks with their inductors and feedback dividers; supervisors; discharge path;
// the capacitors by supply below
at("U_CM4_3V3", "cm4_power", -12, 7)
rows("cm4_power", ["L_CM4_3V3", "R_CM4_3V3_FB1", "R_CM4_3V3_FB2"], -9.5, 8, 5, same)
at("U_CM4_1V8", "cm4_power", -12, 1.5)
rows("cm4_power", ["L_CM4_1V8", "R_CM4_1V8_FB1", "R_CM4_1V8_FB2"], -9.5, 2.5, 5, same)
at("U_CM4_PG3", "cm4_power", -1, 7)
at("U_CM4_PG1", "cm4_power", -1, 1.5)
rows("cm4_power", ["R_CM4_EN1V8"], 1.5, 8, 2, same)
at("C_CM4_EN1V8", "cm4_power", 4.2, 7.2, 0)
at("U_CARRIER_DISCHARGE", "cm4_power", 8, 7)
at("Q_CARRIER_DISCHARGE", "cm4_power", 8, 1.5)
rows("cm4_power", ["R_DUMP_GATE", "R_CARRIER_DUMP"], 10.5, 2.5, 4, same)
block("cm4_power", -14, -3, 28)
// sheet 6: carrier-side level shifter, I2C buffer and external reset supervisor with their pull-ups; capacitors by supply
at("U_CARRIER_LEVEL", "carrier_if", -10, 5)
at("U_CARRIER_I2C", "carrier_if", 1, 5)
at("U_EXTRST", "carrier_if", 11, 5)
rows("carrier_if", byRail(refsOn("carrier_if", (r) => twoPin(r) && !decoupling(r))), -14, 1, 28)
block("carrier_if", -14, -4.5, 28)
// sheet 7: the two CM4 board-to-board connectors
at("J1", "cm4_connectors", -6, 0)
at("J2", "cm4_connectors", 6, 0)
// sheet 8: decoupling, one rail per group
block("decoupling", -14, 9, 29)
for (const r of allRefs) if (!PLACE.has(r)) throw new Error(`schematic: ${r} not placed`)

// ---------- pin arrangement and attributes of the chips ----------
const sorted = (pins: string[]) => [...pins].sort((a, b) => a.localeCompare(b, undefined, { numeric: true }))
const byNet = (ref: string, pins: string[]) => { const n = netsOf(ref); return [...pins].sort((a, b) => n[a].localeCompare(n[b], undefined, { numeric: true }) || a.localeCompare(b, undefined, { numeric: true })) }
/** a BGA drawn with its connected balls only: supply balls left, ground (and leftovers) right, `top` group on top */
function bga(ref: string, topGroup: RegExp): Record<string, any> {
  const n = netsOf(ref), balls = Object.keys(n)
  const power = byNet(ref, balls.filter((b) => RAILS.has(n[b]) && n[b] !== "DDR_VREF"))
  const ground = sorted(balls.filter((b) => n[b] === "GND"))
  const sig = byNet(ref, balls.filter((b) => !power.includes(b) && !ground.includes(b)))
  const top = sig.filter((b) => topGroup.test(n[b]))
  const others = sig.filter((b) => !top.includes(b))
  // balance the right side (ground plus some signals) against the left (supplies); the rest go to the bottom
  const room = Math.max(0, power.length - ground.length)
  const right = [...ground, ...others.slice(0, room)], bottom = others.slice(room)
  const attrs: Record<string, any> = {}
  for (const b of power) attrs[b] = { requiresPower: true }
  for (const b of ground) attrs[b] = { requiresGround: true }
  // keep the corner pins of the top row clear of the side pins and their labels
  const schPinStyle: Record<string, any> = {}
  for (const row of [top, bottom]) if (row.length) { schPinStyle[row[0]] = { leftMargin: 0.2 }; schPinStyle[row[row.length - 1]] = { rightMargin: 0.2 } }
  return {
    // as wide as tscircuit's schematic check asks for, so the corner pin names keep 0.1 units apart
    schWidth: ref === "U1" ? 10.9 : 6.925,
    schPinStyle,
    schPinArrangement: {
      leftSide: { direction: "top-to-bottom", pins: power },
      rightSide: { direction: "top-to-bottom", pins: right },
      topSide: { direction: "left-to-right", pins: top },
      bottomSide: { direction: "left-to-right", pins: bottom },
    },
    pinAttributes: attrs,
  }
}
function connector(ref: string): Record<string, any> {
  const pins = Array.from({ length: 100 }, (_, i) => `pin${i + 1}`)
  const attrs: Record<string, any> = {}
  for (const p of pins) attrs[p] = { requiresPower: false, requiresGround: false }
  // CM4 functions the module does not provide: their pins stay unconnected
  const n = netsOf(ref)
  return {
    noConnect: pins.filter((p) => !n[p]),
    schPinArrangement: {
      leftSide: { direction: "top-to-bottom", pins: pins.filter((_, i) => i % 2 === 0) },
      rightSide: { direction: "top-to-bottom", pins: pins.filter((_, i) => i % 2 === 1) },
    },
    pinAttributes: attrs,
  }
}
function ic(ref: string, def: IcDef): Record<string, any> {
  const n = netsOf(ref), pins = Object.keys(def.labels)
  const label = (p: string) => def.labels[p]
  const attrs: Record<string, any> = {}
  for (const p of pins) {
    const a: Record<string, boolean> = {}
    if (def.supply?.includes(p)) a.requiresPower = true
    if (def.ground?.includes(p)) a.requiresGround = true
    if (def.noSupplyPins) Object.assign(a, { requiresPower: false, requiresGround: false })
    if (Object.keys(a).length) attrs[label(p)] = a
  }
  const side = (s: string[] | undefined) => (s ?? []).map(label)
  for (const p of Object.keys(n)) if (!pins.includes(p)) throw new Error(`schematic: ${ref}.${p} has no label`)
  // a small chip is drawn with two pin rows: supplies (`top`) head the left row and ground (`bottom`) ends it, so the
  // pin names inside a narrow box never meet; only the PMIC keeps its unused pins on a top row
  const big = pins.length > 20
  const middle = pins.filter((p) => !def.top?.includes(p) && !def.bottom?.includes(p) && !def.right?.includes(p))
  const left = big ? middle : [...(def.top ?? []), ...middle, ...(def.bottom ?? [])]
  return {
    pinLabels: Object.fromEntries(pins.map((p) => [p, [label(p)]])),
    ...(def.schWidth ? { schWidth: def.schWidth } : {}),
    schPinArrangement: {
      leftSide: { direction: "top-to-bottom", pins: side(left) },
      rightSide: { direction: "top-to-bottom", pins: side(def.right) },
      ...(big && def.top ? { topSide: { direction: "left-to-right", pins: side(def.top) } } : {}),
      ...(big && def.bottom ? { bottomSide: { direction: "left-to-right", pins: side(def.bottom) } } : {}),
    },
    ...(def.noConnect ? { noConnect: def.noConnect.map(label) } : {}),
    pinAttributes: attrs,
  }
}

/** props that draw a part on its schematic sheet */
export const schProps = (ref: string): Record<string, any> => {
  const p = PLACE.get(ref)
  if (!p) throw new Error(`schematic: ${ref} not placed`)
  const base = { schSheetName: p.sheet, schX: p.x, schY: p.y, ...(p.rot !== undefined ? { schRotation: p.rot } : {}) }
  if (ref === "U1") return { ...base, ...bga(ref, /^DDR_(?!VREF|VTP)/) }
  if (ref === "U_DDR") return { ...base, ...bga(ref, /^DDR_(D\d|DQ)/) }
  if (ref === "J1" || ref === "J2") return { ...base, ...connector(ref) }
  const def = ICS[PART.get(ref)!]
  if (def) return { ...base, ...ic(ref, def) }
  // an unfitted footprint is drawn as a chip: two passive pins
  if (DNP.has(ref)) return { ...base, pinAttributes: { pin1: PASSIVE, pin2: PASSIVE } }
  return base
}
