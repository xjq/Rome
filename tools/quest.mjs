/* Build and serve a Quest 2 WebXR package over HTTPS on the local network. */
import {createServer} from 'node:https'
import {createReadStream, existsSync, mkdirSync, readFileSync, writeFileSync, cpSync, rmSync, statSync} from 'node:fs'
import {networkInterfaces} from 'node:os'
import {extname, join, relative, resolve, sep} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'

const root=resolve(fileURLToPath(new URL('..',import.meta.url)))
const packOnly=process.argv.includes('--pack')
const port=Number(process.env.QUEST_PORT||5188)
const site=join(root,'quest','site')
const cache=join(root,'.cache','quest')
const mime={
  '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8',
  '.json':'application/json','.glb':'model/gltf-binary','.gltf':'model/gltf+json','.hdr':'application/octet-stream',
  '.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml',
  '.wasm':'application/wasm','.ico':'image/x-icon','.txt':'text/plain; charset=utf-8','.geojson':'application/geo+json'
}

function lanAddresses() {
  return Object.values(networkInterfaces()).flat().filter(n=>n&&n.family==='IPv4'&&!n.internal).map(n=>n.address)
}

function openssl() {
  const candidates=[
    process.env.OPENSSL,
    'C:/Program Files/Git/usr/bin/openssl.exe',
    'C:/Program Files/Git/mingw64/bin/openssl.exe',
    'openssl'
  ].filter(Boolean)
  return candidates.find(path=>path==='openssl'||existsSync(path))
}

function ensureCert(hosts) {
  mkdirSync(cache,{recursive:true})
  const key=join(cache,'key.pem'), cert=join(cache,'cert.pem'), stamp=join(cache,'hosts.txt')
  const label=hosts.join(',')
  if(existsSync(key)&&existsSync(cert)&&existsSync(stamp)&&readFileSync(stamp,'utf8')===label)return {key,cert}
  const bin=openssl()
  if(!bin)throw new Error('Need OpenSSL to create the Quest HTTPS certificate. Install Git for Windows or set OPENSSL.')
  const san=['DNS:localhost','IP:127.0.0.1',...hosts.map(ip=>'IP:'+ip)].join(',')
  const result=spawnSync(bin,['req','-x509','-newkey','rsa:2048','-sha256','-days','825','-nodes',
    '-keyout',key,'-out',cert,'-subj','/CN=roma-quest','-addext','subjectAltName='+san],{stdio:'inherit'})
  if(result.status)throw new Error('OpenSSL failed to create the Quest certificate')
  writeFileSync(stamp,label)
  return {key,cert}
}

function build() {
  const result=spawnSync(process.execPath,[join(root,'tools','bundle.mjs')],{cwd:root,stdio:'inherit'})
  if(result.status)throw new Error('Production build failed')
}

function pack() {
  rmSync(site,{recursive:true,force:true})
  mkdirSync(site,{recursive:true})
  cpSync(join(root,'dist'),site,{recursive:true,filter:src=>{
    const rel=relative(join(root,'dist'),src).replaceAll('\\','/')
    return rel!=='renders'&&!rel.startsWith('renders/')
  }})
  const note=`ROMA · Quest 2

这是可在 Meta Quest 2 浏览器中运行的 WebXR 版本。头显与电脑需要在同一局域网。

1. 在电脑上运行 npm run quest
2. 戴上头显，打开 Quest 浏览器
3. 访问启动时打印的 https 地址，并接受证书提示
4. 等待场景载入后点“进入 VR”

操作
- 左摇杆行走，右摇杆左右瞬间转向
- 按住右扳机指向地面，松开后传送
- 按住握持键并用摇杆上下飞行
- 右手柄 A / B 切换地点，左手柄 X 切换复原与遗迹，Y 进出街巷
- 左摇杆按下回到当前默认位置

Quest 2 使用较低分辨率贴图、较短阴影和更近的街区加载距离。完整桌面画质仍用 npm run dev。
`
  writeFileSync(join(root,'quest','打开说明.txt'),note)
  writeFileSync(join(site,'quest.txt'),note)
}

function serve(cert) {
  const server=createServer({key:readFileSync(cert.key),cert:readFileSync(cert.cert)},(req,res)=>{
    const url=new URL(req.url||'/','https://localhost')
    let file=join(site,decodeURIComponent(url.pathname))
    if(url.pathname.endsWith('/'))file=join(file,'index.html')
    if(!file.startsWith(site+sep) && file!==site){
      res.writeHead(403);res.end();return
    }
    if(!existsSync(file)||statSync(file).isDirectory())file=join(site,'index.html')
    res.writeHead(200,{'content-type':mime[extname(file)]||'application/octet-stream','cache-control':'no-cache'})
    createReadStream(file).pipe(res)
  })
  server.listen(port,'0.0.0.0',()=>{
    const hosts=['127.0.0.1',...lanAddresses()]
    console.log('Quest 2 WebXR package is ready.')
    for(const host of hosts)console.log('  https://'+host+':'+port+'/?quest=1')
    console.log('Open the LAN URL in the Quest Browser, accept the certificate warning, then enter VR.')
  })
}

const hosts=lanAddresses()
ensureCert(hosts)
build()
pack()
if(!packOnly)serve({key:join(cache,'key.pem'),cert:join(cache,'cert.pem')})
else console.log('Packed',site)
