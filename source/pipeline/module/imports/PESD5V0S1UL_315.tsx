import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["C"],
  pin2: ["A"]
} as const

const pinAttributes = {
  pin2: {isPassive: true},
  pin1: {isPassive: true}
} satisfies NonNullable<ChipProps["pinAttributes"]>

export const PESD5V0S1UL_315 = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      symbol={
        <symbol>
          <port name="pin1" pinNumber={1} aliases={["C"]} direction="left" schX={-0.4} schY={0} schStemLength={0.3} />
          <port name="pin2" pinNumber={2} aliases={["A"]} direction="right" schX={0.4} schY={0} schStemLength={0.3} />
          <schematicpath points={[{"x":-0.1,"y":0.16},{"x":-0.1,"y":0.16},{"x":-0.1,"y":0.16},{"x":-0.1,"y":-0.16},{"x":-0.06,"y":-0.16},{"x":-0.06,"y":-0.16}]} strokeColor="#880000" />
          <schematicpath svgPath="M 0.1 0.12 L -0.1 0 L 0.1 -0.14 Z" strokeColor="#880000" />
          <schematictext schX={0} schY={0.36} text="{NAME}" fontSize={0.2} anchor="bottom_center" />
        </symbol>
      }
      supplierPartNumbers={{
  "jlcpcb": [
    "C85402"
  ]
}}
      manufacturerPartNumber="PESD5V0S1UL,315"
      footprint={<footprint>
        <smtpad portHints={["pin2"]} pcbX="0.324993mm" pcbY="0mm" width="0.350012mm" height="0.499999mm" shape="rect" />
<smtpad portHints={["pin1"]} pcbX="-0.324993mm" pcbY="0mm" width="0.350012mm" height="0.499999mm" shape="rect" />
<silkscreenpath route={[{"x":-0.010033000000021275,"y":-0.5700013999999101},{"x":-0.5901182000000063,"y":-0.5599937999999156},{"x":-0.7425182000000632,"y":-0.40759379999997236},{"x":-0.7425182000000632,"y":0.40632379999999557},{"x":-0.5901182000000063,"y":0.5587238000000525},{"x":-0.010033000000021275,"y":0.5599938000000293}]} />
<silkscreenpath route={[{"x":0.7354824000000235,"y":-0.5593587999999272},{"x":0.23230839999996533,"y":-0.5593587999999272}]} />
<silkscreenpath route={[{"x":0.7354824000000235,"y":0.5593588000000409},{"x":0.7354824000000235,"y":-0.5593587999999272}]} />
<silkscreenpath route={[{"x":0.23230839999996533,"y":0.5593588000000409},{"x":0.7354824000000235,"y":0.5593588000000409}]} />
<silkscreentext text="{NAME}" pcbX="-0.1525524mm" pcbY="1.5588mm" anchorAlignment="center" fontSize="1mm" />
<fabricationnotepath route={[{"x":0.18999199999996108,"y":0.05496559999994588},{"x":0.18999199999996108,"y":-0.05501639999999952},{"x":0.5099812000000838,"y":-0.05501639999999952},{"x":0.5099812000000838,"y":0.05496559999994588},{"x":0.18999199999996108,"y":0.05496559999994588}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":0.29502100000001974,"y":-0.15999459999989085},{"x":0.4050030000000788,"y":-0.15999459999989085},{"x":0.4050030000000788,"y":0.15999460000000454},{"x":0.29502100000001974,"y":0.15999460000000454},{"x":0.29502100000001974,"y":-0.15999459999989085}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":-0.5100066000001107,"y":0.05496559999994588},{"x":-0.5100066000001107,"y":-0.05501639999999952},{"x":-0.1900173999999879,"y":-0.05501639999999952},{"x":-0.1900173999999879,"y":0.05496559999994588},{"x":-0.5100066000001107,"y":0.05496559999994588}]} strokeWidth="0mm" isFilled hasStroke={false} />
<courtyardoutline outline={[{"x":-0.7501514000000498,"y":0.5499993999999333},{"x":0.7499990000001162,"y":0.5499993999999333},{"x":0.7499990000001162,"y":-0.5499993999998196},{"x":-0.7501514000000498,"y":-0.5499993999998196},{"x":-0.7501514000000498,"y":0.5499993999999333}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C85402.obj?uuid=a0892bf8c7334ec99e98e842d5af3936",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C85402.step?uuid=a0892bf8c7334ec99e98e842d5af3936",
        pcbRotationOffset: 180,
        modelOriginPosition: { x: -0.00015239999993355013, y: 0, z: -0.01 },
      }}
      {...props}
    />
  )
}