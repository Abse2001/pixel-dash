// Read-only metadata derivation using the installed, actual circuit-json helpers.
const fs=require('fs'),path=require('path'),zlib=require('zlib'),crypto=require('crypto');
const {createRequire}=require('module');const ROOT=process.env.HDMI_REPO_ROOT||path.resolve(__dirname,'../../../../../..');const req=createRequire(path.join(ROOT,'source/pipeline/module/placement/package.json'));
const {analyzePcbPin1Location}=req('@tscircuit/circuit-json-util');
const {getRotationBetweenPcbPin1Locations}=req('circuit-json');
const P=process.env.HDMI_METADATA_OUTPUT||__dirname,H=path.join(ROOT,'handoff/hdmi-55x40'),S=path.join(H,'prototype-order/evidence/import-audit/supplier');fs.mkdirSync(P,{recursive:true});
const sha=b=>crypto.createHash('sha256').update(b).digest('hex'),read=f=>JSON.parse(fs.readFileSync(f));
const raw=zlib.gunzipSync(fs.readFileSync(process.argv[2]));if(sha(raw)!=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6')throw Error('native digest');
const cj=JSON.parse(raw),src=new Map(cj.filter(x=>x.type==='source_component').map(x=>[x.source_component_id,x])),sp=new Map(cj.filter(x=>x.type==='source_port').map(x=>[x.source_port_id,x])),pp=new Map(cj.filter(x=>x.type==='pcb_port').map(x=>[x.pcb_port_id,x]));
const Papa=req('papaparse');const bom=Papa.parse(fs.readFileSync(H+'/prototype-order/single-board/BOM.csv','utf8'),{header:true,skipEmptyLines:true}).data;
const chosen=new Map();for(const x of bom)for(const ref of x.Designator.split(','))chosen.set(ref.trim(),x);
const orig=Papa.parse(fs.readFileSync(H+'/prototype-order/evidence/import-audit/reference-native-input/CPL.csv','utf8'),{header:true,skipEmptyLines:true}).data,old=new Map(orig.map(x=>[x.Designator,x]));
const full=read(H+'/prototype-order/evidence/import-audit/rotation/numbered-fit-details.json'),expected=new Map(read(H+'/prototype-order/evidence/import-audit/rotation/candidate-reference-changes.json').map(x=>[x.ref,x.candidateEasyEDAReferenceDeg]));
const fits=new Map(full.map(x=>[x.ref,x]));const deg=x=>((x%360)+360)%360,delta=(x,y)=>((x-y+180)%360+360)%360-180;
const toLocal=(p,c)=>{const x=p.x-c.center.x,y=p.y-c.center.y,t=-c.rotation*Math.PI/180,a=x*Math.cos(t)-y*Math.sin(t),b=x*Math.sin(t)+y*Math.cos(t);return{x:c.layer==='bottom'?-a:a,y:b}};
function nativePads(c,ref){
 const out=[];for(const x of cj){if(x.type!=='pcb_smtpad'||x.pcb_component_id!==c.pcb_component_id||!x.pcb_port_id)continue;const q=pp.get(x.pcb_port_id),s=sp.get(q.source_port_id),xy=toLocal(x,c);let hints;
 if(ref==='U1'||ref==='U_DDR')hints=s.name==='A1'?['1','A1']:s.name==='A2'?['2','A2']:[s.name];
 else if(ref==='J1'||ref==='J2'){const n=s.pin_number;hints=['pin'+(n%2?101-(n+1)/2:n/2)];}
else hints=['pin'+s.pin_number];out.push({type:'pcb_smtpad',...xy,port_hints:hints,sourceLabel:s.name,sourcePinNumber:s.pin_number,nativePadId:x.pcb_smtpad_id});}return out;
}
function supplierPads(code,ref){
 const x=read(S+'/raw/'+code+'.json'),pkg=x.result?.packageDetail;if(!pkg)return null;const ds=typeof pkg.dataStr==='string'?JSON.parse(pkg.dataStr):pkg.dataStr,h=ds.head;const all=[];
 for(const s of ds.shape){if(!s.startsWith('PAD~'))continue;const v=s.split('~'),label=v[8];let hints;
 if(ref==='J1'||ref==='J2'){
  const n=Number(label);if(!(n>=1&&n<=100))continue;
  // Use supplier perimeter auxiliary labels on both frames; do not change functional CM4 numbering.
  hints=['pin'+n];
 }else if(ref==='U1'||ref==='U_DDR')hints=label==='A1'?['1','A1']:label==='A2'?['2','A2']:[label];
 else hints=['pin'+label];all.push({type:'pcb_smtpad',x:(Number(v[2])-Number(h.x))*.254,y:-(Number(v[3])-Number(h.y))*.254,port_hints:hints,supplierLabel:label});}
 return{pkg,pads:all,rawSha256:sha(fs.readFileSync(S+'/raw/'+code+'.json'))};
}
const rows=[],contracts=[],errors=[];
for(const c of cj){if(c.type!=='pcb_component')continue;const source=src.get(c.source_component_id),ref=source?.name;if(!chosen.has(ref))continue;
 const b=chosen.get(ref),code=b['LCSC Part #'],np=nativePads(c,ref),a=analyzePcbPin1Location(np),sup=supplierPads(code,ref),rawSupplierFrame=sup?analyzePcbPin1Location(sup.pads):null,sl=rawSupplierFrame,adj=a&&sl?getRotationBetweenPcbPin1Locations(sl,a):null;
 if(!sup&&code==='C5137158'&&(a!=='topside_left'||np.length!==2||c.rotation!==90))throw Error('ARG manufacturer axis exception changed');
 const output=adj===null?null:deg(c.rotation+adj),want=expected.get(ref)??deg(c.rotation),nonpolar=/^(R_|C_|L_|FB_)/.test(ref)&&np.length===2;
 const equivalent=output===null?false:Math.abs(delta(output,want))<1e-6||(nonpolar&&Math.abs(Math.abs(delta(output,want))-180)<1e-6);
 const type=ref==='J1'||ref==='J2'?'explicit-custom-CM4-to-supplier-perimeter-auxiliary-frame':!sup?'explicit-manufacturer-ARG02-nonpolar-axis-adapter; exact supplier CAD remains unavailable':ref==='U1'||ref==='U_DDR'?'A1/A2 auxiliary geometry frame; functional source numbers unchanged':'full-number verified native and selected-supplier frames';
 const contract={reference:ref,pcbComponentId:c.pcb_component_id,selectedMpn:b.Comment,supplierCode:code,side:c.layer,authoredRotationDeg:c.rotation,existingAuthoredMetadata:c.pin1_location??null,verifiedAuthoredFrame:a,verifiedSupplierFrame:rawSupplierFrame,effectiveSupplierFrame:sl,authoredPin1Location:a,supplierPin1Location:sl,expectedStrictAngle:output,rotationAdjustmentDeg:adj,helperExpectedRotationDeg:output,fullNumberExpectedRotationDeg:want,expectedEquivalent:equivalent,twoTerminalNonpolar180Equivalence:nonpolar,metadataKind:type,authoredPadCount:np.length,supplierPadCount:sup?.pads.length??0,supplierRawSha256:sup?.rawSha256??null,supplierPackageUuid:sup?.pkg.uuid??null,fullNumberProofReference:fits.has(ref)?'numbered-fit-details.json#'+ref:null,bottomFrameRecovery:c.layer==='bottom'?'Mx * R(-nativeRotation) * (worldPad-center); explicit known native imported TOP frame':'R(-nativeRotation) * (worldPad-center)',functionalSourcePortNumbersMutated:false,manufacturerPhysicalMarkOrMachineZeroInferred:false};
 if(sup&&(!a||!sl||adj===null||!equivalent))errors.push({ref,a,sl,adj,output,want,type});
 if(ref==='J1'||ref==='J2')contract.requiredAdapter='Auxiliary reference labels use supplier perimeter1..100 on BOTH native and supplier geometry: native2k-1 -> supplier101-k; native2k -> supplierk. This is an explicit full-number adapter, not a claim native logical pin1 is supplier pin1. Four mechanical lands excluded from both analyzers.';
 if(!sup){contract.explicitExceptionPolicy={kind:'manufacturer-nonpolar-axis-reference',supplierCadUnavailable:true,manufacturer:'Viking',mpn:'ARG02BTC3601',primaryPdfSha256:'c5ec899e27455ff2f547e953c3f63eb7102a58c188dcad1895a68c2b6b76288b',primaryPdfPages:[2],bodyMm:{L:1,W:.5,T:.3},referenceDefinition:'Declared two equivalent end terminals on manufacturer long-axis X; auxiliary1left/2right; topside_left. Actual JLC library zero is NOT claimed.',allowedEquivalence:'0 or180deg only; no90degree equivalence',noSupplierMetadataMapIsProvided:true,exportPolicy:'Export this one row outside supplier-adjustment mode, checking current90degree long axis and exact two-terminal nonpolar geometry; strict supplier mode must reject it.'};}
 contracts.push(contract);rows.push({ref,side:c.layer,existing_authored:c.pin1_location??'',verified_authored:a??'',verified_supplier:sl??'',raw_rotation:c.rotation,helper_adjustment:adj??'',helper_rotation:output??'',full_number_expected:want,match_or_nonpolar_equivalence:equivalent,kind:type});
}
if(contracts.length!==265)throw Error('population count');
fs.writeFileSync(P+'/orientation-metadata-contract.json',JSON.stringify({nativeSha256:sha(raw),derivationHelper:'Installed actual analyzePcbPin1Location + getRotationBetweenPcbPin1Locations',contracts,errors},null,2)+'\n');
fs.writeFileSync(P+'/all265-metadata-expected-angles.csv',Papa.unparse(rows)+'\n');
const metadata=contracts.filter(x=>x.verifiedAuthoredFrame&&x.effectiveSupplierFrame&&x.expectedEquivalent).map(x=>({reference:x.reference,pcb_component_id:x.pcbComponentId,pin1_location:x.verifiedAuthoredFrame,supplier_pin1_location_map:{jlcpcb:x.effectiveSupplierFrame},requiresCustomHeaderAdapter:x.metadataKind.startsWith('explicit-custom')}));
fs.writeFileSync(P+'/manufacturer-nonpolar-exception.json',JSON.stringify({nativeSha256:sha(raw),exception:contracts.find(x=>x.reference==='R_CM4_3V3_FB2')},null,2)+'\n');
fs.writeFileSync(P+'/placements-contract.json',JSON.stringify({nativeSha256:sha(raw),placements:contracts.map(x=>({ref:x.reference,side:x.side,x:Number(old.get(x.reference)['Mid X']),y:Number(old.get(x.reference)['Mid Y']),supplierAngleDeg:x.fullNumberExpectedRotationDeg,expectedStrictAngle:x.helperExpectedRotationDeg,nonpolar180Equivalent:x.twoTerminalNonpolar180Equivalence,authoredPin1Location:x.authoredPin1Location,supplierPin1Location:x.supplierPin1Location,explicitExceptionPolicy:x.explicitExceptionPolicy??null,metadataKind:x.metadataKind}))},null,2)+'\n');
fs.writeFileSync(P+'/verified-metadata-overlay.json',JSON.stringify({scope:'264 supplier metadata entries only; no geometry/native rotations. Headers use supplier-perimeter auxiliary numbering on both frames; ARG02 has NO supplier map and is exported separately via explicit manufacturer nonpolar axis contract.',components:metadata},null,2)+'\n');
fs.writeFileSync(P+'/summary.json',JSON.stringify({nativeSha256:sha(raw),contracts:contracts.length,completeMetadataEntries:metadata.length,supplierCadUnavailableWithExplicitException:contracts.filter(x=>!x.supplierPackageUuid).map(x=>({ref:x.reference,policy:x.explicitExceptionPolicy})),unresolvedMetadata:contracts.filter(x=>!x.effectiveSupplierFrame).map(x=>x.reference),unexpectedErrors:errors,existingMetadataChanged:contracts.filter(x=>x.existingAuthoredMetadata!==x.verifiedAuthoredFrame).map(x=>({ref:x.reference,old:x.existingAuthoredMetadata,new:x.verifiedAuthoredFrame})),all264AvailableSupplierHelperAnglesAgreeOrNonpolarEquivalent:errors.length===0},null,2)+'\n');
console.log(JSON.stringify({contracts:contracts.length,completeMetadataEntries:metadata.length,unexpectedErrors:errors,unresolvedMetadata:contracts.filter(x=>!x.effectiveSupplierFrame).map(x=>x.reference),supplierCadUnavailableWithDeclaredException:contracts.filter(x=>!x.supplierPackageUuid).map(x=>x.reference)},null,2));
