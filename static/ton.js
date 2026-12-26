'use strict';
/* Alle Geräusche und der Lofi-Beat entstehen live per WebAudio, keine Audiodateien. */
const Ton=(()=>{let c,laut,musik=false,naechst=0,takt=0,uhr;
  const an=()=>{if(!c){const A=window.AudioContext||window.webkitAudioContext;if(!A)return false;c=new A();laut=c.createGain();laut.gain.value=.32;laut.connect(c.destination)}if(c.state==='suspended')c.resume();return true};
  const ton=(f,d=.12,art='triangle',v=.5,ziel,t0=0)=>{if(!c)return;const t=c.currentTime+t0,o=c.createOscillator(),g=c.createGain();o.type=art;o.frequency.setValueAtTime(f,t);if(ziel)o.frequency.exponentialRampToValueAtTime(ziel,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g).connect(laut);o.start(t);o.stop(t+d)};
  let rb;const rausch=(d=.2,f=900,v=.5,t0=0,typ='lowpass')=>{if(!c)return;if(!rb){rb=c.createBuffer(1,c.sampleRate,c.sampleRate);const a=rb.getChannelData(0);for(let i=0;i<a.length;i++)a[i]=Math.random()*2-1}
    const t=c.currentTime+t0,q=c.createBufferSource(),b=c.createBiquadFilter(),g=c.createGain();q.buffer=rb;b.type=typ;b.frequency.value=f;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);q.connect(b).connect(g).connect(laut);q.start(t,Math.random()*.5);q.stop(t+d)};
  const S={plopp(){ton(260,.14,'sine',.6,720)},puff(){rausch(.22,1400,.35)},spring(){ton(300,.13,'square',.1,560)},mampf(){for(let i=0;i<3;i++)rausch(.06,2200,.4,i*.09)},bumm(){rausch(.9,420,1.2);ton(110,.6,'sine',.9,32)},
    schuss(){rausch(.12,2600,.6);ton(420,.1,'square',.16,90)},hieb(){rausch(.1,3200,.3,0,'highpass')},treff(){ton(170,.1,'square',.2,70)},aua(){ton(420,.16,'sawtooth',.16,180)},ko(){[400,320,240,150].forEach((f,i)=>ton(f,.18,'square',.16,0,i*.13))},
    zauber(){[523,659,784,1047].forEach((f,i)=>ton(f,.2,'sine',.3,0,i*.06))},zisch(){rausch(.5,5000,.35,0,'highpass')},wolke(){rausch(.8,700,.3)},ziel(){[392,523,659].forEach((f,i)=>ton(f,.24,'triangle',.45,0,i*.09))},
    sieg(){[392,494,587,784,988,1175].forEach((f,i)=>ton(f,.42,'triangle',.42,0,i*.11))},nein(){ton(190,.15,'square',.13,150)},klirr(){for(let i=0;i<4;i++)ton(1800+Math.random()*1600,.12,'sine',.2,0,i*.03)},blitz(){rausch(.4,3000,.9);ton(900,.2,'sawtooth',.2,80)},musik(){[330,392,494].forEach((f,i)=>ton(f,.3,'triangle',.3,0,i*.1))},wasser(){rausch(.35,1200,.4)},schluck(){ton(500,.4,'sine',.4,50)},funke(){rausch(.08,4000,.4,0,'highpass')},nug(){[784,988,1319].forEach((f,i)=>ton(f,.5,'sine',.3,0,i*.12))}};
  Object.assign(S,{geld(){ton(1250,.07,'square',.09);ton(1680,.2,'square',.09,0,.07)},kasse(){ton(900,.06,'square',.12);ton(1350,.22,'square',.12,0,.08);rausch(.08,5000,.2,.02,'highpass')},warn(){ton(740,.09,'square',.09,900)},rolle(){rausch(.25,1100,.28)},nhieb(){rausch(.1,2400,.22,0,'highpass')},laden(){for(const t of[0,.45,.85])rausch(.05,3200,.4,t,'bandpass')},
    paff(){for(let i=0;i<3;i++)rausch(.04,5000,.25,i*.09,'highpass');rausch(.7,2600,.12,.4,'bandpass');rausch(.8,700,.2,1.4)},gluck(){for(let i=0;i<4;i++)ton(230+i*35,.1,'sine',.35,120,i*.22)},herz(){ton(660,.12,'sine',.25);ton(880,.2,'sine',.25,0,.1)},umfall(){rausch(.16,500,.6,.25);ton(130,.18,'sine',.5,50,.25)},daneben(){rausch(.16,3000,.22,0,'highpass')},zensiert(){ton(1000,.7,'square',.12)}});
  S.atem=()=>rausch(.7,900,.7);S.asche=S.puff;S.sag=()=>ton(620,.06,'sine',.2,760);
  /* eigene kleine Akkordfolge */
  const AK=[[146.8,220,261.6,349.2],[196,246.9,293.7,392],[130.8,196,246.9,329.6],[174.6,220,261.6,329.6]];
  const plan=()=>{while(naechst<c.currentTime+.25){const t=naechst-c.currentTime,s=takt%16,a=AK[(takt>>4)%4],sw=s%2?.035:0;
      if(s===0||s===7||s===10){ton(95,.16,'sine',.55,42,t)}if(s===4||s===12)rausch(.13,1900,.24,t);if(s%2===0||s===15)rausch(.03,7000,.07,t+sw,'highpass');
      if(s===0||s===6)a.forEach(f=>ton(f,1.1,'triangle',.07,0,t));if([3,8,11,14].includes(s)&&(takt*7%5)<3)ton(a[(takt*3)%4]*2,.35,'sine',.09,0,t+sw);if(s===0||s===9)ton(a[0]/2,.5,'triangle',.24,0,t);
      naechst+=60/78/4;takt++}};
  return{an,spiel(n){if(c&&S[n]&&c.currentTime)S[n]()},beat(x){if(x===undefined)return musik;musik=x&&an();clearInterval(uhr);if(musik){naechst=c.currentTime+.1;uhr=setInterval(plan,80)}return musik}}
})();
