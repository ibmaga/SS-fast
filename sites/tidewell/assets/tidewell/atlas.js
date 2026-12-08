document.addEventListener('DOMContentLoaded',function(){
  var f=document.querySelector('[data-route-filter]');
  if(f){var rows=Array.prototype.slice.call(document.querySelectorAll('tr[data-mode]'));
    var apply=function(){var m=f.mode.value,k=parseFloat(f.km.value)||Infinity,t=f.tidal.checked,n=0;
      rows.forEach(function(r){var ok=(!m||r.dataset.mode===m)&&parseFloat(r.dataset.km)<=k&&!(t&&r.dataset.tidal==='yes');
        r.style.display=ok?'':'none';if(ok)n++;});f.querySelector('.count').textContent=n+' routes';};
    f.addEventListener('change',apply);apply();}
  var p=document.querySelector('[data-planner]');
  if(p){var W={'saltmarsh-loop':[-4.5,-2,1.2],'lighthouse-spit':[-4,-1.5,0.8],'causeway-crossing':[-6,-3,1.1],'oyster-creeks':[-5,-1,0.9]};
    var fmt=function(m){m=((m%1440)+1440)%1440;var h=Math.floor(m/60),mm=Math.round(m%60);return (h<10?'0':'')+h+':'+(mm<10?'0':'')+mm;};
    var run=function(){var v=p.hw.value.split(':'),hw=(+v[0])*60+(+v[1]),w=W[p.route.value],pace=+p.pace.value;
      var from=hw+w[0]*60,until=hw+w[1]*60-w[2]*60*(pace-1);
      p.querySelector('.result').textContent='Start the tidal section after '+fmt(from)+' and be off it by '+fmt(until)+'.';};
    p.addEventListener('input',run);p.addEventListener('change',run);run();}
});
