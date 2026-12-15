// Electrical-only changes to the original I/O bank copper; DDR geometry stays frozen.
import { padsOf } from "./layout-parts"
import { disc, seg } from "./geom"
export function patchGpio({plan,routes,B,place,addVia,viaOK,innerLinks,additions}: any) {
  const fixed = (name: string) => name === "U_PMIC" || name === "C_PMIC_LS2" || name === "R_PU_RUN_PG" || name === "C_N15" || name === "C_X_3V3_3"
  const fixedBall = new Set(["U1.H14","U1.J14","U1.R15","U1.N15"])
  const bank2 = new Set(["U1.P10","U1.P11"])
  for(const [ball,net] of Object.entries(plan.ballNet)) if(net === "VDD_3V3") plan.ballNet[ball] = bank2.has(ball) ? "PMIC_LDO2" : fixedBall.has(ball) ? "VDD_3V3" : "GPIO_IO"
  const newNames = new Set(additions.map((v: any)=>v.name))
  const changes: any[] = []
  for(const p of plan.parts) {
    const original = !p.name.startsWith("TP_") && !additions.some((v: any)=>v.name.startsWith("V_"+p.name+"_"))
    for(const [pin,net] of Object.entries(p.nets)) if(net === "VDD_3V3" && original && !fixed(p.name)) {
      p.nets[pin] = (p.name === "C_P10" || p.name === "C_P11") ? "PMIC_LDO2" : "GPIO_IO"
    }
    if(p.name.startsWith("R_SYSBOOT")) p.part="R1K8_0201"
    if(p.name === "R_PU_SD_PWR_ON") p.part="R1K8_0402"
  }
  // Translator A supplies and CPU warm-reset buffer run at the selected voltage.
  for(const name of ["U_CARRIER_LEVEL","U_CARRIER_I2C","C_TX_A","C_I2C_A"]) {
    plan.parts.find((p:any)=>p.name===name).nets.pin1="GPIO_IO"
    plan.vias.find((v:any)=>v.name===`V_${name}_pin1`).net="GPIO_IO"
  }
  plan.parts.find((p:any)=>p.name==="R_PU_SD_PWR_ON").nets.pin2="GPIO_IO"
  for(const v of plan.vias) if(v.net === "VDD_3V3") {
    let net = "VDD_3V3"
    if(v.name.startsWith("P_U1_")) { const b="U1."+v.name.slice(5);net=plan.ballNet[b] }
    else {
      for(const p of plan.parts) for(const q of padsOf(p)) if(p.nets[q.pin] && Math.hypot(q.x-v.x,q.y-v.y)<.65 && p.nets[q.pin]!=="VDD_3V3" && p.nets[q.pin]!=="GND") {
        // Explicit reference names take precedence over proximity to another component.
        if(v.name.startsWith("V_"+p.name+"_") || ["C_P10","C_P11","C_L14","C_P7"].includes(p.name) && v.name === "P_U1_"+p.name.slice(2)) net=p.nets[q.pin]
      }
    }
    if(net !== v.net) { changes.push({...v,oldNet:v.net,newNet:net});v.net=net }
  }
  // C_N15 uses the existing N15 ball via. All other fixed USB/SD supply balls stay unchanged.
  for(const p of plan.parts) for(const [pin,net] of Object.entries(p.nets)) if(net==="GPIO_IO") {
    for(const v of plan.vias) if(v.name.startsWith("V_"+p.name+"_") && Math.hypot(padsOf(p).find(q=>q.pin===pin)!.x-v.x,padsOf(p).find(q=>q.pin===pin)!.y-v.y)<1.5 && v.net==="VDD_3V3") {changes.push({...v,oldNet:v.net,newNet:net});v.net=net}
  }
  // Existing point-to-point power traces inherit the net of their source pad.
  for(const g of [...plan.paths,...plan.links]) if(g.net === "VDD_3V3") {
    const ref=String(g.from||"").split(".")[0], pin=String(g.from||"").split(".")[1],p=plan.parts.find((p: any)=>p.name===ref)
    if(p?.nets[pin]) g.net=p.nets[pin]
  }
  // A separate LDO avoids overloading the PMIC's shared 1.8 V rail and starts after VDDS.
  const ldo=place("U_GPIO_1V8","LDO_GPIO_1V8",{x:-56,y:.2},{pin1:"GPIO_1V8",pin3:"GND",pin4:"VDD_3V3",pin5:"GND",pin6:"VDD_3V3",pin7:"GND"},7)
  place("C_GPIO_LDO_IN","C10U_0603",{x:ldo.x+2.5,y:ldo.y},{pin1:"VDD_3V3",pin2:"GND"},5)
  place("C_GPIO_LDO_OUT","C4U7_0402",{x:ldo.x-2,y:ldo.y},{pin1:"GPIO_1V8",pin2:"GND"},4)
  const r3=place("R_GPIO_3V3","R0_0402",{x:ldo.x+3,y:ldo.y+1.5},{pin1:"VDD_3V3",pin2:"GPIO_IO"},5)
  const r1=place("R_GPIO_1V8","R0_0402",{x:r3.x+2,y:r3.y},{pin1:"GPIO_1V8",pin2:"GPIO_IO"},4)
  r1.dnp=true
  place("C_BANK2_BULK","C10U_0603",{x:-60,y:.2},{pin1:"PMIC_LDO2",pin2:"GND"},7)
  const cold=place("U_CPU_COLD","BUF_LVC1G07",{x:-50,y:2.2},{pin2:"RUN_PG",pin3:"GND",pin4:"CPU_PORZ",pin5:"GPIO_IO"},8)
  place("C_CPU_COLD","C100N_0402",{x:cold.x,y:cold.y+2},{pin1:"GPIO_IO",pin2:"GND"},4)
  place("R_CPU_PORZ","R10K_0402",{x:-49.8,y:4.3},{pin1:"CPU_PORZ",pin2:"GPIO_IO"},4)
  const warm=place("U_CPU_WARM","BUF_LVC1G07_DCK",{x:-41.5,y:25.5},{pin2:"NEXTRST",pin3:"GND",pin4:"NEXTRST_MR",pin5:"GPIO_IO"},8)
  place("C_CPU_WARM","C100N_0402",{x:warm.x,y:warm.y+2},{pin1:"GPIO_IO",pin2:"GND"},4)
  place("R_WARM_RAW","R10K_0402",{x:warm.x-2,y:warm.y+2},{pin1:"NEXTRST",pin2:"GPIO_IO"},4)
  const delayed=plan.parts.find((p:any)=>p.name==="U_EXTRST")
  place("R_WARM_MR","R10K_0402",{x:delayed.x,y:delayed.y-2.5},{pin1:"NEXTRST_MR",pin2:"CM4_3V3"},4)
  plan.parts.find((p: any)=>p.name==="U_EXTRST").nets.pin3="NEXTRST_MR"
  plan.vias.find((v: any)=>v.name==="V_U_EXTRST_pin3").net="NEXTRST_MR"
  innerLinks.find((g: any)=>g.net==="NEXTRST").to="V_U_CPU_WARM_pin2"
  // Divide the CPU reset input from the original carrier reset copper, entirely east of the lock.
  const rr=routes.nets.RUN_PG, first=rr.segs[0], cut=5, a=first.pts[cut], b=first.pts[cut+4]
  const cpuName="TP_CPU_PORZ",carrierName="TP_CARRIER_PORZ"
  plan.parts.push({name:cpuName,part:"TESTPOINT",x:a.x,y:a.y,rot:0,layer:"top",nets:{pin1:"CPU_PORZ"}}, {name:carrierName,part:"TESTPOINT",x:b.x,y:b.y,rot:0,layer:"top",nets:{pin1:"RUN_PG"}})
  routes.nets.CPU_PORZ={ball:"B15",conn:cpuName,pin:"pin1",internal:true,segs:[{layer:"top",pts:first.pts.slice(0,cut+1)}],vias:[]}
  rr.segs[0]={layer:"top",pts:first.pts.slice(cut+4)};rr.ball=null;rr.startPad=carrierName+".pin1"
  plan.ballNet["U1.B15"]="CPU_PORZ"
  for(const it of B.items) if(it.net==="RUN_PG" && it.kind==="trace" && it.layers[0]==="top" && it.pts.every((p: any)=>p.x>-43 && p.y>20.7 && p.y<21.6)) it.layers=[]
  for(const it of B.items) if(it.ref === "U1.B15") it.net="CPU_PORZ"
  for(const [net,pts] of [["CPU_PORZ",routes.nets.CPU_PORZ.segs[0].pts],["RUN_PG",rr.segs[0].pts]] as any) for(let i=1;i<pts.length;i++) B.add({...seg(pts[i-1],pts[i],.1),layers:["top"],net,kind:"trace"})
  // Reuse the original cold-reset ball via; isolate only its old RUN_PG plane connection.
  const escape=plan.vias.find((v:any)=>v.name==="P_U1_B15")
  if(!escape)throw Error("Missing original CPU cold-reset via")
  changes.push({...escape,oldNet:escape.net,newNet:"CPU_PORZ"});escape.net="CPU_PORZ"
  for(const it of B.items) if(it.kind==="via"&&Math.hypot(it.pts[0].x-escape.x,it.pts[0].y-escape.y)<1e-6)it.net="CPU_PORZ"
  innerLinks.push({net:"CPU_PORZ",fromPoint:escape,to:"V_U_CPU_COLD_pin4",branch:true})
  const off=place("U_CARRIER_DISCHARGE","INV_LVC1G04_DCK",{x:-31.8,y:28},{pin2:"CM4_EN1V8",pin3:"GND",pin4:"CM4_DUMP_GATE",pin5:"CM4_3V3"},8)
  place("C_CARRIER_DISCHARGE","C100N_0402",{x:off.x,y:off.y+2},{pin1:"CM4_3V3",pin2:"GND"},4)
  const dump=place("R_CARRIER_DUMP","R1_0805",{x:-31.8,y:35.3},{pin1:"CM4_1V8",pin2:"CM4_DUMP_DRAIN"},10)
  const fet=plan.parts.find((p:any)=>p.name==="Q_CARRIER_DISCHARGE") ?? place("Q_CARRIER_DISCHARGE","NFET_DMN2053UW",{x:-35,y:24.8},{pin1:"CM4_DUMP_GATE",pin2:"GND",pin3:"CM4_DUMP_DRAIN"},10)
  place("R_DUMP_GATE","R100K_0402",{x:-32,y:4},{pin1:"CM4_DUMP_GATE",pin2:"GND"},15)
  // Normalize I/O names only. The plane editor will partition supply copper east of the frozen area.
  return {changes,defaultVoltage:3.3,selectedBanks:[1,3,5,6],fixedBank2:"PMIC_LDO2",fixedBank4:"VDD_3V3"}
}
