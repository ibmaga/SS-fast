(function(){
  function q(s,r){return (r||document).querySelector(s)}
  var c=q('[data-price]');
  if(c){var run=function(){var m=c.machine.selectedOptions[0],r=+m.dataset.rate,h=+c.hours.value||0,d=+c.days.value||0,s=+c.seats.value||1,st=+c.storage.value||0;
      var t=r*h*d*s+st*0.04*s;q('.total',c).textContent='≈ €'+t.toFixed(2)+' / month';};c.addEventListener('input',run);run();}
  var st=q('[data-status]');
  if(st){fetch('/api/v1/status.json',{cache:'no-store'}).then(function(r){return r.json()}).then(function(d){
      q('[data-overall]').textContent=d.overall;q('[data-updated]').textContent='Updated '+new Date().toLocaleTimeString();
      d.components.forEach(function(x){var el=q('[data-comp="'+x.id+'"] .state');if(el){el.textContent=x.state;el.className='state '+(x.state==='Operational'?'ok':'warn');}});
    }).catch(function(){q('[data-overall]').textContent='Status data unavailable';});}
  var rg=q('[data-regions]');
  if(rg){rg.addEventListener('click',function(e){if(!e.target.matches('button'))return;var o=q('[data-rtt]');o.textContent='Measuring…';var best=1e9,n=0;
      var go=function(){var t0=performance.now();fetch('/api/v1/regions.json?'+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(){
        best=Math.min(best,performance.now()-t0);if(++n<5)go();else o.textContent='Round trip to this edge: '+best.toFixed(0)+' ms (best of 5). Sessions feel local below 40 ms.';});};go();});}
  var lf=q('[data-login]');
  if(lf){lf.addEventListener('submit',function(e){e.preventDefault();var b=lf.querySelector('button');b.disabled=true;b.textContent='Signing in…';
      setTimeout(function(){q('.err',lf).textContent='Unknown workspace or wrong password. SSO users: use your company sign-in link.';b.disabled=false;b.textContent='Sign in';},1000);});}
})();
