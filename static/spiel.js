'use strict';
const $=q=>document.querySelector(q),el=(t,k,x)=>{const e=document.createElement(t);if(k)e.className=k;if(x!=null)e.textContent=x;return e};
const cv=$('#welt'),K=cv.getContext('2d'),RUHIG=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ST=['brennt','eis','high','schlaf','tanz','nass','liebe','voll','trip','gift','schub','schrumpf','wachs','stark','angst'];
let ICH=null,WOERTER=[],ws=null,offen=false,W=null,dinge=new Map(),leute=new Map(),teile=[],blasen=new Map(),wahl={},geschafft=new Set();
let bw=0,bh=0,skala=1,dpr=1,cam={x:400,y:300},ruettel=0,gewaehlt=null,zug=null,letzte=0;
const ich={x:300,y:500,vx:0,vy:0,f:1,steht:false,hp:100,st:0,koyote:0,sprung2:true,wasser:false,leiter:false,ph:0};
const tasten={l:0,r:0,o:0,u:0},hat=(s,n)=>!!(s&(1<<ST.indexOf(n)));

/* ---------- Verbindung ---------- */
const sende=o=>{if(ws&&ws.readyState===1)ws.send(JSON.stringify(o))};
let warte=600,ersetzt=false;
function verbinde(){
  ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/live');
  ws.onopen=()=>{offen=true;warte=600;ueberlagerung()};
  ws.onmessage=e=>{const m=JSON.parse(e.data);(EMPFANG[m.t]||(()=>{}))(m)};
  ws.onclose=async e=>{offen=false;if(e.code===4000)ersetzt=true;ueberlagerung();if(ersetzt)return;
    try{const s=await(await fetch('/api/session',{cache:'no-store'})).json();if(!s.user)return location.reload()}catch{}
    setTimeout(verbinde,warte);warte=Math.min(8000,warte*1.7)}
}
const EMPFANG={
  welt(m){W=m;dinge.clear();const alt=leute;leute=new Map();gewaehlt=null;zug=null;teile=[];blasen.clear();wahl=m.wahl||{};geschafft=new Set(m.geschafft);
    for(const d of m.dinge)neuesDing(d);
    for(const p of m.leute){const v=alt.get(p.n)||{};leute.set(p.n,{n:p.n,x:p.x,y:p.y,rx:p.x,ry:p.y,f:1,a:0,look:p.a,st:0,hp:100,ph:0,...(v.n?{ph:v.ph}:{})})}
    const s=leute.get(ICH.name);if(s){ich.x=s.x;ich.y=s.y;ich.vx=ich.vy=0;cam.x=s.x;cam.y=s.y-120}
    sprech.clear();zeigeZiele();zeigeLeute();ueberlagerung();$('#sieg').hidden=true;
    if(m.level!==null&&!m.fertig&&letzterLevel!==m.level)meldung(`Mission ${m.level+1}: ${m.name}`,m.text,6500);letzterLevel=m.level},
  s(m){for(const[n,x,y,f,a]of m.p){const p=leute.get(n);if(p&&n!==ICH.name){p.x=x;p.y=y;p.f=f;p.a=a}}
    for(const i of m.weg||[]){dinge.delete(i);if(gewaehlt===i)waehle(null);if(zug&&zug.id===i)zug=null}
    for(const d of m.neu||[])neuesDing(d);
    for(const[i,x,y,f,b,hp]of m.d||[]){const d=dinge.get(i);if(d){d.x=x;d.y=y;d.f=f;d.st=b;d.hp=hp}}
    for(const e of m.e||[])ereignis(e)},
  nein(m){Ton.spiel('nein');if(m.u)unbekannt(m.u,m.v);else hinweis(m.s)},
  setz(m){ich.x=m.x;ich.y=m.y;ich.vx=0;ich.vy=0},stoss(m){ich.vx=m.vx;ich.vy=m.vy;ich.steht=false;ich.stoss=.25},
  wahl(m){wahl=m.wahl;ueberlagerung()}
};
let letzterLevel;
function neuesDing(d){const a=dinge.get(d.i),t=new Set(d.g.split(' '));dinge.set(d.i,{...d,t,st:a?a.st:0,hp:a?a.hp:20,rx:a?a.rx:d.x,ry:a?a.ry:d.y,da:a?a.da:performance.now()});
  if(d.si.includes(ICH.name)&&meinSitz!==d.i){meinSitz=d.i}else if(meinSitz===d.i&&!d.si.includes(ICH.name))meinSitz=null;knoepfe()}
let meinSitz=null;
const meinDing=()=>{for(const d of dinge.values())if(d.ha===ICH.name)return d;return null};

/* ---------- Ereignisse und Partikel ---------- */
function teil(x,y,o={}){if(teile.length<260)teile.push({x,y,vx:(Math.random()-.5)*(o.v||160),vy:-Math.random()*(o.v||160)+(o.hoch||0),l:o.l||.7,m:o.l||.7,r:o.r||6,c:o.c||PAPIER,z:o.z,g:o.g??300,w:o.w||0})}
const viele=(n,x,y,o)=>{for(let i=0;i<n;i++)teil(x+(Math.random()-.5)*(o.s||20),y+(Math.random()-.5)*(o.s||20),o)};
function ereignis(e){const[a,x,y,z,w]=e;Ton.spiel(a);if(AKTION[a])return AKTION[a](e);
  if(a==='plopp')viele(10,x,y,{s:z*.6,c:'#ffe14d',v:220});
  else if(a==='puff'||a==='asche')viele(12,x,y,{s:z*.6,c:a==='asche'?'#4a4458':PAPIER,g:-60,r:9,v:90});
  else if(a==='bumm'){ruettel=Math.min(26,z/11);viele(34,x,y,{s:z*.7,c:'#ff8a2a',v:560,r:15,l:.9});viele(20,x,y,{s:z*.5,c:'#ffe14d',v:380,r:10});viele(14,x,y,{s:z,c:'#4a4458',v:120,r:22,g:-80,l:1.4})}
  else if(a==='wolke')viele(8,x,y,{s:z,c:'#a8f0a0',g:-70,r:24,v:50,l:2.2,w:1});
  else if(a==='zauber')viele(16,x,y,{s:60,z:'✦',c:'#ffe14d',v:240,r:18});
  else if(a==='wasser'||a==='zisch')viele(14,x,y,{s:40,c:a==='zisch'?'#e8f0ff':'#5ab8ff',v:240,r:7});
  else if(a==='mampf')viele(7,x,y,{s:16,c:'#d9a05a',v:150,r:4});
  else if(a==='funke'||a==='klirr')viele(7,x,y,{s:10,c:'#ffb02b',v:260,r:5});
  else if(a==='musik')viele(6,x,y,{s:60,z:'♪',c:'#ff8ad8',g:-140,v:80,r:26,l:1.4});
  else if(a==='atem')for(let i=0;i<18;i++)teile.push({x,y,vx:z*(260+Math.random()*260),vy:(Math.random()-.5)*130,l:.6,m:.6,r:15,c:i%3?'#ff7a1a':'#ffe14d',g:0});
  else if(a==='blitz'){teile.push({blitz:1,x,y,y2:z,l:.25,m:.25});ruettel=8}
  else if(a==='schluck')viele(8,x,y,{c:'#a05aff',v:40});
  else if(a==='ko'){const p=x===ICH.name?ich:leute.get(x);if(p)viele(18,p.x,p.y-50,{c:'#ff4f6a',v:220});hinweis(x===ICH.name?'K.o.! Gleich stehst du wieder.':`${gross(x)} ist umgekippt.`)}
  else if(a==='sag')blasen.set(x,{s:y,bis:performance.now()+5500});
  else if(a==='look'){const p=leute.get(x);if(p)p.look=y;zeigeLeute()}
  else if(a==='st'){const p=leute.get(x);if(p){p.st=y;p.hp=z}if(x===ICH.name){ich.st=y;ich.hp=z}zeigeLeben()}
  else if(a==='info')hinweis(x);
  else if(a==='ziel'){W.ziele[x].ok=true;zeigeZiele();hinweis('✔ '+W.ziele[x].t)}
  else if(a==='nug'){viele(30,x,y,{s:60,c:'#ffe14d',v:320});meldung('Das Goldene Nug ist da!','Stellt euch beide direkt daneben und schnappt es euch.',5000)}
  else if(a==='sieg'){W.fertig=true;geschafft.add(x);for(let i=0;i<4;i++)setTimeout(()=>viele(26,cam.x+(Math.random()-.5)*600,cam.y-150,{s:80,c:['#ff4f7b','#ffe14d','#5cd65c','#4ab8ff'][i],v:420,l:1.6}),i*260);setTimeout(siegtafel,1500)}
}
const gross=s=>s[0].toUpperCase()+s.slice(1);

/* ---------- Eigene Figur ---------- */
const platten=()=>[...dinge.values()].filter(d=>d.t.has('fest')&&!d.ha);
const oben=d=>d.ry-d.h+(d.d.includes('bruecke')?d.h*.5:0);
function wasserBei(x,y){for(const[a,b,w,h]of W.wasser)if(x>a&&x<a+w&&y>b&&y<b+h+40)return b;return null}
function bewegeMich(dt){
  if(!W||W.pause)return;
  const s=ich.st,fest=hat(s,'eis')||hat(s,'schlaf'),sitz=meinSitz&&dinge.get(meinSitz);
  let r=fest?0:tasten.r-tasten.l;if(hat(s,'voll'))r*=.75+.5*Math.sin(performance.now()/300);
  if(r&&!(haelt&&haelt.x!==undefined)&&!(ich.rolle>0))ich.f=r>0?1:-1;if(ich.akt&&['Rauchen','Trinken','Heilen'].includes(ich.akt.v))r*=.45;ich.stoss=Math.max(0,(ich.stoss||0)-dt);
  if(sitz&&sitz.si[0]!==ICH.name){ich.x=sitz.rx;ich.y=sitz.ry;ich.f=sitz.f;return}
  let hb=15,v=265,luft=false;const t=sitz?sitz.t:null;
  if(sitz){hb=Math.min(60,sitz.w/2);v=t.has('langsam')?95:t.has('schnell')?600:370;luft=t.has('luft')||t.has('fliegt')}
  if(hat(s,'schub'))v*=1.55;if(hat(s,'high')&&!sitz)v*=.8;
  const naechstesWasser=wasserBei(ich.x,ich.y-(sitz?sitz.h*.2:40)),imW=naechstesWasser!==null;
  if(sitz&&t.has('boot')&&!imW&&!luft)v=70;if(imW&&!(sitz&&(t.has('boot')||t.has('schwimmt'))))v*=.6;
  ich.vx+=(r*v-ich.vx)*Math.min(1,dt*(ich.stoss?2:ich.steht?14:8));
  if(ich.rolle>0&&!sitz)ich.vx=(tasten.r-tasten.l||ich.f)*520;
  let leiter=false;if(!sitz)for(const d of dinge.values())if(d.t.has('leiter')&&!d.ha&&Math.abs(d.rx-ich.x)<Math.max(26,d.w/2)&&ich.y>d.ry-d.h-6&&ich.y<=d.ry+12){leiter=true;break}
  if(luft){const h=(tasten.u-tasten.o)*v*.8;ich.vy+=((h||Math.sin(performance.now()/500)*8)-ich.vy)*Math.min(1,dt*6)}
  else if(imW){const b=naechstesWasser;if(sitz&&(t.has('boot')||t.has('schwimmt')))ich.vy+=((b+sitz.h*.25-ich.y)*6-ich.vy)*Math.min(1,dt*6);
    else{ich.vy+=((tasten.o?-230:tasten.u?200:40)-ich.vy)*Math.min(1,dt*5);if(tasten.o&&ich.y-60<b)ich.vy=-560;ich.steht=false}}
  else if(leiter&&(tasten.o||tasten.u||ich.leiter)){ich.leiter=true;ich.vy=(tasten.u-tasten.o)*220;ich.sprung2=true}
  else ich.vy=Math.min(950,ich.vy+(hat(s,'high')&&!sitz?1050:1500)*dt);
  if(!leiter)ich.leiter=false;
  const h=!sitz&&meinDing();if(h&&h.t.has('schirm')&&ich.vy>120)ich.vy=120;
  const ny0=ich.y;let nx=ich.x+ich.vx*dt,ny=ich.y+ich.vy*dt;ich.steht=false;
  for(const[a,b,w,hh]of W.grund){if(nx+hb>a&&nx-hb<a+w){
      const ueber=ny0<=b+10;if(ueber&&ny>=b&&ich.vy>=0&&nx>a-6&&nx<a+w+6){ny=b;ich.vy=0;ich.steht=true}
      else if(!ueber&&hh>60&&ny0-(sitz?20:60)<b+hh&&ny0>b+10){if(ich.x<=a+2)nx=Math.min(nx,a-hb);else if(ich.x>=a+w-2)nx=Math.max(nx,a+w+hb)}}}
  if(ich.vy>=0&&!ich.steht&&!tasten.u&&!ich.leiter&&!(luft&&sitz))for(const d of platten()){if(d.i===meinSitz)continue;const o=oben(d);
      if(Math.abs(d.rx-nx)<d.w/2+6&&ny0<=o+12&&ny>=o-1){if(d.t.has('feder')){ich.vy=-930;Ton.spiel('spring')}else{ny=o;ich.vy=0;ich.steht=true}break}}
  if(!ich.steht)for(const d of dinge.values())if(d.t.has('feder')&&!d.t.has('fest')&&!d.t.has('lebt')&&!d.ha&&d.w>60&&ich.vy>60&&d.i!==meinSitz&&Math.abs(d.rx-nx)<d.w/2&&ny0<=d.ry-d.h*.4&&ny>=d.ry-d.h*.75){ny=d.ry-d.h*.75;ich.vy=-930;Ton.spiel('spring');break}
  ich.x=Math.max(20,Math.min(W.w-20,nx));ich.y=Math.max(-700,ny);
  if(ich.y>1100){ich.x=300;ich.y=400;ich.vy=0}
  if(ich.steht){ich.koyote=.1;ich.sprung2=true}else ich.koyote-=dt;
}
function springe(){Ton.an();if(!W||hat(ich.st,'eis')||hat(ich.st,'schlaf'))return;const sitz=meinSitz&&dinge.get(meinSitz);if(sitz&&(sitz.t.has('luft')||sitz.t.has('fliegt')||sitz.t.has('boot')))return;
  if(ich.koyote>0||ich.leiter){ich.vy=-640;ich.koyote=0;ich.leiter=false;Ton.spiel('spring')}else if(ich.sprung2&&!sitz){ich.vy=-560;ich.sprung2=false;Ton.spiel('spring');viele(5,ich.x,ich.y,{c:PAPIER,v:70})}}

/* ---------- Welt zeichnen ---------- */
const HIMMEL=[['#2b1055','#d53a9d','#ffb56b','stadt','#3a1c5e','#22123f','#ff8f6b','#5a3a7a'],['#1b2a6b','#5a5ad8','#ffb0d0','huegel','#3f3a94','#2c2470','#fff0c0','#4a8a5a'],['#0f3a3a','#2aa088','#e8f0a0','blaetter','#17645a','#0f4a46','#fff6b0','#3a8a4a'],['#12092e','#5a1a7a','#e2375a','stadt','#2a1450','#190b36','#ff5aa8','#3f3558'],
 ['#1a4a9a','#4ab8e8','#ffe8b0','wellen','#2a7ac0','#1f5a9a','#fff6d0','#d8b06a'],['#2a1030','#a02a5a','#ffb02b','stadt','#4a1a44','#30102e','#ffe14d','#5a4048'],['#3a1420','#c8442a','#ffc86a','huegel','#6a2430','#451824','#ffe8a0','#7a5a3a'],['#16223a','#3a5a8a','#c8d0e0','stadt','#26385a','#182642','#f4f8ff','#4a5268'],['#050418','#2a1a6a','#5ad8c0','pilze','#241a5a','#130e3a','#9affd8','#6a4a8a'],['#1a0a0a','#8a1a2a','#ff9a3b','berge','#451420','#280a12','#ffd86a','#5a3438']];
const zufall=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
function himmel(){const h=HIMMEL[W.himmel%HIMMEL.length],g=K.createLinearGradient(0,0,0,bh);g.addColorStop(0,h[0]);g.addColorStop(.55,h[1]);g.addColorStop(1,h[2]);K.fillStyle=g;K.fillRect(0,0,bw,bh);
  const by=bh/2+(600-cam.y)*skala;
  K.fillStyle='#fff';for(let i=0;i<46;i++){const x=(zufall(i)*1.3*bw-cam.x*.03)%bw,q=zufall(i+99);K.globalAlpha=.25+q*.6;K.fillRect((x+bw)%bw,zufall(i+50)*bh*.5,1.5+q*2,1.5+q*2)}K.globalAlpha=1;
  const sx=bw*.72-cam.x*.04*skala,sy=by*.52,sr=Math.min(bw,bh)*.17;K.fillStyle=h[6];K.beginPath();K.arc(sx,sy,sr,0,7);K.fill();K.save();K.clip();K.fillStyle=h[1];for(let i=0;i<4;i++)K.fillRect(sx-sr,sy+sr*(.15+i*.22),sr*2,sr*(.04+i*.025));K.restore();
  for(const[tiefe,farbe,hoehe,ver]of[[.18,h[4],250,3],[.4,h[5],150,17]]){K.fillStyle=farbe;const sch=170,off=cam.x*tiefe,von=Math.floor((off-bw/2/skala)/sch)-1,bis=Math.ceil((off+bw/2/skala)/sch)+1;
    for(let i=von;i<=bis;i++){const q=zufall(i*ver+ver),x=bw/2+(i*sch-off)*skala,b=sch*skala,ho=(hoehe*(.45+q*.75))*skala,y=by-ho+(cam.y-600)*(1-tiefe)*-.0;K.beginPath();
      if(h[3]==='stadt'){const bb=b*(.62+q*.4);K.rect(x,y,bb,ho+bh);K.fill();K.fillStyle=h[6]+'66';for(let f=0;f<8;f++)if(zufall(i*31+f+ver)>.45)K.fillRect(x+bb*(.15+(f%3)*.28),y+ho*(.12+Math.floor(f/3)*.22),bb*.12,ho*.08);K.fillStyle=farbe;continue}
      if(h[3]==='berge'){K.moveTo(x-b*.7,by+4);K.lineTo(x+b*.3,y-ho*.3);K.lineTo(x+b*1.4,by+4)}
      else if(h[3]==='pilze'){K.rect(x+b*.36,y+ho*.3,b*.2,ho);K.ellipse(x+b*.46,y+ho*.35,b*.55,ho*.34,0,Math.PI,0)}
      else if(h[3]==='blaetter'){for(const w of[-1.2,-.7,-.25,.25,.7,1.2]){K.moveTo(x+b*.5,by);K.quadraticCurveTo(x+b*.5+Math.sin(w-.12)*ho*.6,by-Math.cos(w-.12)*ho*.6,x+b*.5+Math.sin(w)*ho*1.25,by-Math.cos(w)*ho*1.25);K.quadraticCurveTo(x+b*.5+Math.sin(w+.14)*ho*.6,by-Math.cos(w+.14)*ho*.6,x+b*.5,by)}}
      else K.ellipse(x+b*.5,by+10,b*.95,ho*(h[3]==='wellen'?.35:.85),0,Math.PI,0);
      K.fill()}
    K.fillRect(0,by-1,bw,bh)}
}
function boden(){const h=HIMMEL[W.himmel%HIMMEL.length],f=h[7];
  for(const[x,y,w,hh]of W.grund){if(x>cam.x+bw/2/skala+60||x+w<cam.x-bw/2/skala-60)continue;
    K.fillStyle=dunkler(f,34);K.fillRect(x,y,w,y+hh>=1000?2000:hh);K.fillStyle=dunkler(f,48);const a=Math.max(x,Math.floor((cam.x-bw/2/skala)/34)*34),b=Math.min(x+w,cam.x+bw/2/skala+34);
    for(let i=Math.ceil(a/34)*34;i<b;i+=34)for(let r=0;r<Math.min(5,hh/26);r++){K.beginPath();K.arc(i+(r%2)*17,y+42+r*26,Math.max(1,7-r*1.3),0,7);K.fill()}
    K.fillStyle=f;K.beginPath();K.roundRect(x-3,y-3,w+6,25,8);K.fill();K.fillStyle=heller(f,24);for(let i=Math.ceil(a/46)*46;i<b;i+=46){if(zufall(i)>.5)K.fillRect(i,y+3,18,4)}
    K.strokeStyle=TINTE;K.lineWidth=4;K.beginPath();K.roundRect(x-3,y-3,w+6,25,8);K.stroke()}
}
function wasser(z){for(const[x,y,w,h]of W.wasser){K.fillStyle='#2a8ad8b0';K.beginPath();K.moveTo(x,y+h);for(let i=0;i<=w;i+=20)K.lineTo(x+i,y+Math.sin(i/38+z/420)*5);K.lineTo(x+w,y+h);K.fill();K.strokeStyle='#dff4ff';K.lineWidth=4;K.beginPath();for(let i=0;i<=w;i+=20)K.lineTo(x+i,y+Math.sin(i/38+z/420)*5);K.stroke()}}
function flammen(x,y,w,z){const n=Math.min(9,2+w/26|0);for(let i=0;i<n;i++){const q=(z/420+zufall(i))%1,xx=x+(zufall(i+4)-.5)*w*.9;K.globalAlpha=1-q*.8;K.fillStyle=i%2?'#ff7a1a':'#ffd23f';K.beginPath();K.ellipse(xx,y-q*46,9*(1-q)+3,16*(1-q)+4,0,0,7);K.fill()}K.globalAlpha=1}
function zeichen(t,x,y,g,c='#fff'){K.font=`900 ${g}px "Trebuchet MS",system-ui,sans-serif`;K.textAlign='center';K.textBaseline='middle';K.lineWidth=g*.28;K.strokeStyle=TINTE;K.strokeText(t,x,y);K.fillStyle=c;K.fillText(t,x,y)}
function statusBild(st,x,oben_,b,z){let i=0;const zeig=(t,c)=>zeichen(t,x+(i++)*22-8,oben_-16-Math.sin(z/260+i)*4,20,c);
  if(hat(st,'schlaf'))zeig('Zz','#a8c8ff');if(hat(st,'liebe'))zeig('♥','#ff5a8a');if(hat(st,'tanz'))zeig('♪','#ff8ad8');if(hat(st,'high'))zeig('☘','#6ae86a');if(hat(st,'voll'))zeig('✺','#ffd23f');if(hat(st,'gift'))zeig('☠','#b8f03a');if(hat(st,'trip'))zeig('◎','#d8a0ff');if(hat(st,'stark'))zeig('▲','#ffb02b')}
/* Laufbilder: Beine wechseln über Zeichenoptionen, damit der Zwischenspeicher klein bleibt */
function laufForm(d){if(!d.t.has('lebt')||d.ha||hat(d.st,'eis')||hat(d.st,'schlaf')||!/^(mensch|tier)\b/.test(d.d)||(d.geht||0)<.12)return d.d;const g=['+g1','','+g2',''][Math.floor(d.ph||0)&3];if(!g)return d.d;const[a,b]=d.d.split(':');return(a.includes('.')?a:a+'.')+g+(b?':'+b:'')}
function ding(d,z){const s=sticker(laufForm(d),d.c,d.w,d.h);let x=d.rx,y=d.ry;K.save();K.translate(x,y);K.scale(d.f<0?-1:1,1);
  const alt=z-d.da;if(alt<320){const q=alt/320,p=1+Math.sin(q*9)*(1-q)*.35;K.scale(p*Math.min(1,q*3),(2-p)*Math.min(1,q*3))}
  if(d.t.has('lebt')&&!hat(d.st,'eis')){const g=hat(d.st,'schlaf')?0:Math.min(1,Math.abs(d.x-d.rx)/3+(d.geht||0));if(/^(mensch|tier)\b/.test(d.d)){K.translate(0,-Math.abs(Math.sin((d.ph||0)*1.57))*3*g);if(d.schlag>0){const q=Math.sin(d.schlag/.24*3.14);K.translate(q*20,0);K.rotate(q*.22)}else if(d.warn>0)K.rotate(-.13)}K.rotate(Math.sin(z/110+d.i)*(/^(mensch|tier)\b/.test(d.d)?.02:.06)*g+(hat(d.st,'angst')?Math.sin(z/30)*.05:0)+(hat(d.st,'tanz')?Math.sin(z/130)*.18:0)+(hat(d.st,'voll')?Math.sin(z/400)*.14:0));if(hat(d.st,'schlaf'))K.rotate(-1.2);const a=1+Math.sin(z/300+d.i)*.018;K.scale(1/a,a)}
  else if(d.w<80&&!d.ha&&Math.abs(d.y-d.ry)>4)K.rotate(Math.sin(z/90)*.1);
  if(d.t.has('durch')||d.t.has('tarnung')&&d.t.has('zerbrechlich'))K.globalAlpha=.6;
  if(d.t.has('loch')||d.d==='wetter.portal'){K.translate(0,-d.h/2);K.rotate(Math.sin(z/600)*.12);K.translate(0,d.h/2)}
  K.drawImage(s.cv,-s.w/2,-d.h-s.rand,s.w,s.h);if(d.weiss>0){K.globalCompositeOperation='lighter';for(let i=0;i<2;i++)K.drawImage(s.cv,-s.w/2,-d.h-s.rand,s.w,s.h);K.globalCompositeOperation='source-over'}K.globalAlpha=1;npcWaffe(d);
  if(hat(d.st,'eis')){K.fillStyle='#a8e8ff88';K.strokeStyle='#fff';K.lineWidth=3;K.beginPath();K.roundRect(-d.w/2-6,-d.h-6,d.w+12,d.h+8,10);K.fill();K.stroke()}
  K.restore();if(hat(d.st,'brennt'))flammen(x,y-d.h*.25,d.w,z+d.i*99);statusBild(d.st,x,y-d.h,d.w,z);
  if(d.t.has('licht')&&!d.ha){K.globalCompositeOperation='lighter';const r=Math.max(d.w,d.h)*.9,g=K.createRadialGradient(x,y-d.h/2,0,x,y-d.h/2,r);g.addColorStop(0,'#fff0a02a');g.addColorStop(1,'#fff0a000');K.fillStyle=g;K.fillRect(x-r,y-d.h/2-r,r*2,r*2);K.globalCompositeOperation='source-over'}
  if(d.hp<20&&d.t.has('lebt')){K.fillStyle=TINTE;K.fillRect(x-24,y-d.h-14,48,8);K.fillStyle='#ff4f6a';K.fillRect(x-22,y-d.h-12,44*d.hp/20,4)}
  if(d.warn>0)zeichen('!',x,y-d.h-34,36+Math.sin(z/40)*5,'#ff3a4a');else if(hat(d.st,'angst'))zeichen('?!',x,y-d.h-26,22,'#a8e0ff');
  if(d.i===gewaehlt){K.strokeStyle='#ffe14d';K.lineWidth=4;K.setLineDash([10,8]);K.lineDashOffset=-z/40;K.beginPath();K.roundRect(x-d.w/2-12,y-d.h-12,d.w+24,d.h+20,14);K.stroke();K.setLineDash([])}
  if(d.r==='nug')zeichen('Hier zusammenkommen!',x,y-d.h-34-Math.sin(z/300)*6,24,'#ffe14d');
}
function person(p,mich,z){const q=mich?ich:p,x=mich?ich.x:p.rx,y=mich?ich.y:p.ry,sitz=[...dinge.values()].find(d=>d.si.includes(p.n)),st=q.st;let dy=0,dx=0;
  if(sitz){const i=sitz.si.indexOf(p.n);dy=-sitz.h*(sitz.t.has('luft')?.38:.52);dx=(i?-1:1)*Math.min(34,sitz.w*.16)*(sitz.si[1]?1:.2)*sitz.f}
  const gr=hat(st,'schrumpf')?.55:hat(st,'wachs')?1.6:1,hand=[...dinge.values()].find(d=>d.ha===p.n),P=pose(q,hand),lauf=mich?(ich.steht||ich.leiter)&&Math.abs(ich.vx)>25:(p.a&1),luft=mich?!ich.steht&&!sitz&&!ich.leiter:!!(p.a&2);
  const ff=sitz&&!q.hau&&!(q.rueck>0)?sitz.f:q.f;K.save();K.translate(x+dx+ff*P.vor,y+dy);K.scale(ff*gr,gr);if(q.rolle>0){K.translate(0,-34);K.rotate((1-q.rolle/.42)*6.283);K.scale(.82,.82);K.translate(0,46)}if(P.dreh)K.rotate(P.dreh);if(hat(st,'voll'))K.rotate(Math.sin(z/330)*.13);if(hat(st,'tanz'))K.rotate(Math.sin(z/120)*.15);if(hat(st,'schlaf'))K.rotate(-1.4);
  figur(K,p.look,{lauf,phase:q.ph,luft,hand:!!hand,pose:P,blink:q.weiss>0||(z+p.n.length*700)%3600<130||hat(st,'schlaf'),sitzt:!!sitz&&!sitz.t.has('reitbar'),high:hat(st,'high')});
  if(hat(st,'eis')){K.fillStyle='#a8e8ff88';K.strokeStyle='#fff';K.lineWidth=3;K.beginPath();K.roundRect(-30,-104,60,108,10);K.fill();K.stroke()}
  K.restore();
  if(hand&&!(q.rolle>0))handDing(P,hand,x+dx+ff*P.vor,y+dy,ff,gr,z,p);else if(hand){hand.rx=x;hand.ry=y}
  if(P.aus&&Math.random()<.75)rauch(x+dx+ff*16*gr,y+dy-58*gr,ff,hand&&hand.t.has('weed')?'#dff5d0':'#f0f0f4');
  if(q.akt&&q.akt.kruemel&&Math.random()<.25)viele(1,x+dx+ff*14,y+dy-56,{c:'#d9a05a',v:90,r:3});
  if(hat(st,'brennt'))flammen(x,y-30,36,z);statusBild(st,x+dx,y+dy-112*gr,40,z);
  zeichen(gross(p.n),x+dx,y+dy+16,15,mich?'#ffe14d':'#8affd8');
}
function blase(t,x,y){K.font='700 17px "Trebuchet MS",system-ui,sans-serif';const zeilen=[];let c='';for(const w of t.split(' ')){if(K.measureText(c+w).width>210&&c){zeilen.push(c);c=''}c+=w+' '}zeilen.push(c);
  const b=Math.max(...zeilen.map(q=>K.measureText(q).width))+22,h=zeilen.length*21+16,hv=bw/2/skala;y-=h+16;if(Math.abs(x-cam.x)<hv+60)x=Math.max(cam.x-hv+b/2+8,Math.min(cam.x+hv-b/2-8,x));K.fillStyle=PAPIER;K.strokeStyle=TINTE;K.lineWidth=3;K.beginPath();K.roundRect(x-b/2,y,b,h,12);K.fill();K.stroke();K.beginPath();K.moveTo(x-8,y+h-1);K.lineTo(x+2,y+h+14);K.lineTo(x+10,y+h-1);K.fill();K.beginPath();K.moveTo(x-8,y+h);K.lineTo(x+2,y+h+14);K.lineTo(x+10,y+h);K.stroke();
  K.fillStyle=TINTE;K.textAlign='center';K.textBaseline='middle';zeilen.forEach((q,i)=>K.fillText(q.trim(),x,y+19+i*21))}
function partikel(dt){for(const p of teile){p.l-=dt;if(p.l<=0)continue;const a=p.l/p.m;K.globalAlpha=Math.min(1,a*1.6)*(p.w?.24:1);
    if(sonderteil(p,dt,a))continue;
    if(p.blitz){K.strokeStyle='#fff6a0';K.lineWidth=7;K.beginPath();K.moveTo(p.x,p.y2);for(let i=1;i<6;i++)K.lineTo(p.x+(Math.random()-.5)*50,p.y2+(p.y-p.y2)*i/6);K.lineTo(p.x,p.y);K.stroke();continue}
    p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=p.g*dt;p.vx*=.98;if(p.z)zeichen(p.z,p.x,p.y,p.r,p.c);else{K.fillStyle=p.c;K.beginPath();K.arc(p.x,p.y,p.r*(p.w?1.6-a*.6:a),0,7);K.fill()}}
  K.globalAlpha=1;teile=teile.filter(p=>p.l>0)}
let gesendet=0;
function bild(z){requestAnimationFrame(bild);const dt=Math.min(.05,(z-letzte)/1000);letzte=z;if(!W||!ICH||document.hidden)return;
  hauen(z);bewegeMich(dt);ich.ph+=Math.abs(ich.vx)*dt*.045;ablauf(ich,dt);
  for(const p of leute.values())if(p.n!==ICH.name){const a=Math.min(1,dt*15);p.ph+=Math.abs(p.x-p.rx)*a*.045;p.rx+=(p.x-p.rx)*a;p.ry+=(p.y-p.ry)*a;ablauf(p,dt);if(Math.abs(p.x-p.rx)>500){p.rx=p.x;p.ry=p.y}}
  for(const d of dinge.values()){for(const k of['schlag','warn','weiss','rueck'])if(d[k]>0)d[k]-=dt;if(d.pust>0){d.pust-=dt;if(d.pust<1.1&&Math.random()<.5)rauch(d.rx+d.f*d.w*.3,d.ry-d.h*.72,d.f,'#dff5d0')}if(d.ha)continue;if(zug&&zug.id===d.i&&zug.aktiv){d.rx=zug.x;d.ry=zug.y;continue}if(d.i===meinSitz&&d.si[0]===ICH.name){d.rx=ich.x;d.ry=ich.y;d.f=ich.f;continue}
    if(d.si[0]){const p=leute.get(d.si[0]);if(p){d.rx=p.rx;d.ry=p.ry;continue}}const a=Math.min(1,dt*15);d.geht=(d.geht||0)*.9+Math.abs(d.x-d.rx)*.03;if(Math.abs(d.x-d.rx)>420){d.rx=d.x;d.ry=d.y}else{d.ph=(d.ph||0)+Math.abs(d.x-d.rx)*a*.085*96/Math.max(40,d.h);d.rx+=(d.x-d.rx)*a;d.ry+=(d.y-d.ry)*a}}
  if(z-gesendet>50){gesendet=z;const a=((ich.steht||ich.leiter)&&Math.abs(ich.vx)>25?1:0)|(!ich.steht&&!ich.leiter?2:0),k=[ich.x.toFixed(1),ich.y.toFixed(1),ich.f,a].join();if(k!==bild.k||z-bild.t>1000){bild.k=k;bild.t=z;sende({t:'p',x:+ich.x.toFixed(1),y:+ich.y.toFixed(1),f:ich.f,a})}if(zug&&zug.aktiv)sende({t:'zieh',id:zug.id,x:Math.round(zug.x),y:Math.round(zug.y)})}
  const hb=bw/2/skala,zy=ich.y-(bh>bw?70:110);cam.x+=(ich.x+ich.f*40-cam.x)*Math.min(1,dt*5);cam.y+=(Math.min(zy,W.grund[0][1]-(bh>bw?60:110)+Math.max(0,ich.y-600))-cam.y)*Math.min(1,dt*5);cam.x=W.w<hb*2?W.w/2:Math.max(hb,Math.min(W.w-hb,cam.x));
  K.setTransform(dpr,0,0,dpr,0,0);himmel();ruettel*=.88;const rx=RUHIG?0:(Math.random()-.5)*ruettel,ry=RUHIG?0:(Math.random()-.5)*ruettel;
  K.save();K.translate(bw/2+rx,bh/2+ry);if(!RUHIG&&(hat(ich.st,'high')||hat(ich.st,'trip')))K.rotate(Math.sin(z/900)*.022);K.scale(skala,skala);K.translate(-cam.x,-cam.y);boden();
  const sicht=[...dinge.values()].filter(d=>!d.ha&&Math.abs(d.rx-cam.x)<hb+d.w&&Math.abs(d.ry-d.h/2-cam.y)<bh/2/skala+d.h).sort((a,b)=>(b.t.has('haus')?b.w*b.h:b.t.has('fest')?1e3+b.w:0)-(a.t.has('haus')?a.w*a.h:a.t.has('fest')?1e3+a.w:0));
  for(const d of sicht)ding(d,z);for(const p of leute.values())if(p.n!==ICH.name)person(p,false,z);const s=leute.get(ICH.name);if(s)person(s,true,z);
  if(W.wasser.length)wasser(z);partikel(dt);
  for(const d of sicht)if(d.sg)blase(d.sg,d.rx,d.ry-d.h-8);
  for(const[i,b]of sprech){const d=dinge.get(i);if(b.bis<z||!d)sprech.delete(i);else if(Math.abs(d.rx-cam.x)<hb+40)blase(b.s,d.rx,d.ry-d.h-10)}
  nutzSchild(z);
  for(const[n,b]of blasen){if(b.bis<z){blasen.delete(n);continue}const p=n===ICH.name?ich:leute.get(n);if(p)blase(b.s,n===ICH.name?ich.x:p.rx,(n===ICH.name?ich.y:p.ry)-108)}
  K.restore();
  if(!RUHIG){const f=hat(ich.st,'trip')?`hue-rotate(${(z/12)%360}deg) saturate(1.7)`:hat(ich.st,'high')?`hue-rotate(${Math.sin(z/1300)*26}deg) saturate(1.35)`:hat(ich.st,'voll')?`blur(${(1+Math.sin(z/500))*.9}px)`:'';if(cv.style.filter!==f)cv.style.filter=f}
  if(z%8<1||!bild.m||z-bild.m>250){bild.m=z;kontext();menueOrt()}
}
function groesse(){bw=innerWidth;bh=innerHeight;dpr=Math.min(2,devicePixelRatio||1);cv.width=bw*dpr;cv.height=bh*dpr;skala=Math.max(.42,Math.min(1.5,Math.min(bh/620,bw/560)))}
addEventListener('resize',groesse);groesse();

/* ---------- Zeiger: antippen und ziehen ---------- */
const zuWelt=e=>({x:(e.clientX-bw/2)/skala+cam.x,y:(e.clientY-bh/2)/skala+cam.y});
function trifft(p){let b=null,bf=1e9;for(const d of dinge.values()){if(d.ha)continue;const r=Math.max(0,22-Math.min(d.w,d.h)/2);if(Math.abs(p.x-d.rx)<d.w/2+r&&p.y>d.ry-d.h-r&&p.y<d.ry+r&&d.w*d.h<bf){b=d;bf=d.w*d.h}}return b}
cv.onpointerdown=e=>{if(e.button===2)return;Ton.an();if(document.activeElement)document.activeElement.blur();const p=zuWelt(e),d=trifft(p);if(!d){waehle(null);return}zug={id:d.i,pid:e.pointerId,sx:e.clientX,sy:e.clientY,ox:d.rx-p.x,oy:d.ry-p.y,x:d.rx,y:d.ry,aktiv:false,fest:d.sp||d.si.some(Boolean)};cv.setPointerCapture(e.pointerId)};
cv.onpointermove=e=>{if(!zug||zug.pid!==e.pointerId)return;if(!zug.aktiv&&!zug.fest&&Math.hypot(e.clientX-zug.sx,e.clientY-zug.sy)>8){zug.aktiv=true;waehle(null)}const p=zuWelt(e);zug.x=p.x+zug.ox;zug.y=Math.min(p.y+zug.oy,W.wasser.length?860:600)};
cv.onpointerup=cv.onpointercancel=e=>{if(!zug||zug.pid!==e.pointerId)return;if(zug.aktiv){sende({t:'zieh',id:zug.id,x:Math.round(zug.x),y:Math.round(zug.y)});sende({t:'los'})}else waehle(gewaehlt===zug.id?null:zug.id);zug=null};
function waehle(i){gewaehlt=i;const m=$('#dingmenue');m.replaceChildren();const d=dinge.get(i);m.hidden=!d;if(!d)return;m.append(el('strong','',d.n));
  if(d.sp){m.append(el('span','',d.r?'Gehört zur Mission':'Fest verbaut'));return}
  const b=(t,f,k)=>{const q=el('button',k,t);q.onclick=()=>{f();waehle(null)};m.append(q)};
  if(d.t.has('fahrzeug')||d.t.has('reitbar'))b(d.t.has('fahrzeug')?'Einsteigen':'Reiten',()=>sende({t:'reit',id:i}));
  if(Math.max(d.w,d.h)<=135&&!d.t.has('schwer'))b('Nehmen',()=>sende({t:'nimm',id:i}));b('Löschen',()=>sende({t:'weg',id:i}),'rot');menueOrt()}
function menueOrt(){const d=dinge.get(gewaehlt),m=$('#dingmenue');if(!d)return;const x=(d.rx-cam.x)*skala+bw/2,y=(d.ry-d.h-cam.y)*skala+bh/2-14;m.style.left=Math.max(110,Math.min(bw-110,x))+'px';m.style.top=Math.max(130,Math.min(bh-90,y))+'px'}

/* ---------- Steuerung ---------- */
const TASTE={ArrowLeft:'l',a:'l',ArrowRight:'r',d:'r',ArrowUp:'o',w:'o',' ':'o',ArrowDown:'u',s:'u'};
const imDialog=()=>document.activeElement&&/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)||document.querySelector('dialog[open]');
addEventListener('keydown',e=>{if(imDialog()||e.ctrlKey||e.metaKey||e.altKey)return;const k=TASTE[e.key]||TASTE[e.key.toLowerCase()];Ton.an();
  if(k){e.preventDefault();if(k==='o'&&!e.repeat)springe();tasten[k]=1;return}if(e.repeat)return;const q=e.key.toLowerCase();
  if(q==='enter'||q==='t'){e.preventDefault();oeffneWort()}else if(q==='c'){e.preventDefault();oeffneWort(true)}else if(q==='q')sende({t:'nimm'});else if(q==='f')sende({t:'wirf'});else if(q==='r')sende({t:'reit'});else if((q==='delete'||q==='backspace')&&gewaehlt)sende({t:'weg',id:gewaehlt});else if(q==='escape')waehle(null)});
addEventListener('keyup',e=>{const k=TASTE[e.key]||TASTE[e.key.toLowerCase()];if(k)tasten[k]=0});addEventListener('blur',()=>{for(const k in tasten)tasten[k]=0});
for(const b of document.querySelectorAll('[data-t]')){const k=b.dataset.t;b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);if(k==='o')springe();tasten[k]=1;b.classList.add('an')};b.onpointerup=b.onpointercancel=()=>{tasten[k]=0;b.classList.remove('an')};b.oncontextmenu=e=>e.preventDefault()}
$('#nehmen').onclick=()=>sende({t:'nimm'});$('#werfen').onclick=()=>sende({t:'wirf'});$('#reiten').onclick=()=>sende({t:'reit'});
function knoepfe(){const h=ICH&&meinDing();$('#nehmen').textContent=h?'Ablegen':'Nehmen';$('#werfen').hidden=!h;$('#nehmen').hidden=!h}
function kontext(){const s=meinSitz&&dinge.get(meinSitz);let nah=!!s;if(!s)for(const d of dinge.values())if(!d.sp&&(d.t.has('fahrzeug')||d.t.has('reitbar'))&&Math.abs(d.rx-ich.x)<d.w/2+110&&Math.abs(d.ry-ich.y)<180){nah=true;break}
  $('#reiten').hidden=!nah;$('#reiten').textContent=s?'Absteigen':'Aufsteigen';$('#runter').hidden=!(s&&(s.t.has('luft')||s.t.has('fliegt')))&&!W.wasser.length;knoepfe();aktionsKnoepfe()}

/* ---------- Worteingabe ---------- */
let sagen=false;const verlauf=JSON.parse(localStorage.getItem('verlauf')||'[]');
const n=s=>s.toLowerCase().replace(/ä/g,'ae').replace(/ö/g,'oe').replace(/ü/g,'ue').replace(/ß/g,'ss');
function oeffneWort(chat=false){sagen=chat;$('#wortleiste').hidden=false;$('#wortknopf').hidden=$('#sagknopf').hidden=true;const w=$('#wort');w.value='';w.placeholder=chat?'Was willst du sagen?':'z. B. fliegender Döner';$('#wortlos').textContent=chat?'Sagen':'Her damit';w.focus();vorschlaege()}
function schliesseWort(){$('#wortleiste').hidden=true;$('#wortknopf').hidden=$('#sagknopf').hidden=false;$('#wort').blur();$('#vorschlaege').replaceChildren();for(const k in tasten)tasten[k]=0}
function bildchen(d,g=44){const s=sticker(d.d,d.c,d.w,d.h),c=el('canvas');c.width=c.height=g*2;c.style.width=c.style.height=g+'px';const m=Math.min(g*2/(d.w+18),g*2/(d.h+18)),k=c.getContext('2d');k.drawImage(s.cv,g-s.w*m/2,g-(d.h/2+s.rand)*m,s.w*m,s.h*m);return c}
function vorschlaege(){const l=$('#vorschlaege');l.replaceChildren();if(sagen)return;const roh=$('#wort').value,teile_=roh.split(' '),w=n(teile_.pop()||'');let t;
  if(w.length<1)t=[...new Set(verlauf)].slice(0,8).map(x=>({text:x,d:WOERTER.find(q=>q.n===x)}));
  else{const a=[],b=[];for(const d of WOERTER){const q=d.q||(d.q=n(d.n));if(q.startsWith(w))a.push(d);else if(w.length>1&&q.includes(w))b.push(d);if(a.length>9)break}t=[...a,...b].slice(0,9).map(d=>({text:[...teile_,d.n].join(' '),name:d.n,d}))}
  for(const v of t){const b=el('button');b.type='button';if(v.d)b.append(bildchen(v.d,38));b.append(el('span','',v.name||v.text));b.onclick=()=>erschaffe(v.text);l.append(b)}}
function erschaffe(s){s=s.trim();if(!s)return schliesseWort();if(sagen)sende({t:'sag',s});else{sende({t:'wort',s});const i=verlauf.indexOf(s);if(i>=0)verlauf.splice(i,1);verlauf.unshift(s);verlauf.length=Math.min(20,verlauf.length);localStorage.setItem('verlauf',JSON.stringify(verlauf))}schliesseWort()}
$('#wortknopf').onclick=()=>{Ton.an();oeffneWort()};$('#sagknopf').onclick=()=>oeffneWort(true);$('#wort').oninput=vorschlaege;$('#wortleiste').onsubmit=e=>{e.preventDefault();erschaffe($('#wort').value)};$('#wortzu').onclick=schliesseWort;$('#wort').onkeydown=e=>{if(e.key==='Escape')schliesseWort()};
function unbekannt(u,v){const h=$('#hinweis');h.replaceChildren(el('span','',`„${u}“ kenne ich noch nicht.`));for(const x of v||[]){const b=el('button','',x);b.onclick=()=>{sende({t:'wort',s:x});h.hidden=true};h.append(b)}const b=el('button','gold','Selber basteln');b.onclick=()=>{h.hidden=true;basteln(u)};h.append(b);h.hidden=false;clearTimeout(hinweis.t);hinweis.t=setTimeout(()=>h.hidden=true,12000)}
function hinweis(s){if(!s)return;const h=$('#hinweis');h.replaceChildren(el('span','',s));h.hidden=false;clearTimeout(hinweis.t);hinweis.t=setTimeout(()=>h.hidden=true,3000+s.length*45)}
function meldung(t,x,d=4000){const m=$('#meldung');m.replaceChildren(el('h2','',t),el('p','',x));m.hidden=false;clearTimeout(meldung.t);meldung.t=setTimeout(()=>m.hidden=true,d);m.onclick=()=>m.hidden=true}

/* ---------- Anzeigen ---------- */
function zeigeZiele(){const z=$('#ziele');z.replaceChildren();if(!W||W.level===null){z.hidden=true;return}z.hidden=false;const k=el('div','kopf');k.append(el('strong','',`${W.level+1}. ${W.name}`));const t=el('button','','Tipp');t.onclick=()=>sende({t:'tipp'});k.append(t);z.append(k);
  for(const q of W.ziele){const r=el('div','ziel'+(q.ok?' ok':''));r.append(el('b',q.w===0?'luis':q.w===1?'jimmy':'beide',q.w===0?'Luis':q.w===1?'Jimmy':'Beide'),el('span','',q.t));z.append(r)}
  if(W.ziele.every(q=>q.ok)&&!W.fertig)z.append(el('div','ziel gold','Schnappt euch zusammen das Goldene Nug!'))}
function gesichtBild(a,g=40){const c=el('canvas');c.width=c.height=g*2;c.style.width=c.style.height=g+'px';const k=c.getContext('2d');k.translate(g,g*3.55);k.scale(g/27,g/27);figur(k,a,{});return c}
function zeigeLeute(){const b=$('#leute');b.replaceChildren();for(const nn of['luis','jimmy']){const p=leute.get(nn),d=el('div','leut'+(p?'':' weg'));d.id='leut-'+nn;d.append(p?gesichtBild(p.look):el('i','','?'));const t=el('div');t.append(el('strong','',gross(nn)));const l=el('div','leben');l.append(el('u'));t.append(p?l:el('small','','offline'));if(p)t.append(el('small','geld'));d.append(t);b.append(d)}zeigeLeben();zeigeStand()}
function zeigeLeben(){for(const p of leute.values()){const u=$(`#leut-${p.n} u`);if(u)u.style.width=Math.max(0,p.hp)+'%'}}
function ueberlagerung(){const u=$('#pause'),anderer=ICH&&ICH.name==='luis'?'Jimmy':'Luis';u.replaceChildren();u.hidden=true;
  const zeig=(t,x,...b)=>{u.append(el('h2','',t),el('p','',x),...b);u.hidden=false},k=(t,f,c)=>{const b=el('button',c,t);b.onclick=f;return b};
  if(ersetzt)return zeig('Woanders angemeldet','Du spielst gerade auf einem anderen Gerät.',k('Hier weiterspielen',()=>location.reload(),'gold'));
  if(!offen)return zeig('Verbindung weg','Ich versuche es gleich wieder …');
  if(W&&W.pause)return zeig(`Warte auf ${anderer}`,'Missionen laufen nur, wenn ihr beide online seid. Euer Stand bleibt so lange stehen.',k('Zurück ins freie Spiel',()=>sende({t:'wahl',n:null})));
  const w=Object.entries(wahl);if(w.length){const[nn,lv]=w.find(([a])=>a!==ICH.name)||w[0],m=ICH.missionen[lv];$('#menue').close();
    if(nn===ICH.name)zeig(`Mission ${lv+1} vorgeschlagen`,`Warte, bis ${anderer} zusagt …`,k('Abbrechen',()=>sende({t:'nichtwahl'})));else zeig(`${gross(nn)} will los!`,`Mission ${lv+1}: ${m.name}. Bist du dabei?`,k('Bin dabei',()=>sende({t:'wahl',n:lv}),'gold'),k('Nö',()=>sende({t:'nichtwahl'})))}}
function siegtafel(){const s=$('#sieg'),nr=W.level;if(nr===null)return;s.replaceChildren(el('h2','','High Five!'),el('p','',`Mission ${nr+1} geschafft: ${W.name}. ${geschafft.size} von ${ICH.missionen.length} Nugs gesammelt.`));
  if(nr+1<ICH.missionen.length){const b=el('button','gold','Nächste Mission');b.onclick=()=>{s.hidden=true;sende({t:'wahl',n:nr+1})};s.append(b)}else s.append(el('p','','Ihr habt alle Missionen durch. Legenden.'));const f=el('button','','Freies Spiel');f.onclick=()=>sende({t:'wahl',n:null});s.append(f);s.hidden=false}

/* ---------- Dialoge ---------- */
const api=async(m,u,d)=>{const r=await fetch(u,{method:m,headers:{'Content-Type':'application/json','X-CSRF-Token':ICH.csrf},body:JSON.stringify(d||{})}),j=await r.json();if(!r.ok)throw Error(j.error||'Das hat nicht geklappt.');return j};
const auf=q=>{for(const d of document.querySelectorAll('dialog[open]'))d.close();for(const k in tasten)tasten[k]=0;$(q).showModal()};
for(const d of document.querySelectorAll('dialog'))d.onclick=e=>{if(e.target===d||e.target.closest('[data-zu]'))d.close()};
$('#menueknopf').onclick=()=>{Ton.an();const l=$('#missionen');l.replaceChildren();ICH.missionen.forEach((m,i)=>{const b=el('button','mission'+(geschafft.has(i)?' ok':''));b.append(el('b','',i+1),el('span','',m.name),el('small','',geschafft.has(i)?'Nug geholt':'offen'));b.onclick=()=>{$('#menue').close();sende({t:'wahl',n:i})};l.append(b)});$('#musik').textContent=Ton.beat()?'Musik aus':'Musik an';$('#frei').hidden=W.level===null;auf('#menue')};
$('#frei').onclick=()=>{$('#menue').close();sende({t:'wahl',n:null})};$('#musik').onclick=()=>{$('#musik').textContent=Ton.beat(!Ton.beat())?'Musik aus':'Musik an'};
$('#leeren').onclick=()=>{if(confirm('Alle Dinge in dieser Welt löschen? Das gilt für euch beide.')){sende({t:'leeren'});$('#menue').close()}};
$('#abmelden').onclick=async()=>{await api('POST','/api/logout');location.reload()};$('#hilfeknopf').onclick=()=>auf('#hilfe');
$('#pwform').onsubmit=async e=>{e.preventDefault();const f=e.target;try{await api('PATCH','/api/passwort',{alt:f.alt.value,neu:f.neu.value});f.reset();hinweis('Passwort geändert.');$('#hilfe').close()}catch(x){$('#pwfehler').textContent=x.message}};
/* Aussehen */
let look;
$('#lookknopf').onclick=()=>{look={...leute.get(ICH.name).look};lookBau();auf('#look')};
function lookBau(){const w=$('#lookwahl');w.replaceChildren();const titel={frisur:'Frisur',bart:'Bart',oben:'Oberteil',hose:'Hose',kopf:'Kopf',brille:'Brille',kette:'Kette',extra:'Extra'};
  const farbe=(k,t,liste)=>{const z=el('div','zeile');z.append(el('span','',t));for(const f of liste||[]){const b=el('button','farbe'+(look[k]===f?' an':''));b.style.background=f;b.ariaLabel=t+' '+f;b.onclick=()=>{look[k]=f;lookBau()};z.append(b)}const i=el('input');i.type='color';i.value=look[k];i.ariaLabel=t+' frei wählen';i.oninput=()=>{look[k]=i.value;lookMal()};z.append(i);w.append(z)};
  const art=k=>{const z=el('div','zeile');z.append(el('span','',titel[k]));for(const[a,t]of Object.entries(LOOK[k])){const b=el('button',look[k]===a?'an':'',t);b.onclick=()=>{look[k]=a;lookBau()};z.append(b)}w.append(z)};
  farbe('haut','Haut',LOOKFARBEN.haut);art('frisur');farbe('haar','Haarfarbe',LOOKFARBEN.haar);art('bart');art('oben');farbe('obenfarbe','Oberteil-Farbe');art('hose');farbe('hosenfarbe','Hosen-Farbe');farbe('schuhe','Schuhe');art('kopf');farbe('kopffarbe','Kopf-Farbe');art('brille');art('kette');art('extra');lookMal()}
function lookMal(){const c=$('#lookbild'),k=c.getContext('2d');k.setTransform(1,0,0,1,0,0);k.clearRect(0,0,c.width,c.height);k.translate(c.width/2,c.height-24);k.scale(3.5,3.5);figur(k,look,{})}
$('#lookspeichern').onclick=async()=>{try{await api('PUT','/api/aussehen',look);$('#look').close();hinweis('Sieht gut aus!')}catch(x){hinweis(x.message)}};
/* Lexikon */
async function lade(){const r=await fetch('/api/ich',{cache:'no-store'});if(!r.ok)return location.reload();ICH=await r.json();WOERTER=await(await fetch('/api/woerter')).json()}
$('#lexknopf').onclick=async()=>{await lade();const a=ICH.zahlen;$('#lexzahl').textContent=`Benutzt: Luis ${a.luis||0}, Jimmy ${a.jimmy||0} von ${ICH.gesamt} Dingen. Mit Adjektiven und Zusammensetzungen gehen noch viel mehr.`;$('#lexsuche').value='';lexikon();auf('#lexikon')};
const guck=new IntersectionObserver(l=>{for(const e of l)if(e.isIntersecting){guck.unobserve(e.target);e.target.prepend(bildchen(e.target.d,46))}});
function lexikon(){const l=$('#lexliste'),s=n($('#lexsuche').value.trim()),e=new Set(ICH.entdeckt);l.replaceChildren();guck.disconnect();for(const d of WOERTER){if(s&&!n(d.n).includes(s))continue;const b=el('button',(e.has(d.n)?'da':'')+(d.e?' eigen':''));b.append(el('span','',d.n));b.d=d;b.onclick=()=>{$('#lexikon').close();erschaffe(d.n)};l.append(b);guck.observe(b)}}
$('#lexsuche').oninput=lexikon;
/* Basteln */
let bvorlage=null;$('#bastelknopf').onclick=()=>basteln('');
function basteln(name){const f=$('#bastelform');f.reset();f.elements.name.value=name;bvorlage=WOERTER.find(d=>d.n==='Hund');f.vorlage.value='Hund';$('#bastelfehler').textContent='';const t=$('#basteltags');t.replaceChildren();for(const[k,x]of Object.entries(ICH.basteltags)){const l=el('label'),i=el('input');i.type='checkbox';i.value=k;l.append(i,x);t.append(l)}vorlage();auf('#basteln')}
function vorlage(){const f=$('#bastelform'),d=WOERTER.find(q=>n(q.n)===n(f.vorlage.value.trim()));if(d&&d!==bvorlage||d&&!f.dataset.f){bvorlage=d;const c=d.c.split(' ').map(x=>x.length===4?'#'+[...x.slice(1)].map(y=>y+y).join(''):x);f.f1.value=c[0];f.f2.value=c[1]||dunkler(c[0]);f.dataset.f=1}bastelMal()}
function bastelMal(){const f=$('#bastelform');if(!bvorlage)return;const c=bvorlage.c.split(' ');c[0]=f.f1.value;c[1]=f.f2.value;$('#bastelbild').replaceChildren(bildchen({...bvorlage,c:c.join(' ')},120))}
{const f=$('#bastelform');f.vorlage.oninput=()=>{const l=$('#formen');if(!l.children.length)for(const d of WOERTER){const o=el('option');o.value=d.n;l.append(o)}vorlage()};f.f1.oninput=f.f2.oninput=bastelMal;
 f.onsubmit=async e=>{e.preventDefault();try{const r=await api('POST','/api/basteln',{name:f.elements.name.value,vorlage:f.vorlage.value,farben:[f.f1.value,f.f2.value],groesse:+f.groesse.value,tags:[...f.querySelectorAll('#basteltags input:checked')].map(x=>x.value)});await lade();$('#basteln').close();sende({t:'wort',s:r.name})}catch(x){$('#bastelfehler').textContent=x.message}}}

document.addEventListener('visibilitychange',()=>{for(const k in tasten)tasten[k]=0});
lade().then(()=>{verbinde();requestAnimationFrame(bild)});
