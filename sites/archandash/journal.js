'use strict'
const el = id => document.getElementById(id)
const all = selector => [...document.querySelectorAll(selector)]
const menu = el('menu')
menu.setAttribute('aria-controls','nav')
function toggleMenu(open){
  el('nav').classList.toggle('expanded',open)
  menu.setAttribute('aria-expanded',String(open))
}
toggleMenu(false)
menu.onclick = ()=>toggleMenu(menu.getAttribute('aria-expanded')!=='true')
document.addEventListener('keydown',event=>{
  if(event.key==='Escape') toggleMenu(false)
})
document.addEventListener('click',event=>{
  if(!event.target.closest('header')) toggleMenu(false)
})
const slides = all('.slide')
if(slides.length){
  let current=0
  function rotate(n){
    slides[current].hidden=true
    current=(current+n+slides.length)%slides.length
    slides[current].hidden=false
    el('num').textContent=String(current+1).padStart(2,'0')
  }
  el('prev').onclick=()=>rotate(-1)
  el('next').onclick=()=>rotate(1)
}
const cards=all('.card')
const filters=all('[data-filter]')
for(const filter of filters){
  filter.onclick=()=>{
    filters.forEach(f=>f.setAttribute('aria-pressed',String(f===filter)))
    const category=filter.dataset.filter
    cards.forEach(c=>c.hidden=category!=='All' && c.dataset.category!==category)
    el('count').textContent=cards.filter(c=>!c.hidden).length+' stories'
  }
}

const storageKey='arch-ash-saved-v1'
let saved=new Set()
function loadSaved(){
  try{
    const ids=JSON.parse(localStorage.getItem(storageKey)||'[]')
    saved=new Set(ids.filter(id=>window.stories.some(a=>a.id===id)))
  }catch{ saved=new Set() }
}
let timer
function notify(text){
  clearTimeout(timer)
  el('toast').textContent=text
  timer=setTimeout(()=>el('toast').textContent='',2800)
}
function renderSaved(){
  el('saved').classList.toggle('marked',saved.size>0)
  if(el('library')){
    const library=el('library')
    const grid=library.querySelector('template').content.firstElementChild.cloneNode(true)
    grid.querySelectorAll('.card').forEach(c=>{if(!saved.has(Number(c.dataset.id))) c.remove()})
    library.querySelector('.grid')?.remove()
    library.append(grid)
    el('empty').hidden=saved.size>0
  }
  for(const btn of all('[data-save]')){
    const id=Number(btn.dataset.save)
    const title=window.stories.find(a=>a.id===id).title
    btn.setAttribute('aria-pressed',String(saved.has(id)))
    btn.setAttribute('aria-label',saved.has(id)?'Remove '+title+' from saved':'Save '+title)
  }
}
function syncBookmarks(){loadSaved();renderSaved()}
syncBookmarks()
window.addEventListener('storage',syncBookmarks)
window.addEventListener('pageshow',syncBookmarks)
document.addEventListener('click',event=>{
  const button=event.target.closest('[data-save]')
  if(!button)return
  const id=Number(button.dataset.save)
  const adding=!saved.has(id)
  adding?saved.add(id):saved.delete(id)
  try{
    localStorage.setItem(storageKey,JSON.stringify([...saved]))
    notify(adding?'Story saved':'Removed from saved')
  }catch{notify('Storage unavailable. Bookmark changed for this page only.')}
  renderSaved()
  if(el('library')) (document.querySelector('.save')||document.querySelector('#empty a')).focus()
})

const search=el('search')
const query=el('query')
function results(){
  const terms=query.value.toLowerCase().trim().split(/\s+/).filter(Boolean)
  const matches=terms.length?window.stories.filter(s=>terms.every(t=>s.text.includes(t))):window.stories.slice(0,4)
  const label=document.createElement('p')
  label.className='label'
  label.setAttribute('role','status')
  label.textContent=terms.length?(matches.length?matches.length+' '+(matches.length===1?'result':'results'):'No matches. Try “timber” or “light”.'):'Suggested stories'
  el('hits').replaceChildren(label)
  for(const a of matches){
    const link=document.createElement('a')
    link.href=a.url
    const image=new Image()
    image.alt=''
    image.src='assets/small/'+a.id+'.jpg'
    const text=document.createElement('span')
    text.textContent=a.title
    const tag=document.createElement('small')
    tag.textContent=a.category
    text.append(tag)
    link.append(image,text)
    el('hits').append(link)
  }
}
el('open').onclick=()=>{
  toggleMenu(false)
  query.value=''
  results()
  search.showModal()
  query.focus()
}
query.oninput=results
query.onkeydown=e=>{if(e.key==='Enter') el('hits').querySelector('a')?.click()}
el('close').onclick=()=>search.close()
const viewer=el('viewer')
const photos=all('.photo img')
let active=0
function showPhoto(i){
  active=(i+photos.length)%photos.length
  const image=photos[active]
  viewer.querySelector('img').src=image.src
  viewer.querySelector('img').alt=image.alt
  viewer.querySelector('span').textContent=`${active+1} / ${photos.length}  ·  ${image.alt}`
}
photos.forEach((image,i)=>image.parentElement.onclick=()=>{showPhoto(i);viewer.showModal()})
el('before').onclick=()=>showPhoto(active-1)
el('after').onclick=()=>showPhoto(active+1)
el('exit').onclick=()=>viewer.close()
viewer.onkeydown=e=>{
  if(e.key==='ArrowLeft')showPhoto(active-1)
  if(e.key==='ArrowRight')showPhoto(active+1)
}
for(const modal of [viewer,search]){
  modal.addEventListener('click',event=>{
    if(event.target!==modal)return
    const box=modal.getBoundingClientRect()
    if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)modal.close()
  })
}
