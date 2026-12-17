'use strict';
document.addEventListener('DOMContentLoaded',()=>{
  const quiz=one('#quiz'), names=[ui('Vida cotidiana','Everyday life','Hverdagen'),ui('Ciencia y conducta','Science and behavior','Forskning og adfærd'),ui('Razas y tipos','Breeds and types','Racer og typer')];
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
        add('small',ui('Última ronda · ','Last round · ','Seneste runde · ')+names[round.level]);
        add('h2',round.score+ui(' de 5 aciertos',' out of 5 correct',' af 5 rigtige'));
        add('p',round.score===5?ui('¡Pleno! Prueba con otro tema.','Perfect score! Try a different topic.','Alle rigtige! Prøv et andet emne.'):ui('Puedes volver a practicar con preguntas diferentes.','Try another round with different questions.','Prøv igen med nye spørgsmål.'));
      }else add('h2',ui('Elige un tema','Choose a topic','Vælg et emne'));
      names.forEach((name,level)=>action(name,()=>{
        round={level,score:0,items:shuffle(preguntas[level].length).slice(0,5),pos:0,order:shuffle(4),choice:null};
        store.set('test-v1',round);
      },'choice category'));
      if(round)action(ui('Borrar resultado','Clear result','Slet resultat'),reset,'link');
      return;
    }
    const {level,items,pos,order,choice}=round;
    const [question,...answers]=preguntas[level][items[pos]];
    add('small',names[level]+ui(' · Pregunta ',' · Question ',' · Spørgsmål ')+(pos+1)+ui(' de 5',' of 5',' af 5'));
    const bar=add('progress','');bar.max=5;bar.value=pos+1;bar.setAttribute('aria-label',ui('Progreso','Progress','Fremskridt'));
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
      add('p',choice===0?ui('¡Correcto!','Correct!','Rigtigt!'):ui('La respuesta correcta es «','The correct answer is “','Det rigtige svar er »')+answers[0]+ui('»','”','«'));
      action(pos===4?ui('Ver resultado','See results','Se resultat'):ui('Siguiente pregunta','Next question','Næste spørgsmål'),()=>{
        if(pos===4)round={level,score:round.score,done:true};
        else {round.pos++;round.choice=null;round.order=shuffle(4)}
        store.set('test-v1',round);
      });
    }
    action(ui('Salir de la ronda','Exit round','Afslut runden'),reset,'link');
  }
  function reset(){round=null;store.set('test-v1',null)}
  show();
});
