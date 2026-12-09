// AM3354 + DDR3L compute module (Raspberry Pi CM4 form factor, 55 x 40 mm, 6 layers) as a tscircuit board.
// Parts and their placement, the netlist, the routed copper, vias and pours come from board-data/ (written by
// source/pipeline/module/tsx/gen-board-data.ts from the released, checked board). Nothing is autorouted or moved:
// the copper is placed as saved. The schematic (schematic/) is drawn on tscircuit schematic sheets.
import { AM3354BZCZD80 } from "./imports/AM3354BZCZD80"
import { MT41K512M16VRP_107_IT_P } from "./imports/MT41K512M16VRP_107_IT_P"
import { TMK063ABJ104KP_F } from "./imports/TMK063ABJ104KP_F"
import { RC0201FR_07240RL } from "./imports/RC0201FR_07240RL"
import { A_0402WGF499JTCE } from "./imports/A_0402WGF499JTCE"
import { CL05B104KO5NNNC } from "./imports/CL05B104KO5NNNC"
import { CL10A106KP8NNNC } from "./imports/CL10A106KP8NNNC"
import { A_0402CG150F500NT } from "./imports/A_0402CG150F500NT"
import { A_0402WGF1001TCE } from "./imports/A_0402WGF1001TCE"
import { TXM24M0004322DBCDO00T } from "./imports/TXM24M0004322DBCDO00T"
import { CL05A105KA5NQNC } from "./imports/CL05A105KA5NQNC"
import { DF40C_100DP_0_4V_51_ } from "./imports/DF40C_100DP_0_4V_51_"
import { POWER_COMP } from "./imports/power-parts"
import data from "./board-data"
import { SHEETS, schProps } from "./schematic"

const COMPONENT: Record<string, any> = {
  C100N_0201: TMK063ABJ104KP_F,
  C100N_0402: CL05B104KO5NNNC,
  C1U_0402: CL05A105KA5NQNC,
  C10U_0603: CL10A106KP8NNNC,
  C15P_0402: A_0402CG150F500NT,
  R240_0201: RC0201FR_07240RL,
  R49R9_0402: A_0402WGF499JTCE,
  R1K_0402: A_0402WGF1001TCE,
  XTAL_24M: TXM24M0004322DBCDO00T,
  DF40_100: DF40C_100DP_0_4V_51_,
  ...POWER_COMP, // PMIC, load switch, bucks, supervisors, level shifting and their passives
}
// board outline in the placement frame (plan.json): parts are placed relative to its centre
const EDGE = { x0: -77.7, x1: -22.7, y0: -3, y1: 37 }
const CX = (EDGE.x0 + EDGE.x1) / 2
const CY = (EDGE.y0 + EDGE.y1) / 2
const HOLES = [
  { x: -74.2, y: 0.5 },
  { x: -26.2, y: 0.5 },
  { x: -74.2, y: 33.5 },
  { x: -26.2, y: 33.5 },
]
const outline = (xs: number[]) => Array.from({ length: xs.length / 2 }, (_, i) => ({ x: xs[2 * i], y: xs[2 * i + 1] }))

export default () => (
  <board
    width={EDGE.x1 - EDGE.x0}
    height={EDGE.y1 - EDGE.y0}
    layers={6}
    thickness={1.0}
    routingDisabled
    schAutoLayoutEnabled={false}
    schMaxTraceDistance={0.3}
    minTraceWidth={0.09}
    minTraceToPadEdgeClearance={0.1}
    minViaHoleDiameter={0.1}
    minViaPadDiameter={0.25}
    isViaInPadAllowed={true}
    title="AM3354 DDR3L compute module"
  >
    {SHEETS.map((s) => (
      <schematicsheet key={s.name} name={s.name} displayName={s.displayName} sheetIndex={s.index} sheetSize="A4" />
    ))}
    <group pcbX={-CX} pcbY={-CY}>
      <AM3354BZCZD80 name="U1" pcbX={-44.8} pcbY={15.15} {...schProps("U1")} />
      <MT41K512M16VRP_107_IT_P name="U_DDR" pcbX={-70} pcbY={15.15} pcbRotation={270} {...schProps("U_DDR")} />
      {data.parts.map((p) => {
        const Part = COMPONENT[p.part]
        return (
          <Part
            key={p.name}
            name={p.name}
            pcbX={p.x}
            pcbY={p.y}
            pcbRotation={p.rot}
            layer={p.layer}
            {...(p.dnp ? { dnp: true } : {})}
            {...(p.part === "XTAL_24M" ? { loadCapacitance: "12pF" } : {})}
            {...schProps(p.name)}
          />
        )
      })}
      {HOLES.map((h, i) => (
        <hole key={`H${i + 1}`} name={`H${i + 1}`} pcbX={h.x} pcbY={h.y} diameter={2.7} />
      ))}
    </group>
    {/* netlist: every pad to its net */}
    {data.ports.map((p, i) => (
      <trace key={`n${i}`} from={p.sel} to={`net.${p.net}`} />
    ))}
    {/* saved copper, board coordinates */}
    {data.traces.map((t, i) => (
      <pcbtrace key={`t${i}`} route={t.route} source_trace_id={t.st} />
    ))}
    {data.vias.map((v, i) => (
      <via
        key={`v${i}`}
        pcbX={v.x}
        pcbY={v.y}
        fromLayer="top"
        toLayer="bottom"
        holeDiameter={v.hole}
        outerDiameter={v.d}
        connectsTo={`net.${v.net}`}
      />
    ))}
    {data.pours.map((p, i) => (
      // the outline already keeps its clearances; tscircuit only has to place it
      <copperpour
        key={`p${i}`}
        connectsTo={`net.${p.net}`}
        layer={p.layer}
        outline={outline(p.outline)}
        clearance={0}
        coveredWithSolderMask={true}
      />
    ))}
  </board>
)
