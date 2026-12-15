import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const [input,out,modulePath]=process.argv.slice(2);if(!modulePath)throw Error('Usage: node export-coupon.mjs INPUT OUT CONVERTER_DIST_INDEX_JS');
const {convertCircuitJsonToGerberFiles}=await import(pathToFileURL(modulePath).href);
const files=convertCircuitJsonToGerberFiles(JSON.parse(readFileSync(input)));mkdirSync(out,{recursive:true});for(const [name,content] of Object.entries(files))writeFileSync(out+'/'+name,content);console.log(JSON.stringify(Object.keys(files)));
