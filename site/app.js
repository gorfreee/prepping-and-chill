"use strict";
const $=id=>document.getElementById(id);
const fmt=new Intl.NumberFormat("es-ES",{useGrouping:"always"});
const euro=n=>n==null?"—":fmt.format(n)+" €";
const num=n=>n==null?"—":fmt.format(n);
const labels={availability:{listed:"Ficha consultada",unverified:"Anuncio no comprobable",withdrawn:"Anuncio retirado",rejected:"Descartado",stale:"Anuncio sin actualizar"},dwelling:{habitable:"Habitable según anuncio",minor_renovation:"Reforma menor",renovation_unknown:"Reforma sin cuantificar",major_renovation:"Reforma mayor",recreation_building:"Construcción de recreo",land_only:"Solo terreno"},setting:{edge:"Afueras",isolated:"Aislada",town:"Casco urbano"},water:{verified_reliable:"Agua legal y fiable comprobada",claimed_well:"Pozo o manantial anunciado",claimed_network:"Red anunciada",claimed_irrigation:"Regadío anunciado",none:"Sin agua anunciada"},energy:{grid_solar:"Red + solar",solar:"Solar anunciada",grid:"Red eléctrica anunciada",preinstallation:"Preinstalación",none:"Sin energía"},climate:{favorable:"Favorable",moderate:"Moderado",extreme:"Extremo"},legal_status:{verified_residential:"Residencial comprobado",incompatible:"Incompatible"},risk:{acceptable:"Aceptable según comprobación",significant:"Significativo",unacceptable:"Inaceptable"},access:{verified:"Comprobado",claimed:"Anunciado",difficult:"Difícil"}};
const factorLabels={price:"Precio",travel:"Viaje",land:"Terreno",dwelling:"Vivienda",water:"Agua",setting:"Entorno",energy:"Energía",climate:"Clima"};
const FILTER_IDS=["area","maxPrice","minLand","phase","water"];
const storage={get(key){try{return localStorage.getItem(key)}catch{return null}},set(key,value){try{localStorage.setItem(key,value)}catch{}}};
let data,visible=[],visualPhotos=storage.get("pc-photo-mode")!=="compact",compare=new Set(),view="list",map,markers,currentGroup,highlighted=null,mapReady=false,mapPromise;
const scrollPositions={list:0,map:0,compare:0};
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e}
function link(text,url,cls){const a=el("a",cls,text);a.href=url;a.target="_blank";a.rel="noopener noreferrer";return a}
function button(text,handler,cls){const b=el("button",cls,text);b.type="button";b.addEventListener("click",handler);return b}
function fact(key,v){
  if(v==null)return "Por comprobar";
  if(key.endsWith("_eur"))return euro(v);
  if(key.endsWith("_m2"))return num(v)+" m²";
  if(key.endsWith("_minutes")||key==="travel_minutes_madrid")return num(v)+" min";
  if(typeof v==="boolean")return v?"Sí":"No";
  return labels[key]?.[v]??(typeof v==="number"?num(v):String(v));
}
function sourceListing(p){return gallery.galleries(p)[0]?.listing||p.sources.find(s=>s.kind==="listing")}
function normalize(s){return s.toLowerCase().normalize("NFD").replace(/\p{Diacritic}/gu,"")}
function travel(v){return v==null?"Por comprobar":(Math.floor(v/60)+" h "+(v%60?num(v%60)+" min":"")).trim()}
function dateLabel(date){return date.split("-").reverse().join("/")}
function initTheme(){
  const toggle=$("theme"),auto=$("autoTheme"),media=matchMedia("(prefers-color-scheme: dark)");
  const root=document.documentElement;
  function apply(value){
    auto.checked=value!=="dark"&&value!=="light";
    if(auto.checked)delete root.dataset.theme;
    else root.dataset.theme=value;
    const dark=auto.checked?media.matches:value==="dark";
    toggle.value=dark?"light":"dark";
    toggle.title=dark?"Cambiar a modo claro":"Cambiar a modo oscuro";
    toggle.setAttribute("aria-label",toggle.title);
    document.querySelector('meta[name="theme-color"]').content=getComputedStyle(root).getPropertyValue("--bg").trim();
  }
  function save(value){
    storage.set("pc-theme",value);
    apply(value);
  }
  apply(storage.get("pc-theme"));
  toggle.addEventListener("click",()=>save(toggle.value));
  auto.addEventListener("change",()=>save(auto.checked?"system":media.matches?"dark":"light"));
  media.addEventListener("change",()=>{if(auto.checked)apply("system")});
}
function calcStats(){
  const p=data.properties;
  $("statTotal").textContent=p.length;
  $("statPotential").textContent=p.filter(x=>["pending","reviewed"].includes(x.evaluation.phase)&&["listed","unverified","stale"].includes(x.evaluation.availability)).length;
  const prices=p.filter(x=>!["archived","rejected"].includes(x.evaluation.phase)).map(x=>x.facts.price_eur).filter(x=>x!=null).sort((a,b)=>a-b);
  const mid=Math.floor(prices.length/2);$("statPrice").textContent=euro(prices.length?(prices.length%2?prices[mid]:(prices[mid-1]+prices[mid])/2):null);
  $("statTowns").textContent=new Set(p.map(x=>x.location.municipality+"|"+x.location.province)).size;
  $("updated").textContent="Actualizado: "+dateLabel(data.generated_at);
}
function loadAsset(tag,attrs){
  return new Promise((resolve,reject)=>{
    const node=el(tag);let timer;
    function done(error){clearTimeout(timer);node.onload=node.onerror=null;if(error){node.remove();reject(error)}else resolve(node)}
    node.onload=()=>done();node.onerror=()=>done(Error("No se pudo cargar el mapa"));
    Object.assign(node,attrs);
    timer=setTimeout(()=>done(Error("Tiempo de carga del mapa agotado")),12000);
    document.head.append(node);
  });
}
async function ensureMap(){
  if(mapReady)return true;
  if(mapPromise)return mapPromise;
  $("mapFallback").textContent="Abriendo mapa…";
  mapPromise=(async()=>{
    try{
      // The map and tiles are deliberately not requested until the map view is opened.
      const assets=await Promise.allSettled([
        loadAsset("script",{src:"./map.js"}),
        loadAsset("script",{src:"./territory.js"}),
        loadAsset("link",{rel:"stylesheet",href:"./vendor/leaflet/leaflet.css",integrity:"sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=",crossOrigin:"anonymous"}),
        loadAsset("script",{src:"./vendor/leaflet/leaflet.js",integrity:"sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=",crossOrigin:"anonymous"})
      ]);
      if(assets.some(a=>a.status==="rejected")){
        assets.forEach(a=>{if(a.status==="fulfilled")a.value.remove()});
        throw Error("No se pudieron cargar los recursos del mapa");
      }
      if(!window.L)throw Error("Leaflet no disponible");
      $("mapFallback").hidden=true;
      map=L.map("map",{scrollWheelZoom:false,zoomSnap:.25}).setView([41.05,-2.3],7);
      window.atlas=initAtlas(map);
      markers=L.layerGroup().addTo(map);mapReady=true;$("fit").disabled=false;
      map.on("zoomend",()=>{if(view==="map")renderMap(false)});
      return true;
    }catch(error){
      console.warn(error);map?.remove();map=null;$("mapFallback").hidden=false;
      $("mapFallback").replaceChildren(el("p",null,"Mapa no disponible. Las fichas y los enlaces siguen funcionando."),button("Reintentar",()=>{mapPromise=null;setView("map",false)},"secondary"),button("Volver al listado",()=>setView("list"),"secondary"));
      return false;
    }
  })();
  return mapPromise;
}
function renderMap(fit=false){
  const located=visible.filter(p=>p.location.lat!=null&&p.location.lon!=null);
  $("mapCount").textContent=located.length+" de "+visible.length+" propiedades con ubicación aproximada";
  if(!mapReady||view!=="map")return;

  const points=located.map(p=>[p.location.lat,p.location.lon]);
  $("fit").disabled=!points.length;
  if(fit&&points.length&&!window.atlas.exploring)map.fitBounds(points,{padding:[40,40],maxZoom:11,animate:false});
  markers.clearLayers();currentGroup=null;
  const groups=[];
  for(const p of located){
    const {lat,lon}=p.location,pt=map.project([lat,lon]);
    const group=groups.find(g=>g.pt.distanceTo(pt)<40);
    if(group)group.ps.push(p);else groups.push({pt,ps:[p]});
  }
  window.atlas.sync(located);
  for(const {ps} of groups){
    const loc=ps[0].location,towns=[...new Set(ps.map(p=>p.location.municipality))];
    const title=towns.join(" · ");
    const cls=ps.some(p=>["pending","reviewed"].includes(p.evaluation.phase))?"":ps.some(p=>p.evaluation.phase==="alert")?"alert":"other";
    const icon=L.divIcon({className:"custom-icon",html:'<span class="pin '+cls+(ps.some(x=>x.id===highlighted)?" selected":"")+'">'+ps.length+"</span>",iconSize:[34,34],iconAnchor:[17,17]});
    const marker=L.marker([loc.lat,loc.lon],{icon,title:title+" · "+ps.length+(ps.length===1?" propiedad":" propiedades"),alt:title,zIndexOffset:1000}).addTo(markers);
    const pop=el("div","map-popup");
    pop.append(el("strong",null,title),el("small",null,"Ubicación aproximada"));
    if(towns.length>1)pop.append(button("Separar municipios",()=>map.fitBounds(ps.map(p=>[p.location.lat,p.location.lon]),{padding:[65,65],maxZoom:15})));
    for(const town of towns){
      const local=ps.filter(p=>p.location.municipality===town);
      if(towns.length>1)pop.append(el("strong",null,town));
      pop.append(button("Ver tiempos en coche",()=>window.atlas.drive(local[0].location),"drive-link"));
      for(const p of local){pop.append(button(p.reference+" · "+p.title+" · "+euro(p.facts.price_eur),()=>{highlight(p.id);showDetail(p)}));const photos=gallery.create(p,{variant:"popup"});if(photos)pop.append(photos)}
    }
    marker.bindPopup(pop,{maxHeight:Math.max(145,map.getSize().y-125),maxWidth:Math.min(295,map.getSize().x-70),autoPanPaddingTopLeft:[14,30]});
    if(ps.some(p=>p.id===highlighted))currentGroup=marker;
  }
}
function highlight(id){highlighted=id;for(const x of $("results").children)x.classList.toggle("highlight",x.dataset.id===id)}
async function locate(p){
  if(p.location.lat==null)return;
  highlight(p.id);
  if(await setView("map")&&view==="map"){if(window.atlas.exploring)window.atlas.candidates();window.atlas.selectLocation(p.location);map.setView([p.location.lat,p.location.lon],Math.max(map.getZoom(),11),{animate:false});currentGroup?.openPopup()}
}
async function setView(next,scroll=true){
  if(next!=="map")window.atlas?.dismiss();
  if(next!==view)scrollPositions[view]=window.scrollY;
  const previous=view;view=next;
  document.querySelectorAll(".view-btn").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.view===view)));
  $("workspace").dataset.view=view;
  $("workspace").hidden=view==="compare";$("catalogTools").hidden=view==="compare";
  $("compareSection").hidden=view!=="compare";$("mapPanel").hidden=view!=="map";
  if(view==="compare"&&data)renderCompare();
  if(scroll)window.scrollTo({top:previous===view?0:scrollPositions[view],behavior:"instant"});
  if(view==="map"&&data){
    renderMap();
    if(await ensureMap()&&view==="map"){map.invalidateSize();renderMap(true);return true}
  }
  return false;
}
function filters(){
  const terms=normalize($("search").value.trim()).split(/\s+/).filter(Boolean);
  const area=$("area").value,phase=$("phase").value,water=$("water").value;
  const max=$("maxPrice").value===""?Infinity:Math.max(0,Number($("maxPrice").value));
  const min=$("minLand").value===""?0:Math.max(0,Number($("minLand").value));
  return data.properties.filter(p=>{
    const f=p.facts;const searchable=normalize([p.reference,p.id,p.title,p.location.municipality,p.location.province,p.location.area,p.summary,...p.strengths,...p.concerns,...Object.entries(f).map(([k,v])=>fact(k,v))].join(" "));
    return terms.every(q=>/^pc-[0-9]{3,}$/.test(q)?normalize(p.reference)===q:searchable.includes(q))&&(!area||p.location.area===area)&&(!phase||p.evaluation.phase===phase)
      &&(max===Infinity||f.price_eur!=null&&f.price_eur<=max)&&(min===0||f.land_m2!=null&&f.land_m2>=min)
      &&(!water||water==="unknown"&&f.water==null||water==="none"&&f.water==="none"||water==="yes"&&f.water!=null&&f.water!=="none");
  });
}
// Only render meaningful exceptions; the full evaluation stays in the catalogue.
function statusBadges(p){
  const e=p.evaluation,badges=[];
  if(e.phase==="rejected"||e.availability==="rejected")badges.push(["rejected","Descartado"]);
  if(e.phase==="archived"||e.availability==="withdrawn")badges.push(["archived","Anuncio retirado"]);
  if(e.phase==="alert")for(const reason of e.alerts??[])badges.push(["alert",reason]);
  if(e.availability==="unverified"||e.availability==="stale")badges.push(["alert",labels.availability[e.availability]]);
  if(e.phase==="reviewed"&&e.availability==="listed")badges.push(["reviewed","Revisión completa"]);
  if(!badges.length)return null;
  const row=el("div","statusline");
  for(const [kind,label] of badges)row.append(el("span","tag "+kind,label));
  return row;
}
function comparisonAlerts(p){
  const badges=statusBadges(p),notes=[...new Set([...p.evaluation.blockers,...p.concerns])];
  if(!badges&&!notes.length)return null;
  const wrap=el("div","compare-alerts");
  if(badges)wrap.append(badges);
  if(notes.length)wrap.append(el("p",null,notes.join(" · ")));
  return wrap;
}
function scoreBar(p){
  const e=p.evaluation,row=el("div","score-row"),text=el("div","score-text"),bar=el("div","score-bar");
  text.append(el("strong",null,"Potencial "+num(e.minimum)+"–"+num(e.maximum)+"/100"),el("span",null,e.coverage+"% de cobertura"));
  bar.setAttribute("aria-hidden","true");const hi=el("span","score-range");hi.style.width=e.maximum+"%";const low=el("span","score-min");low.style.width=e.minimum+"%";bar.append(hi,low);row.append(text,bar);return row;
}
function syncCompareButtons(){
  for(const b of document.querySelectorAll("[data-compare]")){
    const selected=compare.has(b.dataset.compare);
    b.textContent=selected?"Comparando":compare.size>=4?"Límite de 4":"Comparar";
    b.setAttribute("aria-pressed",String(selected));
    b.setAttribute("aria-disabled",String(!selected&&compare.size>=4));
    b.title=!selected&&compare.size>=4?"Quita una propiedad antes de añadir otra":"";
  }
  $("compareCount").hidden=!compare.size;
  $("compareCount").textContent=compare.size;
  $("compareCount").parentElement.setAttribute("aria-label","Comparar ("+compare.size+" seleccionadas de 4)");
  $("clearCompare").disabled=!compare.size;
}
function compareButton(p){
  const b=button("",()=>toggleCompare(p.id),"compare-toggle");b.dataset.compare=p.id;
  b.setAttribute("aria-label","Comparar "+p.title);return b;
}
function toggleCompare(id){
  if(compare.has(id))compare.delete(id);
  else if(compare.size<4)compare.add(id);
  else{$("selectionMessage").textContent="Puedes comparar hasta cuatro inmuebles. Quita uno antes de añadir otro.";return}
  storage.set("pc-compare",JSON.stringify([...compare]));
  $("selectionMessage").textContent=compare.size+" propiedades seleccionadas de un máximo de cuatro.";
  syncCompareButtons();
  if(view==="compare")renderCompare();
}
function card(p){
  const f=p.facts,e=p.evaluation,article=el("article","property"+(highlighted===p.id?" highlight":""));article.dataset.id=p.id;
  const head=el("div","property-head"),left=el("div"),title=el("h3","property-title");
  title.append(button(p.title,()=>showDetail(p)));const meta=el("div","property-meta");meta.append(el("span","property-ref",p.reference),el("span","location",p.location.municipality+" · "+p.location.province));left.append(meta,title);
  head.append(left,el("div","price",euro(f.price_eur)));
  const photos=gallery.create(p,{variant:"card",visual:visualPhotos});
  if(photos?.classList.contains("gallery-carousel"))article.append(photos);
  article.append(head);if(photos&&!photos.classList.contains("gallery-carousel"))article.append(photos);
  const badges=statusBadges(p);if(badges)article.append(badges);
  const metrics=el("div","metrics");
  for(const [k,v,unknown] of [["Terreno",fact("land_m2",f.land_m2),f.land_m2==null],["Casa",fact("built_m2",f.built_m2),f.built_m2==null],["Agua",fact("water",f.water),f.water==null],["Madrid → municipio",travel(f.travel_minutes_madrid),f.travel_minutes_madrid==null]]){
    const cell=el("div","metric");cell.append(el("span","metric-label",k),el("span","metric-value"+(unknown?" unknown":""),v));metrics.append(cell)
  }
  article.append(metrics,el("p","summary",p.summary));
  const alert=e.blockers[0]??p.concerns[0];
  if(alert)article.append(el("p","card-alert","Atención: "+alert));
  article.append(scoreBar(p));
  const actions=el("div","actions");
  actions.setAttribute("role","group");
  actions.setAttribute("aria-label","Acciones de "+p.reference);
  actions.append(button("Ver ficha",()=>showDetail(p),"primary"),compareButton(p));
  if(p.location.lat!=null){
    actions.append(cardAction(button("",()=>locate(p),"map-link"),"Mapa","Ver en el mapa",
      "M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z"));
  }
  actions.append(cardAction(link("",sourceListing(p).url,"card-source"),"Anuncio",
    "Ver anuncio original en otra pestaña","M14 3h7v7M21 3 10 14M10 5H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"));
  article.append(actions);return article;
}
function cardAction(control,label,description,d){
  const ns="http://www.w3.org/2000/svg";
  const svg=document.createElementNS(ns,"svg"),path=document.createElementNS(ns,"path");
  svg.setAttribute("viewBox","0 0 24 24");
  svg.setAttribute("class","icon");
  svg.setAttribute("aria-hidden","true");
  path.setAttribute("d",d);
  svg.append(path);
  control.title=description;
  control.setAttribute("aria-label",label+" · "+description);
  control.append(svg,el("span",null,label));
  return control;
}
function filterUI(){
  const active=FILTER_IDS.filter(id=>$(id).value!=="");
  $("filterCount").textContent=active.length;$("filterCount").hidden=!active.length;
  const root=$("activeFilters");root.replaceChildren();root.hidden=!active.length;
  for(const id of active){
    const control=$(id);
    const value=id==="maxPrice"?"Hasta "+euro(Number(control.value)):id==="minLand"?"Desde "+num(Number(control.value))+" m²":control.selectedOptions[0].textContent;
    const b=button(value+" ×",()=>{control.value="";render();$("filterToggle").focus()},"chip");
    b.setAttribute("aria-label","Quitar filtro: "+value);root.append(b);
  }
}
function resetFilters(){
  for(const id of ["search",...FILTER_IDS])$(id).value="";
  $("sort").value="rank";if(data)render();
}
function render(){
  visible=filters();const sort=$("sort").value;
  if(sort==="travel")visible.sort((a,b)=>(a.facts.travel_minutes_madrid??Infinity)-(b.facts.travel_minutes_madrid??Infinity));
  if(sort==="price")visible.sort((a,b)=>(a.facts.price_eur??Infinity)-(b.facts.price_eur??Infinity));
  if(sort==="land")visible.sort((a,b)=>(b.facts.land_m2??-1)-(a.facts.land_m2??-1));
  if(sort==="recent")visible.sort((a,b)=>b.last_reviewed.localeCompare(a.last_reviewed));
  $("count").textContent=visible.length+(visible.length===data.properties.length?"":" de "+data.properties.length)+(data.properties.length===1?" propiedad":" propiedades");
  $("loading").hidden=true;
  gallery.dispose($("results"));$("results").replaceChildren(...visible.map(card));
  if(!visible.length){const empty=el("div","empty");empty.append(el("p",null,"Ninguna propiedad coincide con estos filtros."),button("Restablecer filtros",resetFilters,"secondary"));$("results").append(empty)}
  filterUI();syncCompareButtons();renderMap(true);
  if(view==="compare")renderCompare();
}
function rowVals(tbody,label,values,header=false){
  const tr=el("tr"),th=el("th",null,label);th.scope=header?"col":"row";tr.append(th);
  for(const v of values){const td=el(header?"th":"td");if(header)td.scope="col";if(v instanceof Node)td.append(v);else td.textContent=v;tr.append(td)}tbody.append(tr);
}
function renderCompare(){
  if(!data)return;
  const ps=[...compare].map(id=>data.properties.find(p=>p.id===id)).filter(Boolean),root=$("compare");gallery.dispose(root);root.replaceChildren();
  $("compareHint").textContent=ps.length+" de 4 seleccionadas. La selección se guarda en este navegador.";
  if(!ps.length){const empty=el("div","empty");empty.append(el("p",null,"Selecciona propiedades del listado para comparar sus características, alertas y potencial."),button("Ir al listado",()=>setView("list"),"primary"));root.append(empty);return}
  if(ps.length>1)root.append(el("p","compare-note"+(ps.length===2?" pair":""),"Desliza la tabla horizontalmente para ver todas las propiedades."));
  const scroller=el("div","compare-scroll"),table=el("table"),head=el("thead"),body=el("tbody");
  scroller.tabIndex=0;scroller.setAttribute("role","region");scroller.setAttribute("aria-label","Tabla comparativa desplazable");
  table.style.minWidth=(ps.length<=2?100+ps.length*120:108+ps.length*168)+"px";
  rowVals(head,"Campo",ps.map(p=>{
    const h=el("div");h.append(el("span","property-ref",p.reference),button(p.title,()=>showDetail(p),"compare-property-btn"),button("Quitar",()=>{toggleCompare(p.id);$("clearCompare").focus()},"remove-compare"));return h
  }),true);
  rowVals(body,"Fotos",ps.map(p=>gallery.create(p,{variant:"compare"})||"—"));
  rowVals(body,"Municipio",ps.map(p=>p.location.municipality));
  rowVals(body,"Potencial",ps.map(p=>p.evaluation.minimum+"–"+p.evaluation.maximum+"/100"));
  rowVals(body,"Cobertura",ps.map(p=>p.evaluation.coverage+"%"));
  const alerts=ps.map(comparisonAlerts);
  if(alerts.some(Boolean))rowVals(body,"Alertas y estado",alerts.map(a=>a??"—"));
  for(const [k,label] of Object.entries(data.fields))rowVals(body,label,ps.map(p=>fact(k,p.facts[k])));
  table.append(head,body);scroller.append(table);root.append(scroller);
  environment.sectionFor(root,ps,true);
}
function section(root,title,items,cls){
  const wrap=el("section","detail-section");wrap.append(el("h3",null,title));
  const ul=el("ul",cls);for(const item of items)ul.append(el("li",null,item));if(!items.length)ul.append(el("li",null,"No consta."));wrap.append(ul);root.append(wrap)
}
function detailDisclosure(root,title,open=false){
  const d=el("details","detail-section");d.open=open;d.append(el("summary",null,title));root.append(d);return d
}
function showDetail(p){
  const e=p.evaluation,root=$("detailBody"),title=el("h2",null,p.title);title.id="detailTitle";
  $("detailReference").textContent=p.reference;
  gallery.dispose(root);root.replaceChildren(el("p","location",p.location.municipality+" · "+p.location.area+" · Ubicación aproximada"),title,el("p","price",euro(p.facts.price_eur)));
  const photos=gallery.create(p,{variant:"detail"});if(photos)root.append(photos);root.append(el("p",null,p.summary));
  const badges=statusBadges(p);if(badges)root.append(badges);
  root.append(el("p","last-reviewed","Última revisión: "+dateLabel(p.last_reviewed)),scoreBar(p));
  section(root,"Alertas y límites",[...e.blockers,...p.concerns],"risk-list");
  section(root,"A favor",p.strengths);
  environment.sectionFor(root,[p],false);
  const facts=detailDisclosure(root,"Características y evidencias",true),grid=el("div","detail-grid");
  for(const [k,label] of Object.entries(data.fields)){
    const cell=el("div","detail-fact");cell.append(el("strong",null,label),el("div",null,fact(k,p.facts[k])));
    if(p.evidence[k])cell.append(el("small",null,p.evidence[k].note+" ["+p.evidence[k].source+"]"));grid.append(cell);
  }
  facts.append(grid);
  section(root,"Comprobaciones pendientes",[...e.pending,...p.next_checks]);
  const ranking=detailDisclosure(root,"Desglose del ranking"),dl=el("dl");
  for(const [k,v] of Object.entries(e.factors))dl.append(el("dt",null,factorLabels[k]),el("dd",null,v==null?"Pendiente / "+e.weights[k]:num(v)+" / "+e.weights[k]));
  ranking.append(dl);
  const sources=detailDisclosure(root,"Fuentes ("+p.sources.length+")"),ul=el("ul");
  for(const s of p.sources){const li=el("li","source-item");li.append(link(s.provider,s.url),document.createTextNode(" ["+s.id+"] · "+dateLabel(s.checked_at)+" — "+s.note));ul.append(li)}sources.append(ul);
  const history=detailDisclosure(root,"Historial de precios y disponibilidad");
  section(history,"Precios",p.price_history.map(h=>dateLabel(h.date)+" · "+euro(h.price_eur)+" ["+h.source+"]"));
  section(history,"Disponibilidad",p.status_history.map(h=>dateLabel(h.date)+" · "+labels.availability[h.status]+" — "+h.note));
  $("detailActions").replaceChildren(compareButton(p),link("Abrir anuncio",sourceListing(p).url,"primary"));
  syncCompareButtons();const dialog=$("detail");if(!dialog.open)dialog.showModal();root.scrollTop=0;
}
function setFiltersOpen(open){
  $("filterPanel").hidden=!open;$("filterToggle").setAttribute("aria-expanded",String(open));
}
function initControls(){
  initTheme();
  gallery.init(()=>view==="compare"?[...compare].map(id=>data.properties.find(p=>p.id===id)).filter(Boolean):visible);
  function syncPhotoMode(){const b=$("galleryMode");b.setAttribute("aria-pressed",String(visualPhotos));b.title=visualPhotos?"Cambiar a tarjetas compactas":"Mostrar fotografías en las tarjetas"}
  syncPhotoMode();$("galleryMode").addEventListener("click",()=>{visualPhotos=!visualPhotos;storage.set("pc-photo-mode",visualPhotos?"visual":"compact");syncPhotoMode();if(data)render()});
  for(const b of document.querySelectorAll(".view-btn"))b.addEventListener("click",()=>setView(b.dataset.view));
  $("filterToggle").addEventListener("click",()=>setFiltersOpen($("filterPanel").hidden));
  $("applyFilters").addEventListener("click",()=>{setFiltersOpen(false);$("filterToggle").focus()});
  $("reset").addEventListener("click",resetFilters);
  $("fit").addEventListener("click",()=>window.atlas.exploring?window.atlas.candidates():renderMap(true));
  $("clearCompare").addEventListener("click",()=>{compare.clear();storage.set("pc-compare","[]");syncCompareButtons();renderCompare()});
  $("closeDetail").addEventListener("click",()=>$("detail").close());
  $("detail").addEventListener("close",()=>{gallery.dispose($("detailBody"));$("detailBody").replaceChildren()});
  $("detail").addEventListener("click",e=>{if(e.target===$("detail"))$("detail").close()});
  const menu=document.querySelector(".project-menu");
  for(const event of ["click","focusin"])document.addEventListener(event,e=>{
    if(menu.open&&!menu.contains(e.target))menu.open=false;
  });
  document.addEventListener("keydown",e=>{
    if(menu.open&&e.key==="Escape"){
      menu.open=false;
      menu.querySelector("summary").focus();
    }
  });
}
async function start(){
  initControls();
  try{
    const response=await fetch("./catalog.json",{cache:"no-cache"});if(!response.ok)throw Error("HTTP "+response.status);
    data=await response.json();if(!Array.isArray(data.properties))throw Error("Formato de catálogo inválido");
    for(const p of data.properties){
      if(p.status==="listed"&&Math.floor((Date.now()-Date.parse(p.status_history.at(-1).date))/86400000)>data.policy.stale_after_days){
        p.evaluation.availability="stale";
        if(p.evaluation.phase==="reviewed")p.evaluation.phase="pending";
      }
    }
    try{const saved=JSON.parse(storage.get("pc-compare")||"[]");if(Array.isArray(saved))compare=new Set(saved.filter(id=>data.properties.some(p=>p.id===id)).slice(0,4))}catch{}
    $("galleryMode").hidden=!data.properties.some(p=>gallery.galleries(p).some(g=>g.images.length));
    calcStats();
    [...new Set(data.properties.map(p=>p.location.area))].sort().forEach(area=>{let opt=el("option",null,area);opt.value=area;$("area").append(opt)});
    for(const id of ["search","sort",...FILTER_IDS])$(id).addEventListener(["search","maxPrice","minLand"].includes(id)?"input":"change",render);
    render();if(view!=="list")await setView(view,false);
  }catch(err){
    console.error(err);$("loading").textContent="No se ha podido cargar el catálogo. Revisa la publicación o vuelve a intentarlo.";
    $("mapFallback").textContent="Catálogo no disponible.";$("updated").textContent="Error de catálogo";
  }
}
start();
