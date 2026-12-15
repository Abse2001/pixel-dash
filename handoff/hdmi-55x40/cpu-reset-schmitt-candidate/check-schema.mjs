import {isDeepStrictEqual} from 'node:util';import fs from 'node:fs';import crypto from 'node:crypto';import {pathToFileURL} from 'node:url';
const [file,...paths]=process.argv.slice(2), rows=JSON.parse(fs.readFileSync(file)),out=[];
if(rows.length!==1||rows[0].name!=='U_CPU_COLD')throw Error('Expected exactly one reviewedsource');
for(const path of paths){const m=await import(pathToFileURL(path).href);for(const row of rows){const p=m.any_circuit_element.safeParse(row);if(!p.success)throw Error(JSON.stringify(p.error));if(!isDeepStrictEqual(p.data,row))throw Error('Schema changed source record');}out.push({sha256:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),checked:rows.length,sourceFieldsRetained:true});}
console.log(JSON.stringify({inputSha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'),reports:out,nativeAdopted:false,manufacturingHold:true},null,2));
