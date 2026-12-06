// Local wrapper only; imports the repository's unchanged grid solver and heap.
import{readFileSync,writeFileSync,readdirSync,existsSync}from'node:fs'
import{gunzipSync}from'node:zlib'
import{GridVisibilitySearch}from'/workspace/cm4-local-solver/lib/grid-visibility'
import{GridHeap}from'/workspace/cm4-local-solver/lib/grid-heap'
import{VectorScene,fixedCopper}from'/workspace/cm4-local-solver/lib/vector-scene'
import{simplify}from'/workspace/cm4-local-solver/lib/geometry'
const D=process.env.HDMI_SUPPORT_OUTPUT??'/workspace/cm4-hdmi-preserved/hdmi-support-routes-v2',acceptedPath=D+'/accepted.json',accepted:any[]=existsSync(acceptedPath)?JSON.parse(readFileSync(acceptedPath,'utf8')):[];
for(const f of readdirSync(D).filter(f=>f.endsWith('-input.json.gz'))){
 const q=JSON.parse(gunzipSync(readFileSync(D+'/'+f)).toString()),c=q.connections[0];if(accepted.some(t=>t.pcb_trace_id==='NEW_HDMI_SUPPORT_'+c.name))continue;q.traces.push(...accepted);const s=new GridVisibilitySearch(new VectorScene(q,c,q.widthMm,fixedCopper(q)),c.pointsToConnect[0],c.pointsToConnect[1],[],0,undefined,{step:q.gridStep,bounds:q.bounds,allTerminalAttachments:true,starts:q.starts,ends:q.ends}),g=s.getRoutingAccess(),N=g.cellCount; if(N!==q.gridNx*q.gridNy)throw Error('mask mismatch');const free=new Uint8Array(N);for(const i of q.freeCells)free[i]=1;
 const end=new Map(g.ends.map(a=>[a.id,a.path.toReversed()])),root=new Map(),cost=new Float64Array(N).fill(Infinity),parent=new Int32Array(N).fill(-1),heap=new GridHeap(N),start=performance.now();
 for(const a of g.starts){if(!free[a.id]||g.isBlocked(a.id))continue;cost[a.id]=0;root.set(a.id,a.path);heap.push(a.id,0,0)}
 let goal=-1,expanded=0;
 while(heap.length&&performance.now()-start<30000){heap.pop();const cell=heap.id,best=heap.g;if(best!==cost[cell])continue;if(end.has(cell)){goal=cell;break}expanded++;const x=cell%g.nx,y=Math.floor(cell/g.nx);for(const m of g.neighbors){if(x+m.dx<0||x+m.dx>=g.nx||y+m.dy<0||y+m.dy>=q.gridNy)continue;const v=cell+m.offset;if(!free[v]||g.isBlocked(v)||!g.hardEdgeIsClear(cell,m))continue;const nc=best+m.cost;if(nc<cost[v]){cost[v]=nc;parent[v]=cell;heap.push(v,nc,nc)}}}
 let trace=null;if(goal>=0){const ids=[];for(let i=goal;i>=0;i=parent[i])ids.push(i);ids.reverse();const ps=[...root.get(ids[0]),...ids.slice(1).map(i=>g.point(i)),...end.get(goal).slice(1)];trace={type:'pcb_trace',pcb_trace_id:'NEW_HDMI_SUPPORT_'+c.name,connection_name:c.source_trace_id,source_trace_id:c.source_trace_id,route:simplify(ps).map(p=>({...p,route_type:'wire',layer:q.sameLayer,width:q.widthMm}))};writeFileSync(D+'/'+c.name+'-trace.json',JSON.stringify(trace));accepted.push(trace);writeFileSync(acceptedPath,JSON.stringify(accepted))}
 const r={net:c.source_trace_id,solved:!!trace,layer:q.sameLayer,widthMm:q.widthMm,newVias:0,expanded,elapsedMs:Math.round(performance.now()-start),scope:'Local geometry candidate only. Current, native and mutual clearance checks mandatory.'};writeFileSync(D+'/'+c.name+'-report.json',JSON.stringify(r));console.log(JSON.stringify(r));s.cancel();
}
