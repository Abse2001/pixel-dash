// Draws every schematic sheet of a circuit JSON as an SVG and a PNG (the tscircuit schematic view, one file per sheet).
// Usage: bun source/pipeline/module/tsx/render-sheets.ts <circuit.json> <out dir> [width px]
import { convertCircuitJsonToSchematicSvg } from "circuit-to-svg"
import { Resvg } from "@resvg/resvg-js"
import { mkdirSync } from "node:fs"
const [file, dir, w] = process.argv.slice(2)
const cj: any[] = await Bun.file(file).json()
mkdirSync(dir, { recursive: true })
for (const sheet of cj.filter((e) => e.type === "schematic_sheet").sort((a, b) => a.sheet_index - b.sheet_index)) {
  const svg = convertCircuitJsonToSchematicSvg(cj as any, { schematicSheetId: sheet.schematic_sheet_id, width: 2970, height: 2100 })
  const base = `${dir}/sheet-${sheet.sheet_index + 1}-${sheet.name}`
  await Bun.write(base + ".svg", svg)
  await Bun.write(base + ".png", new Resvg(svg, { fitTo: { mode: "width", value: Number(w ?? 3300) }, background: "white" }).render().asPng())
  console.log(base + ".png", "-", sheet.display_name)
}
