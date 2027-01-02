(()=>{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt()+';'),calme=matchMedia('(prefers-reduced-motion:reduce)').matches;
const ic=n=>`<svg aria-hidden="true"><use href="#i-${n}"/></svg>`,sans=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();

/* La garde finit le samedi à 8 h (Abidjan = UTC), le lendemain du jour « fin ». Une page restée ouverte se recharge. */
const finie=f=>!f||Date.now()>=Date.parse(f+'T00:00:00Z')+32*36e5;
const FIN=document.documentElement.dataset.fin;if(FIN&&!finie(FIN)){const voir=()=>finie(FIN)&&location.reload();setInterval(voir,30000);addEventListener('pageshow',voir);document.addEventListener('visibilitychange',voir)}

/* ---------- Recherche d'une commune ou d'un quartier ---------- */
const LIEUX=$$('[data-lieux] a').map(a=>({n:a.textContent,h:a.getAttribute('href'),s:sans(a.textContent+' '+(a.dataset.aussi||''))})),NOMS=Object.fromEntries(LIEUX.map(l=>[l.h.split('/').pop(),l.n]));
{const q=$('[data-cherche]'),u=$('#propositions');if(q){
 const ferme=()=>{u.hidden=true;q.setAttribute('aria-expanded','false')},ouvre=()=>{const v=sans(q.value).replace(/[^a-z0-9]/g,'');if(!v)return ferme();
  /* « n'dotré », « ndotre » et « n dotre » donnent le même lieu : on compare sans espace, tiret ni apostrophe, depuis chaque mot. */
  const r=LIEUX.filter(l=>l.s.split(/[^a-z0-9]+/).some((_,i,m)=>m.slice(i).join('').startsWith(v))).slice(0,10);u.innerHTML=r.length?r.map(l=>`<li><a href="${l.h}">${esc(l.n)}</a></li>`).join(''):'<li class="rien">Pas encore dans notre liste.</li>';u.hidden=false;q.setAttribute('aria-expanded','true')};
 q.addEventListener('input',ouvre);q.addEventListener('focus',ouvre);document.addEventListener('click',e=>e.target.closest('.cherche')||ferme());
 $('.cherche').addEventListener('keydown',e=>{const l=$$('a',u),i=l.indexOf(document.activeElement);if(e.key==='Escape'){q.focus();ferme()}else if(e.key==='Enter'&&e.target===q&&!u.hidden&&l[0])location.href=l[0].href;else if(!u.hidden&&/^Arrow(Up|Down)$/.test(e.key)){e.preventDefault();(e.key==='ArrowDown'?l[i+1]||l[0]:l[i-1]||q)?.focus()}})}}

/* ---------- La carte : chargée après la liste, jamais avant ---------- */
const boite=$('[data-carte]'),fond=boite&&$('.fond',boite);let carte,pretes,stylePret,marques=[];
const large=(a,b,c)=>['interpolate',['exponential',1.5],['zoom'],10,a,14,b,17,c],est=(...k)=>['match',['get','class'],k,true,false];
const STYLE={version:8,glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',sources:{o:{type:'vector',url:'https://tiles.openfreemap.org/planet'}},layers:[
 {id:'fond',type:'background',paint:{'background-color':'#e6eedd'}},
 {id:'bois',type:'fill',source:'o','source-layer':'landcover',filter:est('wood','grass','wetland'),paint:{'fill-color':'#c9deb4'}},
 {id:'parc',type:'fill',source:'o','source-layer':'park',paint:{'fill-color':'#c4dcae'}},
 {id:'eau',type:'fill',source:'o','source-layer':'water',paint:{'fill-color':'#bfe0ea'}},
 {id:'r3',type:'line',source:'o','source-layer':'transportation',minzoom:12.5,filter:est('minor','service','tertiary'),paint:{'line-color':'#f8fbf4','line-width':large(0,3,13)}},
 {id:'r2',type:'line',source:'o','source-layer':'transportation',filter:est('secondary','primary'),layout:{'line-cap':'round'},paint:{'line-color':'#fff','line-width':large(1.2,6,20)}},
 {id:'r1',type:'line',source:'o','source-layer':'transportation',filter:est('trunk','motorway'),layout:{'line-cap':'round'},paint:{'line-color':'#fff','line-width':large(2.4,9,26)}},
 {id:'rues',type:'symbol',source:'o','source-layer':'transportation_name',minzoom:15,layout:{'symbol-placement':'line','text-field':['get','name'],'text-font':['Noto Sans Regular'],'text-size':12},paint:{'text-color':'#5c6e55','text-halo-color':'#fff','text-halo-width':1.5}},
 {id:'lieux',type:'symbol',source:'o','source-layer':'place',minzoom:12.5,filter:est('suburb','quarter','neighbourhood','village'),layout:{'text-field':['get','name'],'text-font':['Noto Sans Regular'],'text-size':13},paint:{'text-color':'#4c5e47','text-halo-color':'#e6eedd','text-halo-width':1.6}}]};
const marge=()=>innerWidth<900?{top:140,bottom:86,left:52,right:52}:{top:150,bottom:90,left:90,right:90};
function cadrer(pts,zoom){if(!pts.length)return;const b=new maplibregl.LngLatBounds;pts.forEach(p=>b.extend(p));carte.fitBounds(b,{padding:marge(),maxZoom:zoom||14.5,animate:!calme&&!!carte.vue,duration:900});carte.vue=1}
const marque=(el,ll,o)=>{const m=new maplibregl.Marker({element:el,...o}).setLngLat(ll).addTo(carte);['role','aria-label','tabindex'].forEach(a=>el.removeAttribute(a));marques.push(m);return m};
const enlever=()=>{marques.forEach(m=>m.remove());marques=[]};
/* L'épingle tourne sur elle-même : elle vit dans une enveloppe que la carte déplace. */
const epingle=(nom,on,clic)=>{const e=document.createElement('div');e.innerHTML=`<button type="button" class="pin${on?' on':''}" aria-label="${esc(nom)}">${ic('croix')}</button>`;if(clic)e.firstChild.onclick=clic;return e};
function depart(){const d=JSON.parse(boite.dataset.carte);enlever();
 if(d.communes){const max=Math.max(0,...d.communes.map(c=>c.c));d.communes.forEach(c=>{const e=document.createElement('div');e.innerHTML=`<a class="nb${c.c===max?' max':''}" href="/pharmacie-de-garde/${c.s}" aria-label="${esc(c.n)} : ${c.c} de garde">${c.c}</a>`;marque(e,[c.x,c.y])});cadrer(d.communes.length?d.communes.map(c=>[c.x,c.y]):[[-4.09,5.25],[-3.88,5.42]])}
 else{const L=$$('[data-avant] .ph');d.points.forEach(p=>marque(epingle(p.n,0,()=>{L[p.i]?.scrollIntoView({behavior:calme?'auto':'smooth',block:'center'})}),[p.x,p.y],{anchor:'bottom',offset:[0,-9]}));cadrer(d.points.length?d.points.map(p=>[p.x,p.y]):[d.centre],d.points.length?14.5:12)}}
function chargerCarte(){return pretes||=new Promise((ok,non)=>{const s=document.createElement('script');s.src='/static/maplibre.js?v=5';s.onload=ok;s.onerror=non;document.head.append(s)}).then(()=>{
 carte=new maplibregl.Map({container:fond,style:STYLE,center:[-3.99,5.34],zoom:10.5,maxZoom:17,attributionControl:false,cooperativeGestures:true,dragRotate:false,pitchWithRotate:false,fadeDuration:0,locale:{'CooperativeGesturesHandler.WindowsHelpText':'Ctrl + molette pour zoomer','CooperativeGesturesHandler.MacHelpText':'⌘ + molette pour zoomer','CooperativeGesturesHandler.MobileHelpText':'Deux doigts pour bouger la carte'}});
 stylePret=new Promise(ok=>carte.once('style.load',ok));carte.touchZoomRotate.disableRotation();fond.removeAttribute('aria-hidden');$('canvas',fond).setAttribute('aria-label','Carte des pharmacies')}).catch(e=>{pretes=null;throw e})}
let trouve=false;if(boite&&!navigator.connection?.saveData){const go=()=>chargerCarte().then(()=>trouve||depart()).catch(()=>{});addEventListener('load',()=>(window.requestIdleCallback||setTimeout)(go,{timeout:1500}))}

/* ---------- La plus proche ---------- */
const dist=(a,b,c,d)=>{const r=Math.PI/180,h=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 12742*Math.asin(Math.sqrt(h))};
const km=d=>d<.95?[Math.max(50,Math.round(d*20)*50),'m']:[d.toFixed(d<10?1:0).replace('.',','),'km'],tel=t=>t.replace(/(..)(?=.)/g,'$1 ');
const nomLieu=l=>NOMS[l]||$('h1').textContent.replace(/^.* (à|au|aux) /,'');
const route=p=>'https://www.google.com/maps/'+(p.lat?`dir/?api=1&destination=${p.lat},${p.lon}`:'search/?api=1&query='+encodeURIComponent(p.nom+' '+nomLieu(p.lieu)+" Côte d'Ivoire"));
const ou=p=>esc([p.lieu&&nomLieu(p.lieu),p.repere].filter(Boolean).join('. '));
const cadre=$('[data-resultats]'),bts=$$('[data-localiser]'),mot=$('[data-message]');
const dire=(t,e)=>{mot.hidden=!t;mot.textContent=t;mot.classList.toggle('erreur',!!e);if(e)mot.scrollIntoView({block:'center',behavior:calme?'auto':'smooth'})};
const charger=()=>fetch('/donnees.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(D=>finie(D.fin)?{...D,fin:null,garde:[]}:D);
const net=t=>sans(t).replace(/pharmacie|\b(de|du|des|la|le|les|l|d)\b|[^a-z0-9]/g,'');
let ici,liste=[];
function fiche(i){const p=liste[i],[n,u]=km(p.d);$('.une',cadre).innerHTML=`<div class="une-t"><p class="km">${n}<small>${u}</small></p><span class="etiq">De garde</span></div><h2>${esc(p.nom)}</h2><p>${ou(p)}</p><div class="duo">${p.tel[0]?`<a class="cta" href="tel:+225${p.tel[0]}"><i>${ic('tel')}</i>${tel(p.tel[0])}</a>`:''}<a class="rond" target="_blank" rel="noopener" href="${route(p)}" aria-label="Itinéraire vers ${esc(p.nom)}">${ic('route')}</a></div>`;
 $$('.fiches button',cadre).forEach((b,k)=>b.setAttribute('aria-pressed',k===i));
 if(!carte)return;const clavier=fond.contains(document.activeElement)&&document.activeElement.matches('.pin');enlever();const m=document.createElement('div');m.innerHTML='<div class="moi"></div>';marque(m,ici);
 liste.forEach((q,k)=>{const x=marque(epingle(q.nom,k===i,()=>fiche(k)),[q.lon,q.lat],{anchor:'bottom',offset:[0,k===i?-12:-9]});if(k===i)x.getElement().style.zIndex=2});
 const trait={type:'Feature',geometry:{type:'LineString',coordinates:[ici,[p.lon,p.lat]]}},pose=()=>{const s=carte.getSource('trait');if(s)return s.setData(trait);carte.addSource('trait',{type:'geojson',data:trait});carte.addLayer({id:'trait',type:'line',source:'trait',layout:{'line-cap':'round'},paint:{'line-color':'#0d1512','line-width':5,'line-dasharray':[.1,2]}})};
 if(clavier)$('.pin.on',fond)?.focus({preventScroll:true});stylePret.then(pose);cadrer([ici,[p.lon,p.lat]],15.5)}
async function montrer(pos,defile){let D;try{D=await charger()}catch{return dire('Connexion impossible. Vérifiez votre réseau, puis réessayez.',1)}
 const {latitude:a,longitude:o}=pos.coords,m=l=>l.map(p=>p.lat?{...p,d:dist(a,o,p.lat,p.lon)}:p),autres=m(D.autres).sort((x,y)=>x.d-y.d),g=m(D.garde),pres=g.filter(p=>p.d!=null).sort((x,y)=>x.d-y.d);
 if(!autres[0]||autres[0].d>60)return defile&&dire('Vous semblez loin des villes que nous connaissons. Cherchez une commune.',1);
 ici=[o,a];liste=pres.filter(p=>p.d<40).slice(0,6);trouve=true;
 const chez=(autres.find(p=>p.lieu&&p.d<6)||{}).lieu,flou=g.filter(p=>p.d==null&&p.lieu===chez),vus=new Set(g.flatMap(p=>[p.lat+','+p.lon,net(p.nom)])),jour=autres.filter(p=>!vus.has(p.lat+','+p.lon)&&!vus.has(net(p.nom))).slice(0,6);
 const commune=flou.length?`<h2${liste.length?' class="apres"':''}>${liste.length?'Aussi de garde':'De garde'} dans votre commune</h2><p class="petit">Nous ne connaissons pas leur position exacte.</p><ul class="lignes">${flou.map(p=>`<li class="ph"><span class="tuile">${ic('croix')}</span><div class="ph-t"><h3>${esc(p.nom)}</h3><p>${esc(p.repere)}</p><p class="ph-b">${p.tel[0]?`<span>${tel(p.tel[0])}</span>`:''}<a target="_blank" rel="noopener" href="${route(p)}">Itinéraire</a></p></div>${p.tel[0]?`<a class="rond" href="tel:+225${p.tel[0]}" aria-label="Appeler ${esc(p.nom)}">${ic('tel')}</a>`:''}</li>`).join('')}</ul>`:'';
 cadre.innerHTML=(liste.length?`<div class="une" aria-live="polite"></div>${liste.length>1?`<div class="fiches" role="group" aria-label="Les plus proches">${liste.map((p,i)=>`<button type="button" data-i="${i}"><b>${esc(p.nom.replace(/^Pharmacie (?=[A-Z0-9É])/,''))}</b><span>${km(p.d).join(' ')}</span></button>`).join('')}</div>`:''}`:flou.length?'':`<h2>Pas de pharmacie de garde connue près de vous</h2><p class="petit">${D.fin?'Aucune à moins de 40 km dans notre liste.':"La liste de cette semaine n'est pas encore arrivée."}</p>`)
 +(liste.length?'':commune)+`<p class="prudence"><strong>Appelez avant de partir.</strong> Notre liste est partielle. Distances à vol d'oiseau.${pos.coords.accuracy>1500?' Votre position est peu précise.':''}</p>`
 +(liste.length?commune:'')
 +`<h2 class="apres">Les autres pharmacies à côté</h2><p class="petit">Hors de notre liste de garde : à voir en journée.</p><ul class="simples">${jour.map(p=>`<li><a target="_blank" rel="noopener" href="${route(p)}">${esc(p.nom)}, ${km(p.d).join(' ')}</a></li>`).join('')}</ul>`;
 cadre.hidden=false;$('[data-avant]').hidden=true;dire('');$$('.fiches button',cadre).forEach(b=>b.onclick=()=>fiche(+b.dataset.i));
 if(liste.length)fiche(0);if(defile){scrollTo({top:0,behavior:calme?'auto':'smooth'});cadre.focus({preventScroll:true})}
 chargerCarte().then(()=>liste.length?fiche($$('.fiches button',cadre).findIndex(b=>b.getAttribute('aria-pressed')==='true')<0?0:$$('.fiches button',cadre).findIndex(b=>b.getAttribute('aria-pressed')==='true')):(enlever(),cadrer([ici],13))).catch(()=>{})}
function localiser(defile){if(!navigator.geolocation)return dire('Votre téléphone ne donne pas sa position. Cherchez une commune.',1);
 bts.forEach(b=>b.disabled=true);const fin=()=>bts.forEach(b=>b.disabled=false);if(defile)dire('Recherche de votre position…');
 navigator.geolocation.getCurrentPosition(p=>{fin();montrer(p,defile)},e=>{fin();if(defile)dire(e.code===1?'Position refusée. Autorisez-la dans les réglages du navigateur, ou cherchez une commune.':'Position introuvable. Activez le GPS et réessayez, ou cherchez une commune.',1)},{enableHighAccuracy:true,timeout:12000,maximumAge:120000})}
bts.forEach(b=>b.addEventListener('click',()=>localiser(true)));
if(bts.length&&location.pathname==='/'&&navigator.permissions)navigator.permissions.query({name:'geolocation'}).then(p=>{if(p.state==='granted')localiser(false)}).catch(()=>{});
})();
