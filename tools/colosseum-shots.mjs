import {chromium} from 'playwright-core'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import {existsSync} from 'node:fs'
import assert from 'node:assert/strict'
const chrome=process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'
const browser=await chromium.launch({executablePath:existsSync(chrome)?chrome:undefined,channel:existsSync(chrome)?undefined:'chrome',
  args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
const catalog=JSON.parse(await readFile('public/sites.json','utf8')).find(s=>s.id==='colosseum')
const dir='.cache/colosseum'
const errors=[]
await mkdir(dir,{recursive:true})
const page=await browser.newPage({viewport:{width:1536,height:864}})
page.on('pageerror',e=>{errors.push(e.message);console.error(e)})
page.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,1500));errors.push(m.text())}})
page.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
async function save(name,w,h,format='jpeg'){
  const img=await page.evaluate(([w,h,format])=>{
    const c=document.createElement('canvas')
    c.width=w;c.height=h
    c.getContext('2d').drawImage(document.querySelector('#world'),0,0,w,h)
    return c.toDataURL('image/'+format,.93).split(',')[1]
  },[w,h,format])
  await writeFile(name,Buffer.from(img,'base64'))
}
try {
  const start=Date.now()
  await page.goto((process.env.ROME_URL||'http://127.0.0.1:5180')+'/?site=colosseum&era=restored&view=view')
  for(const era of ['restored','ruins']){
    if(era==='ruins')await page.click('[data-era="ruins"]')
    await page.waitForFunction(e=>document.documentElement.dataset.ready==='colosseum-'+e,era,{timeout:90000})
    for(const [i,key] of ['view','close','inside',...Object.keys(catalog.shots)].entries()){
      await page.keyboard.press('1234567890-'[i])
      await page.waitForFunction(k=>document.documentElement.dataset.shot===k,key)
      await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
      await save(dir+'/'+era+'-'+key+'.jpg',832,468)
      if(!i&&process.argv.includes('--publish')){
        await save('public/preview/colosseum-'+era+'.webp',462,278,'webp')
        if(era==='restored')await page.screenshot({path:'renders/browser.png'})
      }
      console.log(era,key,Date.now()-start)
    }
  }
  assert.deepEqual(errors,[])
} finally {await browser.close()}
