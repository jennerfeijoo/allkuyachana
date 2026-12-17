'use strict';
const one = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const page = document.body.dataset.page;
const normalize = text => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/æ/g,'ae').replace(/ø/g,'o').replace(/[^a-z0-9]+/g,' ').trim();
const tokens = term => normalize(term).split(' ').filter(x=>x && !stopWords.includes(x));
const contains = (text,words) => words.every(w=>text.includes(w));
const searchEntries = indice.map(([name,url,category,words])=>({
  name,url,category, title:normalize(name), text:normalize([name,category,words].join(' '))
}));
const byUrl = new Map(searchEntries.map(entry=>[entry.url,entry]));
const store = {
  get(key,fallback) { try {return JSON.parse(localStorage.getItem('allku-'+key)) ?? fallback} catch {return fallback} },
  set(key,data) { try {localStorage.setItem('allku-'+key, JSON.stringify(data));return true} catch {return false} }
};
function menu(button,show){
  button.setAttribute('aria-expanded',String(show));
  const panel=document.getElementById(button.getAttribute('aria-controls'));
  if(panel.id==='nav')panel.classList.toggle('open',show);
  else panel.hidden=!show;
}
const mobile=one('#mobile'), topics=one('#topics-toggle');
[mobile,topics].forEach(btn=>btn.onclick=()=>menu(btn,btn.getAttribute('aria-expanded')!=='true'));
function collapse(){menu(topics,false);menu(mobile,false)}
document.addEventListener('click',e=>{
  if(!e.target.closest('.drop'))menu(topics,false);
  if(!e.target.closest('.site') || e.target.closest('nav a'))collapse();
});
document.addEventListener('focusin',e=>{if(!e.target.closest('.site'))collapse()});
const modal=one('#search'), query=one('#query'), results=one('#results');
function renderResults(){
  const raw=query.value.trim(), words=tokens(raw);
  const hits=raw ? searchEntries.filter(e=>contains(e.text,words.length?words:[normalize(raw)])).sort((a,b)=>{
    const score=e=>e.title===normalize(raw)?5:e.title.startsWith(normalize(raw))?4:contains(e.title,words)?3:e.url.startsWith("razas.html#")?1:0;
    return score(b)-score(a);
  }) : ['lenguaje-canino','paseo','problemas-comunes','razas','dudas','guardados'].map(s=>byUrl.get(s+'.html'));
  const description=document.createElement('p');
  description.textContent=!raw?ui('Accesos rápidos','Quick links','Genveje'):
    hits.length?hits.length+' '+(hits.length===1?ui('coincidencia','result','resultat'):ui('coincidencias','results','resultater')):
    ui('Sin resultados. Prueba con «paseo», «miedo» o «cachorro».','No results. Try “walking”, “fear” or “puppy”.','Ingen resultater. Prøv »gåtur«, »frygt« eller »hvalp«.');
  description.setAttribute('role','status');
  results.replaceChildren(description);
  for(const entry of hits){
    const a=document.createElement('a'), small=document.createElement('small');
    a.href=entry.url;a.textContent=entry.name;
    small.textContent=entry.category;a.append(small);
    a.addEventListener('click',()=>{modal.close();if(entry.url.includes('#')){resetFilters();setTimeout(reveal,0)}});
    results.append(a);
  }
  modal.scrollTop=0;
}
function showSearch(){collapse();query.value='';renderResults();modal.showModal();query.focus()}
one('#search-open').onclick=showSearch;
one('#close').onclick=()=>modal.close();
modal.addEventListener('click',e=>{if(e.target===modal)modal.close()});
query.oninput=renderResults;
query.onkeydown=e=>{if(e.key==='Enter')one('a',results)?.click()};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){
    if(topics.getAttribute('aria-expanded')==='true'){menu(topics,false);topics.focus()}
    else if(mobile.getAttribute('aria-expanded')==='true'){collapse();mobile.focus()}
  }
  if(e.key==='/'&&!modal.open&&!e.target.matches('input,textarea,select')){e.preventDefault();showSearch()}
});

const filter=one('#filter'), group=one('#group'), tags=all('.tags button');
let selected='all';
function resetFilters(){
  if(!filter)return;
  selected='all';filter.value='';if(group)group.value='0';
  if(page==='guia')history.replaceState(null,'','guia.html');
  filter.oninput();
}
if(filter){
  const directory=page==='razas';
  const params=new URLSearchParams(location.search);
  if(tags.some(btn=>btn.dataset.group===params.get('tema')))selected=params.get('tema');
  const items=all(directory?'.breed':'.card').map(el=>{
    const ref=byUrl.get(directory?'razas.html#'+el.id:el.dataset.slug+'.html');
    return {el,text:ref.text+' '+normalize(el.textContent)};
  });
  function update(){
    const words=tokens(filter.value);
    let count=0;
    for(const {el,text} of items){
      const inGroup=directory?group.value==='0'||group.value===el.dataset.group:selected==='all'||selected===el.dataset.topic;
      el.hidden=!inGroup||!contains(text,words);if(!el.hidden)count++;
    }
    tags.forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.group===selected)));
    one('#status').textContent=count?count+' '+(directory?(count===1?ui('raza','breed','race'):ui('razas','breeds','racer')):(count===1?ui('guía','guide','guide'):ui('guías','guides','guider'))):
      ui('Sin resultados. Prueba con otra búsqueda o quita los filtros.','No results. Try a different search or clear the filters.','Ingen resultater. Prøv en anden søgning, eller nulstil filtrene.');
    one('.reset').hidden=!!count;
  }
  for(const tag of tags)tag.onclick=()=>{
    selected=tag.dataset.group;
    history.replaceState(null,'','guia.html'+(selected==='all'?'':'?tema='+selected));
    update();
  };
  if(group)group.onchange=update;
  filter.oninput=update;one('.reset').onclick=resetFilters;update();
}
function reveal(){
  const target=document.getElementById(location.hash.slice(1));
  if(!target)return;
  if(target.matches('details:not(.language)')){
    if(target.hidden) resetFilters();
    target.open=true;requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
  }
}
window.addEventListener('hashchange',reveal);reveal();
if(page==='index'){
  let position=0;
  const slides=all('.slide');
  function slide(delta){
    position=(position+delta+slides.length)%slides.length;
    slides.forEach((s,i)=>s.style.display=i===position?'block':'none');
  }
  one('#next').onclick=()=>slide(1);one('#prev').onclick=()=>slide(-1);
  if(location.hash==='#quiz-section')location.replace('test.html');
}
const save=one('#save');
function bookmarks(){
  const list=store.get('lecturas',[]);
  if(save){
    const saved=list.includes(page);
    save.setAttribute('aria-pressed',String(saved));
    save.innerHTML='<svg class="icon" aria-hidden="true"><use href="'+code+'assets/icons.svg#bookmark'+(saved?'-check':'')+'"/></svg>'+(saved?ui('Guardado','Saved','Gemt'):ui('Guardar','Save','Gem'));
    save.onclick=()=>{
      if(store.set('lecturas',saved?list.filter(slug=>slug!==page):[...list,page]))bookmarks();
      else save.textContent=ui('Almacenamiento desactivado','Storage unavailable','Lagring er slået fra');
    };
  }
  if(page==='guardados'){
    const cards=all('.card');
    cards.forEach(el=>el.hidden=!list.includes(el.dataset.slug));
    one('#empty').hidden=cards.some(el=>!el.hidden);
  }
}
bookmarks();window.addEventListener('pageshow',bookmarks);
window.addEventListener('storage',bookmarks);
if(one('#print'))one('#print').onclick=()=>window.print();
if(one('#share'))one('#share').onclick=async()=>{
  const url='https://jennerfeijoo.github.io/allkuyachana/'+(language==='es'?'':language+'/');
  try{await navigator.clipboard.writeText(url);one('#copied').textContent=ui('Enlace copiado.','Link copied.','Link kopieret.')}
  catch{one('#copied').textContent=ui('Comparte este enlace. ','Share this link. ','Del dette link. ')+url}
};
