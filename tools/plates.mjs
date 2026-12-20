// Prepare a lightweight photographic index and verify the portable, offline viewer.
import {chromium} from 'playwright-core'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import {existsSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const chrome=process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe'
const browser=await chromium.launch({executablePath:existsSync(chrome)?chrome:undefined,channel:existsSync(chrome)?undefined:'chrome',
  args:['--allow-file-access-from-files']})
const page=await browser.newPage({viewport:{width:1250,height:815}})
const root=resolve('renders')
const url=path=>pathToFileURL(resolve(root,path)).href
try {
  await mkdir('renders/thumbs',{recursive:true})
  await mkdir('.cache',{recursive:true})
  await page.goto(url('compare.html'))
  const catalog=JSON.parse(await readFile('public/sites.json','utf8')).find(s=>s.id==='colosseum')
  const keys=['view','close','inside',...Object.keys(catalog.shots)]
  for(const key of keys){
    const filename=(key==='view'?'':key[0].toUpperCase()+key.slice(1)+'.')+'colosseum-Roma-restored.png'
    const data=await page.evaluate(async src=>{
      const img=new Image()
      img.src=src
      await img.decode()
      const c=document.createElement('canvas')
      c.width=380;c.height=214
      const ctx=c.getContext('2d')
      ctx.imageSmoothingQuality='high'
      ctx.drawImage(img,0,0,c.width,c.height)
      return c.toDataURL('image/webp',.9).split(',')[1]
    },url(filename))
    await writeFile('renders/thumbs/'+key+'.webp',Buffer.from(data,'base64'))
  }
  if(!process.argv.includes('--index-only')){
    await page.reload()
    const nav=page.locator('nav button')
    assert.equal(await nav.count(),keys.length)
    for(let i=0;i<keys.length;i++){
      await nav.nth(i).click()
      const key=new URL(page.url()).hash.slice(1)
      assert.ok(keys.includes(key))
      const sizes=await page.evaluate(async()=>{
        const imgs=Array.from(document.querySelectorAll('#frame img'))
        await Promise.all(imgs.map(img=>img.decode()))
        return imgs.map(img=>[img.naturalWidth,img.naturalHeight])
      })
      assert.deepEqual(sizes,[[2304,1296],[2304,1296]])
      if(['close','seats','winch','keystone'].includes(key)){
        await page.screenshot({path:(key==='seats'?'renders/':'.cache/')+'compare-'+key+'.jpg',quality:91})
      }
    }
    await page.locator('#slide').press('ArrowRight')
    assert.equal(await page.locator('#slide').inputValue(),'53')
    await page.setViewportSize({width:390,height:844})
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    console.log('Verified 22 Cycles images at 2304 × 1296, image wipe, 11 presets and narrow viewport.')
  }
} finally {await browser.close()}
