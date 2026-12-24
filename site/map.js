"use strict";
function initAtlas(map){
  const panel=$("layerPanel"),wide=$("wideMap"),key=$("mapKey"),status=$("mapStatus");
  const source="https://github.com/gorfreee/prepping-and-chill/blob/main/docs/map.md";
  const active=new Set(),shown=new Map(),inputs={},errors=new Set();
  const poi=L.layerGroup().addTo(map),facts=L.layerGroup().addTo(map),rings=L.layerGroup().addTo(map);
  let base,locations=[],origin=null,metric="",generation=0,driveId=0,timer,alpha=.64;
  const overlay=map.createPane("thematic");
  overlay.style.zIndex=260;overlay.style.pointerEvents="none";
  const defaults={updateWhenIdle:true,keepBuffer:1,maxZoom:19};
  const ign="© <a href='https://www.ign.es/'>IGN</a> · CC BY 4.0";
  const osm="© <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a>";
  const wmts=(service,name)=>"https://www.ign.es/wmts/"+service+"?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER="+name+"&STYLE=default&TILEMATRIXSET=GoogleMapsCompatible&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&FORMAT=image/jpeg";
  const bases={
    street:["Mapa",wmts("ign-base","IGNBaseTodo").replace("image/jpeg","image/png"),ign,19],
    osm:["OSM","https://tile.openstreetmap.org/{z}/{x}/{y}.png",osm,19],
    photo:["Ortofoto",wmts("pnoa-ma","OI.OrthoimageCoverage"),"PNOA · "+ign,19],
    topo:["Relieve",wmts("mapa-raster","MTN"),ign,17]
  };
  const names={
    town:"Poblaciones",hospital:"Hospitales",urgent:"Atención continuada",health:"Centros de salud",clinic:"Consultorios y clínicas",pharmacy:"Farmacias",
    market:"Supermercados",chain:"Cadenas seleccionadas",food:"Tiendas de alimentación",fuel:"Gasolineras",tools:"Ferreterías y suministros",vet:"Veterinarios",garage:"Talleres",
    rail:"Estaciones y apeaderos",junction:"Enlaces de autovía",peak:"Cumbres",spring:"Manantiales",hike:"Postes de rutas",industry:"Áreas industriales"
  };
  const tiers=["Datos parciales","Pueblo básico","Pueblo completo","Centro comarcal","Ciudad de referencia"];
  const colors={town:"#434487",hospital:"#a72845",urgent:"#ce482d",health:"#a12958",clinic:"#9b4569",pharmacy:"#018476",market:"#955015",chain:"#a04312",food:"#aa6d20",fuel:"#445164",tools:"#856128",vet:"#7e438d",garage:"#626351",rail:"#455fb1",junction:"#1563a4",peak:"#815331",spring:"#1671ba",hike:"#337047",industry:"#585854"};
  const idee="https://servicios.idee.es/wms-inspire/",miteco="https://gis.miteco.gob.es/geoserver/",nature="https://iepnb.gob.es/geoserver/";
  const terrain={
    elevation:["Altitud","Verde <600 · ocre 600–1.000 · marrón 1.000–1.500 · blanco >1.500 m"],
    slope:["Pendiente","Verde <5° · amarillo 5–15° · naranja 15–30° · rojo >30°"],
    aspect:["Orientación","Azul N · verde E · naranja S · violeta O · sin color <3°"],
    higher:["Más de 500 m sobre el núcleo","En violeta, terreno a más de 500 m sobre el origen en 10 km"]
  };
  // label, minimum zoom, endpoint, WMS layer (null for XYZ), attribution, native zoom
  const layers={
    river:["Ríos y arroyos",8,idee+"hidrografia","HY.Network",ign],
    lake:["Lagos y embalses",8,idee+"hidrografia","HY.PhysicalWaters.Waterbodies",ign],
    roads:["Red de carreteras",9,idee+"transportes","TN.RoadTransportNetwork.RoadLink",ign],
    trains:["Vías ferroviarias",9,idee+"transportes","TN.RailTransportNetwork.RailwayLink",ign],
    flood:["Inundación fluvial · T100",9,miteco+"agua/Zi_laminas_q100/wms","Zi_laminas_q100","SNCZI · MITECO"],
    fires:["Incendios · frecuencia 2006–15",7,nature+"incendios_forestales/frec_incend_2006_2015/wms","frec_incend_2006_2015","IEPNB · MITECO"],
    parks:["Espacios protegidos",7,nature+"ENP/enp/wms","enp","IEPNB · MITECO"],
    natura:["Red Natura 2000",7,nature+"RN2000/rn2000/wms","rn2000","IEPNB · MITECO"],
    cover:["Bosques y cobertura del suelo",8,idee+"ocupacion-suelo","LC.LandCoverSurfaces",ign],
    land:["Usos del suelo",9,idee+"ocupacion-suelo","LU.ExistingLandUse",ign],
    crops:["Cultivos declarados",16,"https://sigpac-hubcloud.es/wms/ows","AU.Sigpac:cultivo_declarado","SIGPAC · FEGA"],
    fields:["Recintos agrícolas",16,"https://sigpac-hubcloud.es/wms/ows","AU.Sigpac:recinto","SIGPAC · FEGA"],
    irrigation:["Usos en regadío",10,"https://wms.mapama.gob.es/sig/DesarrolloRural/InfoAgroclimatica/UsoSueloRegadio","usos_suelo_regadio","MAPA · SIAR"],
    noise:["Ruido de carreteras · Lden",10,miteco+"evaluacionambiental/mer_carretera_lden/wms","mer_carretera_lden","MER · MITECO"],
    trainNoise:["Ruido ferroviario · Lden",10,miteco+"evaluacionambiental/mer_ferrocarril_lden/wms","mer_ferrocarril_lden","MER · MITECO"],
    lights:["Luz nocturna · 2012",5,"https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_CityLights_2012/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpg",null,"NASA GIBS · VIIRS",8],
    trails:["Rutas de senderismo",9,"https://tile.waymarkedtrails.org/hiking/{z}/{x}/{y}.png",null,"Waymarked Trails · "+osm,16]
  };
  const groups=[
    ["Poblaciones y salud","town hospital urgent health clinic pharmacy","Sanidad y OSM. Algunos centros se sitúan en el núcleo aproximado. Comprueba los horarios."],
    ["Compras y servicios","chain market food fuel vet tools garage","Cadenas seleccionadas según enseña. El tamaño de cada tienda puede variar."],
    ["Carreteras y tren","roads junction rail trains"],
    ["Agua y naturaleza","river lake spring peak parks natura trails hike","La cartografía no confirma caudal, potabilidad ni acceso motorizado."],
    ["Relieve","elevation slope aspect higher","Elige un análisis del relieve. La escala es orientativa para la zona."],
    ["Terreno y agricultura","cover land irrigation crops fields","Acerca el mapa para ver las parcelas."],
    ["Riesgos y tranquilidad","flood fires noise trainNoise industry lights","Cobertura parcial. T100 indica un periodo de retorno de 100 años. La luz nocturna muestra brillo observado, no contaminación medida."]
  ];
  const presets={
    "Vida cotidiana":["town health chain pharmacy","madrid"],
    "Naturaleza":["river lake parks peak",""],
    "Autosuficiencia":["river irrigation tools","solar"],
    "Riesgos":["flood fires","balance"]
  };
  function warn(){
    const low=[...active].filter(k=>map.getZoom()<(layers[k]?.[1]||(names[k]?territory.minZoom(k):0)));
    const msg=[];
    if([...active].some(k=>names[k])||territory.select.value){
      const coverage=territory.coverage();
      if(coverage)msg.push(coverage);
    }
    if(errors.size)msg.push("Sin cargar: "+[...errors].join(", "));
    if(low.length)msg.push("Acércate para ver "+low.map(k=>(layers[k]?.[0]||names[k]).toLowerCase()).join(", "));
    status.textContent=msg.join(" · ");status.hidden=!msg.length;
  }
  function watch(layer,label){
    let failed=false;
    layer.on("loading",()=>{failed=false});
    layer.on("tileerror",()=>{if(map.hasLayer(layer)){failed=true;errors.add(label);warn()}});
    layer.on("load",()=>{if(!failed){errors.delete(label);warn()}});
    layer.on("remove",()=>{errors.delete(label);warn()});
    return layer;
  }
  const baseButtons={};
  function baseMap(k){
    if(base)base.remove();
    const [label,url,attribution,maxNativeZoom]=bases[k];
    $("map").classList.toggle("photo",k!=="street"&&k!=="osm");
    base=watch(L.tileLayer(url,{...defaults,maxNativeZoom,attribution}),label).addTo(map);
    for(const [id,b] of Object.entries(baseButtons))b.setAttribute("aria-pressed",id===k);
  }
  function renderTerrain(k){
    const ref=origin;
    const grid=L.gridLayer({...defaults,pane:"thematic",opacity:alpha,maxNativeZoom:12,
      attribution:"<a href='https://github.com/tilezen/joerd/blob/master/docs/attribution.md'>Mapzen Terrain</a>"});
    grid.createTile=(c,done)=>{
      const canvas=el("canvas"),ctx=canvas.getContext("2d");
      canvas.width=canvas.height=256;
      const image=new Image();
      image.crossOrigin="anonymous";
      image.onerror=()=>done(Error("DEM"),canvas);
      image.onload=()=>{
        try{
          ctx.drawImage(image,0,0);
          const pixels=ctx.getImageData(0,0,256,256),data=pixels.data,height=new Float32Array(65536);
          const size=256*2**c.z,lat=map.unproject([c.x*256,c.y*256+128],c.z).lat;
          const step=40075017*Math.cos(lat*Math.PI/180)/size;
          const center=ref&&map.project([ref.lat,ref.lon],c.z);
          for(let i=0;i<height.length;i++)height[i]=data[i*4]*256+data[i*4+1]+data[i*4+2]/256-32768;
          for(let i=0;i<height.length;i++){
            const x=i%256,y=i>>8,h=height[i];
            let color;
            if(k==="higher"){
              if(center&&h>ref.alt+500&&Math.hypot(c.x*256+x-center.x,c.y*256+y-center.y)*step<=10000)color=0x8226c1;
            }else if(k==="elevation")color=h<600?0x4d9b69:h<1000?0xd4ac51:h<1500?0x965439:0xfdf6ee;
            else{
              const dx=(height[i+(x<255?1:0)]-height[i-(x?1:0)])/(x&&x<255?2:1);
              const dy=(height[i+(y<255?256:0)]-height[i-(y?256:0)])/(y&&y<255?2:1);
              const slope=Math.atan(Math.hypot(dx,dy)/step)*180/Math.PI;
              if(k==="slope")color=slope<5?0x359a6a:slope<15?0xf5d052:slope<30?0xe58142:0xad2349;
              else if(slope>=3)color=Math.abs(dx)>Math.abs(dy)?(dx>0?0x8744ae:0x328550):(dy>0?0x3975c6:0xf49533);
            }
            data[i*4]=color>>16;data[i*4+1]=(color>>8)&255;data[i*4+2]=color&255;data[i*4+3]=color?255:0;
          }
          ctx.putImageData(pixels,0,0);done(null,canvas);
        }catch(e){done(e,canvas)}
      };
      image.src="https://s3.amazonaws.com/elevation-tiles-prod/terrarium/"+c.z+"/"+c.x+"/"+c.y+".png";
      return canvas;
    };
    return grid;
  }
  function addRaster(k){
    if(terrain[k])return watch(renderTerrain(k),terrain[k][0]);
    const [label,minZoom,url,id,attribution,maxNativeZoom]=layers[k];
    const opts={...defaults,minZoom,attribution,opacity:alpha,pane:"thematic",maxNativeZoom:maxNativeZoom||19};
    const layer=id?L.tileLayer.wms(url,{...opts,layers:id,format:"image/png",transparent:true,uppercase:true,version:"1.3.0"}):L.tileLayer(url,opts);
    return watch(layer,label);
  }
  const metrics={madrid:["Coche desde Madrid","min"],...environment.measures};
  function showFacts(){
    facts.clearLayers();
    if(!metric)return;
    const points=locations.map(q=>map.project([q.lat,q.lon]));
    const crowded=points.some((p,i)=>points.slice(0,i).some(b=>Math.abs(p.x-b.x)<118&&Math.abs(p.y-b.y)<36));
    if(crowded)return;
    for(const q of locations){
      const value=metric==="madrid"?q.madrid?.[0]:q[metric];
      if(value==null)continue;
      const label=metric==="madrid"?travel(value):value.toLocaleString("es-ES")+" "+metrics[metric][1];
      const chip=el("span","map-metric",label);
      if(metric==="madrid")chip.dataset.band=value<=120?1:value<=180?2:value<=240?3:4;
      L.marker([q.lat,q.lon],{icon:L.divIcon({className:"fact-label",html:chip,iconSize:[0,0]}),interactive:false,keyboard:false,zIndexOffset:1000}).addTo(facts);
    }
  }
  function legend(){
    key.replaceChildren();territory.legend(key);
    const t=[...active].find(k=>terrain[k]);
    if(t)key.append(el("span",null,terrain[t][1]+(t==="higher"&&origin?" · "+origin.name:"")));
    if(metric){
      const title=el("strong",null,metrics[metric][0]);key.append(title);
      if(!facts.getLayers().length){
        const list=el("div","metric-list");
        for(const q of locations){
          const label=metric==="madrid"?travel(q.madrid?.[0]):q[metric]?.toLocaleString("es-ES")+" "+metrics[metric][1];
          list.append(button(q.name+" · "+(metric!=="madrid"&&q[metric]==null?"Sin datos":label),()=>map.setView([q.lat,q.lon],12)));
        }
        if(!locations.length)list.textContent="Sin datos para esta selección";
        key.append(list);
      }
    }
    if(active.has("drive")&&origin){
      const wrap=el("span","iso-key",origin.name+" · min ");
      for(const [n,c] of Object.entries(bands)){
        const chip=el("b",null,n);chip.style.borderColor=c;wrap.append(chip);
      }
      wrap.append(button("Quitar",()=>{active.delete("drive");apply()}));
      key.append(wrap);
    }
    key.hidden=!key.childElementCount;
  }
  let pointSource=false;
  async function drawPoints(){
    const token=++generation;
    poi.clearLayers();
    const wanted=[...active].filter(k=>names[k]);
    errors.delete("servicios");
    if(wanted.length!==0&&!pointSource){
      map.attributionControl.addAttribution(osm+" · Sanidad · Aragón Open Data · CartoCiudad");
      pointSource=true;
    }
    if(!wanted.length){
      if(pointSource)map.attributionControl.removeAttribution(osm+" · Sanidad · Aragón Open Data · CartoCiudad");
      pointSource=false;warn();return;
    }
    const bounds=map.getBounds().pad(.1),zoom=map.getZoom(),cells=new Map();
    let result;
    try{result=await territory.points(wanted,bounds,zoom)}catch{if(generation===token){errors.add("servicios");warn()}return}
    if(token!==generation||view!=="map")return;
    if(result.partial)errors.add("servicios");
    const points=result.rows;
    const step=zoom>=16?22:zoom>=13?37:56;
    for(const p of points){
      const [k,a,b,,level]=p;
      if(!active.has(k)||zoom<territory.minZoom(k)||!bounds.contains([a,b])||(k==="town"&&level<Number(minimum.value)))continue;
      if(k==="chain"&&active.has("market"))continue;
      const pt=map.project([a,b]),id=Math.floor(pt.x/step)+"/"+Math.floor(pt.y/step);
      if(!cells.has(id))cells.set(id,[]);
      cells.get(id).push(p);
    }
    for(const group of cells.values()){
      const [k,a,b,title,level]=group[0],count=group.length;
      const center=count===1?[a,b]:[1,2].map(i=>group.reduce((sum,p)=>sum+p[i],0)/count);
      const dot=el("span","poi-dot",count>1?String(count):k==="town"?(level?"N"+level:"·"):"");
      dot.style.background=count>1?"#374851":k==="town"&&!level?"#65786f":colors[k];
      const desc=count>1?count+" puntos cercanos":names[k]+(title?" · "+title:"");
      const marker=L.marker(center,{icon:L.divIcon({className:"poi-icon",html:dot,iconSize:[26,26]}),title:desc,zIndexOffset:-500}).addTo(poi);
      if(count>1&&zoom<17){
        marker.on("click",()=>map.setView(center,Math.min(17,zoom+2)));continue;
      }
      if(count===1&&k==="town"){
        marker.on("click",()=>territory.visit(territory.townEntry(group[0])));continue;
      }
      const pop=el("div","map-popup");
      for(const p of group){
        const [type,lat,lon,name]=p;
        if(type==="town"){
          pop.append(button(name,()=>territory.visit(territory.townEntry(p))));continue;
        }
        pop.append(el("strong",null,name||names[type]));
        if(name)pop.append(el("small",null,names[type]));
        if(type==="urgent")pop.append(link("Directorio de Sanidad","https://www.sanidad.gob.es/ciudadanos/centrosCA.do"));
        pop.append(link("Abrir punto en el mapa","https://www.openstreetmap.org/?mlat="+lat+"&mlon="+lon+"#map=17/"+lat+"/"+lon));
      }
      marker.bindPopup(pop,{maxWidth:215,maxHeight:175});
    }
    warn();
  }
  const bands={15:"#087350",30:"#2276b1",45:"#bd7206",60:"#b43357"};
  let renderedDrive;
  async function showDrive(){
    const selected=active.has("drive")?origin:null;
    if(renderedDrive===selected)return;
    renderedDrive=selected;
    const token=++driveId;
    errors.delete("isócronas");rings.clearLayers();
    if(!selected)return;
    try{
      const data=await environment.read(selected.iso);
      if(token!==driveId)return;
      for(const n of [60,45,30,15])L.geoJSON(data[n],{interactive:false,attribution:"Valhalla · "+osm,
        style:{color:bands[n],weight:1.6,fillOpacity:.14}}).addTo(rings);
      map.fitBounds(rings.getLayers()[0].getBounds(),{padding:[22,24],animate:false});
    }catch{if(token===driveId){renderedDrive=null;errors.add("isócronas");warn()}}
  }
  function apply(){
    for(const [k,v] of shown)if(!active.has(k)){v.remove();shown.delete(k)}
    for(const k of active){
      if((layers[k]||terrain[k])&&!shown.has(k))shown.set(k,addRaster(k).addTo(map));
    }
    for(const [k,input] of Object.entries(inputs))input.checked=active.has(k);
    metricSelect.value=metric;
    for(const option of metricSelect.options){
      if(option.value)option.disabled=!locations.some(q=>q[option.value]!=null);
    }
    for(const [label,b] of Object.entries(modes)){
      const [items,m]=presets[label];
      b.setAttribute("aria-pressed",(m===metric||(territory.exploring&&m===territory.select.value&&!metric))&&items.split(" ").length===active.size&&items.split(" ").every(k=>active.has(k)));
    }
    const count=active.size+Number(!!metric)+Number(!!territory.select.value);
    $("layerCount").hidden=!count;$("layerCount").textContent=count;
    legends.replaceChildren();
    for(const k of active){
      const layer=layers[k];
      if(!layer?.[3])continue;
      const params=new URLSearchParams({SERVICE:"WMS",VERSION:"1.3.0",REQUEST:"GetLegendGraphic",FORMAT:"image/png",LAYER:layer[3]});
      legends.append(link("Leyenda · "+layer[0],layer[2]+"?"+params));
    }
    showDrive();showFacts();drawPoints();legend();warn();
  }
  function drawer(target){
    for(const [k,id] of [["layers","layerPanel"],["mapFilters","mapFilterPanel"],["explore","territoryPanel"]]){
      const open=target===k;
      $(id).hidden=!open;$(k).setAttribute("aria-expanded",open);
      if(open){
        map.closePopup();$(id).scrollTop=0;
        if(k==="mapFilters")setFiltersOpen(true);
      }
    }
  }
  function dismiss(){
    const prev=!panel.hidden?"layers":!$("mapFilterPanel").hidden?"mapFilters":!$("territoryPanel").hidden?"explore":null;
    drawer(null);
    if(prev==="mapFilters")setFiltersOpen(false);
    if(prev)$(prev).focus({preventScroll:true});
  }
  function toggleWide(){
    dismiss();
    const enter=!wide.open;
    if(enter){
      setFiltersOpen(false);
      wide.append($("mapPanel"));
      $("mapFilterPanel").append($("catalogTools"));
      wide.showModal();map.scrollWheelZoom.enable();
    }else{
      wide.close();
      $("workspace").append($("mapPanel"));
      filterHome.after($("catalogTools"));map.scrollWheelZoom.disable();
    }
    $("mapFilters").hidden=!enter;
    const title=enter?"Salir de pantalla completa":"Pantalla completa";
    $("expand").setAttribute("aria-label",title);$("expand").title=title;
    $("expand").querySelector("path").setAttribute("d",enter?"M3 9h6V3m6 0v6h6m0 6h-6v6m-6 0v-6H3":"M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6");
    $("expand").focus({preventScroll:true});
    map.invalidateSize({animate:false});drawPoints();
  }
  const filterHome=document.createComment("catalogue filters");
  $("catalogTools").before(filterHome);
  $("expand").disabled=$("layers").disabled=false;
  $("expand").onclick=toggleWide;
  $("fit").addEventListener("click",dismiss);
  for(const [k,id] of [["layers","layerPanel"],["mapFilters","mapFilterPanel"]]){
    $(k).onclick=()=>$(id).hidden?drawer(k):dismiss();
  }
  $("applyFilters").addEventListener("click",()=>{if(wide.open)dismiss()});
  wide.oncancel=e=>{e.preventDefault();toggleWide()};
  document.addEventListener("keydown",e=>{
    if(e.key!=="Escape"||$("detail").open||view!=="map")return;
    if(!panel.hidden||!$("mapFilterPanel").hidden||!$("territoryPanel").hidden){e.preventDefault();dismiss()}
    else if(map.getContainer().querySelector(".leaflet-popup")){e.preventDefault();map.closePopup()}
  },true);
  map.on("click",dismiss);
  map.on("moveend resize",()=>{clearTimeout(timer);timer=setTimeout(()=>{if(view==="map"){drawPoints();warn()}},120)});
  new ResizeObserver(()=>{if(view==="map")map.invalidateSize({animate:false})}).observe($("map"));
  const modes={},metricSelect=el("select"),place=el("select"),minimum=el("select");
  function reset(){
    active.clear();metric="";minimum.value="1";territory.select.value="";territory.redraw();apply();
  }
  const header=el("div","drawer-title");
  header.append(el("strong",null,"Capas del mapa"),button("Limpiar",reset),button("Listo",dismiss,"primary"));
  panel.append(header);
  const baseRow=el("div","base-row"),modeRow=el("div","mode-row");
  for(const [k,[label]] of Object.entries(bases)){
    const b=button(label,()=>baseMap(k));baseButtons[k]=b;baseRow.append(b);
  }
  for(const [label,[items,value]] of Object.entries(presets)){
    const b=button(label,()=>{
      if(b.getAttribute("aria-pressed")==="true"){reset();return}
      active.clear();for(const k of items.split(" "))active.add(k);
      if(territory.exploring&&value&&value!=="madrid"){
        metric="";territory.select.value=value;territory.redraw();
      }else{
        metric=value;apply();
      }
    });modes[label]=b;modeRow.append(b);
  }
  panel.append(baseRow,el("h3",null,"Vistas rápidas"),modeRow);
  function check(k,label){
    const row=el("label","atlas-row"),input=el("input");
    input.type="checkbox";input.value=k;inputs[k]=input;
    input.onchange=()=>{
      if(terrain[k])for(const id in terrain)active.delete(id);
      if(input.checked)active.add(k);else active.delete(k);
      apply();
    };
    if(names[k]){
      const dot=el("i");dot.style.background=colors[k];row.append(dot);
    }
    row.append(el("span",null,label),input);
    return row;
  }
  const locationNote=el("p","geo-note");
  place.setAttribute("aria-label","Punto de partida");
  place.onchange=()=>{
    origin=locations[place.selectedIndex];refreshOrigin();apply();
    if(!active.has("drive"))map.setView([origin.lat,origin.lon],11);
  };
  panel.append(el("h3",null,"Punto de partida"),place,check("drive","En coche · 15, 30, 45 y 60 min"),locationNote);
  metricSelect.setAttribute("aria-label","Indicador por municipio");
  metricSelect.append(new Option("Sin indicador",""));
  for(const [id,[label]] of Object.entries(metrics))metricSelect.append(new Option(label,id));
  metricSelect.onchange=()=>{metric=metricSelect.value;apply()};
  panel.append(el("h3",null,"Comparar municipios"),metricSelect,el("p","geo-note","Viaje desde Madrid, cobertura, clima, agua y energía. Los valores se muestran junto a las propiedades."));
  minimum.append(new Option("Todos los núcleos","0"));
  minimum.setAttribute("aria-label","Nivel mínimo de servicios");
  for(const [i,t] of tiers.entries())if(i)minimum.append(new Option(i+" · "+t+" o superior",String(i)));
  minimum.value="1";
  minimum.onchange=drawPoints;
  for(const [title,items,note] of groups){
    const group=el("details"),summary=el("summary",null,title);
    group.append(summary);
    for(const k of items.split(" ")){
      group.append(check(k,names[k]||terrain[k]?.[0]||layers[k][0]));
      if(k==="town")group.append(minimum);
    }
    if(note)group.append(el("p","geo-note",note));
    panel.append(group);
  }
  const legends=el("div","raster-legends");
  panel.append(legends);
  const slider=el("input"),opacity=el("label","atlas-row","Opacidad");
  Object.assign(slider,{type:"range",min:10,max:100,value:64});
  slider.oninput=()=>{alpha=Number(slider.value)/100;territory.setOpacity(alpha);for(const layer of shown.values())layer.setOpacity(alpha)};
  opacity.append(slider);
  panel.append(opacity,el("p","geo-note","Servicios en nueve provincias y entorno limítrofe. La cobertura es parcial. Elige Explorar para ver el clima y la conectividad regionales."),link("Fuentes, niveles y fechas",source));
  let implicitTown=false,previousMinimum="1";
  const territory=createTerritory(map,names,tiers,{
    dismiss,drawer,drive,opacity:()=>alpha,legend:apply,
    error:(name,failed)=>{if(failed)errors.add(name);else errors.delete(name);warn()},
    discover(){
      previousMinimum=minimum.value;implicitTown=!active.has("town");
      active.add("town");active.delete("drive");active.delete("higher");
      metric="";minimum.value="0";apply();
    },
    candidates(){
      if(implicitTown)active.delete("town");
      minimum.value=previousMinimum;apply();
    }
  });
  const regionShortcut=button("Clima y conectividad regional",()=>{
    if(!territory.exploring)territory.setMode(true);
    drawer("explore");territory.select.focus();
  },"secondary region-link");
  modeRow.after(regionShortcut);
  baseMap("street");
  let lastSync=0;
  function refreshOrigin(){
    if(shown.has("higher")){shown.get("higher").remove();shown.delete("higher")}
    place.disabled=inputs.drive.disabled=inputs.higher.disabled=!origin;
    if(!origin){active.delete("drive");active.delete("higher")}
    locationNote.textContent=origin?"Desde el núcleo o zona. Estimación sin tráfico.":"Sin datos de entorno para esta selección.";
  }
  async function sync(located){
    const token=++lastSync;
    try{
      const data=await environment.read("places.json");
      if(token!==lastSync)return;
      locations=territory.exploring?[...data.places]:[...new Set(located.map(p=>environment.find(data.places,p.location)).filter(Boolean))].sort((a,b)=>a.name.localeCompare(b.name));
      if(!locations.includes(origin)){
        active.delete("drive");origin=locations[0]||null;refreshOrigin();
      }
      place.replaceChildren(...locations.map(q=>new Option(q.name,q.name)));
      if(origin)place.value=origin.name;
      errors.delete("entorno");apply();
    }catch{if(token===lastSync){locations=[];origin=null;refreshOrigin();errors.add("entorno");apply()}}
  }
  function selectLocation(loc){
    const q=environment.find(locations,loc);
    if(!q||q===origin)return;
    origin=q;place.value=q.name;refreshOrigin();apply();
  }
  function drive(loc){
    map.closePopup();
    const q=environment.find(locations,loc);
    if(!q){drawer("layers");locationNote.textContent="Aún no hay isócronas para "+loc.municipality+".";return}
    origin=q;place.value=q.name;refreshOrigin();active.add("drive");renderedDrive=null;apply();
  }
  refreshOrigin();
  return {sync,drive,dismiss,selectLocation,get exploring(){return territory.exploring},candidates:()=>territory.setMode(false)};
}
