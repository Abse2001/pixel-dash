import {createHash} from 'node:crypto'
import {gunzipSync,inflateRawSync} from 'node:zlib'
import {mkdirSync,readFileSync,writeFileSync,existsSync,linkSync} from 'node:fs'
import {join} from 'node:path'
import manifest from './publish-manifest.json'
const root=import.meta.dir,H=(b:Uint8Array)=>createHash('sha256').update(b).digest('hex')
mkdirSync(join(root,'dist/index'),{recursive:true});mkdirSync(join(root,'dist/order'),{recursive:true})
for(const [kind,entry] of Object.entries(manifest.transport)){
 const chunks=await Promise.all(entry.chunks.map(n=>Bun.file(join(root,n)).json()));const data=gunzipSync(Buffer.from(chunks.join(''),'base64'));if(H(data)!==entry.sha256||data.length!==entry.bytes)throw Error(kind+' transport checksum mismatch')
 if(kind==='layout'){await Bun.write(join(root,'index.circuit.json'),data);const target=join(root,'dist/index/circuit.json');if(!existsSync(target))linkSync(join(root,'index.circuit.json'),target);if(H(readFileSync(target))!==entry.sha256)throw Error('Linked native artifact mismatch')}
 else{
  const name='MS7210-CM4-55x40-512MB-prototype-order.zip';await Bun.write(join(root,'dist/order',name),data)
  // Read only the known, hash-bound files in our checked ZIP. Do not regenerate CAM/BOM/CPL.
  let end=data.length-22;while(end>=0&&data.readUInt32LE(end)!==0x06054b50)end--;if(end<0)throw Error('ZIP directory missing');let pos=data.readUInt32LE(end+16),count=data.readUInt16LE(end+10)
  for(let i=0;i<count;i++){
   if(data.readUInt32LE(pos)!==0x02014b50)throw Error('Bad central directory');const method=data.readUInt16LE(pos+10),size=data.readUInt32LE(pos+20),nl=data.readUInt16LE(pos+28),el=data.readUInt16LE(pos+30),cl=data.readUInt16LE(pos+32),lo=data.readUInt32LE(pos+42),fn=data.subarray(pos+46,pos+46+nl).toString();pos+=46+nl+el+cl
   if(!['MS7210-CM4-55x40-gerbers.zip','BOM.csv','CPL.csv','ORDER-FILES-SHA256.json','README.txt'].includes(fn))continue
   if(data.readUInt32LE(lo)!==0x04034b50)throw Error('Bad ZIP local record');const offset=lo+30+data.readUInt16LE(lo+26)+data.readUInt16LE(lo+28),compressed=data.subarray(offset,offset+size),plain=method===8?inflateRawSync(compressed):method===0?compressed:null;if(!plain)throw Error('Unsupported ZIP method')
   const expected=manifest.artifactFiles[fn];if(expected&&(H(plain)!==expected.sha256||plain.length!==expected.bytes))throw Error(fn+' artifact mismatch');await Bun.write(join(root,'dist/order',fn),plain)
  }
 }
}
for(const [fn,e]of Object.entries(manifest.artifactFiles)){const bytes=readFileSync(join(root,'dist/order',fn));if(H(bytes)!==e.sha256)throw Error('Final artifact mismatch '+fn)}
await Bun.write(join(root,'dist/order/publication-manifest.json'),JSON.stringify(manifest,null,2)+'\n')
for(const side of ['top','bottom'])if(existsSync(join(root,'preview-'+side+'.json'))){const p=await Bun.file(join(root,'preview-'+side+'.json')).json();const b=Buffer.from(p.base64,'base64');if(H(b)!==p.sha256)throw Error('Preview hash');await Bun.write(join(root,'dist/preview-'+side+'.png'),b);if(side==='top')await Bun.write(join(root,'dist/index/pcb.svg'),'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1048" viewBox="0 0 1440 1048"><image width="1440" height="1048" href="data:image/png;base64,'+p.base64+'"/></svg>')}
await Bun.write(join(root,'dist/index.html'),readFileSync(join(root,'site-template.html')))
await Bun.write(join(root,'dist/index.js'),'import circuitJson from "./index/circuit.json" with {type:"json"}; export default circuitJson;\n')
await Bun.write(join(root,'dist/index.cjs'),'module.exports = require("./index/circuit.json");\n')
console.log(JSON.stringify({passed:true,version:manifest.version,layoutSha256:manifest.publicationCircuitSha256,originalNativeSha256:manifest.originalNativeSha256,checkedDownloadFiles:manifest.artifactFiles,geometryUnchanged:true},null,2))
