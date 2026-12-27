(()=>{
"use strict";
const $=id=>document.getElementById(id);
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
    try{localStorage.setItem("pc-theme",value)}catch{}
    apply(value);
  }
  try{apply(localStorage.getItem("pc-theme"))}catch{apply("system")}
  toggle.addEventListener("click",()=>save(toggle.value));
  auto.addEventListener("change",()=>save(auto.checked?"system":media.matches?"dark":"light"));
  media.addEventListener("change",()=>{if(auto.checked)apply("system")});
}
initTheme();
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
})();
