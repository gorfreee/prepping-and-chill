(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const number = new Intl.NumberFormat("es-ES", {maximumFractionDigits:2});
  const currency = new Intl.NumberFormat("es-ES",{style:"currency",currency:"EUR",maximumFractionDigits:2});
  const money = n => currency.format(n);
  const unit = (n,u) => number.format(n)+" "+u;
  const set = (id, value) => { $(id).textContent = value; };
  const nav = document.querySelector(".guide-index");
  if (nav && matchMedia("(max-width: 760px)").matches) nav.open=false;
  const filter = $("aid-filter");
  if (filter) {
    const cards = [...document.querySelectorAll(".aid-card")];
    filter.addEventListener("change",()=>{
      let count=0;
      for(const row of cards){row.hidden=!!filter.value&&row.dataset.fit!==filter.value;if(!row.hidden) count++}
      set("aid-count",count+" registros");
    });
  }
  function bindCalc(id, outputIds, update) {
    const block=$(id);
    if(!block)return;
    const form=block.querySelector("form");
    function refresh(){
      if(!form.checkValidity()){for(const out of outputIds)set(out,"—");return;}
      const get = name => $(name).valueAsNumber;
      update(get);
    }
    form.addEventListener("input",refresh);
    form.addEventListener("change",refresh);
    form.addEventListener("reset",()=>setTimeout(refresh,0));
    form.addEventListener("submit",e=>e.preventDefault());
    refresh();
  }
  function tax(base,bands){
    let result=0,last=0;
    for(const [limit,rate] of bands){
      const upper=limit??base;
      result+=Math.max(0,Math.min(base,upper)-last)*rate/100;
      if(base<=upper) break;
      last=upper;
    }
    return result;
  }
  if($("purchase-calc")){
    fetch("knowledge-taxes.json").then(r=>{if(!r.ok)throw Error("Datos no disponibles");return r.json()}).then(data=>{
      bindCalc("purchase-calc",["base","itp","total","margin","yearly"],g=>{
        const region=data.regions.find(r=>r.id===$("region").value);
        const base=Math.max(g("price"),g("reference"));
        const itp=tax(base,region.bands);
        const total=g("price")+itp+g("fees")+g("works")+g("adapt")+g("reserve");
        set("base",money(base));set("itp",money(itp));set("total",money(total));
        set("margin",money(g("ceiling")-total));set("yearly",money(g("ibi")+g("annual")));
        const note=$("tax-note");
        note.replaceChildren(document.createTextNode((region.note||"Tipo general; confirmar base imponible y supuestos especiales.")+" "));
        const link=document.createElement("a");link.href=region.source;link.target="_blank";link.rel="noopener noreferrer";link.textContent="Fuente del tipo";note.append(link);
      });
    }).catch(()=>set("tax-note","No se han podido cargar los tipos de ITP. No se calcula el coste hasta recuperarlos."));
  }
  bindCalc("energy-calc",["battery","production","balance"],g=>{
    const nominal=g("load")*g("backup")/(g("dod")/100*g("eff")/100);
    const production=g("kwp")*g("yield");
    set("battery",unit(nominal,"kWh"));set("production",unit(production,"kWh/día"));set("balance",unit(production-g("load"),"kWh/día"));
  });
  bindCalc("water-calc",["daily-water","tank","harvest"],g=>{
    const daily=g("people")*g("lpp")+g("garden");
    set("daily-water",unit(daily,"L/día"));set("tank",unit(daily*g("days"),"L"));set("harvest",unit(g("roof")*g("rain")*g("collect")/100,"L"));
  });
})();
