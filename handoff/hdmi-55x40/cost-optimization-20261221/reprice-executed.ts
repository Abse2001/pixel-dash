import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
const engineRoot=process.env.HDMI_QUOTE_ENGINE_ROOT??'/workspace/hdmi-product-proposal/new-cli/quote-package/package';
const {estimateJlcpcbQuote}=await import(engineRoot+'/lib/estimate-jlcpcb-quote.ts');
const {getBilledQuantity}=await import(engineRoot+'/lib/estimate/estimate-parts-cost.ts');
const root=import.meta.dir,out=root+'/replayed';mkdirSync(out,{recursive:true});const totals=[];
for(const n of [2,10,50,100]){
 const prior=JSON.parse(readFileSync(root+`/estimates/baseline-${n}.json`,'utf8'));
 const options={quantity:prior.order.quantity,assembledQuantity:n,assembly:'standard' as const,surfaceFinish:'enig' as const,carrier:'ups' as const};
 const replay=estimateJlcpcbQuote({features:prior.features,bom:prior.bom,options});
 if(replay.grandTotal!==prior.grandTotal)throw Error(`Replay mismatch ${n}: ${replay.grandTotal} vs ${prior.grandTotal}`);
 writeFileSync(out+`/baseline-${n}.json`,JSON.stringify(replay,null,2));
 const bom=structuredClone(prior.bom),audit=[];
 for(const line of bom){
  const code=line.part.lcsc,d=JSON.parse(readFileSync(root+'/current-parts/'+code+'.json','utf8'));
  const p=d.matches.findLast((x:any)=>'initialPrice'in x&&'resolvedPriceTiers'in x);if(!p)throw Error('No exact product '+code);
  const expected=line.part.mfr;
  // Only known spelling/ordering-suffix differences, no new device identity.
  const aliases:any={C2861750:['TLV75533PDRV','TLV75533PDRVR'],C2868686:['TLV75518PDRV','TLV75518PDRVR'],C107002:['CC0402JRNPO9BN270','CC0402JRNPO9BN270']};
  if(p.componentModelEn!==expected&&!(aliases[code]?.includes(expected)&&aliases[code]?.includes(p.componentModelEn)))throw Error('MPN mismatch '+code+' '+expected+' '+p.componentModelEn);
  const oldPrice=line.part.unitPrice,oldTiers=line.part.priceTiers;
  if(code!=='C544571'){
   line.part.unitPrice=p.initialPrice;
   line.part.priceTiers=[{fromQuantity:1,unitPrice:p.initialPrice},...p.resolvedPriceTiers.filter(Boolean).map((t:any)=>({fromQuantity:t.startNumber,unitPrice:t.productPrice}))];
  }
  line.part.stock=p.canPresaleNumber;
  audit.push({code,expectedMPN:expected,sourceMPN:p.componentModelEn,perBoard:line.quantity,used:n*line.quantity,billed:getBilledQuantity(line.part,n*line.quantity),available:p.canPresaleNumber,stockSufficient:p.canPresaleNumber>=getBilledQuantity(line.part,n*line.quantity),priceSource:code==='C544571'?'Retained external DigiKey planning supplement; NOT available JLC stock':'Fresh direct JLC public tiers',checkedUTC:d.checkedUTC,source:d.source});
 }
 const q=estimateJlcpcbQuote({features:prior.features,bom,options,warnings:['Same exact released BOM and geometry; public direct-JLC price refresh only. PMIC external planning supplement retained, sourcing and stock gaps unresolved. Not a checkout quote.']});
 writeFileSync(out+`/current-${n}.json`,JSON.stringify(q,null,2));writeFileSync(out+`/stock-${n}.json`,JSON.stringify(audit,null,2));
 const parts=(x:any)=>x.summary.rows.find((a:any)=>a.key==='parts').total;
 totals.push({assembled:n,bare:prior.order.quantity,baselineParts:parts(prior),refreshedParts:parts(q),partsSaving:Math.round((parts(prior)-parts(q))*100)/100,baselineLanded:prior.grandTotal,refreshedLanded:q.grandTotal,landedSaving:Math.round((prior.grandTotal-q.grandTotal)*100)/100,stockGaps:audit.filter(x=>!x.stockSufficient)});
}
writeFileSync(out+'/cost-comparison.json',JSON.stringify(totals,null,2));console.log(JSON.stringify(totals));
