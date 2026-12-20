// Rebuild the street filmstrip from the actual WebGL scenes, then test navigation and movement.
import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
import {existsSync} from 'node:fs'
import {mkdir,writeFile,readFile} from 'node:fs/promises'
const base=process.env.ROME_URL||'http://127.0.0.1:5180'
const chrome=process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'
const browser=await chromium.launch({executablePath:existsSync(chrome)?chrome:undefined,channel:existsSync(chrome)?undefined:'chrome',
  args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
const page=await browser.newPage({viewport:{width:1400,height:820}})
const errors=[]
const publish=process.argv.includes('--publish')
page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)})
page.on('console',m=>{if(m.type()==='error'&&!m.text().includes('404')){console.log(m.text().slice(0,1000));errors.push(m.text())}})
page.on('response',r=>{if(r.status()>=400&&!(publish&&r.url().includes('/preview/street-')))errors.push(r.url())})
const streets=JSON.parse(await readFile('data/streets.json','utf8'))
const last=Object.keys(streets.shots).at(-1)
async function shot(name,width,height,format){
  const data=await page.evaluate(([width,height,format])=>{
    const c=document.createElement('canvas')
    c.width=width;c.height=height
    const ctx=c.getContext('2d')
    ctx.imageSmoothingQuality='high'
    ctx.drawImage(document.getElementById('world'),0,0,width,height)
    return c.toDataURL('image/'+format,.94).split(',')[1]
  },[width,height,format])
  await writeFile(name,Buffer.from(data,'base64'))
}
async function wait(era,key) {
  await page.waitForFunction(([e,k])=>{
    const d=document.documentElement.dataset
    return d.ready==='streets-'+e&&d.shot===k
  },[era,key],{timeout:90000})
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
}
async function pose(){
  await page.click('#camera')
  await page.click('#remember')
  await page.click('#close')
  return page.evaluate(()=>JSON.parse(localStorage.getItem('roma.camera.v1.streets')).pos)
}
try{
  await mkdir('.cache',{recursive:true})
  await mkdir('renders/streets',{recursive:true})
  const start=Date.now()
  await page.goto(base+'/?site=streets&era=restored&view=east',{waitUntil:'domcontentloaded'})
  await wait('restored','east')
  for(const era of ['restored','ruins']){
    if(era==='ruins'){
      await page.click('[data-era=ruins]')
      await wait(era,last)
    }
    for(const [i,key] of Object.keys(streets.shots).entries()){
      await page.locator('#rail button').nth(i).click()
      await wait(era,key)
      const prefix='street-'+key+'-'+era
      if(publish){
        await shot('public/preview/'+prefix+'.webp',462,278,'webp')
        await shot('renders/streets/'+prefix+'.jpg',1400,820,'jpeg')
      }
      await shot('.cache/'+prefix+'.jpg',900,528,'jpeg')
      console.log(key,era,Date.now()-start)
    }
  }
  await page.click('[data-era=restored]')
  await wait('restored',last)
  await page.keyboard.press('3')
  await wait('restored','lane')
  const before=await pose()
  await page.keyboard.down('w')
  await page.waitForTimeout(730)
  await page.keyboard.up('w')
  const after=await pose()
  assert.ok(Math.hypot(before[0]-after[0],before[2]-after[2])>.05)
  assert.ok(Math.abs(before[1]-after[1])<1.2)
  await page.keyboard.down('e')
  await page.waitForTimeout(470)
  await page.keyboard.up('e')
  assert.ok((await pose())[1]>after[1]+.15)
  await page.keyboard.press('r')
  await page.waitForTimeout(260)
  const reset=await pose()
  assert.ok(Math.hypot(...reset.map((v,i)=>v-before[i]))<.05)
  assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem('roma.camera.v1.streets')).grounded),true)
  await page.click('#streets')
  await page.waitForFunction(()=>document.documentElement.dataset.ready==='colosseum-restored')
  await page.click('#streets')
  await wait('restored','east')
  await page.screenshot({path:'.cache/street-header.jpg'})
  await page.setViewportSize({width:375,height:812})
  await page.waitForTimeout(500)
  await page.screenshot({path:'.cache/street-mobile.jpg'})
  assert.equal(await page.locator('#rail button').count(),Object.keys(streets.shots).length)
  assert.deepEqual(errors,[])
}finally{await browser.close()}
