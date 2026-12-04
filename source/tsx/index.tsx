// AM3354 + DDR3L compute module as a tscircuit board.
// Parts, netlist, saved routing and planes all come from board-data.json (written by gen.ts from the checked
// board). Nothing is routed here: the two <autoroutingphase> elements carry the copper as saved paths, which
// tscircuit takes in place of a router's result, so the PCB records are the ones it writes for routed copper.
import { AM3354BZCZD80 } from "../../am3354/imports/AM3354BZCZD80"
import { MT41K512M16VRP_107_IT_P } from "../../am3354/imports/MT41K512M16VRP_107_IT_P"
import { TMK063ABJ104KP_F } from "../../am3354/imports/TMK063ABJ104KP_F"
import { RC0201FR_07240RL } from "../../am3354/imports/RC0201FR_07240RL"
import { A_0402WGF499JTCE } from "../../am3354/imports/A_0402WGF499JTCE"
import { CL05B104KO5NNNC } from "../../imports/CL05B104KO5NNNC"
import { CL10A106KP8NNNC } from "../../imports/CL10A106KP8NNNC"
import { A_0402CG150F500NT } from "../../imports/A_0402CG150F500NT"
import { A_0402WGF1001TCE } from "../../imports/A_0402WGF1001TCE"
import { TXM24M0004322DBCDO00T } from "../imports/TXM24M0004322DBCDO00T"
import { CL05A105KA5NQNC } from "../imports/CL05A105KA5NQNC"
import { DF40C_100DP_0_4V_51_ } from "../imports/DF40C_100DP_0_4V_51_"
import { POWER_COMP } from "../imports/power-parts"
import data from "./board-data.json"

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
  ...POWER_COMP, // PMIC, load switch, bucks, buffer and their passives
}
const E = data.edge
const CX = (E.x0 + E.x1) / 2
const CY = (E.y0 + E.y1) / 2

export default () => (
  <board
    width={E.x1 - E.x0}
    height={E.y1 - E.y0}
    layers={6}
    thickness={1.0}
    schAutoLayoutEnabled={false}
    minTraceWidth={0.09}
    minTraceToPadEdgeClearance={0.1}
    minViaHoleDiameter={0.1}
    minViaPadDiameter={0.25}
    isViaInPadAllowed={true}
    placementDrcChecksDisabled={true}
    title="AM3354 DDR3L compute module"
  >
    <group pcbX={-CX} pcbY={-CY}>
      <AM3354BZCZD80 name="U1" pcbX={-44.8} pcbY={15.15} />
      <MT41K512M16VRP_107_IT_P name="U_DDR" pcbX={-70} pcbY={15.15} pcbRotation={270} />
      {(data.parts as any[]).map((p) => {
        const Part = COMPONENT[p.part]
        return (
          <Part
            key={p.name}
            name={p.name}
            pcbX={p.x}
            pcbY={p.y}
            pcbRotation={p.rot}
            layer={p.layer}
            {...(p.part === "XTAL_24M" ? { loadCapacitance: "12pF" } : {})}
          />
        )
      })}
      {(data.holes as any[]).map((h, i) => (
        <hole key={`H${i + 1}`} name={`H${i + 1}`} pcbX={h.x} pcbY={h.y} diameter={h.d} />
      ))}
      {(data.netlist as any[]).map((t) => (
        <trace key={t.name} name={t.name} from={t.from} to={t.to} />
      ))}
      {(data.vias as any[]).map((v) => (
        <via
          key={v.name}
          name={v.name}
          pcbX={v.x}
          pcbY={v.y}
          fromLayer="top"
          toLayer="bottom"
          holeDiameter={v.hole}
          outerDiameter={v.d}
          connectsTo={v.pad ?? `net.${v.net}`}
        />
      ))}
      {(data.pours as any[]).map((p, i) => (
        // a pour's outline is in board coordinates, not the group's
        <copperpour
          key={`pour${i}`}
          connectsTo={`net.${p.net}`}
          layer={p.layer}
          outline={p.outline.map((q: any) => ({ x: q.x - CX, y: q.y - CY }))}
          // the outline already keeps its clearances (planes.ts); tscircuit only has to place it
          clearance={0.001}
          coveredWithSolderMask={true}
        />
      ))}
      {/* plane-net pads: each pad to the via that takes it into its plane */}
      <autoroutingphase phaseIndex={0} autorouter="fanout" fanoutPourNetMap={data.pourMap as any} pcbTracePaths={data.drops as any} />
      {/* signals: complete routes, pad to pad */}
      <autoroutingphase phaseIndex={1} pcbTracePaths={data.routes as any} />
    </group>
  </board>
)
