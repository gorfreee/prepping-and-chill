"use strict";
// Independent of Leaflet so the catalogue and comparison also work offline after loading.
const environment = (()=>{
  const cache=new Map();
  function read(file){
    if(!cache.has(file))cache.set(file,fetch("./geo/"+file).then(r=>{
      if(!r.ok)throw Error(r.status);
      return r.json();
    }).catch(e=>{cache.delete(file);throw e}));
    return cache.get(file);
  }
  const find=(places,loc)=>places.find(q=>q.lat===loc.lat&&q.lon===loc.lon&&q.name===loc.municipality);
  const routes={town:"Centro comarcal o ciudad",chain:"Supermercado de cadena¹",market:"Supermercado",health:"Centro de salud",urgent:"Atención continuada",hospital:"Hospital",pharmacy:"Farmacia",fuel:"Gasolinera",junction:"Enlace de autovía",rail:"Estación",vet:"Veterinario",tools:"Ferretería o suministros",garage:"Taller"};
  const measures={
    fiber:["Fibra FTTH · 2025","% hogares"],four:["4G · 2025","% hogares"],five:["5G · 2025","% hogares"],
    alt:["Altitud","m"],relief:["Desnivel en 10 km","m"],rise:["Cota máxima sobre el núcleo","m"],
    temp:["Temperatura media estimada","°C"],heat:["Días con ≥35 °C","días/año"],frost:["Heladas","días/año"],
    rain:["Precipitación","mm/año"],snow:["Nieve acumulada","cm/año"],balance:["Lluvia y nieve menos ET₀","mm/año"],solar:["Irradiación horizontal","kWh/m² al año"]
  };
  const decimal=x=>x.toLocaleString("es-ES");
  function rows(q){
    const list=[];
    function route(label,r){
      list.push([label,r?[(r[0]<60?r[0]+" min":travel(r[0])),r[1]===0?"<0,1 km":decimal(r[1])+" km",r[2]].filter(Boolean).join(" · "):"Sin datos"]);
    }
    route("Desde Madrid",q?.madrid);
    for(const [key,label] of Object.entries(routes))route(label,q?.trips[key]);
    for(const [key,label] of [["river","Río"],["reservoir","Embalse"]]){
      const r=q?.[key];
      list.push([label+" en línea recta",r?(r[0]===0?"<0,1":decimal(r[0]))+" km"+(r[1]?" · "+r[1]:""):"Sin datos"]);
    }
    for(const [key,[label,unit]] of Object.entries(measures))list.push([label,q?.[key]!=null?decimal(q[key])+" "+unit:"Sin datos"]);
    return list;
  }
  function sectionFor(root,properties,compareMode){
    const panel=detailDisclosure(root,compareMode?"Comparar entornos":"Entorno y desplazamientos");
    panel.classList.add("surroundings");
    const content=el("div");panel.append(content);
    panel.addEventListener("toggle",async()=>{
      if(!panel.open||content.dataset.ready)return;
      content.textContent="Consultando el entorno…";
      try{
        const {places,updated}=await read("places.json");
        const selected=properties.map(p=>find(places,p.location));
        content.replaceChildren(el("p","geo-note","Estimaciones desde el punto del municipio o zona · "+dateLabel(updated)));
        if(selected.some(q=>!q))content.append(el("p","geo-note","Faltan datos de entorno para "+properties.filter((_,i)=>!selected[i]).map(p=>p.reference).join(", ")+"."));
        if(selected.some(Boolean)){
          const columns=selected.map(rows);
          if(compareMode){
            const scroll=el("div","compare-scroll"),table=el("table"),head=el("thead"),body=el("tbody");
            scroll.tabIndex=0;
            rowVals(head,"Entorno",properties.map(p=>p.reference+" · "+p.location.municipality),true);
            columns[0].forEach(([label],i)=>rowVals(body,label,columns.map(col=>col[i][1])));
            table.append(head,body);scroll.append(table);content.append(scroll);
          }else{
            const dl=el("dl");
            for(const [k,v] of columns[0])dl.append(el("dt",null,k),el("dd",null,v));
            content.append(dl);
          }
          content.append(el("p","geo-note","En coche, sin tráfico, entre los destinos registrados. ¹ Selección de cadenas, superficie sin verificar. Agua cartografiada, caudal sin confirmar. Clima medio de 2016–2025. El balance resta la evapotranspiración de referencia a la precipitación."),link("Fuentes y método","https://github.com/gorfreee/prepping-and-chill/blob/main/docs/map.md"));
        }
        content.dataset.ready="1";
      }catch{content.textContent="Entorno no disponible. Cierra y vuelve a abrir para reintentar."}
    });
  }
  return {read,find,measures,sectionFor};
})();
