/** Exact supplier-qualified assembly export. Does not alter the routed native. */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {populatePartOrientationMetadata,convertCircuitJsonToPickAndPlaceRows} from 'circuit-json-to-pnp-csv';
const [inputPath,contractPath,outDir]=process.argv.slice(2);if(!inputPath||!contractPath||!outDir)throw Error('Usage: node export-supplier-placement.mjs <qualified-input.json> <contract.json> <output-directory>');
const H=b=>crypto.createHash('sha256').update(b).digest('hex');
const inputBytes=fs.readFileSync(inputPath),input=JSON.parse(inputBytes),contract=JSON.parse(fs.readFileSync(contractPath));
assert.equal(H(inputBytes),contract.qualifiedInputSha256);assert.equal(contract.nativeSha256,'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6');
const require=createRequire(import.meta.url);const modulePath=require.resolve('circuit-json-to-pnp-csv');const packageInfo=JSON.parse(fs.readFileSync(path.resolve(path.dirname(modulePath),'../package.json')));
assert.equal(packageInfo.version,'0.0.23');assert.equal(H(fs.readFileSync(modulePath)),contract.pnpPublishedModuleSha256);
// One explicit manufacturer-backed nonpolar exception; never invent an unavailable supplier frame.
const exceptions=contract.manufacturerNonpolarExceptions;assert.equal(exceptions.length,1);const ex=exceptions[0];assert.equal(ex.ref,'R_CM4_3V3_FB2');assert.equal(ex.exactMpn,'ARG02BTC3601');assert.equal(ex.supplierCode,'C5137158');assert.equal(ex.nonpolar180Equivalent,true);assert.equal(ex.nativePadCaptureChecked,true);
const exSource=input.find(x=>x.type==='source_component'&&x.name===ex.ref);assert.equal(exSource.manufacturer_part_number,ex.exactMpn);assert.deepEqual(exSource.supplier_part_numbers.jlcpcb,[ex.supplierCode]);
const strictInput=input.filter(x=>x.source_component_id!==exSource.source_component_id);const exceptionInput=input.filter(x=>x.source_component_id===exSource.source_component_id);assert.equal(exceptionInput.length,2);
const before=JSON.stringify(input);const prepared=await populatePartOrientationMetadata(strictInput,{supplier:'jlcpcb',partsEngineDisabled:true});assert.equal(JSON.stringify(input),before);
const warnings=[];const strictRows=convertCircuitJsonToPickAndPlaceRows(prepared,{supplier:'jlcpcb',requireSupplierRotation:true,onRotationWarning:w=>warnings.push(w)});assert.equal(strictRows.length,264);assert.equal(warnings.length,0);
const passiveRows=convertCircuitJsonToPickAndPlaceRows(exceptionInput);assert.equal(passiveRows.length,1);assert.equal(passiveRows[0].rotation,ex.originalAxisRotationDeg);
const placementOrder=new Map(input.filter(x=>x.type==='pcb_component').map((x,i)=>[x.source_component_id,i]));const sourcesByName=new Map(input.filter(x=>x.type==='source_component').map(x=>[x.name,x.source_component_id]));const rows=[...strictRows,...passiveRows].sort((a,b)=>placementOrder.get(sourcesByName.get(a.designator))-placementOrder.get(sourcesByName.get(b.designator)));assert.equal(rows.length,265);assert.equal(new Set(rows.map(x=>x.designator)).size,265);
const expected=new Map(contract.placements.map(x=>[x.ref,x]));assert.equal(expected.size,265);
for(const row of rows){const e=expected.get(row.designator);assert(e,`Unexpected ${row.designator}`);assert.equal(row.layer,e.side);assert(Math.abs(row.mid_x-e.x)<1e-8&&Math.abs(row.mid_y-e.y)<1e-8,`Origin changed ${row.designator}`);const delta=((row.rotation-e.supplierAngleDeg)%360+360)%360;assert(delta<1e-5||360-delta<1e-5||(e.nonpolar180Equivalent&&Math.abs(delta-180)<1e-5),`Wrong qualified rotation ${row.designator}`);}
// Preserve already checked coordinates at8 decimals; use official rows rather than its3-decimal CSV formatter.
const csv='Designator,Mid X,Mid Y,Layer,Rotation\n'+rows.map(r=>`${r.designator},${r.mid_x.toFixed(8)},${r.mid_y.toFixed(8)},${r.layer==='top'?'Top':'Bottom'},${r.rotation}`).join('\n')+'\n';fs.mkdirSync(outDir,{recursive:true});fs.writeFileSync(path.join(outDir,'CPL.csv'),csv);
// Actual selected board controls: strict option must reject unresolved fields, and independent angle contract must reject plausible wrong rotations.
const tests=[];const target=input.find(x=>x.type==='pcb_component'&&input.some(s=>s.type==='source_component'&&s.source_component_id===x.source_component_id&&s.name==='U_CPU_WARM'));assert(target);
for(const field of ['pin1_location','supplier_pin1_location_map']){const bad=structuredClone(strictInput);delete bad.find(x=>x.pcb_component_id===target.pcb_component_id)[field];assert.throws(()=>convertCircuitJsonToPickAndPlaceRows(bad,{supplier:'jlcpcb',requireSupplierRotation:true}));tests.push({mutation:`delete actual U_CPU_WARM ${field}`,rejected:true});}
const bad=structuredClone(strictInput);bad.find(x=>x.pcb_component_id===target.pcb_component_id).supplier_pin1_location_map.jlcpcb=target.pin1_location;
const badRow=convertCircuitJsonToPickAndPlaceRows(bad,{supplier:'jlcpcb',requireSupplierRotation:true}).find(x=>x.designator==='U_CPU_WARM');assert.notEqual(badRow.rotation,expected.get('U_CPU_WARM').supplierAngleDeg);tests.push({mutation:'replace actual CPU_WARM supplier frame with authored frame',rejectedByIndependentAngleContract:true});
const receipt={passed:true,nativeSha256:contract.nativeSha256,qualifiedInputSha256:H(inputBytes),pnpPackage:'circuit-json-to-pnp-csv',pnpVersion:packageInfo.version,pnpModuleSha256:H(fs.readFileSync(modulePath)),helperExecuted:true,partsEngineDisabled:true,supplier:'jlcpcb',requireSupplierRotation:true,strictSupplierPlacements:264,explicitManufacturerNonpolarExceptions:1,warnings:0,placements:rows.length,allPositionsAndSidesChecked:true,allAnglesCheckedAgainstNumberedPadContract:true,outputCplSha256:H(Buffer.from(csv)),nativeGeometryModified:false,machinePreviewObserved:false,negativeControls:tests};fs.writeFileSync(path.join(outDir,'strict-export-receipt.json'),JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify(receipt,null,2));
