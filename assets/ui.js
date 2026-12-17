'use strict';
const language = document.documentElement.lang;
const ui = (es,en,da) => ({es,en,da})[language];
const code = language === 'es' ? '' : '../';
const stopWords = ui('que los las del por como mi un una el la de en a se al', 'the a an how do i is in my on what to', 'det den en et min mit og af med er hvad kan jeg hvordan').split(' ');
const languageMenu=document.querySelector('.language');
function syncLanguageLinks(){
  for(const a of languageMenu.querySelectorAll('a')){
    a.search=location.search;
    a.hash=location.hash;
    if(a.lang===language)a.setAttribute('aria-current','page');
  }
}
syncLanguageLinks();
languageMenu.addEventListener('toggle',()=>{
  if(languageMenu.open){
    syncLanguageLinks();
    if(typeof collapse==='function')collapse();
  }
});
window.addEventListener('hashchange',syncLanguageLinks);
document.addEventListener('click',e=>{if(!languageMenu.contains(e.target))languageMenu.open=false});
document.addEventListener('focusin',e=>{if(!languageMenu.contains(e.target))languageMenu.open=false});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && languageMenu.open){
    languageMenu.open=false;
    languageMenu.querySelector('summary').focus();
  }
});
