'use strict';
/* Spielfiguren: komplett aus Formen, laufend animiert und frei anpassbar. Raster 100x100, Füße bei y=100. */
const LOOK={
 frisur:{mittel:'Mittelkurz',kurz:'Kurz',scheitel:'Scheitel',locken:'Locken',lang:'Lang',zopf:'Dutt',afro:'Afro',iro:'Iro',buzz:'Buzzcut',glatze:'Glatze'},
 bart:{nix:'Ohne',baby:'Babyface',schnurr:'Schnurrbart',stoppel:'Stoppeln',voll:'Vollbart',ziegen:'Kinnbart',lang:'Zauselbart'},
 oben:{hemd:'Offenes Hemd',shirt:'Shirt',hanf:'Hanfshirt',hoodie:'Hoodie',puffer:'Pufferjacke',trainer:'Trainingsjacke',leder:'Lederjacke',anzug:'Sakko',hawaii:'Hawaiihemd',weste:'Weste',frei:'Oberkörperfrei'},
 hose:{jeans:'Jeans',jogger:'Jogger',anzug:'Stoffhose',cargo:'Cargo',shorts:'Shorts',boxer:'Boxershorts'},
 kopf:{nix:'Ohne',kappe:'Kappe',beanie:'Beanie',kapuze:'Kapuze',sturm:'Sturmhaube',bucket:'Fischerhut',stirnband:'Stirnband',cowboy:'Cowboyhut',krone:'Krone',zauber:'Zauberhut'},
 brille:{nix:'Ohne',sonne:'Sonnenbrille',lese:'Lesebrille',schnell:'Schnelle Brille',herz:'Herzbrille'},
 kette:{nix:'Ohne',gold:'Goldkette',silber:'Silberkette',blatt:'Hanfkette',dick:'Dicker Klunker'},
 extra:{nix:'Ohne',bauchtasche:'Bauchtasche',rucksack:'Rucksack',umhang:'Umhang',fluegel:'Flügel',joint:'Joint im Mund',zahn:'Goldzahn'}};
const LOOKFARBEN={haut:['#f6d2b4','#e9b489','#e0a880','#dba27a','#c68a5e','#a56a42','#7c4a2c','#57331f','#8fd87a','#b8a0f0'],
 haar:['#17131f','#3a2417','#6a4022','#a0662e','#e0b458','#f4ecd8','#c8442a','#ff6ab0','#4a8aff','#4fd06a']};

function figur(k,a,z={}){
  const{lauf=0,phase=0,luft=0,hand=0,blink=0,sitzt=0,high=0,pose=null}=z,H=a.haut,HD=dunkler(H,26),O=a.obenfarbe,OD=dunkler(O,26),F=a.haar;
  const sw=lauf?Math.sin(phase)*11:0,wipp=lauf?-Math.abs(Math.cos(phase))*2.2:Math.sin(performance.now()/520)*.7;
  for(const rand of[true,false]){const s=new Stift(k,100,100,rand);s.lw=2.6;
    const bein=(x,d,v)=>{const kn=sitzt?[x,73,x+14,78,x+14,90]:luft?[x,73,x+d*.4,84,x-5+d*.3,93]:[x,73,x+d*.5,85,x+d,95],n=kn.length;
      const kurz=a.hose==='shorts'||a.hose==='boxer';s.l(kn,kurz?H:a.hosenfarbe,a.hose==='cargo'?13:11);if(kurz)s.l([kn[0],kn[1],(kn[0]+kn[2])/2,(kn[1]+kn[3])/2],a.hosenfarbe,14);
      if(a.hose==='jogger')s.L([kn[0]+3,kn[1],kn[2]+3,kn[3]],'#ffffffcc',2);
      s.e(kn[n-2]+3,kn[n-1]+2,8,4.6,a.schuhe)};
    const arm=(x,d,vorn)=>{const fest=pose&&(vorn?pose.arm:pose.hinten),p=fest?[x,55,...fest]:vorn&&hand?[x,55,x+11,63,x+24,60]:luft?[x,55,x+(vorn?12:-12),48]:[x,55,x+(vorn?4:-4)+d*.4,64,x+d*.8+(vorn?3:-3),72],n=p.length;
      if(a.oben==='frei'||a.oben==='weste')s.l(p,H,8);else{s.l(p,vorn?O:OD,a.oben==='puffer'?12:9);if(a.oben==='trainer')s.L(p,'#ffffffcc',2)}
      s.o(p[n-2]+(fest?1:0),p[n-1]+(fest?0:luft?-2:2),fest?5.6:5,H)};
    k.save();k.translate(0,wipp*.6);
    if(a.extra==='umhang')s.g([38,50,62,50,56-sw*.4,94,18-sw*.6,92],'#c8243a',0);
    if(a.extra==='fluegel'){s.g([42,54,10,34,4,58,26,72],'#fff',1);s.g([44,56,20,42,14,66,34,74],'#e8ecff',1)}
    if(a.extra==='rucksack')s.r(24,50,18,26,7,'#3a8a5a');
    arm(39,-sw,0);k.restore();bein(45,-sw,0);bein(55,sw,1);k.save();k.translate(0,wipp);
    /* Oberkörper */
    s.r(35,47,30,30,9,a.oben==='frei'?H:O);
    if(a.oben==='hemd'||a.oben==='hawaii'){s.G([46,47,60,47,53,68],H);s.L([46,48,53,68,60,48],TINTE,1.8);s.L([53,68,53,77],TINTE,1.4);if(a.bart!=='nix'||a.oben==='hemd'){s.L([51,54,53,57],F,1.2);s.L([55,55,54,59],F,1.2)}if(a.oben==='hawaii')for(const[x,y]of[[40,54],[42,68],[62,62],[60,73]])blatt(s,x,y,5,'#ffe14d')}
    if(a.oben==='hanf')blatt(s,51,66,10,'#5fe05f');
    if(a.oben==='hoodie'||a.oben==='puffer'){s.e(50,49,13,4.5,OD);if(a.oben==='puffer')for(const y of[57,65,72])s.L([37,y,63,y],OD,2.4);else s.r(42,64,17,8,4,OD)}
    if(a.oben==='trainer'){s.L([53,48,53,76],TINTE,1.8);s.L([39,50,38,74],'#ffffffcc',2)}
    if(a.oben==='leder'||a.oben==='anzug'){s.G([47,47,60,47,54,64],a.oben==='anzug'?'#fff':'#e8e8f0');s.L([47,48,54,66,60,48],TINTE,1.8);if(a.oben==='anzug')s.G([52,49,56,49,55,62,53,62],'#c8243a')}
    if(a.oben==='weste'){s.G([45,47,61,47,58,77,48,77],H);s.L([45,48,48,77]);s.L([61,48,58,77])}
    if(a.oben==='frei'){s.L([46,57,51,58],HD,2);s.L([55,58,60,57],HD,2);s.L([53,63,53,71],HD,1.6)}
    if(a.kette!=='nix'){const kf=a.kette==='silber'?'#dfe6f5':a.kette==='blatt'?'#5fe05f':'#ffd23f';s.B(53,49,8,.15,3,TINTE,a.kette==='dick'?5.4:4);s.B(53,49,8,.15,3,kf,a.kette==='dick'?3.6:2.2);if(a.kette==='blatt')blatt(s,53,62,6,kf);else if(!rand)s.O(53,58,a.kette==='dick'?4.4:2.6,kf)}
    if(a.extra==='bauchtasche'){s.L([37,50,63,68],TINTE,3);s.r(48,60,14,9,3,'#15131c');s.L([50,63,60,63],'#ffd23f',1.4)}
    /* Kopf */
    if(a.frisur==='lang'&&a.kopf!=='sturm')s.g([28,14,72,14,72,52,60,56,32,56,26,40],F,1);
    if(a.frisur==='afro'&&a.kopf==='nix')s.o(50,22,29,F);
    if(a.kopf==='kapuze')s.o(50,29,26,OD);
    s.o(50,30,20.5,a.kopf==='sturm'?a.kopffarbe:H);
    if(a.kopf==='sturm')s.R(37,23,32,11,5,H);else{s.o(31,33,4,H);if(a.bart==='baby'){s.E(50,38,19,12.5,H);s.E(41,37.5,4.6,2.9,'#ff7f7f66');s.E(67,37.5,3.6,2.9,'#ff7f7f66')}}
    /* Gesicht, blickt leicht nach rechts */
    const ay=29,roh=high?'#ffc0c0':'#fff';
    for(const x of[47,61]){if(blink)s.L([x-3,ay,x+3,ay],TINTE,2);else{s.o(x,ay,4.6,roh);s.O(x+1.3,ay+(high?1:0),2.4,TINTE);if(high)s.G([x-5,ay-5,x+5,ay-5,x+5,ay-.6,x-5,ay-.6],HD)}}
    if(a.kopf!=='sturm'){s.L([42,22.5,50,22],F,2.6);s.L([58,22,65,22.8],F,2.6);
      if(a.bart==='voll')s.G([31,34,40,40,52,38,62,38,69,34,66,47,54,52.5,42,49],F,1);
      if(a.bart==='lang')s.g([33,37,52,39,68,37,64,54,54,66,44,56],F,1);
      if(a.bart==='stoppel')for(let i=0;i<14;i++)s.O(39+i*2,43+Math.sin(i*2.1)*2.6,.8,F);
      if(a.bart==='ziegen')s.G([50,45,59,45,55,53],F,1);
      s.E(57,35.5,2.6,1.8,HD);
      if(a.bart==='schnurr')s.G([46,39.5,55,36.8,64,39.5,60,41.5,55,39.6,50,41.5],F);
      if(pose&&pose.mund)s.E(59,42,3,2.6,TINTE);else s.B(55,38.5,6,.35,2.5,a.bart==='voll'?'#fff':TINTE,2);if(a.extra==='zahn')s.O(57,44,1.8,'#ffd23f')}
    if(a.extra==='joint')s.l([59,43,70,41],'#fff8e6',3.4),s.O(71,41,2,'#ff7a1a');
    if(a.brille==='sonne'){s.r(41,24.5,12,9,3,'#15131c');s.r(55,24.5,12,9,3,'#15131c');s.L([31,28,41,27],TINTE,2.2);s.L([44,27,47,31],'#ffffffaa',1.6);s.L([58,27,61,31],'#ffffffaa',1.6)}
    if(a.brille==='lese'){s.B(47,29,6.4,0,7,TINTE,2);s.B(61,29,6.4,0,7,TINTE,2)}
    if(a.brille==='schnell')s.g([33,25,69,23,71,30,56,34,53,30,46,34],'#ff5aa8');
    if(a.brille==='herz')for(const x of[47,61])s.g([x,27,x+7,21,x+7,30,x,36,x-7,30,x-7,21],'#ff4f7b',1);
    /* Haare */
    const mitHut=!['nix','stirnband','krone'].includes(a.kopf);
    if(a.kopf!=='sturm'&&a.kopf!=='kapuze'&&!mitHut){
      if(a.frisur==='mittel')s.g([29,34,26,20,33,8,42,6,50,2,60,5,70,8,73,20,69,24,64,16,57,21,51,14,44,22,38,18,35,28],F,0);
      if(a.frisur==='kurz')s.g([29,29,29,14,42,7,58,7,71,15,70,23,56,17,38,18],F,1);
      if(a.frisur==='scheitel')s.g([29,31,27,14,42,3,62,4,75,16,70,24,48,15,36,22],F,1);
      if(a.frisur==='locken')for(const[x,y]of[[31,22],[35,13],[43,8],[52,7],[61,10],[68,17]])s.o(x,y,7,F);
      if(a.frisur==='lang')s.g([28,34,27,14,44,5,62,6,73,18,71,26,58,15,38,20],F,1);
      if(a.frisur==='zopf'){s.o(42,4,7,F);s.g([29,29,30,12,46,7,64,10,71,20,58,17,38,18],F,1)}
      if(a.frisur==='iro')s.g([40,14,36,2,44,6,46,-6,54,3,60,-5,63,7,70,4,66,16],F,0);
      if(a.frisur==='buzz')s.G([30,26,31,13,44,8,60,9,70,18,70,23,54,18,38,20],F+'cc',1)}
    else if(mitHut&&a.kopf!=='sturm'&&a.kopf!=='kapuze'&&a.frisur!=='glatze')s.G([30,24,37,22,35,35,30,34],F);
    const K=a.kopffarbe;
    if(a.kopf==='kappe'){s.g([29,23,29,8,46,2,66,6,71,22],K,1);s.r(56,17,26,6,3,dunkler(K))}
    if(a.kopf==='beanie'){s.g([28,22,30,4,48,-4,68,3,72,22],K,1);s.r(28,16,44,8,3,dunkler(K))}
    if(a.kopf==='kapuze')s.B(50,30,21,3,6.3,O,8);
    if(a.kopf==='bucket'){s.g([33,17,37,3,63,3,67,17],K);s.g([22,24,33,14,67,14,78,24],dunkler(K,12))}
    if(a.kopf==='stirnband')s.r(29.5,14,41,6.5,3,K);
    if(a.kopf==='cowboy'){s.g([34,16,36,-2,50,5,64,-2,66,16],K);s.e(50,17,33,4.6,K)}
    if(a.kopf==='krone')s.g([32,14,29,-5,41,4,50,-9,59,4,71,-5,68,14],'#ffd23f');
    if(a.kopf==='zauber'){s.g([33,15,56,-26,67,15],K);s.e(50,16,30,4.4,K);s.O(50,2,3,'#ffd23f')}
    arm(62,sw,1);k.restore()}
}
