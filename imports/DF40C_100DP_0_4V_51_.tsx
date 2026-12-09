import type { ChipProps } from "@tscircuit/props"

// Hirose DF40C-100DP-0.4V(51): the 100-pin, 0.4 mm double-row HEADER (plug) a Raspberry Pi CM4 carries on its
// underside. A CM4 carrier fits the mating receptacle DF40C-100DS-0.4V (1.5 mm stack) or DF40HC(3.0)-100DS-0.4V
// (3.0 mm stack): CM4 datasheet section 3.1 item 4. LCSC C531031.
//
// Land pattern: Hirose DF40 catalogue, "Header" page, "Recommended PCB layout": 0.23 x 0.66 mm signal pads at 0.4 mm
// pitch, rows 2.05 mm apart inside / 3.37 mm outside (centres 2.71 mm apart), B = 19.6 mm from the first to the last
// signal pad, and a 0.35 mm wide pad 0.30 mm beyond each end of each row (the four corner metal-fitting contacts,
// "do not use them as signal or power contacts", note 3).
//
// Pin numbering is the CM4's (datasheet Table 6 and Figure 4): odd pins on one row, even pins on the other,
// pin n in column floor((n - 1) / 2). In this part's own frame (seen from the side it is soldered on) pin 1 is at
// -x and the odd row at +y; on the bottom side of the board tscircuit mirrors x, so seen from the top pin 1 is at +x.
const pinLabels: Record<string, string[]> = {}
for (let n = 1; n <= 100; n++) pinLabels[`pin${n}`] = [`pin${n}`]

const PITCH = 0.4, ROW = 1.355, END = 9.8 + 0.3 + 0.175
export const df40HeaderPads = [
  ...Array.from({ length: 100 }, (_, i) => ({ pin: `pin${i + 1}`, x: -9.8 + PITCH * Math.floor(i / 2), y: i % 2 === 0 ? ROW : -ROW, w: 0.23, h: 0.66 })),
  ...[[-END, ROW], [END, ROW], [-END, -ROW], [END, -ROW]].map(([x, y], i) => ({ pin: `MH${i + 1}`, x, y, w: 0.35, h: 0.66 })),
]

export const DF40C_100DP_0_4V_51_ = (props: ChipProps<typeof pinLabels>) => (
  <connector
    pinLabels={pinLabels}
    supplierPartNumbers={{ jlcpcb: ["C531031"] }}
    manufacturerPartNumber="DF40C-100DP-0.4V(51)"
    footprint={
      <footprint>
        {df40HeaderPads.map((p) => (
          <smtpad key={p.pin} portHints={[p.pin]} pcbX={`${p.x}mm`} pcbY={`${p.y}mm`} width={`${p.w}mm`} height={`${p.h}mm`} shape="rect" />
        ))}
        {/* pin 1 mark */}
        <silkscreencircle pcbX="-10.9mm" pcbY="1.355mm" radius="0.15mm" />
        <courtyardoutline outline={[{ x: -11.0, y: 1.95 }, { x: 11.0, y: 1.95 }, { x: 11.0, y: -1.95 }, { x: -11.0, y: -1.95 }, { x: -11.0, y: 1.95 }]} />
      </footprint>
    }
    cadModel={{
      // EasyEDA model of C531031 (DF40C-100DP-0.4V(51)); its length runs along x like this footprint
      objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C531031.obj?uuid=ce99aa9c9b99479886406c51319c4718",
      stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C531031.step?uuid=ce99aa9c9b99479886406c51319c4718",
      pcbRotationOffset: 0,
      modelOriginPosition: { x: 0, y: 0, z: 0 },
    }}
    {...props}
  />
)
