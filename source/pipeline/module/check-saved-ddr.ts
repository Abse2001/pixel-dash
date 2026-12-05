// Revalidate retained copper with the repository's locally restored solver, without solving or moving traces.
// SOLVER_ROOT=/workspace/cm4-local-solver bun check-saved-ddr.ts
const root=process.env.SOLVER_ROOT
if(!root)throw Error("Set SOLVER_ROOT to the locally restored repository solver")
const {validateRouting}=await import(root+"/scripts/negotiated/validate-routing")
const saved=await Bun.file(import.meta.dir+"/ddr/ddr-cpu-ram.routed.json").json()
// The published fixture retains its historical four-layer metadata, but names inner3 on the six-layer module.
// Normalize only the in-memory layer count to the actual board; all routed coordinates, widths and vias stay exact.
const physicalLayers=["top","inner1","inner2","inner3","inner4","bottom"]
const routed={...saved,layerCount:6,traces:saved.traces.map((t:any)=>({...t,route:t.route.map((q:any)=>q.route_type==="via"?{...q,layers:physicalLayers}:q)}))}
const input={...routed,traces:routed.traces.filter((t:any)=>!t.pcb_trace_id.startsWith("ddr_lane_"))}
const verdict=validateRouting({input,routed,newTraces:routed.traces.filter((t:any)=>t.pcb_trace_id.startsWith("ddr_lane_")),planeNets:{},spacing:{withinBus:3,toOtherDdr:4,pairToOthers:4,relaxedLengthMm:31.75}})
const report={kind:"retained-output revalidation",layerCountNormalization:{saved:saved.layerCount,actual:6,physicalViaLayers:"full six-layer through barrels, as exported by build.tsx"},...verdict}
await Bun.write(import.meta.dir+"/dist/ddr-validation.json",JSON.stringify(report,null,2)+"\n")
console.log(JSON.stringify(report,null,2));process.exitCode=verdict.pass?0:1
