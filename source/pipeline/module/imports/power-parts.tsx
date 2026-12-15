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
// TPS3808G01DBVR, TI SBVS050N Table 5-1. Same DBV-6 pad numbering as TPS22918.
// Fitted: TECH PUBLIC TPS3808G01DBVR-TP (C42394092, in JLCPCB stock); datasheet pinout identical:
// 1 RESET, 2 GND, 3 MR, 4 CT, 5 SENSE, 6 VDD; 0.4 V reference.
POWER_FP.RESET_TPS3808 = POWER_FP.LS_TPS22918
export const RESET_TPS3808 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TPS3808G01DBVR-TP" supplierPartNumbers={{ jlcpcb: ["C42394092"] }}
    footprint={<footprint>{POWER_FP.RESET_TPS3808.pads.map((p) => (
      <smtpad key={p.pin} portHints={[p.pin]} pcbX={`${p.x}mm`} pcbY={`${p.y}mm`}
        width={`${p.w}mm`} height={`${p.h}mm`} shape="rect" />
    ))}</footprint>} />
)

POWER_FP.RESET_TPS3808_G18 = POWER_FP.LS_TPS22918
export const RESET_TPS3808_G18 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TPS3808G18DBVR" supplierPartNumbers={{ jlcpcb: ["C129330"] }}
    footprint={<footprint>{POWER_FP.RESET_TPS3808_G18.pads.map((p) => (
      <smtpad key={p.pin} portHints={[p.pin]} pcbX={`${p.x}mm`} pcbY={`${p.y}mm`}
        width={`${p.w}mm`} height={`${p.h}mm`} shape="rect" />
    ))}</footprint>} />
)
POWER_FP.RESET_TPS3808_G33 = POWER_FP.LS_TPS22918
export const RESET_TPS3808_G33 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TPS3808G33DBVR" supplierPartNumbers={{ jlcpcb: ["C43698"] }}
    footprint={<footprint>{POWER_FP.RESET_TPS3808_G33.pads.map((p) => (
      <smtpad key={p.pin} portHints={[p.pin]} pcbX={`${p.x}mm`} pcbY={`${p.y}mm`}
        width={`${p.w}mm`} height={`${p.h}mm`} shape="rect" />
    ))}</footprint>} />
)
// DNP selector footprints carry no orderable part number in generated circuit data.
// The assembly CSV also excludes them, preventing both supply links from being fitted.
export const R0_0402 = ({ dnp, ...props }: any) => {
  const footprint = <footprint>
    <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  </footprint>
  if (dnp) return <chip {...props} manufacturerPartNumber="DNP" footprint={footprint} />
  return <resistor {...props} resistance="0" manufacturerPartNumber="PT0402-R-070RL"
    supplierPartNumbers={{ jlcpcb: ["C2129351"] }} footprint={footprint} />
}
// Unassembled probe pad for the retained warm-reset stub.
POWER_FP.TESTPOINT = { pads: [{ pin: "pin1", x: 0, y: 0, w: .1, h: .1 }], body: [.1, .1] }
export const TESTPOINT = (props: any) => <chip {...props} footprint={<footprint><smtpad portHints={["pin1"]} pcbX={0} pcbY={0} radius={.05} shape="circle" /></footprint>} />
// TI PW-14 and D-8 recommended land patterns, pin numbering viewed from the top.
POWER_FP.LEVEL_TXU0104 = {
  pads: [
    ...Array.from({ length: 7 }, (_, i) => ({ pin: `pin${i + 1}`, x: -2.9, y: 1.9500000000000002 - i * 0.65, w: 1.5, h: 0.45 })),
    ...Array.from({ length: 7 }, (_, i) => ({ pin: `pin${i + 8}`, x: 2.9, y: -1.9500000000000002 + i * 0.65, w: 1.5, h: 0.45 })),
  ],
  body: [4.6, 5.2],
}
export const LEVEL_TXU0104 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TXU0104PWR" supplierPartNumbers={{ jlcpcb: ["C2938871"] }}
    footprint={<footprint>{POWER_FP.LEVEL_TXU0104.pads.map((p) => (
      <smtpad key={p.pin} portHints={[p.pin]} pcbX={`${p.x}mm`} pcbY={`${p.y}mm`}
        width={`${p.w}mm`} height={`${p.h}mm`} shape="rect" />
    ))}</footprint>} />
)
POWER_FP.I2C_TCA9517 = {
  pads: [
    ...Array.from({ length: 4 }, (_, i) => ({ pin: `pin${i + 1}`, x: -2.7, y: 1.905 - i * 1.27, w: 1.55, h: 0.6 })),
    ...Array.from({ length: 4 }, (_, i) => ({ pin: `pin${i + 5}`, x: 2.7, y: -1.905 + i * 1.27, w: 1.55, h: 0.6 })),
  ],
  body: [4.2, 5.1],
}
export const I2C_TCA9517 = (props: ChipProps) => (
  <chip {...props} manufacturerPartNumber="TCA9517DR" supplierPartNumbers={{ jlcpcb: ["C182421"] }}
    footprint={<footprint>{POWER_FP.I2C_TCA9517.pads.map((p) => (
      <smtpad key={p.pin} portHints={[p.pin]} pcbX={`${p.x}mm`} pcbY={`${p.y}mm`}
        width={`${p.w}mm`} height={`${p.h}mm`} shape="rect" />
    ))}</footprint>} />
)
// Precision feedback resistors. 0.1%, 10 ppm/K. Confirm procurement before assembly.
export const R90K9_0P1_0402 = (props: any) => (
  <resistor {...props} resistance="90.9k" manufacturerPartNumber="RT0402BRB0790K9L"
    footprint={<footprint>
      <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
      <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    </footprint>} />
)
export const R20K2_0P1_0402 = (props: any) => (
  <resistor {...props} resistance="20.2k" manufacturerPartNumber="RT0402BRB0720K2L"
    footprint={<footprint>
      <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
      <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    </footprint>} />
)
export const R20K_0P1_0402 = (props: any) => (
  <resistor {...props} resistance="20k" manufacturerPartNumber="RT0402BRB0720KL"
    footprint={<footprint>
      <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
      <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    </footprint>} />
)
export const R10K_0P1_0402 = (props: any) => (
  <resistor {...props} resistance="10k" manufacturerPartNumber="RT0402BRB0710KL"
    footprint={<footprint>
      <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
      <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
    </footprint>} />
)
// Unpopulated delay capacitor: retain the saved copper lands, omit from assembly.
export const DNP_C0402 = (props: any) => <chip {...props} manufacturerPartNumber="DNP" footprint={<footprint>
  <smtpad portHints={["pin1"]} pcbX="-0.420116mm" pcbY="0mm" width="0.499999mm" height="0.540004mm" shape="rect" />
  <smtpad portHints={["pin2"]} pcbX="0.420116mm" pcbY="0mm" width="0.499999mm" height="0.540004mm" shape="rect" />
</footprint>} />
// TI DBV-5 inverter and AOS SOT-23 transistor, top-view numbering per manufacturer drawings.
POWER_FP.INV_LVC1G04 = POWER_FP.BUF_LVC1G07
POWER_FP.NFET_AO3400 = { pads: [
  { pin: "pin1", x: 1.3, y: -.95, w: 1.1, h: .6 },
  { pin: "pin2", x: 1.3, y: .95, w: 1.1, h: .6 },
  { pin: "pin3", x: -1.3, y: 0, w: 1.1, h: .6 },
], body: [3.7, 3.1] }
POWER_FP.C22U_0805 = { pads: [
  { pin: "pin1", x: -1.05, y: 0, w: 1.2, h: 1.4 },
  { pin: "pin2", x: 1.05, y: 0, w: 1.2, h: 1.4 },
], body: [3.4, 1.45] }
POWER_FP.R1_0805 = POWER_FP.C22U_0805
// TI DRV0006A recommended lands, 0.65 mm pitch; pad 7 is the grounded thermal pad.
POWER_FP.LDO_GPIO_1V8 = { pads: [
  ...Array.from({length:3},(_,i)=>({pin:`pin${i+1}`,x:-.975,y:.65-i*.65,w:.45,h:.3})),
  ...Array.from({length:3},(_,i)=>({pin:`pin${i+4}`,x:.975,y:-.65+i*.65,w:.45,h:.3})),
  {pin:"pin7",x:0,y:0,w:1,h:1.6},
], body:[2.4,2.2] }
const ownChip = (fp: string, mpn: string, lcsc: string | null) => (props: any) => <chip {...props} manufacturerPartNumber={mpn} supplierPartNumbers={lcsc ? { jlcpcb: [lcsc] } : undefined} footprint={<footprint>{POWER_FP[fp].pads.map((p) => <smtpad key={p.pin} portHints={[p.pin]} pcbX={p.x} pcbY={p.y} width={p.w} height={p.h} shape="rect" />)}</footprint>} />
// TPS7A26 fixed: pin3 PG may be grounded; pin5 MUST be grounded. Max plastic body 2.1 x 2.1 mm.
export const LDO_GPIO_1V8 = ownChip("LDO_GPIO_1V8","TPS7A2618DRVR",null)
export const INV_LVC1G04 = ownChip("INV_LVC1G04", "SN74LVC1G04DBVR", "C7827")
// Diodes DMN2053UW DS41138 Rev 2-2, p6: X=.47, Y=.60, C=.65, G=1.30, Y1=2.50 mm.
// Standard top-view numbering: lower-left gate 1, lower-right source 2, upper drain 3.
POWER_FP.NFET_DMN2053UW={pads:[{pin:"pin1",x:-.65,y:-.95,w:.47,h:.6},{pin:"pin2",x:.65,y:-.95,w:.47,h:.6},{pin:"pin3",x:0,y:.95,w:.47,h:.6}],body:[2.2,2.5]}
export const NFET_DMN2053UW=ownChip("NFET_DMN2053UW","DMN2053UW-TP","C51939544")
// TI DCK0005A recommended land pattern: 2.2 mm row centers, .65 mm pitch, .95 x .4 mm lands.
POWER_FP.BUF_LVC1G07_DCK={pads:[{pin:"pin1",x:-1.1,y:.65,w:.95,h:.4},{pin:"pin2",x:-1.1,y:0,w:.95,h:.4},{pin:"pin3",x:-1.1,y:-.65,w:.95,h:.4},{pin:"pin4",x:1.1,y:-.65,w:.95,h:.4},{pin:"pin5",x:1.1,y:.65,w:.95,h:.4}],body:[3.15,2.35]}
POWER_FP.INV_LVC1G04_DCK=POWER_FP.BUF_LVC1G07_DCK
export const BUF_LVC1G07_DCK=ownChip("BUF_LVC1G07_DCK","SN74LVC1G07DCKR","C7830")
export const INV_LVC1G04_DCK=ownChip("INV_LVC1G04_DCK","SN74LVC1G04DCKR","C8207")
export const NFET_AO3400 = ownChip("NFET_AO3400", "AO3400A", "C20917")
export const C22U_0805 = ownChip("C22U_0805", "CL21A226MAQNNNE", "C45783")
export const R1_0805 = ownChip("R1_0805", "0805W8F100KT5E", "C25271")
const yageoRc0201Footprint = <footprint>
  <smtpad portHints={["pin1"]} pcbX="-0.241554mm" pcbY="0mm" width="0.3031mm" height="0.324mm" shape="rect" />
  <smtpad portHints={["pin2"]} pcbX="0.241554mm" pcbY="0mm" width="0.3031mm" height="0.324mm" shape="rect" />
</footprint>
export const R1K8_0201 = (props: any) => <resistor {...props} resistance="1.8k" manufacturerPartNumber="RC0201FR-071K8L" supplierPartNumbers={{ jlcpcb: ["C295785"] }} footprint={yageoRc0201Footprint} />
export const R33_0201 = (props: any) => <resistor {...props} resistance="33" manufacturerPartNumber="RC0201FR-0733RL" supplierPartNumbers={{ jlcpcb: ["C295794"] }} footprint={yageoRc0201Footprint} />
export const R16K2_0P1_0402 = (props: any) => <resistor {...props} resistance="16.2k" manufacturerPartNumber="PTFR0402B16K2N9" supplierPartNumbers={{jlcpcb:["C2693061"]}} footprint={<footprint>
  <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
</footprint>} />
export const R3K6_0P1_0402 = (props: any) => <resistor {...props} resistance="3.6k" manufacturerPartNumber="ARG02BTC3601" supplierPartNumbers={{jlcpcb:["C5137158"]}} footprint={<footprint>
  <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
</footprint>} />
export const R2K_0P1_0402 = (props: any) => <resistor {...props} resistance="2k" manufacturerPartNumber="RT0402BRB072KL" supplierPartNumbers={{ jlcpcb: ["C852373"] }} footprint={<footprint>
  <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
</footprint>} />
export const R1K_0P1_0402 = (props: any) => <resistor {...props} resistance="1k" manufacturerPartNumber="RT0402BRB071KL" supplierPartNumbers={{ jlcpcb: ["C852354"] }} footprint={<footprint>
  <smtpad portHints={["pin1"]} pcbX="-0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
  <smtpad portHints={["pin2"]} pcbX="0.432816mm" pcbY="0mm" width="0.565658mm" height="0.54mm" shape="rect" />
</footprint>} />
// value, package, LCSC part, planner land pattern (null: POWER_FP)
export const POWER_INFO: Record<string, [string, string, string, string | null]> = {"C2U2_0402": ["2.2uF", "0402", "C12530", "C0402"], "C4U7_0402": ["4.7uF", "0402", "C23733", "C0402"], "C1N_0402": ["1nF", "0402", "C1523", "C0402"], "R100K_0402": ["100k 1%", "0402", "C25741", "R0402"], "R10K_0402": ["10k 1%", "0402", "C25744", "R0402"], "R4K7_0402": ["4.7k 1%", "0402", "C25900", "R0402"], "R22K_0402": ["22k 1%", "0402", "C25768", "R0402"], "R20K_0402": ["20k 1%", "0402", "C25765", "R0402"], "R1K8_0402": ["1.8k 1%", "0402", "C25871", "R0402"], "R10K_0201": ["10k 1%", "0201", "C106225", "R0201"], "PMIC_TPS65217D": ["TPS65217DRSLR", "VQFN-48 6x6", "C702315", null], "LS_TPS22918": ["TPS22918DBVR", "SOT-23-6", "C131941", null], "BUCK_TLV62569": ["TLV62569DBVR", "SOT-23-5", "C141836", null], "BUF_LVC1G07": ["SN74LVC1G07DBVR", "SOT-23-5", "C7829", null], "L2U2_1008": ["2.2uH 1.3A", "1008", "C86092", null]}
POWER_INFO.R90K9_0P1_0402 = ["RT0402BRB0790K9L 90.9k 0.1% 10ppm/K", "0402", "", "R0402"]
POWER_INFO.R20K2_0P1_0402 = ["RT0402BRB0720K2L 20.2k 0.1% 10ppm/K", "0402", "", "R0402"]
POWER_INFO.R20K_0P1_0402 = ["RT0402BRB0720KL 20k 0.1% 10ppm/K", "0402", "", "R0402"]
POWER_INFO.R10K_0P1_0402 = ["RT0402BRB0710KL 10k 0.1% 10ppm/K", "0402", "", "R0402"]
POWER_INFO.RESET_TPS3808 = ["TPS3808G01DBVR-TP (TECH PUBLIC, TI-compatible DBV-6 pinout)", "SOT-23-6", "C42394092", null]
POWER_INFO.RESET_TPS3808_G18 = ["TPS3808G18DBVR", "SOT-23-6", "C129330", null]
POWER_INFO.RESET_TPS3808_G33 = ["TPS3808G33DBVR", "SOT-23-6", "C43698", null]
POWER_INFO.R0_0402 = ["PT0402-R-070RL 0R selector, 10mOhm max", "0402", "C2129351", "R0402"]
POWER_INFO.DNP_C0402 = ["DNP", "0402", "", "C0402"]
POWER_INFO.LEVEL_TXU0104 = ["TXU0104PWR", "TSSOP-14", "C2938871", null]
POWER_INFO.I2C_TCA9517 = ["TCA9517DR", "SOIC-8", "C182421", null]
POWER_INFO.TESTPOINT = ["Copper testpoint (no assembly)", "TP", "", null]
POWER_INFO.LDO_GPIO_1V8 = ["TPS7A2618DRVR 1.8V 500mA engineering candidate", "WSON-6 2x2", "", null]
POWER_INFO.INV_LVC1G04 = ["SN74LVC1G04DBVR", "SOT-23-5", "C7827", null]
POWER_INFO.NFET_DMN2053UW = ["DMN2053UW-TP 20V N-MOSFET (G-S-D as DMN2053UW-7)", "SOT323", "C51939544", null]
POWER_INFO.NFET_AO3400 = ["AO3400A", "SOT-23", "C20917", null]
POWER_INFO.C22U_0805 = ["22uF 25V X5R", "0805", "C45783", null]
POWER_INFO.R1_0805 = ["1R 1% 0.125W pulse discharge", "0805", "C25271", null]
POWER_INFO.R1K8_0201 = ["1.8k 1%", "0201", "C295785", "R0201"]
POWER_INFO.R33_0201 = ["33R 1%", "0201", "C295794", "R0201"]
POWER_INFO.R16K2_0P1_0402 = ["PTFR0402B16K2N9 16.2k 0.1% 10ppm/K", "0402", "C2693061", "R0402"]
POWER_INFO.R3K6_0P1_0402 = ["ARG02BTC3601 3.6k 0.1% 25ppm/K", "0402", "C5137158", "R0402"]
POWER_INFO.R2K_0P1_0402 = ["RT0402BRB072KL 2k 0.1% 10ppm/K", "0402", "C852373", "R0402"]
POWER_INFO.R1K_0P1_0402 = ["RT0402BRB071KL 1k 0.1% 10ppm/K", "0402", "C852354", "R0402"]
POWER_INFO.BUF_LVC1G07_DCK=["SN74LVC1G07DCKR open-drain buffer","SC70-5","C7830",null]
POWER_INFO.INV_LVC1G04_DCK=["SN74LVC1G04DCKR inverter","SC70-5","C8207",null]
// TDK MPZ1005S series recommended land pattern.
POWER_FP.FB90_0402 = {
  pads: [
    { pin: "pin1", x: -.45, y: 0, w: .5, h: .5 },
    { pin: "pin2", x: .45, y: 0, w: .5, h: .5 },
  ],
  body: [1.0, .5],
}
export const FB90_0402 = ownChip("FB90_0402", "MPZ1005S900HT000", "C524454")
POWER_INFO.FB90_0402 = ["MPZ1005S900HT000 90R at 100MHz", "0402", "C524454", null]
export const POWER_COMP: Record<string, any> = { BUF_LVC1G07_DCK, INV_LVC1G04_DCK, NFET_DMN2053UW, R3K6_0P1_0402, R2K_0P1_0402, R1K_0P1_0402, R16K2_0P1_0402, LDO_GPIO_1V8, INV_LVC1G04, NFET_AO3400, C22U_0805, R1_0805, R1K8_0201, R33_0201, FB90_0402, LEVEL_TXU0104, I2C_TCA9517, DNP_C0402, TESTPOINT, RESET_TPS3808, RESET_TPS3808_G18, RESET_TPS3808_G33, R0_0402, R90K9_0P1_0402, R20K2_0P1_0402, R20K_0P1_0402, R10K_0P1_0402, PMIC_TPS65217D, LS_TPS22918, BUCK_TLV62569, BUF_LVC1G07, C2U2_0402, C4U7_0402, C1N_0402, R100K_0402, R10K_0402, R4K7_0402, R22K_0402, R20K_0402, R1K8_0402, R10K_0201, L2U2_1008 }

// ---- HDMI transmitter block (on-module IT66121FN, see hdmi/parts.py) ----
// IT66121FN QFN-64 9 x 9 mm, 0.5 mm pitch (ITE datasheet rev 0.99 fig. 17: b 0.18-0.30, L 0.30-0.50, EP 3.58/3.78/3.98).
// Lands 0.25 x 0.75 mm from 3.95 to 4.70 mm; exposed-pad land 3.78 x 2.49 mm offset 0.645 mm south (keeps 0.5 mm from
// the DDR VREF divider vias under the package; the package pad overlaps the land on three sides).
POWER_FP.IT66121FN = { pads: [{"pin": "pin1", "x": -4.325, "y": 3.75, "w": 0.75, "h": 0.25}, {"pin": "pin2", "x": -4.325, "y": 3.25, "w": 0.75, "h": 0.25}, {"pin": "pin3", "x": -4.325, "y": 2.75, "w": 0.75, "h": 0.25}, {"pin": "pin4", "x": -4.325, "y": 2.25, "w": 0.75, "h": 0.25}, {"pin": "pin5", "x": -4.325, "y": 1.75, "w": 0.75, "h": 0.25}, {"pin": "pin6", "x": -4.325, "y": 1.25, "w": 0.75, "h": 0.25}, {"pin": "pin7", "x": -4.325, "y": 0.75, "w": 0.75, "h": 0.25}, {"pin": "pin8", "x": -4.325, "y": 0.25, "w": 0.75, "h": 0.25}, {"pin": "pin9", "x": -4.325, "y": -0.25, "w": 0.75, "h": 0.25}, {"pin": "pin10", "x": -4.325, "y": -0.75, "w": 0.75, "h": 0.25}, {"pin": "pin11", "x": -4.325, "y": -1.25, "w": 0.75, "h": 0.25}, {"pin": "pin12", "x": -4.325, "y": -1.75, "w": 0.75, "h": 0.25}, {"pin": "pin13", "x": -4.325, "y": -2.25, "w": 0.75, "h": 0.25}, {"pin": "pin14", "x": -4.325, "y": -2.75, "w": 0.75, "h": 0.25}, {"pin": "pin15", "x": -4.325, "y": -3.25, "w": 0.75, "h": 0.25}, {"pin": "pin16", "x": -4.325, "y": -3.75, "w": 0.75, "h": 0.25}, {"pin": "pin17", "x": -3.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin18", "x": -3.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin19", "x": -2.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin20", "x": -2.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin21", "x": -1.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin22", "x": -1.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin23", "x": -0.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin24", "x": -0.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin25", "x": 0.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin26", "x": 0.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin27", "x": 1.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin28", "x": 1.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin29", "x": 2.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin30", "x": 2.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin31", "x": 3.25, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin32", "x": 3.75, "y": -4.325, "w": 0.25, "h": 0.75}, {"pin": "pin33", "x": 4.325, "y": -3.75, "w": 0.75, "h": 0.25}, {"pin": "pin34", "x": 4.325, "y": -3.25, "w": 0.75, "h": 0.25}, {"pin": "pin35", "x": 4.325, "y": -2.75, "w": 0.75, "h": 0.25}, {"pin": "pin36", "x": 4.325, "y": -2.25, "w": 0.75, "h": 0.25}, {"pin": "pin37", "x": 4.325, "y": -1.75, "w": 0.75, "h": 0.25}, {"pin": "pin38", "x": 4.325, "y": -1.25, "w": 0.75, "h": 0.25}, {"pin": "pin39", "x": 4.325, "y": -0.75, "w": 0.75, "h": 0.25}, {"pin": "pin40", "x": 4.325, "y": -0.25, "w": 0.75, "h": 0.25}, {"pin": "pin41", "x": 4.325, "y": 0.25, "w": 0.75, "h": 0.25}, {"pin": "pin42", "x": 4.325, "y": 0.75, "w": 0.75, "h": 0.25}, {"pin": "pin43", "x": 4.325, "y": 1.25, "w": 0.75, "h": 0.25}, {"pin": "pin44", "x": 4.325, "y": 1.75, "w": 0.75, "h": 0.25}, {"pin": "pin45", "x": 4.325, "y": 2.25, "w": 0.75, "h": 0.25}, {"pin": "pin46", "x": 4.325, "y": 2.75, "w": 0.75, "h": 0.25}, {"pin": "pin47", "x": 4.325, "y": 3.25, "w": 0.75, "h": 0.25}, {"pin": "pin48", "x": 4.325, "y": 3.75, "w": 0.75, "h": 0.25}, {"pin": "pin49", "x": 3.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin50", "x": 3.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin51", "x": 2.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin52", "x": 2.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin53", "x": 1.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin54", "x": 1.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin55", "x": 0.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin56", "x": 0.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin57", "x": -0.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin58", "x": -0.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin59", "x": -1.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin60", "x": -1.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin61", "x": -2.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin62", "x": -2.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin63", "x": -3.25, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin64", "x": -3.75, "y": 4.325, "w": 0.25, "h": 0.75}, {"pin": "pin65", "x": 0.0, "y": -0.645, "w": 3.78, "h": 2.49}], body: [9.1, 9.1] }
POWER_FP.LDO_TLV75512 = POWER_FP.BUCK_TLV62569
POWER_FP.ESD_PESD5V0S1UL = { pads: [{ pin: "pin1", x: -0.4328, y: 0, w: 0.5657, h: 0.54 }, { pin: "pin2", x: 0.4328, y: 0, w: 0.5657, h: 0.54 }], body: [1.05, 0.65] }
POWER_FP.R0201 = { pads: [{ pin: "pin1", x: -0.241554, y: 0, w: 0.3031, h: 0.324 }, { pin: "pin2", x: 0.241554, y: 0, w: 0.3031, h: 0.324 }], body: [0.63, 0.33] }
export const IT66121FN = ownChip("IT66121FN", "IT66121FN", "")
export const LDO_TLV75512 = ownChip("LDO_TLV75512", "TLV75512PDBVR", "C2877864")
export const ESD_PESD5V0S1UL = ownChip("ESD_PESD5V0S1UL", "PESD5V0S1UL,315", "C85402")
const r0201 = (value: string, mpn: string) => (props: any) => <resistor {...props} resistance={value} manufacturerPartNumber={mpn} footprint={<footprint>{POWER_FP.R0201.pads.map((p) => <smtpad key={p.pin} portHints={[p.pin]} pcbX={p.x} pcbY={p.y} width={p.w} height={p.h} shape="rect" />)}</footprint>} />
export const R5K6_0201 = r0201("5.6k", "RC0201FR-075K6L")
export const R4K7_0201 = r0201("4.7k", "RC0201FR-074K7L")
export const R27K_0201 = r0201("27k", "RC0201FR-0727KL")
POWER_INFO.IT66121FN = ["IT66121FN HDMI 1.3 transmitter (LCSC number to confirm; global sourcing)", "QFN-64 9x9", "", null]
POWER_INFO.LDO_TLV75512 = ["TLV75512PDBVR 1.2 V LDO", "SOT-23-5", "C2877864", null]
POWER_INFO.ESD_PESD5V0S1UL = ["PESD5V0S1UL,315 ESD diode", "SOD-882", "C85402", null]
POWER_INFO.R5K6_0201 = ["5.6k 1% (HDMI REXT; LCSC number to confirm)", "0201", "", "R0201"]
POWER_INFO.R4K7_0201 = ["4.7k 1% (LCSC number to confirm)", "0201", "", "R0201"]
POWER_INFO.R27K_0201 = ["27k 1% (HDMI CEC pull-up; LCSC number to confirm)", "0201", "", "R0201"]
Object.assign(POWER_COMP, { IT66121FN, LDO_TLV75512, ESD_PESD5V0S1UL, R5K6_0201, R4K7_0201, R27K_0201 })
