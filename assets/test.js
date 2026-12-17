'use strict';
document.addEventListener('DOMContentLoaded',()=>{
  const quiz=one('#quiz'), names=['Vida cotidiana','Ciencia y conducta','Razas y tipos'];
  let round=store.get('test-v1',null);
  function shuffle(n){
    const arr=Array.from({length:n},(_,i)=>i);
    for(let i=n-1;i>0;i--){
      const j=Math.floor(Math.random()*(i+1));
      [arr[i],arr[j]]=[arr[j],arr[i]];
    }
    return arr;
  }
  function show(){
    quiz.replaceChildren();
    function add(tag,text,cls=''){
      const el=document.createElement(tag);el.className=cls;el.textContent=text;quiz.append(el);return el;
    }
    function action(text,fn,cls='btn'){
      const el=add('button',text,cls);
      el.onclick=()=>{fn();show();quiz.scrollIntoView({block:'nearest'});one('button:not(:disabled)',quiz)?.focus({preventScroll:true})};
      return el;
    }
    if(!round || round.done){
      if(round){
        add('small','Última ronda · '+names[round.level]);
        add('h2',round.score+' de 5 aciertos');
        add('p',round.score===5?'¡Pleno! Prueba con otro tema.':'Puedes volver a practicar con preguntas diferentes.');
      }else add('h2','Elige un tema');
      names.forEach((name,level)=>action(name,()=>{
        round={level,score:0,items:shuffle(preguntas[level].length).slice(0,5),pos:0,order:shuffle(4),choice:null};
        store.set('test-v1',round);
      },'choice category'));
      if(round)action('Borrar resultado',reset,'link');
      return;
    }
    const {level,items,pos,order,choice}=round;
    const [question,...answers]=preguntas[level][items[pos]];
    add('small',names[level]+' · Pregunta '+(pos+1)+' de 5');
    const bar=add('progress','');bar.max=5;bar.value=pos+1;bar.setAttribute('aria-label','Progreso');
    add('h2',question);
    order.forEach(i=>{
      const btn=action(answers[i],()=>{
        round.choice=i;
        if(!i)round.score++;
        store.set('test-v1',round);
      },'choice');
      if(choice!==null){
        btn.disabled=true;
        if(i===0)btn.classList.add('correct');
        else if(i===choice)btn.classList.add('wrong');
      }
    });
    if(choice!==null){
      add('p',choice===0?'¡Correcto!':'La respuesta correcta es «'+answers[0]+'»');
      action(pos===4?'Ver resultado':'Siguiente pregunta',()=>{
        if(pos===4)round={level,score:round.score,done:true};
        else {round.pos++;round.choice=null;round.order=shuffle(4)}
        store.set('test-v1',round);
      });
    }
    action('Salir de la ronda',reset,'link');
  }
  function reset(){round=null;store.set('test-v1',null)}
  show();
});
