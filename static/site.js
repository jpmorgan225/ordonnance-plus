(()=>{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt()+';');
const calme=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- La croix lumineuse : 27 x 27 diodes, comme une vraie enseigne ---------- */
const N=27,A=9,B=17,CAR={'0':'3e4549513e','1':'00427f4000','2':'4261514946','3':'2141454b31','4':'1814127f10','5':'2745454539','6':'3c4a494930','7':'0171090503','8':'3649494936','9':'064949291e',':':'00363600',',':'00503000',D:'7f4141221c',E:'7f49494941',G:'3e4149497a',A:'7e1111117e',R:'7f09192946',K:'7f08142241',M:'7f020c027f',' ':'000000'};
let texte='';const heure=()=>new Date().toISOString().slice(11,16);
const colonnes=t=>[...t].flatMap(c=>[...(CAR[c]||'').match(/../g)||[],'00'].map(h=>parseInt(h,16)));
function croix(c){const x=c.getContext('2d'),p=c.width/N;let t0=0,msg='',col=[];
 const nuit=()=>document.documentElement.dataset.moment==='nuit';
 const peindre=f=>{x.clearRect(0,0,c.width,c.height);x.fillStyle=nuit()?'#06122b':'#0c2b2b';const r=p*.5;x.beginPath();x.roundRect(A*p-r,0,(N-2*A)*p+2*r,N*p,p);x.roundRect(0,A*p-r,N*p,(N-2*A)*p+2*r,p);x.fill();
  for(let i=0;i<N;i++)for(let j=0;j<N;j++){if((i<A||i>B)&&(j<A||j>B))continue;const v=f(i,j);x.fillStyle=v>.04?`rgba(62,240,150,${Math.min(1,v)})`:'rgba(120,220,180,.13)';x.beginPath();x.arc((i+.5)*p,(j+.5)*p,p*.36,0,7);x.fill()}};
 const bord=(i,j)=>{const h=i>=A&&i<=B,w=j>=A&&j<=B;return h&&!w?Math.min(i-A,B-i,j,N-1-j):w&&!h?Math.min(j-A,B-j,i,N-1-i):9};
 const ecrit=dec=>(i,j)=>{const k=i-dec,l=j-10;const bras=j<A||j>B;if(bras)return bord(i,j)===0?.9:0;return l>=0&&l<7&&col[k]>>l&1?1:0};
 if(calme){msg=heure();col=colonnes(msg);const d=Math.round((N-col.length+1)/2);peindre(ecrit(d));return}
 let avant=0;const tour=t=>{requestAnimationFrame(tour);if(t-avant<55||document.hidden)return;avant=t;if(!t0)t0=t;const e=t-t0;
  if(e<2600){const o=e/190;peindre((i,j)=>{const d=Math.max(Math.abs(i-13),Math.abs(j-13));return .25+.75*Math.max(0,Math.cos((d-o*1.6)*.55))});return}
  if(!msg){msg=texte||heure()+'   DE GARDE';col=colonnes(msg)}
  const pas=Math.floor((e-2600)/62);peindre(ecrit(N-pas));if(pas>N+col.length){t0=t;msg=''}};
 requestAnimationFrame(tour);c.relance=()=>{t0=0;msg=''}}
$$('[data-croix]').forEach(croix);

/* ---------- Autour de moi ---------- */
const km=(a,b,c,d)=>{const r=Math.PI/180,h=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 12742*Math.asin(Math.sqrt(h))};
const dit=d=>d<.95?Math.max(50,Math.round(d*20)*50)+' m':d.toFixed(d<10?1:0).replace('.',',')+' km';
const tel=t=>t.replace(/(..)(?=.)/g,'$1 ');const NOMS={};$$('a[href^="/pharmacie-de-garde/"]').forEach(a=>{NOMS[a.pathname.split('/').pop()]=($('b',a)||a).textContent.trim()});
const nomLieu=l=>NOMS[l]||(l?l.replace(/(^|-)./g,m=>m.toUpperCase()):'');
const TEL='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.600 3h3.200l1.700 4.600-2.200 1.700a12 12 0 0 0 5.400 5.400l1.700-2.200L21 14.200v3.200A3.400 3.400 0 0 1 17.400 21 14.800 14.800 0 0 1 3 6.600 3.400 3.400 0 0 1 6.600 3z"/></svg>';
const carte=(p,un)=>`<article class="ph${un?' premiere':''}"><div class="ph-tete"><h3>${esc(p.nom)}</h3>${p.d!=null?`<span class="km">${dit(p.d)}</span>`:''}</div><p class="ou">${esc([nomLieu(p.lieu),p.repere].filter(Boolean).join('. '))}</p><div class="gestes">${p.tel&&p.tel[0]?`<a class="appel" href="tel:+225${p.tel[0]}">${TEL}${tel(p.tel[0])}</a>`:''}<a class="route" target="_blank" rel="noopener" href="https://www.google.com/maps/${p.lat?`dir/?api=1&destination=${p.lat},${p.lon}`:'search/?api=1&query='+encodeURIComponent(p.nom+' '+nomLieu(p.lieu)+" Côte d'Ivoire")}">Itinéraire</a></div></article>`;
const cadre=$('[data-resultats]'),bts=$$('[data-localiser]');const message=(t,e)=>$$('[data-message]').forEach(m=>{m.textContent=t;m.classList.toggle('erreur',!!e)});
/* La garde finit le samedi à 8 h (Abidjan = UTC), le lendemain du jour « fin ». Une page restée ouverte se recharge. */
const finie=f=>!f||Date.now()>=Date.parse(f+'T00:00:00Z')+32*36e5;
const FIN=document.documentElement.dataset.fin;if(FIN&&!finie(FIN)){const voir=()=>finie(FIN)&&location.reload();setInterval(voir,30000);addEventListener('pageshow',voir);document.addEventListener('visibilitychange',voir)}
const charger=()=>fetch('/donnees.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(D=>finie(D.fin)?{...D,fin:null,garde:[]}:D);
async function montrer(pos,defile){let D;try{D=await charger()}catch{return message('Connexion impossible. Vérifiez votre réseau, puis réessayez.',1)}
 const {latitude:a,longitude:o}=pos.coords,m=l=>l.map(p=>p.lat?{...p,d:km(a,o,p.lat,p.lon)}:p);
 const autres=m(D.autres).sort((x,y)=>x.d-y.d),g=m(D.garde),pres=g.filter(p=>p.d!=null).sort((x,y)=>x.d-y.d);
 if(!autres[0]||autres[0].d>60)return message('Vous semblez être loin des villes que nous connaissons. Choisissez une commune plus bas.',1);
 const ici=(autres.find(p=>p.lieu&&p.d<6)||{}).lieu,flou=g.filter(p=>p.d==null&&p.lieu===ici),proche=pres.filter(p=>p.d<40).slice(0,6);
 const net=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/pharmacie|\b(de|du|des|la|le|les|l|d)\b|[^a-z0-9]/g,''),noms=new Set(g.flatMap(p=>[p.lat+','+p.lon,net(p.nom)])),jour=autres.filter(p=>!noms.has(p.lat+','+p.lon)&&!noms.has(net(p.nom))).slice(0,6);
 cadre.innerHTML=(proche.length||flou.length?`<h2 class="resume">De garde près de vous</h2><div class="liste">${proche.map((p,i)=>carte(p,!i)).join('')}</div>`+(flou.length?`<h3 class="groupe">Aussi de garde : ${esc(nomLieu(ici))}, distance inconnue</h3><div class="liste">${flou.map(p=>carte(p)).join('')}</div>`:''):`<h2 class="resume">Pas de pharmacie de garde connue près de vous</h2><p>${D.fin?'Aucune à moins de 40 km dans notre liste.':"La liste de cette semaine n'est pas encore arrivée."}</p>`)
 +`<p class="prudence"><strong>Appelez avant de partir.</strong> Notre liste ne contient pas toutes les pharmacies de garde. Distances à vol d'oiseau.</p><h3 class="groupe">Les autres pharmacies à côté</h3><p class="petit">Elles ne sont pas dans notre liste de garde : à voir en journée.</p><ul class="simples">${jour.map(p=>`<li><a target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${p.lat},${p.lon}">${esc(p.nom)}, ${dit(p.d)}</a></li>`).join('')}</ul>`;
 cadre.hidden=false;const l=$('[data-liste]');if(l)l.hidden=true;message(pos.coords.accuracy>1500?'Position peu précise : les distances sont approximatives.':'Classées depuis votre position.');
 bts.forEach(b=>$('span',b).textContent='Actualiser ma position');
 if(proche[0]){texte=dit(proche[0].d).toUpperCase();$$('[data-croix]').forEach(c=>c.relance&&c.relance())}
 if(defile){cadre.scrollIntoView({behavior:calme?'auto':'smooth',block:'start'});cadre.focus({preventScroll:true})}}
function localiser(defile){if(!navigator.geolocation)return message('Votre téléphone ne donne pas sa position. Choisissez une commune.',1);
 bts.forEach(b=>b.disabled=true);message('Recherche de votre position…');
 const fin=()=>bts.forEach(b=>b.disabled=false);
 navigator.geolocation.getCurrentPosition(p=>{fin();montrer(p,defile)},e=>{fin();message(e.code===1?"Position refusée. Autorisez-la dans les réglages du navigateur, ou choisissez une commune.":'Position introuvable. Activez le GPS et réessayez, ou choisissez une commune.',1)},{enableHighAccuracy:true,timeout:12000,maximumAge:120000})}
bts.forEach(b=>b.addEventListener('click',()=>localiser(true)));
if(bts.length&&document.body.classList.contains('accueil')&&navigator.permissions)navigator.permissions.query({name:'geolocation'}).then(p=>{if(p.state==='granted')localiser(false)}).catch(()=>{});
})();
