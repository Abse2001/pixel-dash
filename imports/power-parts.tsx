// Power-tree parts of the CM4-format module (pads from the LCSC/EasyEDA land patterns, converted by
// module/power/ee2pads.py; mm, part frame, y up, pin 1 first as numbered by the manufacturer).
import type { ChipProps } from "@tscircuit/props"

export const POWER_FP: Record<string, { pads: { pin: string; x: number; y: number; w: number; h: number }[]; body: [number, number] }> = {"PMIC_TPS65217D": {"pads": [{"pin": "pin1", "x": -2.9075, "y": 2.1999, "w": 0.665, "h": 0.224}, {"pin": "pin2", "x": -2.9075, "y": 1.8001, "w": 0.665, "h": 0.224}, {"pin": "pin3", "x": -2.9075, "y": 1.4, "w": 0.665, "h": 0.224}, {"pin": "pin4", "x": -2.9075, "y": 1.0, "w": 0.665, "h": 0.224}, {"pin": "pin5", "x": -2.9075, "y": 0.5999, "w": 0.665, "h": 0.224}, {"pin": "pin6", "x": -2.9075, "y": 0.1999, "w": 0.665, "h": 0.224}, {"pin": "pin7", "x": -2.9075, "y": -0.1999, "w": 0.665, "h": 0.224}, {"pin": "pin8", "x": -2.9075, "y": -0.5999, "w": 0.665, "h": 0.224}, {"pin": "pin9", "x": -2.9075, "y": -1.0, "w": 0.665, "h": 0.224}, {"pin": "pin10", "x": -2.9075, "y": -1.4, "w": 0.665, "h": 0.224}, {"pin": "pin11", "x": -2.9075, "y": -1.8001, "w": 0.665, "h": 0.224}, {"pin": "pin12", "x": -2.9075, "y": -2.1999, "w": 0.665, "h": 0.224}, {"pin": "pin13", "x": -2.1999, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin14", "x": -1.8001, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin15", "x": -1.4, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin16", "x": -1.0, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin17", "x": -0.5999, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin18", "x": -0.1999, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin19", "x": 0.1999, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin20", "x": 0.5999, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin21", "x": 1.0, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin22", "x": 1.4, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin23", "x": 1.8001, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin24", "x": 2.1999, "y": -2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin25", "x": 2.9075, "y": -2.1999, "w": 0.665, "h": 0.224}, {"pin": "pin26", "x": 2.9075, "y": -1.8001, "w": 0.665, "h": 0.224}, {"pin": "pin27", "x": 2.9075, "y": -1.4, "w": 0.665, "h": 0.224}, {"pin": "pin28", "x": 2.9075, "y": -1.0, "w": 0.665, "h": 0.224}, {"pin": "pin29", "x": 2.9075, "y": -0.5999, "w": 0.665, "h": 0.224}, {"pin": "pin30", "x": 2.9075, "y": -0.1999, "w": 0.665, "h": 0.224}, {"pin": "pin31", "x": 2.9075, "y": 0.1999, "w": 0.665, "h": 0.224}, {"pin": "pin32", "x": 2.9075, "y": 0.5999, "w": 0.665, "h": 0.224}, {"pin": "pin33", "x": 2.9075, "y": 1.0, "w": 0.665, "h": 0.224}, {"pin": "pin34", "x": 2.9075, "y": 1.4, "w": 0.665, "h": 0.224}, {"pin": "pin35", "x": 2.9075, "y": 1.8001, "w": 0.665, "h": 0.224}, {"pin": "pin36", "x": 2.9075, "y": 2.1999, "w": 0.665, "h": 0.224}, {"pin": "pin37", "x": 2.1999, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin38", "x": 1.8001, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin39", "x": 1.4, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin40", "x": 1.0, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin41", "x": 0.5999, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin42", "x": 0.1999, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin43", "x": -0.1999, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin44", "x": -0.5999, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin45", "x": -1.0, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin46", "x": -1.4, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin47", "x": -1.8001, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin48", "x": -2.1999, "y": 2.9075, "w": 0.224, "h": 0.665}, {"pin": "pin49", "x": 0.0, "y": -0.0, "w": 4.05, "h": 3.6}], "body": [6.6, 6.6]}, "LS_TPS22918": {"pads": [{"pin": "pin1", "x": 1.35, "y": -0.95, "w": 1.1, "h": 0.6}, {"pin": "pin2", "x": 1.35, "y": -0.0, "w": 1.1, "h": 0.6}, {"pin": "pin3", "x": 1.35, "y": 0.95, "w": 1.1, "h": 0.6}, {"pin": "pin4", "x": -1.35, "y": 0.95, "w": 1.1, "h": 0.6}, {"pin": "pin5", "x": -1.35, "y": -0.0, "w": 1.1, "h": 0.6}, {"pin": "pin6", "x": -1.35, "y": -0.95, "w": 1.1, "h": 0.6}], "body": [3.7, 3.1]}, "BUCK_TLV62569": {"pads": [{"pin": "pin1", "x": 1.3001, "y": -0.95, "w": 1.1, "h": 0.6}, {"pin": "pin2", "x": 1.3001, "y": -0.0, "w": 1.1, "h": 0.6}, {"pin": "pin3", "x": 1.3001, "y": 0.95, "w": 1.1, "h": 0.6}, {"pin": "pin4", "x": -1.3001, "y": 0.95, "w": 1.1, "h": 0.6}, {"pin": "pin5", "x": -1.3001, "y": -0.95, "w": 1.1, "h": 0.6}], "body": [3.7, 3.1]}, "BUF_LVC1G07": {"pads": [{"pin": "pin1", "x": 1.3001, "y": -0.95, "w": 1.1, "h": 0.6}, {"pin": "pin2", "x": 1.3001, "y": -0.0, "w": 1.1, "h": 0.6}, {"pin": "pin3", "x": 1.3001, "y": 0.95, "w": 1.1, "h": 0.6}, {"pin": "pin4", "x": -1.3001, "y": 0.95, "w": 1.1, "h": 0.6}, {"pin": "pin5", "x": -1.3001, "y": -0.95, "w": 1.1, "h": 0.6}], "body": [3.7, 3.1]}, "L2U2_1008": {"pads": [{"pin": "pin1", "x": -1.1675, "y": -0.0, "w": 1.635, "h": 2.16}, {"pin": "pin2", "x": 1.1675, "y": -0.0, "w": 1.635, "h": 2.16}], "body": [4.0, 2.2]}}

// TPS65217DRSLR: PMIC, 3 buck + 4 LDO, DDR3L 1.35 V default (VQFN-48 6x6, 0.4 mm), LCSC C702315
export const PMIC_TPS65217D = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TPS65217DRSLR" supplierPartNumbers={{ jlcpcb: ["C702315"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-2.9075mm" pcbY="2.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="-2.9075mm" pcbY="1.8001mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin3"]} pcbX="-2.9075mm" pcbY="1.4mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin4"]} pcbX="-2.9075mm" pcbY="1.0mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin5"]} pcbX="-2.9075mm" pcbY="0.5999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin6"]} pcbX="-2.9075mm" pcbY="0.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin7"]} pcbX="-2.9075mm" pcbY="-0.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin8"]} pcbX="-2.9075mm" pcbY="-0.5999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin9"]} pcbX="-2.9075mm" pcbY="-1.0mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin10"]} pcbX="-2.9075mm" pcbY="-1.4mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin11"]} pcbX="-2.9075mm" pcbY="-1.8001mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin12"]} pcbX="-2.9075mm" pcbY="-2.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin13"]} pcbX="-2.1999mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin14"]} pcbX="-1.8001mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin15"]} pcbX="-1.4mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin16"]} pcbX="-1.0mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin17"]} pcbX="-0.5999mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin18"]} pcbX="-0.1999mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin19"]} pcbX="0.1999mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin20"]} pcbX="0.5999mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin21"]} pcbX="1.0mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin22"]} pcbX="1.4mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin23"]} pcbX="1.8001mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin24"]} pcbX="2.1999mm" pcbY="-2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin25"]} pcbX="2.9075mm" pcbY="-2.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin26"]} pcbX="2.9075mm" pcbY="-1.8001mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin27"]} pcbX="2.9075mm" pcbY="-1.4mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin28"]} pcbX="2.9075mm" pcbY="-1.0mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin29"]} pcbX="2.9075mm" pcbY="-0.5999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin30"]} pcbX="2.9075mm" pcbY="-0.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin31"]} pcbX="2.9075mm" pcbY="0.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin32"]} pcbX="2.9075mm" pcbY="0.5999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin33"]} pcbX="2.9075mm" pcbY="1.0mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin34"]} pcbX="2.9075mm" pcbY="1.4mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin35"]} pcbX="2.9075mm" pcbY="1.8001mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin36"]} pcbX="2.9075mm" pcbY="2.1999mm" width="0.665mm" height="0.224mm" shape="rect" />
    <smtpad portHints={["pin37"]} pcbX="2.1999mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin38"]} pcbX="1.8001mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin39"]} pcbX="1.4mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin40"]} pcbX="1.0mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin41"]} pcbX="0.5999mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin42"]} pcbX="0.1999mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin43"]} pcbX="-0.1999mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin44"]} pcbX="-0.5999mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin45"]} pcbX="-1.0mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin46"]} pcbX="-1.4mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin47"]} pcbX="-1.8001mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin48"]} pcbX="-2.1999mm" pcbY="2.9075mm" width="0.224mm" height="0.665mm" shape="rect" />
    <smtpad portHints={["pin49"]} pcbX="0.0mm" pcbY="-0.0mm" width="4.05mm" height="3.6mm" shape="rect" />
  </footprint>} />
)
// TPS22918DBVR: 5.5 V 2 A load switch with CT/QOD (SOT-23-6), LCSC C131941
export const LS_TPS22918 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TPS22918DBVR" supplierPartNumbers={{ jlcpcb: ["C131941"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="1.35mm" pcbY="-0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="1.35mm" pcbY="-0.0mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin3"]} pcbX="1.35mm" pcbY="0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin4"]} pcbX="-1.35mm" pcbY="0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin5"]} pcbX="-1.35mm" pcbY="-0.0mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin6"]} pcbX="-1.35mm" pcbY="-0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
  </footprint>} />
)
// TLV62569DBVR: 2 A 1.5 MHz buck, FB 0.6 V (SOT-23-5), LCSC C141836
export const BUCK_TLV62569 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TLV62569DBVR" supplierPartNumbers={{ jlcpcb: ["C141836"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="1.3001mm" pcbY="-0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="1.3001mm" pcbY="-0.0mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin3"]} pcbX="1.3001mm" pcbY="0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin4"]} pcbX="-1.3001mm" pcbY="0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin5"]} pcbX="-1.3001mm" pcbY="-0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
  </footprint>} />
)
// SN74LVC1G07DBVR: single open-drain buffer (SOT-23-5), LCSC C7829
export const BUF_LVC1G07 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="SN74LVC1G07DBVR" supplierPartNumbers={{ jlcpcb: ["C7829"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="1.3001mm" pcbY="-0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="1.3001mm" pcbY="-0.0mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin3"]} pcbX="1.3001mm" pcbY="0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin4"]} pcbX="-1.3001mm" pcbY="0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
    <smtpad portHints={["pin5"]} pcbX="-1.3001mm" pcbY="-0.95mm" width="1.1mm" height="0.6mm" shape="rect" />
  </footprint>} />
)
export const C2U2_0402 = (props: any) => (
  <capacitor {...props} capacitance="2.2uF" manufacturerPartNumber="CL05A225MQ5NSNC" supplierPartNumbers={{ jlcpcb: ["C12530"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.420116mm" pcbY="0mm" width="0.5mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.420116mm" pcbY="0mm" width="0.5mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const C4U7_0402 = (props: any) => (
  <capacitor {...props} capacitance="4.7uF" manufacturerPartNumber="CL05A475MP5NRNC" supplierPartNumbers={{ jlcpcb: ["C23733"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.420116mm" pcbY="0mm" width="0.5mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.420116mm" pcbY="0mm" width="0.5mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const C1N_0402 = (props: any) => (
  <capacitor {...props} capacitance="1nF" manufacturerPartNumber="0402B102K500NT" supplierPartNumbers={{ jlcpcb: ["C1523"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.420116mm" pcbY="0mm" width="0.5mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.420116mm" pcbY="0mm" width="0.5mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const R100K_0402 = (props: any) => (
  <resistor {...props} resistance="100k" manufacturerPartNumber="0402WGF1003TCE" supplierPartNumbers={{ jlcpcb: ["C25741"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const R10K_0402 = (props: any) => (
  <resistor {...props} resistance="10k" manufacturerPartNumber="0402WGF1002TCE" supplierPartNumbers={{ jlcpcb: ["C25744"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const R4K7_0402 = (props: any) => (
  <resistor {...props} resistance="4.7k" manufacturerPartNumber="0402WGF4701TCE" supplierPartNumbers={{ jlcpcb: ["C25900"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const R22K_0402 = (props: any) => (
  <resistor {...props} resistance="22k" manufacturerPartNumber="0402WGF2202TCE" supplierPartNumbers={{ jlcpcb: ["C25768"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const R20K_0402 = (props: any) => (
  <resistor {...props} resistance="20k" manufacturerPartNumber="0402WGF2002TCE" supplierPartNumbers={{ jlcpcb: ["C25765"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const R1K8_0402 = (props: any) => (
  <resistor {...props} resistance="1.8k" manufacturerPartNumber="0402WGF1801TCE" supplierPartNumbers={{ jlcpcb: ["C25871"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  </footprint>} />
)
export const R10K_0201 = (props: any) => (
  <resistor {...props} resistance="10k" manufacturerPartNumber="RC0201FR-0710KL" supplierPartNumbers={{ jlcpcb: ["C106225"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.241554mm" pcbY="0mm" width="0.3031mm" height="0.324mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.241554mm" pcbY="0mm" width="0.3031mm" height="0.324mm" shape="rect" />
  </footprint>} />
)
// Murata LQM2HPN2R2MG0L, 2.2 uH 1.3 A 1008 (TPS65217 datasheet Table 35), LCSC C86092
export const L2U2_1008 = (props: any) => (
  <inductor {...props} inductance="2.2uH" manufacturerPartNumber="LQM2HPN2R2MG0L" supplierPartNumbers={{ jlcpcb: ["C86092"] }} footprint={<footprint>
    <smtpad portHints={["pin1"]} pcbX="-1.1675mm" pcbY="-0.0mm" width="1.635mm" height="2.16mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="1.1675mm" pcbY="-0.0mm" width="1.635mm" height="2.16mm" shape="rect" />
  </footprint>} />
)
// value, package, LCSC part, planner land pattern (null: POWER_FP)
export const POWER_INFO: Record<string, [string, string, string, string | null]> = {"C2U2_0402": ["2.2uF", "0402", "C12530", "C0402"], "C4U7_0402": ["4.7uF", "0402", "C23733", "C0402"], "C1N_0402": ["1nF", "0402", "C1523", "C0402"], "R100K_0402": ["100k 1%", "0402", "C25741", "R0402"], "R10K_0402": ["10k 1%", "0402", "C25744", "R0402"], "R4K7_0402": ["4.7k 1%", "0402", "C25900", "R0402"], "R22K_0402": ["22k 1%", "0402", "C25768", "R0402"], "R20K_0402": ["20k 1%", "0402", "C25765", "R0402"], "R1K8_0402": ["1.8k 1%", "0402", "C25871", "R0402"], "R10K_0201": ["10k 1%", "0201", "C106225", "R0201"], "PMIC_TPS65217D": ["TPS65217DRSLR", "VQFN-48 6x6", "C702315", null], "LS_TPS22918": ["TPS22918DBVR", "SOT-23-6", "C131941", null], "BUCK_TLV62569": ["TLV62569DBVR", "SOT-23-5", "C141836", null], "BUF_LVC1G07": ["SN74LVC1G07DBVR", "SOT-23-5", "C7829", null], "L2U2_1008": ["2.2uH 1.3A", "1008", "C86092", null]}
export const POWER_COMP: Record<string, any> = { PMIC_TPS65217D, LS_TPS22918, BUCK_TLV62569, BUF_LVC1G07, C2U2_0402, C4U7_0402, C1N_0402, R100K_0402, R10K_0402, R4K7_0402, R22K_0402, R20K_0402, R1K8_0402, R10K_0201, L2U2_1008 }
