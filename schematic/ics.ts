// Pin names, schematic sides and supply pins of the module's chips (by part type, as in imports/power-parts.tsx).
// Names follow the manufacturers' pin tables; the PMIC keeps its pin numbers (its nets name every function).
export type IcDef = {
  labels: Record<string, string> // pinN -> name
  right?: string[]
  top?: string[]
  bottom?: string[] // pins not listed on another side are drawn on the left
  supply?: string[] // supply inputs (requiresPower)
  ground?: string[] // ground pins (requiresGround)
  noConnect?: string[] // pins with no internal connection
  noSupplyPins?: boolean // a part without supply pins (a transistor)
  schWidth?: number
}
const pins = (names: string[]) => Object.fromEntries(names.map((n, i) => [`pin${i + 1}`, n]))
const p = (...ns: number[]) => ns.map((n) => `pin${n}`)

// TI TLV62569DBV: 1 EN, 2 GND, 3 SW, 4 VIN, 5 FB
const TLV62569: IcDef = { labels: pins(["EN", "GND", "SW", "VIN", "FB"]), right: p(3, 5), top: p(4), bottom: p(2), supply: p(4), ground: p(2) }
// TI SN74LVC1G07 / SN74LVC1G04 (DBV and DCK): 1 NC, 2 A, 3 GND, 4 Y, 5 VCC
const LVC1G: IcDef = { labels: pins(["NC", "A", "GND", "Y", "VCC"]), right: p(4), top: p(5), bottom: p(3), supply: p(5), ground: p(3), noConnect: p(1) }
// TI TPS3808 (DBV): 1 RESET, 2 GND, 3 MR, 4 CT, 5 SENSE, 6 VDD
const TPS3808: IcDef = { labels: pins(["RESET", "GND", "MR", "CT", "SENSE", "VDD"]), right: p(1), top: p(6), bottom: p(2), supply: p(6), ground: p(2), schWidth: 1.4 }
// TPS65217D (RSL, 48 pins and the thermal pad 49): supplies and inputs left, outputs right, ground below, unused on top
const PMIC: IcDef = {
  labels: Object.fromEntries(Array.from({ length: 49 }, (_, i) => [`pin${i + 1}`, `pin${i + 1}`])),
  right: p(1, 3, 19, 20, 23, 24, 26, 29, 31, 40, 43, 45, 46, 47, 48),
  bottom: p(30, 41, 49),
  top: p(11, 14, 15, 16, 17, 25, 33, 34, 35, 36, 37, 38, 44),
  supply: p(2, 7, 8, 10, 12, 21, 22, 32, 39, 42),
  ground: p(30, 41, 49),
}

export const ICS: Record<string, IcDef> = {
  PMIC_TPS65217D: PMIC,
  // TI TPS22918 (DBV): 1 VIN, 2 GND, 3 ON, 4 CT, 5 QOD, 6 VOUT
  LS_TPS22918: { labels: pins(["VIN", "GND", "ON", "CT", "QOD", "VOUT"]), right: p(6, 5), bottom: p(2), supply: p(1), ground: p(2) },
  BUCK_TLV62569: TLV62569,
  BUF_LVC1G07: LVC1G,
  BUF_LVC1G07_DCK: LVC1G,
  INV_LVC1G04_DCK: LVC1G,
  RESET_TPS3808: TPS3808,
  RESET_TPS3808_G18: TPS3808,
  RESET_TPS3808_G33: TPS3808,
  // TI TXU0104 (PW-14): 1 VCCA, 2-5 A1-A4, 6 NC, 7 GND, 8 OE, 9 NC, 10-13 B4-B1, 14 VCCB
  LEVEL_TXU0104: {
    labels: pins(["VCCA", "A1", "A2", "A3", "A4", "NC1", "GND", "OE", "NC2", "B4", "B3", "B2", "B1", "VCCB"]),
    right: p(13, 12, 11, 10), top: p(1, 14), bottom: p(7, 6, 9), supply: p(1, 14), ground: p(7), noConnect: p(6, 9),
  },
  // TI TCA9517 (D-8): 1 VCCA, 2 SCLA, 3 SDAA, 4 GND, 5 EN, 6 SDAB, 7 SCLB, 8 VCCB
  I2C_TCA9517: { labels: pins(["VCCA", "SCLA", "SDAA", "GND", "EN", "SDAB", "SCLB", "VCCB"]), right: p(7, 6), top: p(1, 8), bottom: p(4), supply: p(1, 8), ground: p(4) },
  // TI TLV75518P (DRV): 1 OUT, 2 NC, 3 GND, 4 EN, 5 NC, 6 IN, 7 thermal pad (ground)
  LDO_GPIO_1V8: { labels: pins(["OUT", "NC1", "GND", "EN", "NC2", "IN", "PAD"]), right: p(1, 2, 5), bottom: p(3, 7), supply: p(6), ground: p(3, 7), noConnect: p(2, 5) },
  // Diodes DMN2053UW (SOT-323): 1 gate, 2 source, 3 drain
  NFET_DMN2053UW: { labels: pins(["G", "S", "D"]), top: p(3), bottom: p(2), noSupplyPins: true },
}
