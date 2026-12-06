import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["DVDD1"],
  pin2: ["12SDATA3_SPDIF"],
  pin3: ["12SDATA2"],
  pin4: ["12SDATA1"],
  pin5: ["12SDATA0"],
  pin6: ["WS"],
  pin7: ["SCLK_MCLK"],
  pin8: ["DVDD121"],
  pin9: ["NC1"],
  pin10: ["INT"],
  pin11: ["SDA"],
  pin12: ["SCL"],
  pin13: ["DVDD33"],
  pin14: ["HPD"],
  pin15: ["DDCSDA"],
  pin16: ["DDCSCL"],
  pin17: ["CEC"],
  pin18: ["DVDD122"],
  pin19: ["AVDD33"],
  pin20: ["REXT"],
  pin21: ["HDMITXCN"],
  pin22: ["HDMITXCP"],
  pin23: ["AVDD122"],
  pin24: ["HDMITX0N"],
  pin25: ["HDMITX0P"],
  pin26: ["HDMITX1N"],
  pin27: ["HDMITX1P"],
  pin28: ["AVDD121"],
  pin29: ["HDMITX2N"],
  pin30: ["HDMITX2P"],
  pin31: ["NC2"],
  pin32: ["SA"],
  pin33: ["RSTN"],
  pin34: ["DVDD2"],
  pin35: ["DVDD123"],
  pin36: ["D23"],
  pin37: ["D22"],
  pin38: ["D21"],
  pin39: ["D20"],
  pin40: ["D19"],
  pin41: ["D18"],
  pin42: ["D17"],
  pin43: ["D16"],
  pin44: ["D15"],
  pin45: ["D14"],
  pin46: ["D13"],
  pin47: ["D12"],
  pin48: ["D11"],
  pin49: ["D10"],
  pin50: ["D9"],
  pin51: ["PCLK"],
  pin52: ["D8"],
  pin53: ["D7"],
  pin54: ["D6"],
  pin55: ["D5"],
  pin56: ["NC3"],
  pin57: ["D4"],
  pin58: ["D3"],
  pin59: ["D2"],
  pin60: ["D1"],
  pin61: ["D0"],
  pin62: ["DE"],
  pin63: ["HSYNC"],
  pin64: ["VSYNC"],
  pin65: ["E_PAD"]
} as const

const pinAttributes = {
  pin9: {doNotConnect: true},
  pin31: {doNotConnect: true},
  pin56: {doNotConnect: true}
} as const

export const MS7210 = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C2914249"
  ]
}}
      manufacturerPartNumber="MS7210"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-3.750056mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin2"]} pcbX="-3.24993mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin3"]} pcbX="-2.750058mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin4"]} pcbX="-2.249932mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin5"]} pcbX="-1.75006mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin6"]} pcbX="-1.249934mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin7"]} pcbX="-0.750062mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin8"]} pcbX="-0.249936mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin9"]} pcbX="0.249936mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin10"]} pcbX="0.750062mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin11"]} pcbX="1.249934mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin12"]} pcbX="1.75006mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin13"]} pcbX="2.249932mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin14"]} pcbX="2.750058mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin15"]} pcbX="3.24993mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin16"]} pcbX="3.750056mm" pcbY="-4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin65"]} pcbX="0.000254mm" pcbY="0mm" width="7.200011mm" height="7.200011mm" shape="rect" />
<smtpad portHints={["pin31"]} pcbX="4.474972mm" pcbY="3.24993mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin30"]} pcbX="4.474972mm" pcbY="2.750058mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin29"]} pcbX="4.474972mm" pcbY="2.249932mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin28"]} pcbX="4.474972mm" pcbY="1.75006mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin27"]} pcbX="4.474972mm" pcbY="1.249934mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin26"]} pcbX="4.474972mm" pcbY="0.750062mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin25"]} pcbX="4.474972mm" pcbY="0.249936mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin24"]} pcbX="4.474972mm" pcbY="-0.249936mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin23"]} pcbX="4.474972mm" pcbY="-0.750062mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin22"]} pcbX="4.474972mm" pcbY="-1.249934mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin21"]} pcbX="4.474972mm" pcbY="-1.75006mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin20"]} pcbX="4.474972mm" pcbY="-2.249932mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin19"]} pcbX="4.474972mm" pcbY="-2.750058mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin18"]} pcbX="4.474972mm" pcbY="-3.24993mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin17"]} pcbX="4.474972mm" pcbY="-3.750056mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin48"]} pcbX="-3.750056mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin47"]} pcbX="-3.24993mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin46"]} pcbX="-2.750058mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin45"]} pcbX="-2.249932mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin44"]} pcbX="-1.75006mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin43"]} pcbX="-1.249934mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin42"]} pcbX="-0.750062mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin41"]} pcbX="-0.249936mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin40"]} pcbX="0.249936mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin39"]} pcbX="0.750062mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin38"]} pcbX="1.249934mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin37"]} pcbX="1.75006mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin36"]} pcbX="2.249932mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin35"]} pcbX="2.750058mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin34"]} pcbX="3.24993mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin33"]} pcbX="3.750056mm" pcbY="4.474972mm" width="0.2500122mm" height="0.7500112mm" radius="0.1250061mm" shape="pill" />
<smtpad portHints={["pin32"]} pcbX="4.474972mm" pcbY="3.750056mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin64"]} pcbX="-4.474972mm" pcbY="-3.750056mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin63"]} pcbX="-4.474972mm" pcbY="-3.24993mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin62"]} pcbX="-4.474972mm" pcbY="-2.750058mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin61"]} pcbX="-4.474972mm" pcbY="-2.249932mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin60"]} pcbX="-4.474972mm" pcbY="-1.75006mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin59"]} pcbX="-4.474972mm" pcbY="-1.249934mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin58"]} pcbX="-4.474972mm" pcbY="-0.750062mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin57"]} pcbX="-4.474972mm" pcbY="-0.249936mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin56"]} pcbX="-4.474972mm" pcbY="0.249936mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin55"]} pcbX="-4.474972mm" pcbY="0.750062mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin54"]} pcbX="-4.474972mm" pcbY="1.249934mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin53"]} pcbX="-4.474972mm" pcbY="1.75006mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin52"]} pcbX="-4.474972mm" pcbY="2.249932mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin51"]} pcbX="-4.474972mm" pcbY="2.750058mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin50"]} pcbX="-4.474972mm" pcbY="3.24993mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<smtpad portHints={["pin49"]} pcbX="-4.474972mm" pcbY="3.750056mm" width="0.750062mm" height="0.249936mm" radius="0.124968mm" shape="pill" />
<silkscreenpath route={[{"x":4.274820000000091,"y":-4.690084599999977},{"x":4.689856000000191,"y":-4.690084599999977},{"x":4.689856000000191,"y":-4.275099400000045}]} />
<silkscreenpath route={[{"x":4.689856000000191,"y":4.275073999999904},{"x":4.689856000000191,"y":4.690110000000004},{"x":4.274820000000091,"y":4.690110000000004}]} />
<silkscreenpath route={[{"x":-4.690084599999864,"y":4.275073999999904},{"x":-4.690084599999864,"y":4.690110000000004},{"x":-4.275048599999764,"y":4.690110000000004}]} />
<silkscreenpath route={[{"x":-4.275048599999764,"y":-4.690084599999977},{"x":-4.690084599999864,"y":-4.690084599999977},{"x":-4.690084599999864,"y":-4.275099400000045}]} />
<silkscreenpath route={[{"x":-4.499990999999795,"y":-5.149977000000035},{"x":-4.623179380049237,"y":-5.27506552850457},{"x":-4.498720999999932,"y":-5.398890520239547},{"x":-4.374262619950741,"y":-5.275065528504683},{"x":-4.4974509999999555,"y":-5.149977000000035}]} />
<silkscreentext text="{NAME}" pcbX="0.009144mm" pcbY="5.84759mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-5.1000029999999015,"y":5.099977599999988},{"x":5.100003000000015,"y":5.099977599999988},{"x":5.100003000000015,"y":-5.099977599999988},{"x":-5.1000029999999015,"y":-5.099977599999988},{"x":-5.1000029999999015,"y":5.099977599999988}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2914249.obj?uuid=6c2af9d3f6594413b4109d6a55288186",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2914249.step?uuid=6c2af9d3f6594413b4109d6a55288186",
        pcbRotationOffset: 90,
        modelOriginPosition: { x: -0.000012700000070253736, y: 0, z: 0.01 },
      }}
      {...props}
    />
  )
}