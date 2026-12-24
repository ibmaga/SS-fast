const {chromium,webkit}=require(process.env.PW || 'playwright')
const fs=require('node:fs')
const http=require('node:http')
const assert=require('node:assert/strict')
const path=require('node:path')
const root=path.resolve(__dirname,'../../sites/archandash')
const files=fs.readdirSync(root).filter(f=>f.endsWith('.html'))
const errors=[]
const server=http.createServer((req,res)=>{
 const resource=new URL(req.url,'http://localhost').pathname.slice(1)||'index.html'
 const file=path.resolve(root,resource)
 if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){
   res.writeHead(404).end();errors.push(resource);return
 }
 const types={html:'text/html',js:'text/javascript',css:'text/css',jpg:'image/jpeg',ttf:'font/ttf',svg:'image/svg+xml',xml:'application/xml'}
 res.setHeader('Content-Type',types[path.extname(file).slice(1)]||'text/plain')
 fs.createReadStream(file).pipe(res)
})
async function run(engine){
 const browser=await engine.launch()
 try{
 const p=await browser.newPage()
 p.setDefaultTimeout(18000)
 const url='http://127.0.0.1:'+server.address().port+'/'
 p.on('pageerror',e=>errors.push(e.message))
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 if(engine===chromium){
  await p.setViewportSize({width:320,height:720})
  await p.goto(url)
  for(const width of [320,568,701,980]){
   await p.setViewportSize({width,height:650})
   await p.evaluate(()=>document.fonts.ready)
   for(let i=0;i<4;i++){
     const top=await p.evaluate(()=>document.querySelector('.slide:not([hidden]) .feature').getBoundingClientRect().top-document.querySelector('.hero').getBoundingClientRect().top)
     assert(top>=0,'clipped feature '+width+' slide '+i)
     await p.evaluate(()=>document.querySelector('#next').click())
   }
  }
  await p.setViewportSize({width:320,height:720})
  for(const f of files){
   await p.goto(url+f)
   const problems=await p.evaluate(async()=>{
    await document.fonts.ready
    const links=[...document.querySelectorAll('a[href],link[href],script[src],img[src]')].map(x=>x.href||x.src)
    return {over:document.documentElement.scrollWidth-innerWidth,links:links.filter(x=>x.startsWith(location.origin)).map(x=>new URL(x).pathname.slice(1))}
   })
   if(problems.over>0)errors.push([f,problems.over])
   for(const file of problems.links) if(!fs.existsSync(path.join(root,file)))errors.push([f,file])
  }
  console.log('pages',files.length,errors)
 }
 for(const width of [390,1366]){
  await p.setViewportSize({width,height:830})
  await p.goto(url)
  const click=s=>p.locator(s).first().click()
  for(let i=0;i<4;i++){
   assert.equal(await p.locator('.slide:visible').count(),1)
   await click('#next')
  }
  await click('#prev')
  await click('#next')
  await click('.slide:visible a')
  await click('.photo')
  await click('#after')
  assert.match(await p.locator('#viewer span').innerText(),/^2 \/ 3/)
  await p.keyboard.press('Escape')
  await click('.byline .save')
  await click('#saved')
  await p.reload()
  assert.equal(await p.locator('.card').count(),1)
  await click('.save')
  assert(await p.locator('#empty').isVisible())
  await click('#empty a')
  await click('[data-filter="Materials"]')
  assert.equal(await p.locator('.card:visible').count(),8)
  await click('#open')
  await p.fill('#query','zzznoresults')
  assert.equal(await p.locator('#hits a').count(),0)
  await p.fill('#query','beneath the canopy')
  await p.keyboard.press('Enter')
  await p.waitForURL('**/beneath-the-canopy.html')
  if(width<980)await click('#menu')
  await click('nav a[href="interiors.html"]')
  assert.equal(await p.locator('.card').count(),8)
  console.log(engine.name(),width,'interaction checks passed')
 }
 }finally{await browser.close()}
}
server.listen(0,'127.0.0.1',async()=>{
 try{
  if(!process.env.WEBKIT_ONLY)await run(chromium)
  await run(webkit)
  assert.deepEqual(errors,[])
 }catch(e){console.error(e);process.exitCode=1}
 finally{server.close()}
})
