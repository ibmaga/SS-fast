(function(){
  function $(s,r){return (r||document).querySelector(s)}
  var cat=$('[data-catalog]');
  if(cat){fetch('/assets/driftreel/catalog.json').then(function(r){return r.json()}).then(function(items){
    var q=$('[name=q]'),g=$('[name=genre]'),k=$('[name=uhd]'),out=$('[data-count]');
    function draw(){var s=(q.value||'').toLowerCase(),n=0;cat.innerHTML='';
      items.forEach(function(t){if(g.value&&t.genre!==g.value)return;if(k.checked&&!t.uhd)return;
        if(s&&(t.name+' '+t.director+' '+t.country+' '+t.synopsis).toLowerCase().indexOf(s)<0)return;n++;
        var a=document.createElement('a');a.className='tile';a.href='/films/'+t.slug+'.html';
        a.innerHTML='<img src="/assets/driftreel/posters/'+t.slug+'.svg" alt="" width="200" height="300" style="width:100%;height:auto;border-radius:6px"><b></b><span></span>';
        a.querySelector('b').textContent=t.name;a.querySelector('span').textContent=t.year+' · '+t.country+(t.uhd?' · 4K':'');cat.appendChild(a);});
      out.textContent=n+' titles';}
    [q,g,k].forEach(function(e){e.addEventListener('input',draw)});draw();});}
  var pl=$('[data-player]');
  if(pl){var slug=new URLSearchParams(location.search).get('t')||pl.dataset.default,log=$('.log'),gate=$('.gate',pl);
    function w(m){log.textContent+=m+'\n'}
    var title=$('[data-title]');if(title)title.textContent=(pl.dataset.names?JSON.parse(pl.dataset.names)[slug]:'')||'';
    w('session: probing bandwidth…');var t0=performance.now();
    fetch('/stream/'+slug+'/master.m3u8',{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.text()}).then(function(m){
      var ms=Math.max(1,performance.now()-t0),lines=m.split('\n'),v=lines.filter(function(l){return l.indexOf('#EXT-X-STREAM-INF')===0});
      w('manifest: '+v.length+' renditions, '+m.length+' bytes in '+ms.toFixed(0)+' ms');
      var est=(m.length*8/ms).toFixed(1);w('estimate: '+est+' kbit/s (manifest only, refining on first segment)');
      v.forEach(function(l){var b=/BANDWIDTH=(\d+)/.exec(l),res=/RESOLUTION=(\d+x\d+)/.exec(l);w('  '+(res?res[1]:'?')+' @ '+(b?(b[1]/1e6).toFixed(1):'?')+' Mbit/s')});
      var pick=v.length>3?lines[lines.indexOf(v[3])+1]:'720p/index.m3u8';
      return fetch('/stream/'+slug+'/'+pick,{cache:'no-store'}).then(function(r){w('rendition '+pick+': HTTP '+r.status+' — a signed-in session is required');gate.hidden=false;});
    }).catch(function(e){w('manifest error: '+e.message);gate.hidden=false;});}
  var f=$('[data-signin]');
  if(f){f.addEventListener('submit',function(e){e.preventDefault();var b=f.querySelector('button');b.disabled=true;b.textContent='Checking…';
    setTimeout(function(){$('.err',f).textContent='That email and password do not match an account.';b.disabled=false;b.textContent='Sign in';},900);});}
  var chk=$('[data-check]');
  if(chk){chk.addEventListener('click',function(){var o=$('[data-check-out]');o.textContent='Measuring…';var t0=performance.now();
    fetch('/assets/driftreel/catalog.json?'+Date.now(),{cache:'no-store'}).then(function(r){return r.text()}).then(function(t){
      var ms=performance.now()-t0;o.textContent='Round trip '+ms.toFixed(0)+' ms. The app measures throughput on the first video segment and picks a quality automatically.';});});}
})();
