import {mkdirSync,readFileSync,writeFileSync,copyFileSync,renameSync}from'node:fs';import{join}from'node:path';import{createHash}from'node:crypto';import manifest from'./publish-manifest.json';
const R=import.meta.dir,H=(b:Uint8Array)=>createHash('sha256').update(b).digest('hex');mkdirSync(join(R,'checked-output/index'),{recursive:true});mkdirSync(join(R,'checked-output/order'),{recursive:true});
for(const e of Object.values(manifest.transport))for(const n of e.chunks)copyFileSync(join(R,n),join(R,'dist',n));
for(const[n,e]of Object.entries(manifest.artifactFiles)){const p=join(R,'dist/order',n),b=readFileSync(p);if(H(b)!==e.sha256)throw Error('Checked download changed');renameSync(p,join(R,'checked-output/order',n));}
renameSync(join(R,'dist/index/circuit.json'),join(R,'checked-output/index/circuit.json'));
const script=readFileSync(join(R,'checked-downloads.js'),'utf8');let html=readFileSync(join(R,'site-template.html'),'utf8');html=html.replace('</body>','<script src="./checked-downloads.js"></script></body>');writeFileSync(join(R,'dist/index.html'),html);writeFileSync(join(R,'dist/checked-downloads.js'),script);writeFileSync(join(R,'dist/downloads.json'),JSON.stringify(manifest,null,2)+'\n');
// The complete native remains available losslessly; do not advertise a missing conventional JSON artifact.
writeFileSync(join(R,'dist/index.js'),'export const publicationManifest = '+JSON.stringify(manifest)+';\n');writeFileSync(join(R,'dist/index.cjs'),'module.exports = '+JSON.stringify({publicationManifest:manifest})+';\n');
console.log('Static checked-download build ready; original artifact bytes verified before transport.');
