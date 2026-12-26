'use strict';
/* Kämpfen, Benutzen, Dienstleistungen und die passenden Animationen. Baut auf spiel.js und figur.js auf. */
let Stand={hitze:0,pvp:false,rekord:0,welle:null,leute:{}},nutzZiel=null,redeZiel=null,haelt=null,hauT=0,dienst=null;
const sprech=new Map(),wer=x=>x===ICH.name?ich:leute.get(x),mix=(a,b,t)=>a+(b-a)*t,glatt=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)},imWagen=()=>meinSitz&&dinge.get(meinSitz);
const text=(x,y,s,c,r=22)=>teile.push({x,y,vx:(Math.random()-.5)*50,vy:-130,l:.9,m:.9,r,c,z:s,g:120});
const rauch=(x,y,f,c='#eef4e8',n=1)=>{for(let i=0;i<n;i++)teil(x,y,{c,g:-46,r:7+Math.random()*9,l:1.5,w:1,v:20}),teile.length&&(teile[teile.length-1].vx=f*(70+Math.random()*90))};

/* ---------- Ereignisse vom Server ---------- */
const AKTION={
  schuss([,x,y,x2,art,y2,w,nr]){const c={kugel:'#ffe14d',heiss:'#ff7a1a',eis:'#bff0ff',wasser:'#4ab8ff',weed:'#6ae86a',liebe:'#ff6ab0',strom:'#8ff',knall:'#ffb02b'}[art]||'#d8a0ff',f=x2<x?-1:1,d=Math.hypot(x2-x,y2-y),t=Math.max(.05,d/2400),u={kug:1,x0:x,y0:y,x2,y2,l:t,m:t,c,b:art==='kugel'?4:9};
    teile.push(u,{blitzer:1,x,y,l:.07,m:.07,c,g:0,a:Math.atan2(y2-y,x2-x)});const q=typeof w==='string'?wer(w):dinge.get(w);if(q){q.rueck=.14;q.ziel=Math.atan2(y2-y,Math.abs(x2-x))}
    if(art==='kugel'&&!nr)teile.push({x,y:y-4,vx:-f*(70+Math.random()*60),vy:-190,l:.7,m:.7,r:3,c:'#e8b83a',g:900});
    if(w===ICH.name)ruettel=Math.max(ruettel,3);setTimeout(()=>{if(W)viele(art==='wasser'?9:5,x2,y2,{c,v:190,r:art==='kugel'?4:7})},t*1000)},
  hieb([,n,art,k]){const q=wer(n);if(q)q.hau={art,k,l:{faust:.24,stich:.22,hieb:.32,wucht:.5,saege:.13}[art]||.3,m:{faust:.24,stich:.22,hieb:.32,wucht:.5,saege:.13}[art]||.3}},
  treff([,x,y,n,k,id]){const d=dinge.get(id);if(d)d.weiss=.13;text(x,y-14,(k?'KRIT ':'')+n,k?'#ffb02b':'#fff',k?30:Math.min(30,17+n/6));viele(k?12:5,x,y,{c:k?'#ffb02b':'#fff',v:260,r:5});if(n>30)ruettel=Math.max(ruettel,6)},
  aua([,n,d]){const q=wer(n);if(!q)return;q.weiss=.15;viele(5,mx(q,n),my(q,n)-50,{c:'#ff4f6a',v:220});if(d)text(mx(q,n),my(q,n)-100,'-'+d,'#ff6a7a',24);if(n===ICH.name)ruettel=Math.max(ruettel,7)},
  akt([,n,v,d,id]){const q=wer(n);if(!q)return;q.akt={v,l:d,m:d,id};const h=dinge.get(id);if(v==='Nachladen'&&h)h.lad=performance.now()+d*1000;Ton.spiel({Rauchen:'paff',Trinken:'gluck',Essen:'mampf',Einwerfen:'mampf',Ziehen:'zisch',Nachladen:'laden',Werfen:'hieb',Heilen:'herz',Anziehen:'puff','Spülen':'wasser'}[v]||'');if(v==='Essen'||v==='Snacken')q.akt.kruemel=1},
  rolle([,n]){const q=wer(n);if(q&&n!==ICH.name)q.rolle=.42;if(q)viele(6,mx(q,n),my(q,n),{c:PAPIER,v:70})},
  daneben([,n]){const q=wer(n);if(q)text(mx(q,n),my(q,n)-90,'Ausgewichen!','#8affd8',20)},
  mag([,id,n]){const d=dinge.get(id);if(d){d.m=n;d.lad=0}},
  geld([,x,y,n]){text(x,y,(n>0?'+':'')+n+' €',n>0?'#7dff8a':'#ff8a8a',22)},
  stand([,s]){Stand=s;zeigeStand()},
  welle([,n,t,s]){meldung(t,s,3200);Ton.spiel(t.startsWith('Schluss')?'ko':'ziel')},
  umfall([,x,y,d,c,w,h,f]){teile.push({umf:1,d,c,w,h,x,y,vx:f*170,vy:-260,l:1.1,m:1.1,g:900,f,yb:y})},
  warn([,i]){const d=dinge.get(i);if(d)d.warn=.5},
  nhieb([,i,f]){const d=dinge.get(i);if(d){d.schlag=.24;d.f=f}},
  nsag([,i,s]){if(sprech.size<4||sprech.has(i))sprech.set(i,{s,bis:performance.now()+3200})},
  npuste([,i]){const d=dinge.get(i);if(d)d.pust=1.6},
  herz([,x,y]){viele(6,x,y,{s:40,z:'♥',c:'#ff5a8a',g:-120,v:60,r:22,l:1.3})},
  zensiert([,x,y]){teile.push({balken:1,x,y,l:3.4,m:3.4});for(let i=0;i<5;i++)setTimeout(()=>AKTION.herz([0,x,y-60]),i*550)}
};
const mx=(q,n)=>n===ICH.name?ich.x:q.rx,my=(q,n)=>n===ICH.name?ich.y:q.ry;
/* Zusätzliche Teilchen: Kugeln, Mündungsfeuer, Umfaller, Zensurbalken. true = fertig gezeichnet */
function sonderteil(p,dt,a){
  if(p.kug){const t=1-a,t0=Math.max(0,t-.22);K.globalAlpha=1;K.strokeStyle=p.c;K.lineWidth=p.b;K.beginPath();K.moveTo(mix(p.x0,p.x2,t0),mix(p.y0,p.y2,t0));K.lineTo(mix(p.x0,p.x2,t),mix(p.y0,p.y2,t));K.stroke();K.strokeStyle='#fff';K.lineWidth=p.b*.4;K.stroke();return true}
  if(p.blitzer){K.save();K.globalAlpha=1;K.translate(p.x,p.y);K.rotate(p.a);for(const[r,c]of[[26,p.c],[14,'#fff']]){K.fillStyle=c;K.beginPath();for(let i=0;i<14;i++){const w=i/14*6.283,q=r*(i%2?.45:1)*(Math.cos(w)>0?1.35:.7);K.lineTo(Math.cos(w)*q,Math.sin(w)*q)}K.fill()}K.restore();return true}
  if(p.umf){p.vy+=p.g*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;if(p.y>p.yb){p.y=p.yb;p.vy*=-.3;p.vx*=.5}const s=sticker(p.d,p.c,p.w,p.h);K.save();K.globalAlpha=Math.min(1,a*2.2);K.translate(p.x,p.y-p.w*.25);K.rotate(p.f*Math.min(1.57,(1-a)*5));K.drawImage(s.cv,-s.w/2,-p.h*.75-s.rand,s.w,s.h);K.restore();return true}
  if(p.balken){const q=Math.min(1,(p.m-p.l)*7,p.l*4);K.save();K.globalAlpha=1;K.translate(p.x,p.y);K.rotate(-.07+Math.sin(p.l*20)*.015);K.scale(q,q);K.fillStyle='#000';K.fillRect(-150,-34,300,68);zeichen('ZENSIERT',0,2,42);K.restore();return true}
  return false}

/* ---------- Posen ---------- */
const MUND=[61,41];
/* Liefert Armhaltung im 100er-Raster der Figur, Lage und Drehung des gehaltenen Dings. */
function pose(q,hand){
  const waffe=hand&&hand.t.has('schuss'),P={arm:null,hinten:null,rot:0,h:[87,61],mund:0,dreh:0,vor:0,glut:0};
  if(hand){P.arm=waffe?[74,60,87,55]:[73,63,86,60];P.h=waffe?[90,55]:[87,61]}
  if(waffe){const r=(q.rueck||0)/.14,z=q.rueck>0?q.ziel||0:0;P.h=[92-r*8,55-r*3];P.arm=[75-r*4,58,88-r*8,55-r*2];P.rot=z-r*.16}
  const k=q.akt;
  if(k&&k.l>0){const t=1-k.l/k.m,zu=glatt(t/.18)*(1-glatt((t-.62)/.2));
    if(hand&&k.id===hand.i){
      if(k.v==='Rauchen'){const gross=hand.h>44;P.h=[mix(87,gross?74:MUND[0]+7,zu),mix(61,gross?58:MUND[1]+3,zu)];P.arm=[mix(73,74,zu),mix(63,60,zu),...P.h];P.mundstueck=zu*(gross?0:1);P.hoch=gross?zu:0;P.mund=t>.16?1:0;P.glut=t>.2&&t<.6?1:0;P.aus=t>.64&&t<.98}
      else if(k.v==='Trinken'){P.h=[mix(87,75,zu),mix(61,44,zu)];P.arm=[78,58,...P.h];P.rot=-1.75*zu;P.mund=zu>.5;P.dreh=-.1*zu}
      else if(k.v==='Essen'||k.v==='Einwerfen'){const b=k.v==='Essen'?Math.abs(Math.sin(t*9.4)):zu;P.h=[mix(87,69,b),mix(61,46,b)];P.arm=[78,60,...P.h];P.mund=b>.5}
      else if(k.v==='Ziehen'){P.h=[mix(87,70,zu)+Math.sin(t*60)*zu,mix(61,42,zu)];P.arm=[78,58,...P.h];P.dreh=.14*zu}
      else if(k.v==='Nachladen'){P.rot=-.7*Math.sin(t*3.14);P.hinten=[60,62,80,mix(70,58,Math.abs(Math.sin(t*7)))]}
      else if(k.v==='Zaubern'||k.v==='Posen'){P.h=[86,mix(61,24,Math.sin(t*3.14))];P.arm=[76,48,...P.h];P.rot=Math.sin(t*12)*.4}
      else{const s=Math.sin(t*3.14);P.h=[mix(87,68,s),mix(61,k.v==='Anziehen'?18:50,s)];P.arm=[78,54,...P.h]}}
    else if(k.v==='Werfen')P.arm=t<.35?[56,38,46,24]:[80,48,98,52];
    else if(k.v!=='Nachladen'&&!hand)P.arm=[76,56,92,54+Math.sin(t*14)*3]}
  const a=q.hau;
  if(a&&a.l>0){const t=1-a.l/a.m,s=Math.sin(Math.min(1,t*1.5)*3.14);P.vor=s*5;
    if(a.art==='faust'){if(a.k===2){P.arm=[mix(74,80,s),mix(66,50,s),mix(76,95,s),mix(70,24,s)];P.dreh=-.16*s}else if(a.k===1){P.hinten=[mix(56,72,s),58,mix(66,103,s),mix(66,50,s)];P.arm=[70,62,74,52]}else{P.arm=[mix(72,80,s),mix(62,53,s),mix(76,106,s),mix(56,50,s)];P.hinten=[52,62,64,54]}P.dreh+=.1*s}
    else if(a.art==='stich'){P.h=[mix(80,108,s),56];P.arm=[78,58,P.h[0]-3,56];P.rot=1.5}
    else if(a.art==='saege'){P.h=[92+Math.random()*3,58+Math.random()*3];P.arm=[76,60,...P.h]}
    else{const u=a.art==='wucht'?glatt((t-.25)/.45):glatt(t/.6),um=a.k===1;P.rot=um?mix(1.9,-1,u):mix(-1.5,1.9,u);P.h=[mix(66,96,Math.sin(u*3.14)*.6+u*.4),mix(um?70:32,um?36:68,u)];P.arm=[76,52,...P.h];P.dreh=mix(-.12,.16,u);P.bogen=u>.05&&u<.95?[u,um]:0}}
  return P}
/* Hand, gehaltenes Ding, Schwungspur und Rauch, gezeichnet nach der Figur */
function handDing(P,hand,x,y,f,gr,z,q){
  const hx=x+f*(P.h[0]-50)*gr,hy=y+(P.h[1]-100)*gr,klein=hand.h<=70||hand.t.has('schuss');let ox=0,oy=klein?hand.h*.5+(hand.t.has('schuss')?-hand.h*.12:2):hand.h*.22;
  if(P.mundstueck)ox=f*hand.w*.42*P.mundstueck;if(P.hoch)oy=mix(oy,hand.h*.62,P.hoch);
  if(P.bogen){const[u,um]=P.bogen,w=P.rot-1.57,r=(18+Math.min(74,hand.h*.68))*gr;K.save();K.translate(hx,hy);K.scale(f,1);K.globalAlpha=.8*Math.sin(u*3.14);for(const[b,c]of[[16,'#ffffff66'],[6,'#fff']]){K.strokeStyle=c;K.lineWidth=b;K.beginPath();K.arc(0,0,r,um?w:w-1.1,um?w+1.1:w);K.stroke()}K.restore()}
  hand.rx=hx+ox;hand.ry=hy+oy;hand.f=f;K.save();if(P.rot){K.translate(hx,hy);K.rotate(f*P.rot);K.translate(-hx,-hy)}ding(hand,z);K.restore();
  if(P.glut){const gx=hand.rx+f*hand.w*.44,gy=hand.h>44?hand.ry-hand.h*.6:hand.ry-hand.h*.5,g=K.createRadialGradient(gx,gy,0,gx,gy,22);g.addColorStop(0,'#fff2a0');g.addColorStop(.3,'#ff8a2acc');g.addColorStop(1,'#ff5a1a00');K.fillStyle=g;K.fillRect(gx-22,gy-22,44,44);if(Math.random()<.2)rauch(gx,gy-6,f*.2)}
  K.fillStyle=TINTE;K.beginPath();K.arc(hx,hy,6.6*gr,0,7);K.fill();K.fillStyle=(leute.get(q.n||ICH.name)||{look:{haut:'#e9b489'}}).look.haut;K.beginPath();K.arc(hx,hy,4.7*gr,0,7);K.fill()}
function ablauf(q,dt){for(const k of['akt','hau'])if(q[k]&&(q[k].l-=dt)<=0)q[k]=null;for(const k of['rueck','weiss','rolle'])q[k]=Math.max(0,(q[k]||0)-dt)}
/* Bewaffnete Leute zeigen, was sie dabeihaben */
function npcWaffe(d){if(!d.t.has('mensch')||d.d.startsWith('monster')||!(d.t.has('feind')||d.t.has('crew')||d.t.has('bewaffnet')))return;const g=d.h/96,r=(d.rueck||0)/.14,s=Math.sin((d.schlag||0)/.24*3.14);
  let w;if(d.t.has('schuss')){w=sticker('pistole','#4a4f63 #2a2d3a',38,27);K.save();K.translate((25-r*7)*g,(d.warn>0?-44:-33)*g);K.rotate(-r*.25);K.scale(g,g);K.drawImage(w.cv,-w.w/2+10,-w.h/2,w.w,w.h);K.restore()}
  else if(d.t.has('waffe')&&d.d.startsWith('mensch')){w=sticker('stiel','#a8703a #7a4a24',11,54);K.save();K.translate(19*g,-32*g);K.rotate(d.warn>0?-.9:s?1.9*s:.25);K.scale(g,g);K.drawImage(w.cv,-w.w/2,-w.h+w.rand+8,w.w,w.h);K.restore()}}

/* ---------- Steuerung ---------- */
function rollen(){const z=performance.now();if(!W||W.pause||meinSitz||z<(ich.rollCd||0)||hat(ich.st,'eis')||hat(ich.st,'schlaf'))return;ich.rollCd=z+870;ich.rolle=.42;ich.akt=null;Ton.spiel('rolle');sende({t:'rolle'})}
function hauen(z){if(!haelt||z-hauT<70||!W||document.querySelector('dialog[open]'))return;hauT=z;const m={t:'hau'};if(haelt.x!==undefined){m.x=Math.round((haelt.x-bw/2)/skala+cam.x);m.y=Math.round((haelt.y-bh/2)/skala+cam.y);ich.f=m.x>=ich.x?1:-1}sende(m)}
const nutzen=()=>{const h=meinDing();if(!h&&nutzZiel&&!nutzZiel.v[1]&&(nutzZiel.t.has('fahrzeug')||nutzZiel.t.has('reitbar')))return sende({t:'reit',id:nutzZiel.i});sende({t:'nutz',id:nutzZiel&&nutzZiel.i})},reden=()=>{if(redeZiel)sende({t:'nutz',id:redeZiel.i,w:1})};
function sucheZiel(){nutzZiel=redeZiel=null;if(meinSitz)return;let a=1e9,b=1e9;for(const d of dinge.values()){if(d.ha||!d.v)continue;const e=Math.hypot(Math.max(0,Math.abs(d.rx-ich.x)-d.w/2),Math.max(0,Math.abs(d.ry-d.h/2-ich.y+45)-d.h/2));if(e>88)continue;
    const w=d.v[1],n=!d.sp&&Math.max(d.w,d.h)<=135&&!d.t.has('schwer')&&!d.t.has('feind'),r=!d.sp&&(d.t.has('fahrzeug')||d.t.has('reitbar'));if(!w&&!n&&!r)continue;const k=e+Math.abs(d.rx-ich.x)*.4-(d.t.has('lebt')&&w?14:0)+(d.t.has('haus')?26:0);
    if(k<a){a=k;nutzZiel=d}if((w==='Ansprechen'||w==='Reingehen')&&k<b){b=k;redeZiel=d}}}
function aktionsKnoepfe(){sucheZiel();const h=meinDing(),z=nutzZiel,sitz=imWagen();
  $('#nutzen').textContent=h?h.v[0]:z?z.v[1]||(z.t.has('fahrzeug')?'Einsteigen':z.t.has('reitbar')?'Reiten':'Nehmen'):'Nutzen';$('#nutzen').classList.toggle('stark',!!(h||z));
  $('#reden').hidden=!(h&&redeZiel);if(redeZiel)$('#reden').textContent=redeZiel.v[1];
  const w=h&&h.t.has('schuss')?h:sitz&&sitz.t.has('schuss')?sitz:null,b=$('#hauen');let s='Hauen';if(w)s=w.lad>performance.now()?'Lädt …':w.mg?`${w.m??w.mg}/${w.mg}`:'Feuer';b.textContent=s;$('#rollen').hidden=!!sitz}
/* Schild über dem Ding, das „Nutzen“ gerade meint */
function nutzSchild(z){const h=meinDing(),d=h?redeZiel:nutzZiel;if(!d||zug||gewaehlt||document.querySelector('dialog[open]'))return;const t=d.v[1]||(d.t.has('fahrzeug')?'Einsteigen':d.t.has('reitbar')?'Reiten':'Nehmen');zeichen((matchMedia('(pointer:fine)').matches?(h?'G · ':'E · '):'')+t,d.rx,Math.min(d.ry-d.h-20,ich.y-116)-Math.sin(z/260)*3,17,'#8affd8')}
{const b=$('#hauen');b.onpointerdown=e=>{e.preventDefault();Ton.an();b.setPointerCapture(e.pointerId);haelt={};hauT=0;b.classList.add('an')};b.onpointerup=b.onpointercancel=()=>{haelt=null;b.classList.remove('an')};b.oncontextmenu=e=>e.preventDefault()}
$('#rollen').onpointerdown=e=>{e.preventDefault();Ton.an();rollen()};$('#nutzen').onclick=nutzen;$('#reden').onclick=reden;
cv.oncontextmenu=e=>e.preventDefault();addEventListener('blur',()=>haelt=null);
cv.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse')return;if(e.button===2||e.button===0&&!zug){haelt={x:e.clientX,y:e.clientY};hauT=0;cv.setPointerCapture(e.pointerId)}});
cv.addEventListener('pointermove',e=>{if(haelt&&haelt.x!==undefined){haelt.x=e.clientX;haelt.y=e.clientY}});
for(const t of['pointerup','pointercancel'])cv.addEventListener(t,()=>{if(haelt&&haelt.x!==undefined)haelt=null});
addEventListener('keydown',e=>{if(imDialog()||e.ctrlKey||e.metaKey||e.altKey||e.repeat)return;const q=e.key.toLowerCase();if(q==='j')haelt={};else if(q==='shift'||q==='l'||q==='k')rollen();else if(q==='e')nutzen();else if(q==='g')reden()});
addEventListener('keyup',e=>{if(e.key.toLowerCase()==='j')haelt=null});

/* ---------- Anzeige, Dienste, Menü ---------- */
function zeigeStand(){const s=$('#stand');s.replaceChildren();for(const[n,[g,r,k]]of Object.entries(Stand.leute||{})){const e=$(`#leut-${n} .geld`);if(e)e.textContent=`${g} €`+(r>0?` · Weste ${r}`:'')+(Stand.pvp?` · ${k} K.o.`:'')}
  if(Stand.hitze)s.append(el('b','hitze','★'.repeat(Stand.hitze)+'☆'.repeat(5-Stand.hitze)));
  if(Stand.welle){const[n,r,l,t]=Stand.welle;s.append(el('b','',t?(n?`Nächste Welle in ${t}`:`Los in ${t}`):`Welle ${n}: noch ${r}`),el('b','herzen',l>6?`♥ ${l}`:'♥'.repeat(l)))}
  if(Stand.pvp)s.append(el('b','','Duell'));s.hidden=!s.children.length;$('#welleknopf').textContent=Stand.welle?'Stress abbrechen':'Stress im Viertel';$('#welleknopf').title=`Rekord: Welle ${Stand.rekord}`;$('#pvpknopf').textContent=Stand.pvp?'Duell beenden':'Duell starten'}
EMPFANG.dienst=m=>{dienst=m;$('#dienstname').textContent=m.name;$('#dienstgruss').textContent=m.gruss;const l=$('#dienstliste');l.replaceChildren();m.a.forEach(([t,p],i)=>{const b=el('button');b.append(el('span','',t),el('b','',p?p+' €':'gratis'));b.onclick=()=>sende({t:'dienst',id:m.id,n:i});l.append(b)});dienstGeld(m.geld);if(!$('#dienst').open)auf('#dienst')};
EMPFANG.dienstok=m=>{if($('#dienst').open){$('#dienstgruss').textContent=m.s;dienstGeld(m.geld)}else hinweis(m.s);Ton.spiel(m.fehl?'nein':'kasse')};
EMPFANG.look=()=>{$('#dienst').close();$('#lookknopf').click()};
const dienstGeld=g=>{$('#dienstgeld').textContent=g+' €';[...$('#dienstliste').children].forEach((b,i)=>b.classList.toggle('teuer',dienst.a[i][1]>g))};
const menueTut=(k,t,frage)=>$(k).onclick=()=>{if(frage&&!confirm(frage))return;$('#menue').close();sende({t})};
menueTut('#welleknopf','welle');menueTut('#pvpknopf','pvp');menueTut('#viertelknopf','viertel','Das Viertel neu aufbauen? Alles, was gerade rumsteht, verschwindet für euch beide.');
