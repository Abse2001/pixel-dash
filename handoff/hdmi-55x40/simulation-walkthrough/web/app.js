'use strict';
(() => {
  const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
  const names={strong_light:'strong / light',typ:'typical',weak_heavy:'weak / heavy'}, corners=['strong_light','typ','weak_heavy'], lanes=['TX0','TX1','TX2','CLK'];
  let evidence,selected='TX2',corner=2,metric='height',zoom=1,offset={x:0,y:0},board,playing=false,frame=0,lastDraw=0,lastCorner=0,eyeVisible=true;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fmt=(v,n=1)=>Number(v).toLocaleString('en-US',{maximumFractionDigits:n,minimumFractionDigits:n});
  const fail=err=>{$('#load-error').hidden=false;console.error('Evidence presentation could not load:',err.message);};
  function infoButtons(){
    $$('[data-info]').forEach(b=>{b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls',b.dataset.info);b.addEventListener('click',()=>{const p=document.getElementById(b.dataset.info),open=p.hidden;p.hidden=!open;b.setAttribute('aria-expanded',String(open));});});
  }
  infoButtons();
  function getCase(){return evidence.cases.find(c=>c.lane===selected&&c.corner===corners[corner]);}
  function sized(canvas){const r=canvas.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);if(canvas.width!==Math.round(r.width*d)||canvas.height!==Math.round(r.height*d)){canvas.width=Math.round(r.width*d);canvas.height=Math.round(r.height*d);}const ctx=canvas.getContext('2d');ctx.setTransform(d,0,0,d,0,0);return {ctx,w:r.width,h:r.height};}
  function path(ctx,xs,ys,X,Y){ctx.beginPath();for(let i=0;i<xs.length;i++){const x=X(xs[i]),y=Y(ys[i]);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);}ctx.stroke();}
  function eyeDraw(now=0){
    if(!evidence)return;const c=getCase(),{ctx,w,h}=sized($('#eye-canvas'));if(w<1||h<1)return;
    const m={l:w<400?43:53,r:18,t:35,b:43},pw=w-m.l-m.r,ph=h-m.t-m.b,X=x=>m.l+(x+1)/2*pw,Y=y=>m.t+(.5-y/1600)*ph;
    ctx.fillStyle='#101324';ctx.fillRect(0,0,w,h);ctx.font=`${w<400?10:12}px Inter,system-ui,sans-serif`;ctx.lineWidth=1;ctx.strokeStyle='#20243a';ctx.fillStyle='#8d95b1';ctx.textAlign='right';ctx.textBaseline='middle';
    for(let y=-600;y<=600;y+=200){ctx.beginPath();ctx.moveTo(m.l,Y(y));ctx.lineTo(w-m.r,Y(y));ctx.stroke();ctx.fillText(String(y),m.l-7,Y(y));}
    ctx.textAlign='center';for(const x of [-1,-.5,0,.5,1]){ctx.beginPath();ctx.moveTo(X(x),m.t);ctx.lineTo(X(x),h-m.b);ctx.stroke();ctx.fillText(String(x),X(x),h-m.b+18);}
    ctx.fillStyle='#a8afc8';ctx.fillText('Time from eye centre (UI)',m.l+pw/2,h-10);ctx.save();ctx.translate(13,m.t+ph/2);ctx.rotate(-Math.PI/2);ctx.fillText('Differential voltage (mV)',0,0);ctx.restore();
    ctx.save();ctx.beginPath();ctx.rect(m.l,m.t,pw,ph);ctx.clip();
    if($('#show-guide').checked){ctx.beginPath();ctx.moveTo(X(-.35),Y(0));ctx.lineTo(X(0),Y(200));ctx.lineTo(X(.35),Y(0));ctx.lineTo(X(0),Y(-200));ctx.closePath();ctx.fillStyle='#bd665444';ctx.fill();ctx.strokeStyle='#c77b66';ctx.lineWidth=1.5;ctx.stroke();}
    if($('#show-prbs').checked){ctx.lineWidth=1.15;ctx.strokeStyle='rgba(139,157,237,.22)';for(const ys of c.eye.prbs_mV)path(ctx,c.eye.xUI,ys,X,Y);
      if(playing){const progress=(now%1100)/1100,index=Math.floor(now/1100)%c.eye.prbs_mV.length,n=Math.max(2,Math.floor(progress*c.eye.xUI.length));ctx.lineWidth=1.8;ctx.strokeStyle='rgba(176,191,255,.85)';path(ctx,c.eye.xUI.slice(0,n),c.eye.prbs_mV[index].slice(0,n),X,Y);}
    }
    if($('#show-envelope').checked){ctx.lineWidth=2;ctx.strokeStyle='#d7b251';path(ctx,c.eye.envelopeXUI,c.eye.high_mV,X,Y);path(ctx,c.eye.envelopeXUI,c.eye.low_mV,X,Y);}
    ctx.restore();
  }
  function stepDraw(){
    if(!evidence)return;const c=getCase(),{ctx,w,h}=sized($('#step-canvas')),m={l:52,r:23,t:22,b:40};const X=x=>m.l+x/1500*(w-m.l-m.r),Y=y=>h-m.b-y/1300*(h-m.t-m.b);
    ctx.fillStyle='#f4f5f8';ctx.fillRect(0,0,w,h);ctx.font='12px Inter,system-ui,sans-serif';ctx.fillStyle='#777782';ctx.strokeStyle='#dfe1e8';ctx.lineWidth=1;ctx.textAlign='right';ctx.textBaseline='middle';
    for(let y=0;y<=1200;y+=300){ctx.beginPath();ctx.moveTo(m.l,Y(y));ctx.lineTo(w-m.r,Y(y));ctx.stroke();ctx.fillText(String(y),m.l-8,Y(y));}
    ctx.textAlign='center';for(let x=0;x<=1500;x+=300){ctx.beginPath();ctx.moveTo(X(x),m.t);ctx.lineTo(X(x),h-m.b);ctx.stroke();ctx.fillText(String(x),X(x),h-m.b+17);}
    ctx.fillText('Time (ps)',w/2,h-9);ctx.save();ctx.translate(12,h/2);ctx.rotate(-Math.PI/2);ctx.fillText('Differential voltage (mV)',0,0);ctx.restore();ctx.save();ctx.beginPath();ctx.rect(m.l,m.t,w-m.l-m.r,h-m.t-m.b);ctx.clip();ctx.lineWidth=2.3;ctx.strokeStyle='#1d2bd8';path(ctx,c.step.tPs,c.step.mV,X,Y);ctx.restore();
  }
  function scoreboard(){
    const score=$('#score');score.replaceChildren();
    for(const lane of lanes){const cases=evidence.cases.filter(c=>c.lane===lane),key=metric==='height'?'height_mV':'width_UI',worst=cases.reduce((a,b)=>a.metrics[key]<b.metrics[key]?a:b),v=worst.metrics[key],max=metric==='height'?1200:1;
      const b=document.createElement('button');b.className='score-row'+(lane===selected?' selected':'');b.dataset.lane=lane;b.setAttribute('aria-pressed',String(lane===selected));b.setAttribute('aria-label',`HDMI ${lane}, ${metric==='height'?'eye height':'crossing width'} ${fmt(v,metric==='height'?0:3)} ${metric==='height'?'millivolts':'UI'}`);
      const label=document.createElement('span');label.className='score-text';const title=document.createElement('strong');title.textContent=lane==='CLK'?'HDMI clock':'HDMI '+lane;const small=document.createElement('small');small.textContent='2 legs · worst '+names[worst.corner]+' · assumed I/O';label.append(title,small);
      const track=document.createElement('span');track.className='score-track';const fill=document.createElement('span');fill.className='score-fill';fill.style.display='block';fill.style.width=Math.min(100,v/max*100)+'%';track.append(fill);
      const value=document.createElement('span');value.className='score-value';value.textContent=fmt(v,metric==='height'?0:3)+(metric==='height'?' mV':' UI');b.append(label,track,value);b.addEventListener('click',()=>{selected=lane;update();});score.append(b);
    }
  }
  function update(){
    const c=getCase(),m=c.metrics;$('#pattern-label').textContent=c.eye.pattern;$('#eye-title').textContent=selected==='CLK'?'HDMI clock':'HDMI '+selected;$('#corner-label').textContent=names[c.corner];$('#corner').value=String(corner);
    const labels=[['Pair','HDMI '+selected],['Corner',names[c.corner]+' · engineering scenario'],['Rate',fmt(c.rateMbps,1)+' Mb/s · '+fmt(c.uiPs,2)+' ps/UI'],['Reference', '400 mV height · 0.70 UI + 0.10 UI jitter'],['Eye height',fmt(m.height_mV,1)+' mV'],['Crossing width',fmt(m.width_UI,4)+' UI'],['HDMI-only XT',fmt(m.xtalk_mV,2)+' mV per rail (assumed)'],['Display','Stored step → '+(selected==='CLK'?'alternating clock':'PRBS-7')+' + PDA'],['Source',fmt(c.io.iamp*1000,0)+' mA · '+c.io.tr+' ps edge']];
    const dl=$('#eye-details');dl.replaceChildren();for(const [a,b] of labels){const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=a;dd.textContent=b;dl.append(dt,dd);}
    $('#eye-verdict').textContent='Favorable within this model';$('#step-label').textContent='HDMI '+selected+' · '+names[c.corner]+' · computed response, not a connector measurement.';$('#board-choice').textContent='Selected: HDMI '+selected+' · see the eye diagram below';
    if(board)board.querySelectorAll('.lane-path').forEach(g=>{g.classList.toggle('selected',g.dataset.lane===selected);g.setAttribute('aria-pressed',String(g.dataset.lane===selected));});
    scoreboard();eyeDraw(performance.now());stepDraw();
  }
  function setPlay(on){playing=on;$('#eye-play').checked=on;$('#eye-play-label').textContent=on?'Pause':'Play';lastCorner=performance.now();eyeDraw(performance.now());}
  function viewbox(){if(board)board.setAttribute('viewBox',`${-29/zoom+offset.x} ${-21.5/zoom+offset.y} ${58/zoom} ${43/zoom}`);}
  function controls(){
    $('#corner').addEventListener('input',e=>{corner=Number(e.target.value);setPlay(false);update();});$('#eye-play').addEventListener('change',e=>setPlay(e.target.checked));
    for(const id of ['show-prbs','show-envelope','show-guide'])$('#'+id).addEventListener('change',()=>eyeDraw(performance.now()));
    $$('[data-metric]').forEach(b=>b.addEventListener('click',()=>{metric=b.dataset.metric;$$('[data-metric]').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',String(x===b));});scoreboard();}));
    $$('[data-colour]').forEach(b=>b.addEventListener('click',()=>{$('#board-mount').classList.toggle('by-layer',b.dataset.colour==='layer');$$('[data-colour]').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',String(x===b));});}));
    const ls=$('#layer-buttons');for(const layer of ['all','top','inner1','inner2','inner3','inner4','bottom']){const b=document.createElement('button');b.textContent=layer==='all'?'All':layer==='top'?'Top':layer==='bottom'?'Bottom':'Inner '+layer.slice(-1);b.dataset.layer=layer;b.className=layer==='all'?'active':'';b.setAttribute('aria-pressed',String(layer==='all'));b.addEventListener('click',()=>{ls.querySelectorAll('button').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',String(x===b));});board.querySelectorAll('[data-layer]').forEach(e=>e.style.display=layer==='all'||e.dataset.layer===layer?'':'none');});ls.append(b);}
    $('#signal-play').addEventListener('change',e=>$('#board-mount').classList.toggle('playing',e.target.checked));$('#signal-play').checked=!reduced;$('#board-mount').classList.toggle('playing',!reduced);
    $('#zoom-in').addEventListener('click',()=>{zoom=Math.min(5,zoom*1.35);viewbox();});$('#zoom-out').addEventListener('click',()=>{zoom=Math.max(1,zoom/1.35);if(zoom===1)offset={x:0,y:0};viewbox();});$('#zoom-fit').addEventListener('click',()=>{zoom=1;offset={x:0,y:0};viewbox();});
    board.querySelectorAll('[data-lane]').forEach(g=>{const select=()=>{selected=g.dataset.lane;update();};g.addEventListener('click',select);g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select();}});});
    let drag;board.addEventListener('pointerdown',e=>{if(zoom>1&&!e.target.closest('[data-lane]')){drag={x:e.clientX,y:e.clientY,ox:offset.x,oy:offset.y};board.setPointerCapture(e.pointerId);}});board.addEventListener('pointermove',e=>{if(!drag)return;const r=board.getBoundingClientRect();offset={x:drag.ox-(e.clientX-drag.x)*58/zoom/r.width,y:drag.oy-(e.clientY-drag.y)*43/zoom/r.height};viewbox();});board.addEventListener('pointerup',()=>drag=null);board.addEventListener('pointercancel',()=>drag=null);
    new ResizeObserver(()=>{stepDraw();eyeDraw(performance.now());}).observe($('#eye-canvas'));new ResizeObserver(()=>stepDraw()).observe($('#step-canvas'));
    new IntersectionObserver(([e])=>{eyeVisible=e.isIntersecting;if(eyeVisible)eyeDraw(performance.now());},{rootMargin:'150px'}).observe($('#eye-canvas'));
    setPlay(!reduced);
  }
  function tables(){
    const cases=corners.map(c=>evidence.cases.find(x=>x.lane==='TX0'&&x.corner===c));
    const rows=[['Output strength','Current source',c=>fmt(c.io.iamp*1000,0)+' mA','Engineering scenario'],['Edge speed','Full rise time',c=>c.io.tr+' ps','Engineering scenario'],['Transmitter pad','Cpad',c=>c.io.cpad_tx+' pF','Assumed pin + package load'],['Receiver input','Cin',c=>c.io.cin+' pF','Assumed receiver load'],['Package inductance','TX / RX',c=>c.io.lpkg+' / '+c.io.lpkg_rx+' nH','Generic package assumption'],['Termination','Each leg',c=>c.io.rterm+' Ω','Assumed TMDS receiver termination']];
    for(const [label,used,fn,basis] of rows){const tr=document.createElement('tr');for(const text of [label,used,...cases.map(fn),basis]){const td=document.createElement('td');td.textContent=text;tr.append(td);}$('#io-table').append(tr);}
    for(const row of evidence.independentCrosscheck.rows){const tr=document.createElement('tr');for(const text of ['HDMI '+row.lane,fmt(row.maximumAbsoluteStepDifference_mV,2)+' mV',fmt(row.heightDifference_mV,2)+' mV']){const td=document.createElement('td');td.textContent=text;tr.append(td);}$('#spice-table').append(tr);}
  }
  function animate(now){frame=requestAnimationFrame(animate);if(!playing||!eyeVisible||document.hidden)return;if(now-lastCorner>3600){corner=(corner+1)%3;lastCorner=now;update();}if(now-lastDraw>45){eyeDraw(now);lastDraw=now;}}
  function validate(d){if(d.nativeSha256!=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'||d.physicalQualified!==false||d.cases.length!==12)throw Error('Wrong native or dataset');for(const l of lanes)for(const co of corners){const c=d.cases.find(x=>x.lane===l&&x.corner===co);if(!c||!Number.isFinite(c.metrics.height_mV)||!Number.isFinite(c.metrics.width_UI)||c.eye.prbs_mV.length!==32||c.eye.xUI.length!==201||c.eye.prbs_mV.some(a=>a.length!==201||a.some(v=>!Number.isFinite(v))))throw Error('Missing or nonfinite waveform');}}
  Promise.all([fetch('data/explorer.json').then(r=>{if(!r.ok)throw Error('Result JSON unavailable');return r.json();}),fetch('data/board.svg').then(r=>{if(!r.ok)throw Error('Board unavailable');return r.text();})]).then(([d,svg])=>{validate(d);evidence=d;const node=new DOMParser().parseFromString(svg,'image/svg+xml').documentElement;if(node.tagName!=='svg'||node.querySelector('script,foreignObject'))throw Error('Invalid board asset');$('#board-mount').append(document.importNode(node,true));board=$('#board-mount svg');$('#board-mount').setAttribute('aria-busy','false');tables();controls();update();frame=requestAnimationFrame(animate);}).catch(fail);
})();
