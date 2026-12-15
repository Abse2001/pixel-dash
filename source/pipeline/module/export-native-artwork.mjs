import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {convertCircuitJsonToGerberFiles} from 'circuit-json-to-gerber';
const [input,planPath,option,out]=process.argv.slice(2);const raw=readFileSync(input);const cj=JSON.parse(input.endsWith('.gz')?gunzipSync(raw):raw);const plan=JSON.parse(readFileSync(planPath));
// Manufacturing filter/order copied from supported module/export.ts, before library call.
const sources=new Set(cj.filter(e=>e.type==='source_component'&&e.name?.startsWith('TP_')).map(e=>e.source_component_id));
const anchors=new Set(cj.filter(e=>e.type==='pcb_component'&&sources.has(e.source_component_id)).map(e=>e.pcb_component_id));
const isDnp=p=>p.name==='R_GPIO_3V3'?option!=='3.3':p.name==='R_GPIO_1V8'?option!=='1.8':!!p.dnp;
const names=new Set(plan.parts.filter(p=>isDnp(p)||p.part==='DNP_C0402'||p.part==='TESTPOINT').map(p=>p.name));
const src=new Set(cj.filter(e=>e.type==='source_component'&&names.has(e.name)).map(e=>e.source_component_id));
const comps=new Set(cj.filter(e=>e.type==='pcb_component'&&src.has(e.source_component_id)).map(e=>e.pcb_component_id));
const manufacturing=cj.filter(e=>!(e.type==='pcb_smtpad'&&anchors.has(e.pcb_component_id))&&!(e.type==='pcb_solder_paste'&&comps.has(e.pcb_component_id)));
const area=e=>{const v=e.brep_shape?.outer_ring?.vertices??[];return Math.abs(v.reduce((a,p,i)=>{const q=v[(i+1)%v.length];return a+p.x*q.y-q.x*p.y},0))/2};
const rank=e=>e.type==='pcb_copper_pour'?1:['pcb_smtpad','pcb_trace','pcb_via','pcb_plated_hole','pcb_copper_text'].includes(e.type)?2:0;
manufacturing.sort((a,b)=>rank(a)-rank(b)||(rank(a)===1?area(b)-area(a):0));
const files=convertCircuitJsonToGerberFiles(manufacturing);mkdirSync(out,{recursive:true});for(const [name,content] of Object.entries(files))writeFileSync(out+'/'+name,content);console.log(JSON.stringify({input,option,sourceRows:cj.length,manufacturingRows:manufacturing.length,files:Object.keys(files)}));
