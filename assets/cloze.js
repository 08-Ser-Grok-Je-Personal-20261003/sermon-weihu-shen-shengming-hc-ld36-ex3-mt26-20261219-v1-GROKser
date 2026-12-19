(function(){
  'use strict';
  var list=document.getElementById('cloze-list');
  if(!list)return;
  function norm(s){return (s||'').replace(/\s+/g,'').replace(/[，,；;、]/g,'；')}
  list.addEventListener('click',function(e){
    var btn=e.target.closest('.cloze-check');
    if(!btn)return;
    var li=btn.closest('li');
    var input=li.querySelector('.cloze-in');
    var fb=li.querySelector('.cloze-fb');
    var ans=(li.getAttribute('data-ans')||'').split('|');
    var val=norm(input.value);
    var ok=ans.some(function(a){return norm(a)===val || (a.indexOf('；')<0 && val.indexOf(norm(a))>-1 && val.length<=norm(a).length+2);});
    if(li.getAttribute('data-ans').indexOf('；')>-1 || li.getAttribute('data-ans').indexOf('认')===0){
      var need=ans[0].split(/[；、,]/).map(norm);
      ok=need.every(function(p){return val.indexOf(p)>-1});
    }
    fb.textContent=ok?'正确':'再想想，或点开答案';
    fb.className='cloze-fb '+(ok?'ok':'no');
  });
})();
