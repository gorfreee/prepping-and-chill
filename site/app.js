"use strict";
const $=id=>document.getElementById(id);
const fmt=new Intl.NumberFormat("es-ES",{useGrouping:"always"});
const euro=n=>n==null?"—":fmt.format(n)+" €";
const num=n=>n==null?"—":fmt.format(n);
const labels={phase:{pending:"Pendiente de verificar",alert:"Alerta de encaje",reviewed:"Revisión completa",rejected:"Descartado",archived:"Retirado"},availability:{listed:"Ficha localizada",unverified:"No comprobable",withdrawn:"Retirado",rejected:"Descartado",stale:"Revisión caducada"},dwelling:{habitable:"Habitable según anuncio",minor_renovation:"Reforma menor",renovation_unknown:"Reforma sin cuantificar",major_renovation:"Reforma mayor",recreation_building:"Construcción de recreo",land_only:"Solo terreno"},setting:{edge:"Afueras",isolated:"Aislada",town:"Casco urbano"},water:{verified_reliable:"Agua legal y fiable comprobada",claimed_well:"Pozo/manantial anunciado",claimed_network:"Red anunciada",claimed_irrigation:"Regadío anunciado",none:"Sin agua anunciada"},energy:{grid_solar:"Red + solar",solar:"Solar anunciada",grid:"Red eléctrica anunciada",preinstallation:"Preinstalación",none:"Sin energía"},climate:{favorable:"Favorable",moderate:"Moderado",extreme:"Extremo"},legal_status:{verified_residential:"Residencial comprobado",incompatible:"Incompatible"},risk:{acceptable:"Aceptable según comprobación",significant:"Significativo",unacceptable:"Inaceptable"},access:{verified:"Comprobado",claimed:"Anunciado",difficult:"Difícil"}};
const factorLabels={price:"Precio",travel:"Viaje",land:"Terreno",dwelling:"Vivienda",water:"Agua",setting:"Entorno",energy:"Energía",climate:"Clima"};
let data, visible=[], compare=new Set(), map, markers, currentGroup, highlighted=null, mapReady=false;
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e}
function link(text,url){const a=el("a",null,text);a.href=url;a.target="_blank";a.rel="noopener noreferrer";return a}
function button(text,handler,cls){const b=el("button",cls,text);b.type="button";b.addEventListener("click",handler);return b}
function fact(key,v){
  if(v==null)return "Por comprobar";
  if(key.endsWith("_eur"))return euro(v);
  if(key.endsWith("_m2"))return num(v)+" m²";
  if(key.endsWith("_minutes")||key==="travel_minutes_madrid")return num(v)+" min";
  if(typeof v==="boolean")return v?"Sí":"No";
  return labels[key]?.[v]??numOrString(v);
}
function numOrString(v){return typeof v==="number"?num(v):String(v)}
function sourceListing(p){return p.sources.find(s=>s.kind==="listing")}
function calcStats(){
  const p=data.properties;
  $("statTotal").textContent=p.length;
  $("statPotential").textContent=p.filter(x=>["pending","reviewed"].includes(x.evaluation.phase)&&["listed","unverified","stale"].includes(x.evaluation.availability)).length;
  const prices=p.filter(x=>!["archived","rejected"].includes(x.evaluation.phase)).map(x=>x.facts.price_eur).filter(x=>x!=null).sort((a,b)=>a-b);
  const mid=Math.floor(prices.length/2);$("statPrice").textContent=euro(prices.length?(prices.length%2?prices[mid]:(prices[mid-1]+prices[mid])/2):null);
  $("statTowns").textContent=new Set(p.map(x=>x.location.municipality+"|"+x.location.province)).size;
  $("updated").textContent="Catálogo generado: "+data.generated_at.split("-").reverse().join("/");
}
function initMap(){
  if(!window.L||!document.querySelector('link[href*="leaflet.css"]')?.sheet){$("fit").disabled=true;$("mapFallback").textContent="Mapa no disponible. Las fichas y enlaces siguen funcionando.";return}
  $("mapFallback").remove();
  map=L.map("map",{scrollWheelZoom:false}).setView([41.05,-2.3],7);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map);
  markers=L.layerGroup().addTo(map);mapReady=true;
}
function renderMap(fit=false){
  if(!mapReady)return;
  markers.clearLayers(); const groups=new Map();
  for(const p of visible){
    let {lat,lon}=p.location;if(lat==null||lon==null)continue;
    const k=lat+","+lon;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(p);
  }
  const points=[];
  groups.forEach(ps=>{
    const loc=ps[0].location; points.push([loc.lat,loc.lon]);
    const cls=ps.some(p=>["pending","reviewed"].includes(p.evaluation.phase))?"":ps.some(p=>p.evaluation.phase==="alert")?"alert":"other";
    const icon=L.divIcon({className:"custom-icon",html:'<span class="pin '+cls+(ps.some(x=>x.id===highlighted)?" selected":"")+'">'+ps.length+"</span>",iconSize:[32,31],iconAnchor:[16,16]});
    const marker=L.marker([loc.lat,loc.lon],{icon,title:loc.municipality+" · "+ps.length+(ps.length===1?" propiedad":" propiedades"),alt:loc.municipality}).addTo(markers);
    const pop=el("div","map-popup");pop.append(el("strong",null,loc.municipality),el("small",null,"Ubicación aproximada"));
    for(const p of ps)pop.append(button(p.title+" · "+euro(p.facts.price_eur),()=>{highlight(p.id);showDetail(p)}));
    marker.bindPopup(pop);
    if(ps.some(p=>p.id===highlighted))currentGroup=marker;
  });
  if(fit&&points.length){map.fitBounds(points,{padding:[40,40],maxZoom:11});}
}
function highlight(id){highlighted=id;for(const x of $("results").children)x.classList.toggle("highlight",x.dataset.id===id);renderMap(false)}
function locate(p){
  if(!mapReady||p.location.lat==null)return;
  highlight(p.id);map.setView([p.location.lat,p.location.lon],Math.max(map.getZoom(),10));currentGroup?.openPopup()
}
function filters(){
  const q=$("search").value.trim().toLowerCase().normalize("NFD").replace(/\p{Diacritic}/gu,"");
  const area=$("area").value, phase=$("phase").value, water=$("water").value;
  const max=$("maxPrice").value===""?Infinity:Number($("maxPrice").value);
  const min=$("minLand").value===""?0:Number($("minLand").value);
  return data.properties.filter(p=>{
    const f=p.facts;const searchable=[p.title,p.location.municipality,p.location.province,p.location.area,p.summary,...p.strengths,...p.concerns, ...Object.entries(f).map(([k,v])=>fact(k,v))].join(" ").toLowerCase().normalize("NFD").replace(/\p{Diacritic}/gu,"");
    return (!q||searchable.includes(q))&&(!area||p.location.area===area)&&(!phase||p.evaluation.phase===phase)
      &&(max===Infinity||f.price_eur!=null&&f.price_eur<=max)&&(min===0||f.land_m2!=null&&f.land_m2>=min)
      &&(!water||water==="unknown"&&f.water==null||water==="none"&&f.water==="none"||water==="yes"&&f.water!=null&&f.water!=="none");
  });
}
function scoreBar(p){const e=p.evaluation;const row=el("div","score-row");const bar=el("div","score-bar");bar.setAttribute("aria-label","Puntuación "+e.minimum+" a "+e.maximum+" sobre 100");
  const hi=el("span","score-range");hi.style.width=e.maximum+"%";const low=el("span","score-min");low.style.width=e.minimum+"%";bar.append(hi,low);row.append(bar,el("span","score-label",num(e.minimum)+"–"+num(e.maximum)+"/100 · "+e.coverage+"% de cobertura"));return row}
function card(p){
  const f=p.facts,e=p.evaluation,article=el("article","property"+(highlighted===p.id?" highlight":""));article.dataset.id=p.id;
  const head=el("div","property-head"),left=el("div"),title=el("h3","property-title");title.append(button(p.title,()=>showDetail(p)));left.append(title,el("div","location",p.location.municipality+" · "+p.location.province));head.append(left,el("div","price",euro(f.price_eur)));article.append(head);
  const status=el("div","statusline");status.append(el("span","tag "+e.phase,labels.phase[e.phase]),el("span","tag availability",labels.availability[e.availability]));article.append(status);
  const metrics=el("div","metrics");for(const [k,v] of [["Terreno",f.land_m2==null?"—":num(f.land_m2)+" m²"],["Casa",f.built_m2==null?"—":num(f.built_m2)+" m²"],["Agua",fact("water",f.water)],["Madrid → municipio",f.travel_minutes_madrid==null?"—":Math.floor(f.travel_minutes_madrid/60)+" h "+(f.travel_minutes_madrid%60)+" min"]]){let span=el("span");span.append(el("b",null,k+": "),document.createTextNode(v));metrics.append(span)}article.append(metrics,el("p","summary",p.summary),scoreBar(p));
  const actions=el("div","actions"),check=el("input");check.type="checkbox";check.checked=compare.has(p.id);check.setAttribute("aria-label","Comparar "+p.title);check.addEventListener("change",()=>{if(check.checked&&compare.size>=4){check.checked=false;alert("Puedes comparar hasta cuatro inmuebles.");return}check.checked?compare.add(p.id):compare.delete(p.id);renderCompare()});const label=el("label");label.append(check,document.createTextNode("Comparar"));actions.append(label,button("Detalles",()=>showDetail(p),"secondary"));if(p.location.lat!=null&&mapReady)actions.append(button("Mapa",()=>locate(p),"secondary"));actions.append(link("Anuncio ↗",sourceListing(p).url));article.append(actions);return article
}
function render(){
  visible=filters();const sort=$("sort").value;
  if(sort==="travel")visible.sort((a,b)=>(a.facts.travel_minutes_madrid??Infinity)-(b.facts.travel_minutes_madrid??Infinity));
  if(sort==="price")visible.sort((a,b)=>(a.facts.price_eur??Infinity)-(b.facts.price_eur??Infinity));
  if(sort==="land")visible.sort((a,b)=>(b.facts.land_m2??-1)-(a.facts.land_m2??-1));
  if(sort==="recent")visible.sort((a,b)=>b.last_reviewed.localeCompare(a.last_reviewed));
  $("count").textContent="("+visible.length+")";$("loading").hidden=true;
  $("results").replaceChildren(...visible.map(card));if(!visible.length)$("results").append(el("p","empty","Ninguna propiedad coincide con estos filtros. Prueba a ampliarlos."));
  renderMap(true);renderCompare()
}
function rowVals(tbody,label,values,header=false){const tr=el("tr");const th=el("th",null,label);th.scope="row";tr.append(th);for(const v of values){const td=el(header?"th":"td",null,v);if(header)td.scope="col";tr.append(td)}tbody.append(tr)}
function renderCompare(){
  const ps=data.properties.filter(p=>compare.has(p.id));const root=$("compare");root.replaceChildren();
  if(!ps.length){root.append(el("p","empty","Aún no hay propiedades seleccionadas."));return}
  const table=el("table"),head=el("thead"),body=el("tbody");rowVals(head,"Característica",ps.map(p=>p.title),true);rowVals(body,"Municipio",ps.map(p=>p.location.municipality));rowVals(body,"Evaluación",ps.map(p=>labels.phase[p.evaluation.phase]));rowVals(body,"Potencial",ps.map(p=>p.evaluation.minimum+"–"+p.evaluation.maximum+"/100"));rowVals(body,"Cobertura",ps.map(p=>p.evaluation.coverage+"%"));
  for(const [k,label] of Object.entries(data.fields))rowVals(body,label,ps.map(p=>fact(k,p.facts[k])));
  rowVals(body,"Principales alertas",ps.map(p=>p.concerns.join(" · ")));table.append(head,body);root.append(table)
}
function section(root,title,items,cls){root.append(el("h3",null,title));const ul=el("ul",cls);for(const item of items)ul.append(el("li",null,item));if(!items.length)ul.append(el("li",null,"No consta."));root.append(ul)}
function showDetail(p){
  const e=p.evaluation,root=$("detailBody");root.replaceChildren(el("h2",null,p.title),el("p","location",p.location.municipality+" · "+p.location.area+" · Ubicación aproximada"),el("p","price",euro(p.facts.price_eur)),el("p",null,p.summary),el("p",null,labels.phase[e.phase]+" · "+labels.availability[e.availability]+" · Revisado "+p.last_reviewed),scoreBar(p));
  root.append(el("h3",null,"Características y evidencias"));const grid=el("div","detail-grid");
  for(const [k,label] of Object.entries(data.fields)){const cell=el("div","detail-fact");cell.append(el("strong",null,label),el("div",null,fact(k,p.facts[k])));if(p.evidence[k])cell.append(el("small",null,p.evidence[k].note+" ["+p.evidence[k].source+"]"));grid.append(cell)}root.append(grid);
  root.append(el("h3",null,"Desglose del ranking"));const dl=el("dl");for(const [k,v] of Object.entries(e.factors)){dl.append(el("dt",null,factorLabels[k]),el("dd",null,v==null?"Pendiente / "+e.weights[k]:num(v)+" / "+e.weights[k]))}root.append(dl);
  section(root,"A favor",p.strengths);section(root,"Alertas y límites",p.concerns,"risk-list");section(root,"Comprobaciones pendientes",[...e.blockers,...e.pending,...p.next_checks]);
  root.append(el("h3",null,"Fuentes"));const ul=el("ul");for(const s of p.sources){const li=el("li","source-item");li.append(link(s.provider+" ↗",s.url),document.createTextNode(" ["+s.id+"] · "+s.checked_at+" — "+s.note));ul.append(li)}root.append(ul);
  section(root,"Historial de precios",p.price_history.map(h=>h.date+" · "+euro(h.price_eur)+" ["+h.source+"]"));
  section(root,"Historial de disponibilidad",p.status_history.map(h=>h.date+" · "+labels.availability[h.status]+" — "+h.note));
  const dialog=$("detail");if(!dialog.open)dialog.showModal();
}
async function start(){
  try{const response=await fetch("./catalog.json",{cache:"no-cache"});if(!response.ok)throw Error("HTTP "+response.status);data=await response.json();if(!Array.isArray(data.properties))throw Error("Formato de catálogo inválido");
    for(const p of data.properties){if(p.status==="listed"&&(Date.now()-Date.parse(p.status_history.at(-1).date))/86400000>data.policy.stale_after_days)p.evaluation.availability="stale"}
    calcStats();initMap();
    [...new Set(data.properties.map(p=>p.location.area))].sort().forEach(area=>{let opt=el("option",null,area);opt.value=area;$("area").append(opt)});
    for(const id of ["search","area","maxPrice","minLand","phase","water","sort"])$(id).addEventListener(id==="search"||id==="maxPrice"||id==="minLand"?"input":"change",render);
    $("reset").addEventListener("click",()=>{for(const id of ["search","area","maxPrice","minLand","phase","water"])$(id).value="";$("sort").value="rank";render()});
    $("fit").addEventListener("click",()=>renderMap(true));$("clearCompare").addEventListener("click",()=>{compare.clear();render()});$("closeDetail").addEventListener("click",()=>$("detail").close());render();
  }catch(err){console.error(err);$("loading").textContent="No se ha podido cargar el catálogo. Revisa la publicación o vuelve a intentarlo.";if($("mapFallback"))$("mapFallback").textContent="Catálogo no disponible.";$("updated").textContent="Error de catálogo"}
}
start();
