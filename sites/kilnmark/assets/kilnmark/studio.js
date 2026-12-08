(function(){
  var f=document.querySelector('[data-glaze-filter]');
  if(f){var cards=[].slice.call(document.querySelectorAll('[data-cone]'));
    function run(){var c=f.querySelector('[name=cone]').value,s=f.querySelector('[name=surface]').value,n=0;
      cards.forEach(function(el){var ok=(!c||el.dataset.cone===c)&&(!s||el.dataset.surface===s);el.hidden=!ok;if(ok)n++});
      f.querySelector('output').textContent=n+' of '+cards.length+' glazes';}
    f.addEventListener('change',run);run();}
  var k=document.querySelector('[data-firing-calc]');
  if(k){function calc(){var t=+k.querySelector('[name=cone]').value,start=+k.querySelector('[name=start]').value||20,
      fast=+k.querySelector('[name=fast]').value||150,slow=+k.querySelector('[name=slow]').value||60,
      hold=+k.querySelector('[name=hold]').value||0,mid=Math.min(t,Math.max(start,t-100));
      var h=(mid-start)/fast+(t-mid)/slow+hold/60;
      k.querySelector('output').textContent='Peak '+t+' °C · about '+h.toFixed(1)+' h to peak';}
    k.addEventListener('input',calc);calc();}
})();
