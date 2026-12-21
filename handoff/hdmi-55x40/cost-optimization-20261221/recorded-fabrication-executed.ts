// Supplements missing 1.0 mm price-table coverage with recorded JLC UI inputs.
// The upstream 0.0.7 freight model, all part identities and geometry stay intact.
import { plugin } from 'bun';
import { readFileSync,writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const root=import.meta.dir;
const engineRoot=process.env.HDMI_QUOTE_ENGINE_ROOT??'/workspace/hdmi-product-proposal/new-cli/quote-package/package';
const ui=JSON.parse(readFileSync(root+'/recorded-fabrication-prices.json','utf8'));
const prices=Object.fromEntries(ui.quantities.map((x:any)=>[String(x.bare_pcb??x.bare_pcb_minimum),x]));
const helper=`
const recordedPrices=${JSON.stringify(prices)};
const recordedFor=(order:any)=>{const f=order.features;if(f.material!=='fr4'||f.thicknessMm!==1||f.numLayers!==6||f.widthMm!==55||f.heightMm!==40)return null;const row=recordedPrices[String(order.quantity)];if(!row)throw Error('No recorded 1mm fabrication price for quantity');if(order.surfaceFinish&&order.surfaceFinish!=='enig')throw Error('Recorded input requires ENIG');return row;};
const recordedNote='Recorded live JLCPCB 1.0mm six-layer 55x40 unit plus temporary 70x71 handling quote, before checkout/review. Explicit supplemental fabrication input.';
`;
const receipts:any[]=[];
plugin({name:'disclosed-recorded-fabrication-input',setup(build){build.onLoad({filter:/estimate-(bare-pcb|additional-fees)\.ts$/},args=>{
 if(!args.path.startsWith(engineRoot+'/lib/estimate/'))return undefined;
 const original=readFileSync(args.path,'utf8');let contents=original;
 if(args.path.endsWith('/estimate-bare-pcb.ts')){
 const anchor='  const { features } = order\n  const lineItems: QuoteLineItem[] = []';
 if(contents.split(anchor).length!==2)throw Error('Bare PCB source anchor mismatch');
 contents=helper+contents.replace(anchor,`
 const recorded=recordedFor(order);
 if(recorded){const lineItems=Object.entries(recorded.pcb_charges_usd).filter(([k])=>!['min_via','kelvin_test'].includes(k)).map(([key,cost])=>createQuoteLineItem({category:'fabrication',key:'recorded_'+key,label:'JLC recorded '+key,cost:cost as number,confidence:'quoted',note:recordedNote}));const boardCost=Object.entries(recorded.pcb_charges_usd).filter(([k])=>['engineering','special_offer','board'].includes(k)).reduce((sum,[,v])=>sum+(v as number),0);return {lineItems,warnings:[recordedNote],boardCost};}
 `+anchor);
 }else{
 contents=helper+contents.replace('export const estimateAdditionalFees = (','const originalEstimateAdditionalFees = (')+`
 export const estimateAdditionalFees=(board:ReviewedBoard)=>{const row=recordedFor(board);if(!row)return originalEstimateAdditionalFees(board);return {additionalFees:['min_via','kelvin_test'].map(key=>createAdditionalFee({key:'recorded_'+key,label:'JLC recorded '+key,cost:row.pcb_charges_usd[key],confidence:'quoted',reason:recordedNote,howToAvoid:'Retain required original fabrication process; no design changes proposed.'})),warnings:[...getReviewWarnings(board),recordedNote]};};
 `;
 }
 receipts.push({path:args.path,upstream_sha256:createHash('sha256').update(original).digest('hex'),loaded_sha256:createHash('sha256').update(contents).digest('hex')});
 writeFileSync(root+'/replayed-fabrication-input-receipt.json',JSON.stringify(receipts,null,2));
 return {loader:'ts',contents};
 });}});
