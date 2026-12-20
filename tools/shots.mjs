import {chromium} from 'playwright-core'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import {existsSync} from 'node:fs'
const chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
const exe=process.env.CHROME || (existsSync(chrome)?chrome:undefined)
const browser=await chromium.launch({executablePath:exe,channel:exe?undefined:'chrome',headless:true,
  args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
const base=process.env.ROME_URL||'http://127.0.0.1:5180'
const sites=JSON.parse(await readFile('public/sites.json','utf8'))
const args=process.argv.slice(2)
const mobile=args.includes('mobile')
const thumb=args.includes('gallery')
const viewport=mobile?{width:390,height:844}:thumb?{width:770,height:464}:{width:1500,height:930}
const page=await browser.newPage({viewport,isMobile:mobile,hasTouch:mobile})
const errors=[]
page.on('console',m=>{
  if(m.type()==='error'&&!m.text().includes('404'))errors.push(m.text())
  if(!m.text().includes('404'))console.log(m.type(),m.text().slice(0,1500))
})
page.on('pageerror',e=>{errors.push(e.message);console.log(e)})
page.on('requestfailed',r=>console.log('failed',r.url(),r.failure()))
await mkdir('.cache',{recursive:true})
try {
  const first=sites.find(s=>args.includes(s.id))||sites[0]
  const t=Date.now()
  await page.goto(base+'/?site='+first.id+'&era='+(args.includes('ruins')?'ruins':'restored'),{waitUntil:'domcontentloaded'})
  const wait=async(name)=>{
    await page.waitForFunction(n=>document.documentElement.dataset.ready===n||document.documentElement.dataset.error,name,{timeout:100000})
    if(await page.locator('html').getAttribute('data-error'))throw new Error('boot failed')
  }
  await wait(first.id+'-'+(args.includes('ruins')?'ruins':'restored'))
  console.log('ready',Date.now()-t,await page.evaluate(()=>{
    const gl=document.querySelector('canvas').getContext('webgl2')
    const ext=gl.getExtension('WEBGL_debug_renderer_info')
    return ext && gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)
  }))
  if(thumb){
    for(const era of ['restored','ruins']){
      if(era==='ruins')await page.locator('[data-era=ruins]').click()
      for(const [i,s] of sites.entries()){
        if(i===0&&era==='ruins')await wait(sites.at(-1).id+'-ruins')
        await page.locator('#rail button').nth(i).evaluate(b=>b.click())
        await wait(s.id+'-'+era)
        const data=await page.evaluate(()=>{
          const c=document.createElement('canvas')
          c.width=462;c.height=278
          c.getContext('2d').drawImage(document.getElementById('world'),0,0,c.width,c.height)
          return c.toDataURL('image/webp',.88).split(',')[1]
        })
        await writeFile('public/preview/'+s.id+'-'+era+'.webp',Buffer.from(data,'base64'))
        console.log('saved',s.id,era)
      }
    }
  } else {
    await page.waitForTimeout(600)
    const shot=async name=>page.screenshot({path:'.cache/'+name+'.jpg',quality:92,timeout:60000})
    await shot(mobile?'mobile':first.id+(args.includes('ruins')?'-ruins':''))
    if(args.includes('check')){
      await page.keyboard.press('3')
      await page.waitForTimeout(650)
      await shot(first.id+'-inside')
      await page.locator('[data-era=ruins]').click()
      await wait(first.id+'-ruins')
      await page.keyboard.press('1')
      await page.waitForTimeout(700)
      await shot(first.id+'-ruins')
      await page.locator('#atlas').click()
      await shot('map')
    }
  }
  if(errors.length)process.exitCode=1
} finally {await browser.close()}
