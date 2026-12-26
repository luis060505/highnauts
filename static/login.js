'use strict';
document.querySelector('#anmelden').onsubmit=async e=>{e.preventDefault();const b=e.target.querySelector('button'),f=document.querySelector('#fehler');b.disabled=true;f.textContent='';
  try{const s=await(await fetch('/api/session',{cache:'no-store'})).json(),r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':s.csrf},body:JSON.stringify(Object.fromEntries(new FormData(e.target)))}),j=await r.json();if(!r.ok)throw Error(j.error);location.replace('/')}
  catch(x){f.textContent=x instanceof TypeError?'Keine Verbindung. Versuch es noch mal.':x.message||'Anmelden fehlgeschlagen.';b.disabled=false}};
