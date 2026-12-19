/* No framework or third-party network calls. Data is the only changing asset. */
'use strict';
const $ = (s) => document.querySelector(s);
const nativeExpected = '4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';
const colors = ['#087a7a','#dc8e56','#6d829c','#9a8799','#648c53'];
let dataset = null, selectedMetric = 'impedance', lastData = '';
function el(tag, cls, text) { const x = document.createElement(tag); if (cls) x.className = cls; if (text !== undefined) x.textContent = text; return x; }
function clear(node) { node.replaceChildren(); }
function short(h) { return h ? `${h.slice(0,9)}…${h.slice(-5)}` : 'Not recorded'; }
function safeUrl(raw) { if (typeof raw !== 'string') return null; try { const u = new URL(raw, location.href); return ['http:','https:'].includes(u.protocol) ? u.href : null; } catch { return null; } }
function number(value, digits=2) { return Number(value).toLocaleString('en-US', {maximumFractionDigits:digits,minimumFractionDigits:digits}); }
function assertData(data) {
  if (data.schemaVersion !== 1 || !data.board || !Array.isArray(data.runs) || !Array.isArray(data.downloads)) throw Error('Unsupported or incomplete result dataset.');
  if (data.board.nativeSha256 !== nativeExpected) throw Error('The result dataset identifies a different native board. Results were not displayed.');
  for (const run of data.runs) {
    if (!['pending','running','complete','stopped','failed'].includes(run.status)) throw Error(`Unknown status for ${run.id}.`);
    if (!['fresh','historical'].includes(run.evidenceClass)) throw Error(`Missing evidence class for ${run.id}.`);
    if (run.status === 'complete' && (!run.nativeSha256 || !run.source)) throw Error(`Completed run ${run.id} lacks a geometry hash or source receipt.`);
    if (run.nativeSha256 && run.nativeSha256 !== nativeExpected) throw Error(`Run ${run.id} is not bound to this native geometry.`);
    if (run.status === 'pending' && ((run.metrics || []).length || (run.plots || []).length)) throw Error(`Pending run ${run.id} contains numerical results.`);
    for (const plot of run.plots || []) for (const series of plot.series || []) for (const point of series.points || []) {
      if (point.length !== 2 || !point.every(Number.isFinite)) throw Error(`Invalid plot samples in ${run.id}.`);
    }
  }
  return data;
}
function svgNode(tag, attrs={}, text) { const n=document.createElementNS('http://www.w3.org/2000/svg',tag); for(const [k,v]of Object.entries(attrs))n.setAttribute(k,v);if(text!==undefined)n.textContent=text;return n; }
function baseChart(container, {title, minY, maxY, labels, yUnit='', zero=false, availableWidth}) {
  clear(container);const width=availableWidth||container.clientWidth,W=width<550?Math.max(260,width-20):900,H=270,left=W<550?36:53,right=W<550?12:28,top=23,bottom=37,pw=W-left-right,ph=H-top-bottom;
  const svg=svgNode('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':title,preserveAspectRatio:'xMidYMid meet'});
  svg.append(svgNode('title',{},title));const y=(v)=>top+(maxY-v)/(maxY-minY)*ph;
  for(let i=0;i<=4;i++){const v=minY+(maxY-minY)*i/4,py=y(v);svg.append(svgNode('line',{x1:left,y1:py,x2:W-right,y2:py,stroke:'#e7ece5','stroke-width':1}));svg.append(svgNode('text',{x:left-12,y:py+3,'text-anchor':'end'},String(Math.round(v*10)/10)));}
  svg.append(svgNode('text',{x:9,y:12,'font-size':9},yUnit));
  const x=(i)=>left+pw*(i+.5)/labels.length;
  labels.forEach((s,i)=>svg.append(svgNode('text',{x:x(i),y:H-12,'text-anchor':'middle'},s)));
  container.append(svg);container.setAttribute('aria-label',title);return {svg,x,y,W,H,left,right,top,pw,ph};
}
function legend(container, series) {clear(container);series.forEach((s,i)=>{const item=el('span');const dot=el('i');dot.style.background=s.color||colors[i%colors.length];item.append(dot,document.createTextNode(s.name));container.append(item);});}
function renderHistorical(data) {
  const run=data.runs.find(r=>r.id==='retained-quick-four-lane' && r.evidenceClass==='historical');
  if(!run || !Array.isArray(run.lanes) || run.status!=='complete') { $('#historical').hidden=true;return; }
  $('#historical').hidden=false;
  $('#historical-description').textContent=run.scope;
  const lanes=run.lanes;
  const series=selectedMetric==='impedance'?[{name:'10 µm grid',color:'#bacdbf'},{name:'5 µm grid',color:'#087a7a'}]:[{name:'Trace-only skew · Er 4.7',color:'#087a7a'}];
  $('#chart-title').textContent=selectedMetric==='impedance'?'Projected differential impedance':'Trace-only pair skew';
  const chart=baseChart($('#historical-chart'),{title:selectedMetric==='impedance'?'Retained 2D projected impedance at 10 and 5 micrometre grids by lane':'Retained trace-only skew in picoseconds by lane',minY:selectedMetric==='impedance'?80:0,maxY:selectedMetric==='impedance'?125:10,labels:lanes.map(l=>l.lane),yUnit:selectedMetric==='impedance'?'Ω':'ps'});
  if(selectedMetric==='impedance'){const yy=chart.y(100);chart.svg.append(svgNode('line',{x1:chart.left,y1:yy,x2:chart.W-chart.right,y2:yy,stroke:'#889c8f','stroke-dasharray':'5 5'}));chart.svg.append(svgNode('text',{x:chart.W-chart.right-2,y:yy-5,'text-anchor':'end','font-size':9},'100 Ω nominal reference'));}
  lanes.forEach((l,i)=>{
    const vals=selectedMetric==='impedance'?[l.nominalRepresentativeZdiff10umOhm,l.nominalRepresentativeZdiff5umOhm]:[l.traceOnlySkewPsAtEr4p7];
    vals.forEach((v,j)=>{if(!Number.isFinite(v))return;const compact=chart.W<550,bw=compact?10:22,xx=chart.x(i)+(vals.length===2?(j-.5)*(compact?15:33):0),yy=chart.y(v),base=chart.y(selectedMetric==='impedance'?80:0);const bar=svgNode('rect',{x:xx-bw/2,y:yy,width:bw,height:Math.max(0,base-yy),rx:compact?2:3,fill:series[j].color});bar.append(svgNode('title',{},`${l.lane}: ${number(v)} ${selectedMetric==='impedance'?'Ω':'ps'} · ${series[j].name}`));chart.svg.append(bar);if(!compact||vals.length===1)chart.svg.append(svgNode('text',{x:xx,y:yy-9,'text-anchor':'middle',style:'fill:#526f61;font-size:10px'},number(v,selectedMetric==='impedance'?1:2)));});
  });
  legend($('#chart-legend'),series);
  $('#chart-note').textContent=selectedMetric==='impedance'?'Two discretizations of representative slices. The grid shift is visible; these are not full-channel impedance traces.':'Skew uses trace length and nominal Er 4.7 only. Via, package and chip timing are outside this metric.';
  clear($('#lane-grid'));
  lanes.forEach((l,i)=>{const card=el('article','lane'),title=el('div','lane-name',l.lane),layer=el('span','',l.layer);title.style.color=colors[i];title.append(layer);const value=el('div','lane-data',number(selectedMetric==='impedance'?l.nominalRepresentativeZdiff5umOhm:l.traceOnlySkewPsAtEr4p7,2));value.append(el('small','',selectedMetric==='impedance'?' Ω · 5 µm':' ps · trace only'));const meta=el('div','lane-bottom');meta.append(el('span','',`${number(l.PTraceMm,2)} / ${number(l.NTraceMm,2)} mm`),el('span','',`${l.viasPerLeg.join(' / ')} vias`));card.append(title,value,meta);$('#lane-grid').append(card);});
  const box=$('#historical-limits');clear(box);box.append(el('strong','','MODEL LIMITS'));const ul=el('ul');for(const s of run.limits)ul.append(el('li','',s));box.append(ul);
}
function genericPlot(container,plot) {
  const series=(plot.series||[]).filter(s=>s.points?.length);if(!series.length)return;
  const xs=series.flatMap(s=>s.points.map(p=>p[0])),ys=series.flatMap(s=>s.points.map(p=>p[1]));let lo=Math.min(...ys),hi=Math.max(...ys);const margin=(hi-lo||1)*.1;lo-=margin;hi+=margin;
  const xmin=Math.min(...xs),xmax=Math.max(...xs),card=el('div','run-plot');card.append(el('h3','',plot.title));const node=el('div','chart');card.append(node);
  const c=baseChart(node,{title:`${plot.title}. ${plot.xLabel}; ${plot.yLabel}`,minY:lo,maxY:hi,labels:[],yUnit:plot.yLabel,availableWidth:$('#fresh-runs').clientWidth-90});
  const x=(v)=>c.left+(v-xmin)/(xmax-xmin||1)*c.pw;
  for(let i=0;i<=4;i++){const v=xmin+(xmax-xmin)*i/4;c.svg.append(svgNode('text',{x:x(v),y:c.H-12,'text-anchor':'middle'},number(v,2)));}
  series.forEach((s,i)=>{const line=svgNode('polyline',{points:s.points.map(p=>`${x(p[0])},${c.y(p[1])}`).join(' '),fill:'none',stroke:colors[i%colors.length],'stroke-width':2});line.append(svgNode('title',{},s.name));c.svg.append(line);});
  const name=el('p','small-copy',plot.xLabel),leg=el('div','legend');legend(leg,series);card.append(name,leg);container.append(card);
}
function renderFresh(data) {
  const runs=data.runs.filter(r=>r.evidenceClass==='fresh'),done=runs.filter(r=>r.status==='complete').length;
  $('#fresh-count').textContent=done?`${done} OF ${runs.length} COMPLETED`:'NO NEW NUMERICAL RESULTS';
  const node=$('#fresh-runs');clear(node);
  if(!runs.length)runs.push({title:'New runs have not been supplied',status:'pending',scope:'This page will update when revision-bound numerical results and receipts arrive.'});
  runs.forEach(run=>{
    if(run.status==='pending'){const card=el('article','empty-run'),symbol=el('div','empty-symbol'),arrow=svgNode('svg',{viewBox:'0 0 20 20',width:18,height:18,'aria-hidden':true});arrow.append(svgNode('path',{d:'M5 15 15 5M5 5h10v10',stroke:'currentColor','stroke-width':1.1,fill:'none'}));symbol.append(arrow);card.append(symbol);const copy=el('div');copy.append(el('h3','',run.title),el('p','',run.scope));card.append(copy,el('span','tag pending','PENDING · NO NUMBERS'));node.append(card);return;}
    const card=el('article','run-card'),head=el('div','run-card-head');head.append(el('h3','',run.title),el('span',`tag ${run.status}`,run.status==='complete'?'COMPLETED · MODEL SCOPE':run.status.toUpperCase()));card.append(head,el('p','',run.scope),el('div','hash-line',`Native ${run.nativeSha256||'not yet bound'}${run.revision?' · source '+run.revision:''}`));
    const metrics=el('div','run-metrics');for(const m of run.metrics||[]){const item=el('div','run-metric');item.append(el('strong','',`${typeof m.value==='number'?number(m.value,m.digits??2):m.value} ${m.unit||''}`),el('small','',m.label));metrics.append(item);}if(metrics.childNodes.length)card.append(metrics);
    const plots=el('div','run-plots');for(const plot of run.plots||[])genericPlot(plots,plot);if(plots.childNodes.length)card.append(plots);
    const limits=el('ul','run-limits');for(const s of run.limits||[])limits.append(el('li','',s));if(limits.childNodes.length)card.append(limits);
    if(run.source){const href=safeUrl(run.source);if(href){const a=el('a','text-link','Open run receipt');a.href=href;card.append(a);}}node.append(card);
  });
}
function renderSummary(data){
  const historic=data.runs.find(r=>r.id==='retained-quick-four-lane'),fresh=data.runs.filter(r=>r.evidenceClass==='fresh'&&r.status==='complete').length;
  const items=[['Fresh completed runs',fresh,'','New runs only; retained results excluded',!fresh],['Retained lane screens',historic?.lanes?.length||0,'lanes','Earlier quick regression · same native',false],['Maximum trace-only skew',historic?.lanes?number(Math.max(...historic.lanes.map(l=>l.traceOnlySkewPsAtEr4p7)),2):'—','ps','Retained estimate · not mounted timing',false],['Physical qualification','Unmeasured','','No hardware pass recorded',true]];
  clear($('#summary'));for(const [label,value,unit,note,pending]of items){const card=el('article',`stat ${pending?'pending-stat':''}`);card.append(el('div','stat-name',label));const n=el('div','stat-value',String(value));if(unit)n.append(el('span','stat-unit',unit));if(value==='Unmeasured')n.style.fontSize='21px';card.append(n,el('div','stat-note',note));$('#summary').append(card);}
}
function renderEvidence(data){
  clear($('#downloads'));for(const f of data.downloads){const href=safeUrl(f.url);if(!href)continue;const a=el('a','download');a.href=href;a.setAttribute('download','');const copy=el('div');copy.append(el('strong','',f.label),el('small','',`${f.bytes?number(f.bytes/1024,1)+' KiB · ':''}SHA-256 ${short(f.sha256)}`));a.append(copy,el('span','','↓'));if(f.sha256)a.title=`SHA-256 ${f.sha256}`;$('#downloads').append(a);}
  const p=$('#provenance');clear(p);for(const [name,value,code]of [['Architecture',data.board.architecture],['Native SHA-256',data.board.nativeSha256,true],['Evidence source',data.board.sourceRevision||'Not recorded',true],['Dataset refreshed',data.updatedAt||'Not recorded'],['Reference design',data.reference?.note||'No external design results imported']]){const row=el('div'),dd=el('dd');row.append(el('dt','',name));dd.append(el(code?'code':'span','',value));row.append(dd);p.append(row);}
}
function render(data){
  dataset=data;$('#native-short').textContent=short(data.board.nativeSha256);$('#copy-hash').title=data.board.nativeSha256;
  const pub=data.board.publication;$('#publication-label').textContent=pub?.label||'Publication status not supplied';const href=safeUrl(pub?.url);$('#board-link').hidden=!href;if(href)$('#board-link').href=href;
  renderSummary(data);renderFresh(data);renderHistorical(data);renderEvidence(data);
}
async function refresh(){
  $('#refresh').disabled=true;try{const r=await fetch(`data/results.json?refresh=${Date.now()}`,{cache:'no-store'});if(!r.ok)throw Error(`Result data unavailable (${r.status}).`);const raw=await r.text();const data=assertData(JSON.parse(raw));if(raw!==lastData){render(data);lastData=raw;}$('#data-error').hidden=true;$('#refresh-state').textContent='Evidence loaded · 30 s refresh';}catch(e){$('#data-error').textContent=`${e.message} ${dataset?'The last verified dataset remains visible.':'No results have been inferred.'}`;$('#data-error').hidden=false;$('#refresh-state').textContent='Data update unavailable';}finally{$('#refresh').disabled=false;}
}
$('#refresh').addEventListener('click',refresh);
$('#copy-hash').addEventListener('click',async()=>{if(!dataset)return;try{await navigator.clipboard.writeText(dataset.board.nativeSha256);$('#copy-hash').setAttribute('aria-label','Copied native SHA-256');}catch{$('#copy-hash').setAttribute('aria-label',`Native SHA-256 ${dataset.board.nativeSha256}`);}});
document.querySelectorAll('[data-metric]').forEach(button=>button.addEventListener('click',()=>{selectedMetric=button.dataset.metric;document.querySelectorAll('[data-metric]').forEach(b=>{b.classList.toggle('active',b===button);b.setAttribute('aria-pressed',b===button?'true':'false');});if(dataset)renderHistorical(dataset);}));
const observer=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting){document.querySelectorAll('.nav-link').forEach(a=>a.classList.toggle('selected',a.hash===`#${entry.target.id}`));}},{rootMargin:'-10% 0px -60% 0px'});document.querySelectorAll('main>section[id]').forEach(section=>observer.observe(section));
refresh();setInterval(refresh,30000);
let resizeFrame;addEventListener('resize',()=>{cancelAnimationFrame(resizeFrame);resizeFrame=requestAnimationFrame(()=>{if(dataset){renderHistorical(dataset);renderFresh(dataset);}});});
