const fs = require('node:fs')
const path = require('node:path')
process.chdir(__dirname)
const domain = 'https://de.archandash.com/'
const site = path.resolve(__dirname, '../../sites/archandash')
fs.mkdirSync(site,{recursive:true})
const write = (name,body)=>fs.writeFileSync(path.join(site,name),body.trimEnd()+'\n')
const esc = v => String(v).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const slug = v=>v.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/-$/,'')
const sections=['Architecture','Interiors','Materials']
const articles=sections.flatMap(category=>require('./'+slug(category)+'.json').map(a=>({...a,category,url:slug(a.title)+'.html'})))
const byId=id=>articles.find(a=>a.id===id)
const order=[13,17,32,25,20,14,10,19,18,22,3,37,11,29,2,24,43,38,1,21,26,7,41,42].map(byId)
if(new Set(order).size!==articles.length || order.includes(undefined))throw Error('Check issue order')
const plate = require('./plates.cjs')
const photos = require('./sources.json')
const icons={
 search:'<circle cx="10.5" cy="10.5" r="7.2"/><path d="m16 16 5 5"/>',
 save:'<path d="M5.5 3h13v18L12 16.5 5.5 21Z"/>',
 menu:'<path d="M2 8h20M2 16h20"/>',
 close:'<path d="m5 5 14 14M5 19 19 5"/>',
 next:'<path d="M3 12h18m-7-7 7 7-7 7"/>',
 prev:'<path d="M21 12H3m7-7-7 7 7 7"/>',
 zoom:'<path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/>'
}
const icon=k=>`<svg width="23" height="23" aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.55" fill="none" stroke-linejoin="round" stroke-linecap="round">${icons[k]}</svg>`
const mark=`<svg viewBox="0 0 40 44" width="36" height="40" fill="none" stroke="currentColor" stroke-width="1.65" aria-hidden="true">${[2,6,10,14,18].map(i=>`<path d="M${i} 42V20a${20-i} ${20-i} 0 0 1 ${40-2*i} 0v22"/>`).join('')}</svg>`
write('icon.svg',mark.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg"').replace('currentColor','#a25432'))
const brand=`<a class="brand" href="index.html">${mark}Arch &amp; Ash</a>`
const nav=['Journal',...sections,'About']
const paths=[]
const button=(id,label,ico)=>`<button type="button" aria-label="${label}" id="${id}">${icon(ico)}</button>`
function page(file,title,desc,content,active='',image=10,article=false){
 if(paths.includes(file)) throw Error(file)
 paths.push(file)
 const full=title+' — Arch & Ash'
 const url=domain+(file==='index.html'?'':file)
 const data={'@context':'https://schema.org','@type':article?'Article':'WebPage',headline:title,description:desc,image:domain+'assets/'+image+'.jpg',url,publisher:{'@type':'Organization',name:'Arch & Ash'}}
 write(file,`<!doctype html><html lang="en"><head>
<meta charset="utf-8">${file==='404.html'?'<base href="/"><meta name="robots" content="noindex">':''}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(full)}</title><meta name="description" content="${esc(desc)}">
<link rel="canonical" href="${url}"><link rel="icon" href="icon.svg">
<meta property="og:title" content="${esc(full)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:type" content="${article?'article':'website'}"><meta property="og:url" content="${url}"><meta property="og:image" content="${data.image}">
<link rel="alternate" type="application/rss+xml" href="feed.xml" title="Arch &amp; Ash">
<script type="application/ld+json">${JSON.stringify(data).replaceAll('<','\\u003c')}</script>
<link rel="stylesheet" href="style.css"><script defer src="index-data.js"></script><script defer src="journal.js"></script></head>
<body><a href="#main" class="skip">Skip to content</a>
<header class="wrap">${brand}<nav id="nav" aria-label="Main">${nav.map(n=>`<a href="${slug(n)}.html" ${active===n?'aria-current="page"':''}>${n}</a>`).join('')}</nav>
<div class="tools">${button('open','Search journal','search')}<a id="saved" href="saved.html" aria-label="Saved stories">${icon('save')}</a>${button('menu','Menu','menu')}</div></header>
<main id="main">${content}</main>
<footer class="wrap">${brand}<div>${['Journal','About','Contact','Credits','Privacy'].map(n=>`<a href="${slug(n)}.html">${n}</a>`).join('')}<a href="feed.xml">RSS</a></div><small>© 2026 Arch &amp; Ash</small></footer>
<dialog id="search" aria-label="Search journal"><div class="input">${icon('search')}<input type="search" id="query" aria-label="Search stories" placeholder="Search stories, rooms, materials…" autofocus>${button('close','Close search','close')}</div><div id="hits"></div></dialog>
<dialog id="viewer" aria-label="Photo viewer">${button('exit','Close photograph','close')}<img alt=""><div>${button('before','Previous photograph','prev')}<span aria-live="polite"></span>${button('after','Next photograph','next')}</div></dialog>
<div role="status" id="toast"></div></body></html>`)
}
const img=(a,lazy=true,folder='')=>`<img ${lazy?'loading="lazy"':'fetchpriority="high"'} src="assets/${folder}${a.id}.jpg" alt="${esc(a.alt)}">`
const save=a=>`<button class="save" data-save="${a.id}" aria-label="Save ${esc(a.title)}" aria-pressed="false">${icon('save')}</button>`
function card(a){
 return `<article class="card" data-category="${a.category}" data-id="${a.id}"><a href="${a.url}"><div class="crop">${img(a,true,"small/")}</div><div class="label">${a.category}</div><h3>${esc(a.title)}</h3></a>${save(a)}</article>`
}
const grid=items=>`<div class="grid">${items.map(card).join('')}</div>`
const link=(file,label)=>`<a class="line" href="${file}.html">${label} ${icon('next')}</a>`
const feature=[10,43,18,25]
const intro=(label,h,desc)=>`<div class="intro"><div class="label">${label}</div><h1>${esc(h)}</h1><p>${esc(desc)}</p></div>`
const hero=`<section class="hero" aria-label="Featured stories" aria-roledescription="carousel">
<div aria-live="polite">${feature.map((id,i)=>{
 const a=byId(id)
 return `<div class="slide" ${i?'hidden':''}>${img(a,i>0)}<div class="feature"><div class="label">${a.category}</div><h1>${esc(a.title)}</h1><p>${esc(a.deck)}</p>${link(a.url.slice(0,-5),'Read story')}</div></div>`
}).join('')}</div>
<div class="controls"><span id="num">01</span><i></i>04 ${button('prev','Previous story','prev')}${button('next','Next story','next')}</div></section>`
page('index.html','Architecture, Interiors & Materials','An independent visual journal of architecture, interiors and the materials that shape them.',hero+
 `<section class="wrap block"><div class="row"><h2>Latest stories</h2>${link('journal','View all stories')}</div>${grid(order.slice(0,6))}</section>
 <section class="essay"><a href="${byId(25).url}">${img(byId(25))}</a><div><div class="label">From the archive</div><h2>The Clearing Is the Plan</h2><p>${byId(25).deck}</p>${link('the-clearing-is-the-plan','Read story')}</div></section>
 <section class="wrap block"><div class="row"><h2>Material studies</h2>${link('materials','All materials')}</div>${grid([18,37,26].map(byId))}</section>`)
const filters=`<div class="filters" aria-label="Filter stories">${['All',...sections].map(n=>`<button data-filter="${n}" aria-pressed="${n==='All'}">${n}</button>`).join('')}<span id="count" role="status">24 stories</span></div>`
const descriptions=['The complete collection of visual essays, from the scale of a street to the grain of a board.','Houses, cabins and city streets, seen through their relationships to the ground, the sky and one another.','The life of a room, from the chair by the window to the last picture on the wall.','Short studies of timber, glass, metal and stone, and the details that bring them together.']
for(const [i,n] of ['Journal',...sections].entries()){
 const items=order.filter(a=>!i||a.category===n)
 page(slug(n)+'.html',n,descriptions[i],`<section class="wrap block">${intro(i?'Journal / 0'+i:'All stories',n,descriptions[i])}${i?'':filters}${grid(items)}</section>`,n,items[0].id)
}
page('saved.html','Saved stories','Your personal reading list.',`<section class="wrap block">${intro('Reading list','Saved stories','Bookmarks are kept in this browser.')}<div id="empty" hidden><p>Your reading list is empty. Select the bookmark on any story to save it here.</p>${link('journal','Explore the journal')}</div><div id="library"><template>${grid(order)}</template></div></section>`)
const extras=[{id:6,alt:'The two wings of the house seen across the lawn in daylight.'},{id:4,alt:'The illuminated terrace and the tree at dusk.'}]
const photo=(a,lazy)=>`<button class="photo" aria-label="Enlarge photograph — ${esc(a.alt)}">${img(a,lazy)}${icon('zoom')}</button>`
for(const a of articles){
 const items=order.filter(x=>x.category===a.category && x.id!==a.id)
 const offset=order.indexOf(a)%items.length
 const related=items.concat(items).slice(offset,offset+3)
 const gallery=a.id===10?extras:related.slice(0,2)
 const paragraph=p=>`<p>${esc(p)}</p>`
 page(a.url,a.title,a.deck,`<article class="story wrap">
 <div class="intro"><a class="label" href="${slug(a.category)}.html">${a.category}</a><h1>${esc(a.title)}</h1><p>${esc(a.deck)}</p><div class="byline">Arch &amp; Ash <span>·</span> Issue 01 ${save(a)}</div></div>
 ${photo(a,false)}
 <div class="prose">${a.paragraphs.slice(0,2).map(paragraph).join('')}</div>
 <section class="diptych"><h2 class="label">${a.id===10?'Daylight and dusk':'In dialogue · photographs from related essays'}</h2><div>${gallery.map(x=>`<figure>${photo(x,true)}<figcaption>${x.url?`<a href="${x.url}">${esc(x.title)} ↗</a>`:esc(x.alt)}</figcaption></figure>`).join('')}</div></section>
 <div class="prose">${a.paragraphs.slice(2).map(paragraph).join('')}</div>${plate(a.id)}</article>
 <section class="wrap block"><div class="row"><h2>Further reading</h2>${link('journal','All stories')}</div>${grid(related)}</section>`,a.category,a.id,true)
}
function info(name,desc,content){
 page(slug(name)+'.html',name,desc,`<section class="wrap info">${intro('Arch & Ash',name,desc)}<div class="prose">${content}</div></section>`,name)
}
info('About','A journal about the things we notice on a second look.',`<p>Arch &amp; Ash is an independent collection of short essays about buildings, rooms and the surfaces between them. Each piece starts with one photograph and a question. How do you recognise a front door? When does a roof turn a patch of grass into a room?</p><h2>Our first issue</h2><p>In <em>Ways of Looking</em>, we follow a line from a tree in a courtyard to the edge of a stair tread. Three sections bring together eight studies each. You can read them in sequence or use the paired images to move between related stories.</p><h2>Editorial method</h2><p>These are AI-assisted interpretations of published photographs. The essays describe visible details and propose readings of the spaces. They make no claim to site visits or interviews. Each picture is linked in our <a href="credits.html">image index</a>.</p>${link('journal','Read the issue')}`)
info('Contact','Corrections, image credits and editorial enquiries.',`<h2>Editorial correspondence</h2><p>The journal is currently closed to submissions. For information about the editorial process, see <a href="about.html">About Arch &amp; Ash</a>.</p><p>For questions about image use, consult the original source and licence in the <a href="credits.html">image index</a>.</p>`)
info('Privacy','What stays on your device when you read Arch & Ash.',`<p>The journal uses no analytics, advertising scripts or tracking cookies. Search runs within the page. Photos and typefaces load from the same location as the stories.</p><h2>Saved stories</h2><p>Bookmarking stores story numbers in your browser’s local storage. Remove an item from <a href="saved.html">Saved stories</a> or clear the site data in your browser to delete the list. Private browsing may limit storage.</p><h2>External links</h2><p>Opening a photo source or licence takes you to another site with its own privacy policy. When this journal is hosted online, the hosting service may process request data such as IP addresses.</p>`)
info('Credits','Image index and type licences.',`<p>Photographs from <a href="https://unsplash.com/license">Unsplash</a>. Each link below opens the original photograph. Type set in <a href="assets/Newsreader-LICENSE.txt">Newsreader</a> and <a href="assets/DMSans-LICENSE.txt">DM Sans</a>.</p><ol>${[...order,...extras].map(a=>`<li><a href="${photos[a.id]}">${esc(a.title||a.alt)}</a></li>`).join('')}</ol>`)
write('index-data.js','window.stories='+JSON.stringify(order.map(({id,title,category,url,deck,paragraphs})=>({id,title,category,url,text:[category,title,deck,...paragraphs].join(' ').toLowerCase()}))))
page('404.html','Page not found','This page could not be found.',
  '<section class="wrap block">'+intro('404','Page not found','The page you requested could not be found.')+'<div id="empty">'+link('journal','Browse the journal')+'</div></section>')
write('sitemap.xml',`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${paths.filter(p=>p!=='saved.html' && p!=='404.html').map(p=>`<url><loc>${domain}${p==='index.html'?'':p}</loc></url>`).join('')}</urlset>`)
write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+domain+'sitemap.xml\n')
write('feed.xml',`<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Arch &amp; Ash</title><link>${domain}</link><description>Architecture, interiors and materials</description>${order.map(a=>`<item><title>${esc(a.title)}</title><link>${domain+a.url}</link><guid>${domain+a.url}</guid><description>${esc(a.deck)}</description></item>`).join('')}</channel></rss>`)
console.log(paths.length,'pages built')
