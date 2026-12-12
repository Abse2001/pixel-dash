import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["C"],
  pin2: ["A"],
} as const

export const RB751S40T1G = (props: ChipProps<typeof pinLabels>) => (
  <chip
    pinLabels={pinLabels}
    pinAttributes={{ pin1: { isPassive: true }, pin2: { isPassive: true } }}
    manufacturerPartNumber="RB751S40T1G"
    supplierPartNumbers={{ jlcpcb: ["C232576"] }}
    symbol={
      <symbol>
        <port name="pin1" pinNumber={1} aliases={["C"]} direction="left" schX={-0.4} schY={0} schStemLength={0.3} />
        <port name="pin2" pinNumber={2} aliases={["A"]} direction="right" schX={0.4} schY={0} schStemLength={0.3} />
        <schematicpath svgPath="M 0.1 0.12 L -0.1 0 L 0.1 -0.12 Z M -0.1 0.16 L -0.1 -0.16" strokeColor="#880000" />
      </symbol>
    }
    footprint={
      <footprint>
        <smtpad portHints={["pin1"]} pcbX="-0.66mm" pcbY="0mm" width="0.48mm" height="0.40mm" shape="rect" />
        <smtpad portHints={["pin2"]} pcbX="0.66mm" pcbY="0mm" width="0.48mm" height="0.40mm" shape="rect" />
        <silkscreenpath route={[{ x: -0.59, y: -0.43 }, { x: -0.59, y: 0.43 }]} />
        <courtyardoutline outline={[{ x: -1.0, y: -0.55 }, { x: 1.0, y: -0.55 }, { x: 1.0, y: 0.55 }, { x: -1.0, y: 0.55 }]} />
      </footprint>
    }
    {...props}
  />
)
