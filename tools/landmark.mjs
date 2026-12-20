// Render both live states through the ordinary keyboard and camera controls.
import {chromium} from 'playwright-core'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import assert from 'node:assert/strict'
const base=process.env.ROME_URL||'http://127.0.0.1:5180'
export async function shootLandmark(id,{dir,detail,mobile}){
  const site=JSON.parse(await readFile('public/sites.json')).find(s=>s.id===id)
  const keys=['view','close','inside',...Object.keys(site.shots)]
  const publish=process.argv.includes('--publish')
  await mkdir(dir,{recursive:true})
  const b=await chromium.launch({channel:'chrome',executablePath:process.env.CHROME,args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
  const page=await b.newPage({viewport:{width:1440,height:810}})
  const errors=[]
  page.on('pageerror',e=>{console.error(e);errors.push(e.message)})
  page.on('console',m=>{if(m.type()==='error'){console.log(m.text().slice(0,880));errors.push(m.text())}})
  page.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
  async function save(path,w,h,format='jpeg'){
    const frame=await page.evaluate(([w,h,format])=>{
      const c=document.createElement('canvas')
      c.width=w;c.height=h
      const ctx=c.getContext('2d')
      ctx.imageSmoothingQuality='high'
      ctx.drawImage(document.querySelector('#world'),0,0,w,h)
      return c.toDataURL('image/'+format,.945).split(',')[1]
    },[w,h,format])
    await writeFile(path,Buffer.from(frame,'base64'))
  }
  async function wait(era,key){
    await page.waitForFunction(([era,key,id])=>{
      const data=document.documentElement.dataset
      return data.ready===id+'-'+era && data.shot===key
    },[era,key,id],{timeout:80000})
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
  }
  try{
    const folder='renders/'+id+'/'
    if(publish)await mkdir(folder,{recursive:true})
    await page.goto(base+'/?site='+id+'&era=restored&view=view')
    await wait('restored','view')
    for(const era of ['restored','ruins']){
      if(era==='ruins'){
        await page.click('[data-era=ruins]')
        await wait(era,keys.at(-1))
      }
      for(const [i,key] of keys.entries()){
        await page.keyboard.press('1234567890-=['[i])
        await wait(era,key)
        await save(dir+'/'+era+'-'+key+'.jpg',800,450)
        if(publish){
          await save(folder+key+'-'+era+'.jpg',1440,810)
          if(era==='restored')await save(folder+key+'.webp',380,214,'webp')
          if(!i)await save('public/preview/'+id+'-'+era+'.webp',462,278,'webp')
        }
        console.log(era,key)
      }
    }
    await page.keyboard.press('3')
    await wait('ruins','inside')
    await page.click('#camera')
    assert.equal(await page.locator('[data-view]').count(),keys.length)
    await page.click('[data-view='+detail+']')
    await wait('ruins',detail)
    for(const i of [1,2]){
      await page.click('#sun')
      await page.click('[data-light="'+i+'"]')
      await wait('ruins',detail)
      await save(dir+'/light-'+i+'.jpg',800,450)
    }
    await page.setViewportSize({width:390,height:844})
    await page.click('#camera')
    await page.click('[data-view='+mobile+']')
    await wait('ruins',mobile)
    await page.screenshot({path:dir+'/mobile.jpg'})
    if(id==='baths'){
      await page.click('[data-era=restored]')
      await wait('restored',mobile)
      await page.screenshot({path:dir+'/mobile-service.jpg'})
    }
    assert.deepEqual(errors,[])
  } finally {await b.close()}
}
