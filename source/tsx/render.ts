// Renders module/tsx/index.tsx with tscircuit and writes the circuit JSON next to it (local check of the project).
import { Circuit } from "@tscircuit/core"
import { createElement } from "react"
import Board from "./index"
const t0 = performance.now(), circuit = new Circuit()
circuit.add(createElement(Board))
await circuit.renderUntilSettled()
const cj: any[] = circuit.getCircuitJson()
await Bun.write(import.meta.dir + "/dist.circuit.json", JSON.stringify(cj))
const kinds: Record<string, number> = {}; for (const e of cj) if (/pcb_trace|pcb_via|pour|error|source_net|source_trace/.test(e.type)) kinds[e.type] = (kinds[e.type] ?? 0) + 1
console.log(`rendered in ${((performance.now() - t0) / 1e3).toFixed(0)}s`, JSON.stringify(kinds))
const errs = cj.filter((e) => e.type.includes("error") && !e.type.includes("courtyard"))
const byMsg: Record<string, number> = {}; for (const e of errs) { const k = e.type + ": " + (e.message ?? "").replace(/[-\d.]+/g, "#").slice(0, 110); byMsg[k] = (byMsg[k] ?? 0) + 1 }
for (const [k, n] of Object.entries(byMsg).sort((a, b) => b[1] - a[1]).slice(0, 14)) console.log(`  ${n} x ${k}`)
for (const e of errs.slice(0, 3)) console.log("  e.g.", (e.message ?? "").slice(0, 320))
