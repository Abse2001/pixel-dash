import { rect, type Layer } from "./geom"
import { POWER_FP, POWER_INFO } from "./imports/power-parts"
import { df40HeaderPads } from "./imports/DF40C_100DP_0_4V_51_"
export const FP: Record<string, { pads: { pin: string; x: number; y: number; w: number; h: number }[]; body: [number, number] }> = {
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
