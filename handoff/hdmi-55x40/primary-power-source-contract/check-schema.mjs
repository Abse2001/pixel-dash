import fs from 'node:fs';import crypto from 'node:crypto';import {pathToFileURL} from 'node:url';
const [input,...modules]=process.argv.slice(2);if(modules.length!==2)throw Error('Two actual schema implementations required');
const bytes=fs.readFileSync(input),rows=JSON.parse(bytes),reports=[];
const expected=['546bb1db00b059ad9245990414e6403c47a0f9d9f9aa88ec30e5dc0094a48716','4319678c899a0165ebdf9b374310426c7c13b590f3977c68a5b76e125522b1b1'];
for(let i=0;i<modules.length;i++){
 const path=modules[i],hash=crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex');if(hash!==expected[i])throw Error('Unreviewed schema implementation');const m=await import(pathToFileURL(path).href),fail=[];
 for(const r of rows){const q=m.any_circuit_element.safeParse(r);if(!q.success){const direct=m[r.type]?.safeParse(r);fail.push({id:r[r.type+'_id'],issues:(direct?.success===false?direct.error.issues:q.error.issues).map(x=>({code:x.code,path:x.path,message:x.message})).slice(0,10)});continue;}
  for(const k of Object.keys(r))if(JSON.stringify(q.data[k])!==JSON.stringify(r[k]))fail.push({id:r[r.type+'_id'],field:k,reason:'strippedOrChanged'});
 }
 const sample=structuredClone(rows.find(x=>x.type==='source_net'));delete sample.member_source_group_ids;const negative=m.any_circuit_element.safeParse(sample);if(negative.success)throw Error('Missing required source_net membership accepted');
 reports.push({schemaModuleSha256:hash,records:rows.length,failures:fail,passed:fail.length===0,actualMissingRequiredMembershipNegativeRejected:true});
}
console.log(JSON.stringify({inputSha256:crypto.createHash('sha256').update(bytes).digest('hex'),reports,manufacturingApproval:false},null,2));process.exitCode=reports.every(x=>x.passed)?0:1;
