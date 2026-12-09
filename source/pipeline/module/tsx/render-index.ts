// Renders the root index.tsx with tscircuit core and writes the circuit JSON (default: source/pipeline/module/tsx/out.circuit.json).
// Usage: bun source/pipeline/module/tsx/render-index.ts [out.json] [--no-pcb] [--no-sch]
import { Circuit } from "@tscircuit/core"
import { createElement } from "react"
import Board from "../../../../index"
const out = process.argv.slice(2).find((a) => !a.startsWith("--")) ?? import.meta.dir + "/out.circuit.json"
const t0 = performance.now(), circuit = new Circuit()
if (process.argv.includes("--no-pcb")) (circuit as any).pcbDisabled = true
if (process.argv.includes("--no-sch")) (circuit as any).schematicDisabled = true
circuit.add(createElement(Board))
await circuit.renderUntilSettled()
const cj: any[] = circuit.getCircuitJson()
await Bun.write(out, JSON.stringify(cj))
const kinds: Record<string, number> = {}; for (const e of cj) if (/pcb_trace$|pcb_via|pour|error|warning|source_net|source_trace|schematic_sheet$/.test(e.type)) kinds[e.type] = (kinds[e.type] ?? 0) + 1
console.log(`rendered in ${((performance.now() - t0) / 1e3).toFixed(0)}s`, JSON.stringify(kinds))
