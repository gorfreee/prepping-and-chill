"use strict";
// Geography independent from the current catalogue filter. All requests are same-origin.
function createTerritory(map,names,tiers,actions){
  const read=k=>environment.read("atlas/"+k+".json");
  const provinces={16:"Cuenca",19:"Guadalajara",22:"Huesca",26:"La Rioja",28:"Madrid",31:"Navarra",42:"Soria",44:"Teruel",50:"Zaragoza"};
  const domain=[[39.2,-4.65],[43.34,1.05]];
  const provinceLayer=L.layerGroup().addTo(map);
  const centers={16:[39.9,-2.25],19:[40.87,-2.53],22:[42.2,-.12],26:[42.3,-2.6],28:[40.45,-3.77],31:[42.7,-1.58],42:[41.65,-2.55],44:[40.66,-.81],50:[41.62,-1]};
  function provinceLabels(){
    provinceLayer.clearLayers();
    if(!exploring||map.getZoom()>=9)return;
    for(const [code,center] of Object.entries(centers)){
      const label=el("span",null,provinces[code]);
      const icon=L.divIcon({className:"province-name",html:label,iconSize:[0,0]});
      L.marker(center,{title:provinces[code],icon,zIndexOffset:70}).addTo(provinceLayer)
        .on("click",()=>map.setView(center,9,{animate:false}));
    }
  }
  const regional=$("territoryPanel"),toggle=$("explore");
  const scales={
    temp:["Temperatura media","°C",[8,10,12,14,16],"heat"],
    rain:["Precipitación","mm/año",[350,450,550,700,950],"water"],
    heat:["Días con ≥35 °C","días/año",[2,5,10,20,30],"heat"],
    frost:["Heladas","días/año",[20,40,60,80,100],"ice"],
    solar:["Irradiación estimada","kWh/m² al año",[1300,1450,1550,1650,1750],"heat"],
    balance:["Balance hídrico estimado","mm/año",[-850,-700,-500,-250,0],"water"],
    fiber:["Fibra FTTH","% hogares",[25,50,75,90,98],"net"],
    four:["Cobertura 4G","% hogares",[85,90,95,98,99],"net"],
    five:["Cobertura 5G","% hogares",[25,50,75,90,98],"net"]
  };
  const inks={
    water:["#aa572f","#e29e57","#f3dfae","#80cabb","#278b9b","#185388"],
    ice:["#fff3cf","#c7e9ef","#8bc5df","#6495cf","#355799","#403470"],
    heat:["#4372ad","#8bbdcd","#fae7a5","#f4ab58","#df6137","#a82839"],
    net:["#8a5862","#de8b72","#fae4ab","#a1d6b3","#41aa91","#0e625b"]
  };
  const select=el("select"),scope=el("div","mode-row scope"),holder=el("div","saved-list");
  const query=el("input"),results=el("div","saved-list"),note=el("p","geo-note");
  const fieldset=el("div","region-controls");
  const enabled=el("input"),savedLayer=L.layerGroup().addTo(map);
  const namespace="pc.territory.v1";
  let exploring=false,layer=null,edition=null,version=0,searchId=0,selection=0;
  let saved=[];
  try{
    const rows=JSON.parse(storage.get(namespace)||"[]");
    if(Array.isArray(rows))saved=rows.filter(q=>q&&Number.isFinite(q.lat)&&Number.isFinite(q.lon)&&typeof q.name==="string"&&typeof q.id==="string");
  }catch{}
  const visible=(lat,lon)=>map.getBounds().pad(.1).contains([lat,lon]);
  const fmtValue=(k,v)=>v==null?"Sin datos":num(v)+" "+scales[k][1];
  function index(grid,lat,lon){
    const c=Math.floor((lon-grid.west)/grid.step),r=Math.floor((grid.north-lat)/grid.step);
    return c>=0&&c<grid.w&&r>=0&&r<grid.h?r*grid.w+c:-1;
  }
  let coverageGrid;
  function coverageMask(){
    if(!edition)edition=read("mask").then(mask=>{
      const codes=new Uint16Array(mask.w*mask.h);
      let i=0;
      for(const [code,n] of mask.runs){codes.fill(code,i,i+n);i+=n}
      if(i!==codes.length)throw Error("Cobertura incompleta");
      coverageGrid={mask,codes};return coverageGrid;
    }).catch(e=>{edition=null;throw e});
    return edition;
  }
  async function grid(k){
    const net=k&&scales[k][3]==="net";
    const [mask,muni,climate]=await Promise.all([
      coverageMask(),!k||net?read("municipal"):null,!k||!net?read("climate"):null
    ]);
    return {...mask,muni,climate};
  }
  function value(data,k,x,y,code){
    const {mask,codes,climate,muni}=data;
    if(x<0||y<0||x>=mask.w||y>=mask.h)return null;
    const c=code||codes[y*mask.w+x];
    if(!c)return null;
    const i=climate?.fields.indexOf(k)??-1;
    if(i<0)return muni[c]?.[1+["fiber","four","five"].indexOf(k)];
    const v=climate.cells[Math.floor(y/5)*climate.w+Math.floor(x/5)]?.[i];
    return v==null?null:k==="temp"?v/10:v;
  }
  function sample(data,k,lat,lon,code){
    const i=index(data.mask,lat,lon);
    return i<0?null:value(data,k,i%data.mask.w,Math.floor(i/data.mask.w),code);
  }
  function paint(data,k){
    const {mask}=data,[,,cuts,palette]=scales[k];
    const colors=inks[palette].map(s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16)));
    const canvas=el("canvas"),ctx=canvas.getContext("2d");
    const {west,north,w,h,step}=mask,south=north-h*step;
    canvas.width=w;canvas.height=h*2;
    const image=ctx.createImageData(w,canvas.height);
    const top=map.project([north,west],10).y,bottom=map.project([south,west],10).y;
    for(let r=0;r<canvas.height;r++){
      const lat=map.unproject([0,top+(r+.5)*(bottom-top)/canvas.height],10).lat;
      const y=Math.floor((north-lat)/step);
      for(let x=0;x<w;x++){
        const v=value(data,k,x,y);
        if(v==null)continue;
        let bin=0;
        while(bin<cuts.length&&v>=cuts[bin])bin++;
        const offset=4*(r*w+x);
        image.data.set(colors[bin],offset);image.data[offset+3]=255;
      }
    }
    ctx.putImageData(image,0,0);
    return L.imageOverlay(canvas.toDataURL(),[[south,west],[north,west+w*step]],{
      pane:"thematic",opacity:actions.opacity(),interactive:false,className:"region-grid",
      attribution:"AEMET · GISCO © EuroGeographics · Transformación Digital"
    });
  }
  async function redraw(){
    const token=++version,k=select.value;
    layer?.remove();layer=null;
    actions.error("indicador regional",false);
    actions.legend();
    if(!k)return;
    try{
      const data=await grid(k);
      if(token===version)layer=paint(data,k).addTo(map);
    }catch{if(token===version)actions.error("indicador regional",true)}
  }
  function legend(parent){
    const k=select.value;
    if(!k)return;
    const [label,unit,cuts,palette]=scales[k],box=el("div","region-key"),strip=el("div","color-strip");
    const title=el("div","key-title");
    title.append(el("strong",null,label+" · "+unit),button("×",()=>{select.value="";redraw()}));
    title.lastChild.setAttribute("aria-label","Quitar indicador regional");
    inks[palette].forEach((color,i)=>{
      const sample=el("span",null,i?"≥"+num(cuts[i-1]):"<"+num(cuts[0]));
      sample.style.borderColor=color;strip.append(sample);
    });
    box.append(title,strip,el("small",null,palette==="net"?"Municipio · 2025":"AEMET · 2010–2019 · ≈5 km"));
    parent.append(box);
  }
  async function points(wanted,bounds,zoom){
    const jobs=[];
    if(wanted.includes("town")&&zoom>=minZoom("town"))jobs.push(read("towns"));
    const services=wanted.filter(k=>k!=="town"&&zoom>=minZoom(k));
    if(services.length){
      const meta=await read("index");
      const groups=new Set(services.map(k=>meta.groups[k]));
      const files=new Set(meta.files);
      for(const group of groups){
        for(let y=Math.max(38,Math.floor(bounds.getSouth()));y<=Math.min(43,Math.floor(bounds.getNorth()));y++){
          for(let x=Math.max(-6,Math.floor(bounds.getWest()));x<=Math.min(1,Math.floor(bounds.getEast()));x++){
            const id=group+"-"+y+"-"+x;
            if(files.has(id))jobs.push(read(id));
          }
        }
      }
    }
    const batches=await Promise.allSettled(jobs);
    return {rows:batches.flatMap(b=>b.value||[]),partial:batches.some(b=>b.status==="rejected")};
  }
  function minZoom(k){
    if(k==="town")return exploring?9:0;
    return ["hospital","health","urgent","chain","junction","rail"].includes(k)?7:9;
  }
  function syncPins(){
    savedLayer.clearLayers();
    if(!exploring)return;
    for(const entry of saved){
      if(!visible(entry.lat,entry.lon))continue;
      const icon=L.divIcon({className:"saved-pin",html:"★",iconSize:[26,26]});
      L.marker([entry.lat,entry.lon],{icon,title:entry.name,zIndexOffset:1500})
        .addTo(savedLayer).on("click",()=>visit(entry));
    }
  }
  function updateSaved(){
    holder.replaceChildren();
    for(const q of saved){
      const row=el("div","saved-row"),remove=button("×",()=>flip(q));
      remove.setAttribute("aria-label","Quitar "+q.name);
      row.append(button(q.name,()=>visit(q)),remove);
      holder.append(row);
    }
    if(!saved.length)holder.append(el("p","geo-note","Guarda un núcleo o el centro del mapa para volver después."));
    exportButton.hidden=!saved.length;
    syncPins();
  }
  function flip(entry){
    const exists=saved.some(x=>x.id===entry.id);
    saved=exists?saved.filter(x=>x.id!==entry.id):[entry,...saved];
    storage.set(namespace,JSON.stringify(saved));
    note.textContent=storage.get(namespace)===JSON.stringify(saved)?"Guardado en este navegador.":"Almacenamiento bloqueado. Solo se conserva en esta sesión.";
    updateSaved();
  }
  function saveButton(entry){
    const b=button("",()=>{flip(entry);label()});
    function label(){
      const stored=saved.some(q=>q.id===entry.id);
      b.textContent=stored?"★ Guardado · Quitar":"☆ Guardar zona";
      b.setAttribute("aria-pressed",stored);
    }
    label();return b;
  }
  function townEntry(p){
    return {id:"town-"+p[1]+"-"+p[2],name:p[3]+" · "+provinces[p[6].slice(0,2)],lat:p[1],lon:p[2],code:p[6]};
  }
  async function visit(q,center=true){
    const token=++selection;
    actions.dismiss();if(center)map.setView([q.lat,q.lon],Math.max(map.getZoom(),11),{animate:false});
    const box=el("div","map-popup town-card");
    box.append(el("strong",null,q.name),saveButton(q));
    const details=el("div","town-details","Consultando…");box.append(details);
    const popup=L.popup({autoPanPaddingTopLeft:[8,14],autoPanPaddingBottomRight:[8,60],maxWidth:Math.min(285,map.getSize().x-76),maxHeight:Math.max(145,map.getSize().y-145)})
      .setLatLng([q.lat,q.lon]).setContent(box).openOn(map);
    try{
      const [data,towns,places]=await Promise.all([grid(),read("towns"),environment.read("places.json")]);
      if(token!==selection)return;
      const t=towns.find(p=>p[1]===q.lat&&p[2]===q.lon);
      const code=t?.[6]||data.codes[index(data.mask,q.lat,q.lon)];
      details.replaceChildren();
      if(!code){details.textContent="Sin datos municipales en este punto.";popup.update();return}
      const muni=data.muni[code][0];
      if(!t){
        q.code=String(code);
        if(!q.custom){
          q.name=muni+" · "+provinces[q.code.slice(0,2)];
          box.firstChild.textContent=q.name;
        }
      }
      if(t){
        details.append(el("b",null,(t[4]?"N"+t[4]+" · ":"")+tiers[t[4]]));
        details.append(el("small",null,t[5].length?"A 3 km · "+t[5].map(k=>names[k]).join(", "):"Sin servicios documentados en 3 km."));
      }
      const dl=el("dl");
      for(const [k,[label]] of Object.entries(scales)){
        const v=sample(data,k,q.lat,q.lon,code);
        dl.append(el("dt",null,label),el("dd",null,fmtValue(k,v)));
      }
      details.append(el("small",null,muni+" · AEMET 2010–19 · Conectividad 2025"),dl);
      const ref=places.places.find(p=>normalize(p.name)===normalize(muni)&&map.distance([p.lat,p.lon],[q.lat,q.lon])<1000);
      if(ref)details.append(button("Tiempos desde "+ref.name,()=>actions.drive({municipality:ref.name,lat:ref.lat,lon:ref.lon})));
      popup.update();
    }catch{details.textContent="No se ha podido cargar el entorno. Vuelve a abrir la ficha."}
  }
  async function search(){
    const term=normalize(query.value.trim()),token=++searchId;
    results.replaceChildren();
    if(term.length<2)return;
    try{
      const [towns,muni]=await Promise.all([read("towns"),read("municipal")]);
      if(token!==searchId)return;
      const matches=towns.filter(t=>normalize(t[3]+" "+muni[t[6]][0]+" "+provinces[t[6].slice(0,2)]).includes(term));
      const rank=t=>normalize(t[3])===term?0:normalize(t[3]).startsWith(term)?1:2;
      for(const p of matches.sort((a,b)=>rank(a)-rank(b)||a[3].localeCompare(b[3],"es")).slice(0,12)){
        const q=townEntry(p);
        results.append(button(q.name,()=>visit(q)));
      }
      if(!matches.length)results.textContent="Sin coincidencias en las nueve provincias.";
    }catch{if(token===searchId)results.textContent="No se ha podido cargar el índice."}
  }
  function showProperties(){
    if(!markers)return;
    if(!exploring||enabled.checked)markers.addTo(map);else markers.remove();
  }
  function setMode(next){
    if(exploring===next){
      if(next)map.fitBounds(domain,{padding:[10,10],animate:false});
      return;
    }
    exploring=next;
    $("mapPanel").classList.toggle("discovering",next);
    toggle.classList.toggle("exploring",next);
    for(const b of scope.children)b.setAttribute("aria-pressed",b.dataset.mode===String(next));
    showProperties();syncPins();provinceLabels();
    if(next){
      actions.discover();
      map.fitBounds(domain,{padding:[10,10],animate:false});
    }else{
      actions.candidates();
      actions.dismiss();renderMap(true);
    }
  }
  const header=el("div","region-title");
  header.append(el("strong",null,"Territorio"),button("Listo",actions.dismiss,"primary"));
  for(const [name,flag] of [["Candidatos",false],["Explorar",true]]){
    const b=button(name,()=>setMode(flag));b.dataset.mode=String(flag);scope.append(b);
  }
  enabled.type="checkbox";enabled.onchange=showProperties;
  const row=el("label","atlas-row","Mostrar inmuebles al explorar");row.append(enabled);
  query.type="search";query.placeholder="Buscar pueblo o municipio";
  query.setAttribute("aria-label",query.placeholder);
  query.oninput=search;
  query.onkeydown=e=>{if(e.key==="Enter")results.querySelector("button")?.click()};
  select.setAttribute("aria-label","Indicador territorial");
  select.append(new Option("Sin indicador territorial",""));
  for(const [key,[label]] of Object.entries(scales))select.append(new Option(label,key));
  select.onchange=redraw;
  const pin=button("Guardar centro del mapa",async()=>{
    const center=map.getCenter(),lat=+center.lat.toFixed(3),lon=+center.lng.toFixed(3);
    const id="area-"+lat+"-"+lon;
    if(saved.some(q=>q.id===id)){note.textContent="Esta zona ya está guardada.";return}
    const custom=area.value.trim();
    const entry={id,name:custom||"Zona guardada",lat,lon,custom:!!custom};
    try{
      const data=await grid("fiber");
      const code=data.codes[index(data.mask,lat,lon)];
      if(code){
        entry.code=String(code);
        if(!custom)entry.name=data.muni[code][0]+" · "+provinces[entry.code.slice(0,2)];
      }
    }catch{ /* A local bookmark also works offline. */ }
    if(!saved.some(q=>q.id===id))flip(entry);
    area.value="";
  },"secondary");
  const area=el("input");area.placeholder="Nombre de la zona (opcional)";area.setAttribute("aria-label",area.placeholder);
  const exportButton=button("Exportar selección",()=>{
    const blob=new Blob([JSON.stringify(saved.map(q=>({zona:q.name,codigoMunicipio:q.code||null})),null,2)],{type:"application/json"});
    const a=el("a");a.href=URL.createObjectURL(blob);a.download="zonas-de-interes.json";a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  },"secondary");
  note.textContent="Solo en este navegador. Exporta la selección para compartirla con la búsqueda.";
  fieldset.append(el("h3",null,"Clima y conectividad"),select,el("p","geo-note","Clima 2010–2019 · 5 km. Fibra y móvil 2025 · municipio. Sin color fuera de cobertura."));
  regional.append(header,scope,row,query,results,fieldset,el("h3",null,"Zonas guardadas"),holder,area,pin,note,exportButton);
  updateSaved();
  toggle.disabled=false;
  toggle.onclick=()=>{
    if(!regional.hidden){actions.dismiss();return}
    actions.drawer("explore");
    if(!exploring)setMode(true);
  };
  map.on("moveend",syncPins);
  map.on("zoomend",provinceLabels);
  map.on("click",e=>{
    if(!exploring||!regional.hidden||!$("layerPanel").hidden||!$("mapFilterPanel").hidden||!select.value)return;
    const lat=+e.latlng.lat.toFixed(3),lon=+e.latlng.lng.toFixed(3);
    const id="area-"+lat+"-"+lon;
    visit({id,lat,lon,name:"Zona del mapa"},false);
  });
  function coverage(){
    if(!coverageGrid){
      if(!edition)coverageMask().then(()=>actions.error("cobertura",false)).catch(()=>{});
      return "";
    }
    const p=map.getCenter();
    if(map.getZoom()<8)return "";
    if(!coverageGrid.codes[index(coverageGrid.mask,p.lat,p.lng)])return "Centro fuera de cobertura · servicios limítrofes parciales";
    return "";
  }
  return {points,minZoom,legend,visit,townEntry,redraw,select,coverage,
    get exploring(){return exploring},setMode,
    setOpacity:v=>layer?.setOpacity(v)};
}
