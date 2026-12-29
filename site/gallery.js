"use strict";
/* Galleries use direct HTTPS URLs only. No fetching HTML, proxying, storage of
   image bytes, or guessing CDN paths. One image per visible card; current slide
   and visible thumbnail strip only in the full-screen viewer. */
window.gallery=(()=>{
  const byId=id=>document.getElementById(id);
  const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n};
  const paths={photos:"M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 6M16 9h.01",left:"m15 6-6 6 6 6",right:"m9 6 6 6-6 6",expand:"M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6",close:"M6 6l12 12M6 18 18 6",zoom:"M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM15 15l6 6M7 10h6m-3-3v6",external:"M14 3h7v7M21 3 10 14M10 5H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"};
  function icon(name){
    const ns="http://www.w3.org/2000/svg",s=document.createElementNS(ns,"svg"),p=document.createElementNS(ns,"path");
    s.setAttribute("class","icon");s.setAttribute("viewBox","0 0 24 24");s.setAttribute("aria-hidden","true");p.setAttribute("d",paths[name]);s.append(p);return s;
  }
  function button(label,fn,cls,shape,showText=false){
    const b=el("button",cls);b.type="button";b.title=label;b.setAttribute("aria-label",label);if(shape)b.append(icon(shape));if(showText||!shape)b.append(el("span",null,label));b.addEventListener("click",fn);return b;
  }
  function external(g,cls,label){
    const a=el("a",cls);a.href=g.listing.url;a.target="_blank";a.rel="noopener noreferrer";a.append(icon("photos"),el("span",null,label||sourceLabel(g)));a.title="Abrir fotografías en "+g.listing.provider;return a;
  }
  function galleries(p){
    const stored=new Map((p.photo_galleries||[]).map(g=>[g.source,g]));
    const out=(p.sources||[]).filter(s=>s.kind==="listing"&&s.method!=="index").map(listing=>{
      const g=stored.get(listing.id)||{};
      return {...g,listing,images:g.status==="embedded"&&g.authorization?g.images||[]:[]};
    });
    // Prefer a complete gallery, then the one with the most photos, retaining
    // canonical source order for ties. Never default to a partial cover.
    const complete=g=>g.images.length>0&&g.count===g.images.length;
    return out.sort((a,b)=>Number(complete(b))-Number(complete(a))||
      b.images.length-a.images.length||Number(b.count!=null)-Number(a.count!=null));
  }
  const sourceLabel=g=>g.count==null?"Ver fotos · "+g.listing.provider:(g.count+" "+(g.count_kind==="items"?"imágenes":"fotos")+" · "+g.listing.provider);
  const partial=g=>g.count!=null&&g.count>g.images.length;
  const coverageLabel=g=>partial(g)?g.images.length+" de "+g.count+" enlazadas":g.images.length+" imágenes";
  const lastPositions=new Map();
  const key=(p,g)=>p.id+":"+g.listing.id;
  const position=(p,g)=>Math.min(lastPositions.get(key(p,g))||0,Math.max(0,g.images.length-1));
  const remember=(p,g,i)=>lastPositions.set(key(p,g),i);
  const observer=typeof IntersectionObserver==="function"?new IntersectionObserver(entries=>{
    for(const entry of entries){
      if(entry.isIntersecting&&entry.target.isConnected){
        observer.unobserve(entry.target);
        const img=entry.target;
        if(img.dataset.src){img.src=img.dataset.src;delete img.dataset.src}
      }
    }
  },{rootMargin:"120px"}):null;
  function dispose(root){for(const img of root.querySelectorAll("img[data-src]"))observer?.unobserve(img)}
  function image(photo,{thumb=false,immediate=false,alt=""}={}){
    const img=el("img","gallery-image");img.alt=alt;img.decoding="async";img.referrerPolicy="no-referrer";img.draggable=false;
    const url=(thumb&&photo.thumbnail)||photo.url;
    if(immediate||!observer){img.src=url}else{img.loading="lazy";img.dataset.src=url;observer.observe(img)}
    return img;
  }
  // Try the other already-observed size once, never fabricate a CDN URL.
  function onImageFailure(img,photo,thumb,fail){
    const preferred=(thumb&&photo.thumbnail)||photo.url;
    const alternative=thumb?photo.url:photo.thumbnail;
    let retried=false;
    img.addEventListener("error",()=>{
      if(!retried&&alternative&&alternative!==preferred){retried=true;img.src=alternative;return}
      img.hidden=true;fail();
    });
  }
  function attachSwipe(node,move){
    let start=null;
    node.addEventListener("pointerdown",e=>{if(e.pointerType==="touch")start=[e.clientX,e.clientY]},{passive:true});
    node.addEventListener("pointerup",e=>{
      if(!start||e.pointerType!=="touch")return;
      const dx=e.clientX-start[0],dy=e.clientY-start[1];start=null;
      if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.3){move(dx<0?1:-1);node.addEventListener("click",cancelClick,{capture:true,once:true});setTimeout(()=>node.removeEventListener("click",cancelClick,true),400)}
    });
    node.addEventListener("pointercancel",()=>{start=null});
  }
  const cancelClick=e=>{e.preventDefault();e.stopPropagation()};
  function renderImage(stage,p,g,i,{immediate=false,thumb=false,onError}={}){
    dispose(stage);const photo=g.images[i],img=image(photo,{thumb,immediate,alt:photo.label||p.title+" · imagen "+(i+1)});
    const failure=el("div","gallery-failed");failure.hidden=true;failure.append(icon("photos"),el("span",null,"Imagen no disponible"),external(g,"gallery-failure-link","Ver original"));
    onImageFailure(img,photo,thumb,()=>{failure.hidden=false;onError?.()});
    stage.replaceChildren(img,failure);return img;
  }
  let getProperties=()=>[];
  function compact(p,{variant="compact"}={}){
    const g=galleries(p)[0];if(!g)return el("span","gallery-unavailable","Fotos no comprobadas");
    if(!g.images.length)return external(g,"gallery-compact gallery-external",variant==="compare"?(g.count==null?"Fotos":g.count+" fotos"):sourceLabel(g));
    const b=button("Ver "+g.images.length+" fotos",()=>open(p,g,position(p,g)),"gallery-compact","photos",true);
    return b;
  }
  function carousel(p,g,{variant="card"}={}){
    const root=el("div","gallery-carousel gallery-"+variant),frame=el("div","gallery-frame"),stage=el("div","gallery-stage"),caption=el("div","gallery-caption");
    let i=position(p,g);
    const expand=button("Abrir galería a pantalla completa",showViewer,"gallery-expand gallery-overlay","expand");
    const count=el("span","gallery-counter");
    const prev=button("Foto anterior",()=>move(-1),"gallery-prev gallery-overlay","left");
    const next=button("Foto siguiente",()=>move(1),"gallery-next gallery-overlay","right");
    function paint(){
      remember(p,g,i);renderImage(stage,p,g,i,{thumb:variant==="card"});
      count.textContent=(i+1)+" / "+g.images.length;prev.hidden=next.hidden=g.images.length<2;
      if(variant==="detail"||partial(g))caption.replaceChildren(external(g,"gallery-caption-link",g.listing.provider),el("span",null,coverageLabel(g)));
    }
    function move(delta){i=(i+delta+g.images.length)%g.images.length;paint()}
    function showViewer(){
      open(p,g,i,expand,()=>{
        const last=position(p,g);
        if(root.isConnected&&i!==last){i=last;paint()}
      });
    }
    frame.append(stage,prev,next,expand,count);root.append(frame);if(variant==="detail"||partial(g))root.append(caption);paint();
    stage.addEventListener("click",e=>{if(!e.target.closest("a"))showViewer()});
    attachSwipe(stage,move);
    return root;
  }
  function create(p,{variant="card",visual=true}={}){
    const gs=galleries(p),g=gs[0];
    if(!g)return null;
    if(variant==="detail"){
      const root=el("section","gallery-detail-section");const header=el("div","gallery-detail-head");header.append(el("h3",null,"Fotografías"));
      if(g.images.length)header.append(button("Ver todas",()=>open(p,g,position(p,g)),"gallery-compact","expand",true));root.append(header);
      if(g.images.length)root.append(carousel(p,g,{variant:"detail"}));
      const links=el("div","gallery-sources");
      for(const src of gs)links.append(src.images.length?button(sourceLabel(src),()=>open(p,src,position(p,src)),"gallery-source","photos",true):external(src,"gallery-source"));
      root.append(links);return root;
    }
    if(variant==="card"&&visual&&g.images.length)return carousel(p,g);
    if(variant==="compare"&&g.images.length){
      const cover=el("div","gallery-compare-cover"),b=button("Ver "+g.images.length+" fotos",()=>open(p,g,position(p,g)),"gallery-cover-button","photos",true);
      const photo=g.images[position(p,g)],img=image(photo,{thumb:true,alt:p.title});onImageFailure(img,photo,true,()=>cover.classList.add("gallery-compare-unavailable"));cover.append(img,b);return cover;
    }
    return compact(p,{variant});
  }
  let active=null,origin=null,onClose=null,collection=[],galleryIndex=0,slide=0,zoomed=false,stripKey=null;
  function current(){return galleries(active)[galleryIndex]}
  function open(p,g,i=0,trigger=document.activeElement,afterClose=null){
    const dialog=byId("photoViewer");
    if(!dialog.open){origin=trigger;onClose=afterClose;collection=getProperties().filter(x=>galleries(x).length);if(!collection.some(x=>x.id===p.id))collection=[p,...collection];dialog.showModal()}
    active=p;galleryIndex=Math.max(0,galleries(p).findIndex(x=>x.listing.id===g.listing.id));slide=i;zoomed=false;paintViewer();byId("closePhotos").focus();
  }
  function step(delta){
    const g=current();if(!g?.images.length)return;
    slide=(slide+delta+g.images.length)%g.images.length;zoomed=false;paintViewer();
  }
  function propertyStep(delta){
    const i=collection.findIndex(p=>p.id===active.id),p=collection[i+delta];if(!p)return;
    active=p;galleryIndex=0;slide=position(p,current());zoomed=false;paintViewer();
  }
  function sizeZoom(){
    const stage=byId("photoStage"),img=stage.querySelector("img");
    if(!zoomed||!img?.naturalWidth||!img.naturalHeight)return;
    // Double the fitted image, not its surrounding letterbox. Both dimensions
    // use the same scale, so portrait images and floor plans also pan naturally.
    const scale=2*Math.min(stage.offsetWidth/img.naturalWidth,stage.offsetHeight/img.naturalHeight);
    stage.style.setProperty("--zoom-width",img.naturalWidth*scale+"px");
    stage.style.setProperty("--zoom-height",img.naturalHeight*scale+"px");
    stage.scrollTo({left:(stage.scrollWidth-stage.clientWidth)/2,top:(stage.scrollHeight-stage.clientHeight)/2});
  }
  function applyZoom(){
    const stage=byId("photoStage"),control=byId("photoZoom");
    stage.classList.toggle("zoomed",zoomed);
    control.setAttribute("aria-pressed",String(zoomed));
    control.title=zoomed?"Volver a encajar foto":"Ampliar foto";
    control.querySelector("path").setAttribute("d",paths.zoom.replace("m-3-3v6",zoomed?"":"m-3-3v6"));
    if(zoomed)sizeZoom();
    else {
      stage.style.removeProperty("--zoom-width");stage.style.removeProperty("--zoom-height");
      stage.scrollTo({top:0,left:0});
    }
  }
  function paintViewer(){
    const gs=galleries(active),g=gs[galleryIndex],n=g.images.length,stage=byId("photoStage"),thumbs=byId("photoThumbs"),opts=byId("photoSource");
    slide=Math.min(slide,Math.max(n-1,0));remember(active,g,slide);
    byId("photoTitle").textContent=active.reference+" · "+active.title;
    byId("photoPosition").textContent=n?(slide+1)+" / "+n:sourceLabel(g);
    byId("photoOriginal").href=g.listing.url;
    byId("photoOriginal").textContent="Anuncio · "+g.listing.provider+(n&&partial(g)?" · "+coverageLabel(g):"");
    opts.replaceChildren(...gs.map((x,i)=>{const o=el("option",null,x.listing.provider+(x.images.length?" · "+x.images.length+" enlazadas":" · abrir anuncio"));o.value=i;return o}));opts.value=galleryIndex;opts.hidden=gs.length===1;
    byId("photoPrev").hidden=byId("photoNext").hidden=n<2;
    const zoomControl=byId("photoZoom");
    zoomControl.hidden=!n;zoomControl.disabled=true;applyZoom();
    if(n){
      const img=renderImage(stage,active,g,slide,{immediate:true,onError:()=>{if(img.isConnected)zoomControl.disabled=true}});
      const ready=()=>{if(img.isConnected&&img.naturalWidth)zoomControl.disabled=false};
      img.addEventListener("load",ready,{once:true});if(img.complete)ready();
    }
    else {dispose(stage);const empty=el("div","gallery-failed");empty.append(icon("photos"),el("span",null,"Galería en el portal"),external(g,"gallery-failure-link",sourceLabel(g)));stage.replaceChildren(empty)}
    thumbs.hidden=n<2;
    // Keep existing thumbnail elements while sliding the seven-item window.
    // Recreating them on each arrow press can refetch remote no-cache images.
    const nextStripKey=key(active,g);
    if(stripKey!==nextStripKey){dispose(thumbs);thumbs.replaceChildren();stripKey=nextStripKey}
    const start=Math.max(0,Math.min(slide-3,n-7)),end=n<2?0:Math.min(n,start+7);
    for(const b of Array.from(thumbs.children)){
      const i=Number(b.dataset.index);
      if(i<start||i>=end){dispose(b);b.remove()}
    }
    const existing=new Map(Array.from(thumbs.children,b=>[Number(b.dataset.index),b]));
    for(let i=start;i<end;i++){
      let b=existing.get(i);
      if(!b){
        b=button("Foto "+(i+1),()=>{slide=i;zoomed=false;paintViewer();byId("photoThumbs").querySelector('[aria-current="true"]')?.focus()},"gallery-thumb");
        b.dataset.index=String(i);b.textContent=String(i+1);
        // Only request real thumbnails; never load large originals for a strip.
        if(g.images[i].thumbnail&&g.images[i].thumbnail!==g.images[i].url){
          b.textContent="";const img=image(g.images[i],{thumb:true,alt:""});
          img.addEventListener("error",()=>{img.hidden=true;b.textContent=i+1},{once:true});b.append(img);
        }
      }
      b.setAttribute("aria-current",String(i===slide));
      if(thumbs.children[i-start]!==b)thumbs.insertBefore(b,thumbs.children[i-start]||null);
    }
    const selected=thumbs.querySelector('[aria-current="true"]');
    if(selected){
      const item=selected.getBoundingClientRect(),strip=thumbs.getBoundingClientRect();
      if(item.left<strip.left)thumbs.scrollLeft+=item.left-strip.left-8;
      else if(item.right>strip.right)thumbs.scrollLeft+=item.right-strip.right+8;
    }
    const idx=collection.findIndex(p=>p.id===active.id);byId("photoPropertyPrev").disabled=idx<=0;byId("photoPropertyNext").disabled=idx>=collection.length-1;
    byId("photoPropertyPosition").textContent="Inmueble "+(idx+1)+"/"+collection.length;
  }
  function init(list){
    getProperties=list;
    const dialog=byId("photoViewer"),stage=byId("photoStage");
    byId("closePhotos").addEventListener("click",()=>dialog.close());
    byId("photoPrev").addEventListener("click",()=>step(-1));byId("photoNext").addEventListener("click",()=>step(1));
    byId("photoPropertyPrev").addEventListener("click",()=>propertyStep(-1));byId("photoPropertyNext").addEventListener("click",()=>propertyStep(1));
    byId("photoZoom").addEventListener("click",()=>{zoomed=!zoomed;applyZoom()});
    window.addEventListener("resize",()=>{if(dialog.open&&zoomed)sizeZoom()});
    byId("photoSource").addEventListener("change",e=>{galleryIndex=Number(e.target.value);slide=position(active,current());zoomed=false;paintViewer()});
    dialog.addEventListener("keydown",e=>{if(e.target.tagName==="SELECT")return;if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();step(e.key==="ArrowLeft"?-1:1)}});
    stage.addEventListener("click",e=>{if(e.target.tagName==="IMG")byId("photoZoom").click()});
    attachSwipe(stage,delta=>{if(!zoomed)step(delta)});
    dialog.addEventListener("close",()=>{dispose(stage);dispose(byId("photoThumbs"));stage.replaceChildren();byId("photoThumbs").replaceChildren();stripKey=null;active=null;zoomed=false;applyZoom();onClose?.();onClose=null;if(origin?.isConnected)origin.focus({preventScroll:true});origin=null});
  }
  return {create,compact,init,dispose,galleries};
})();
