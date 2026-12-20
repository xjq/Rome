// Keep esbuild's temporary files beside this checkout on Windows.
import { mkdir,cp } from 'node:fs/promises'
import { resolve } from 'node:path'
const cache=resolve('.cache','build')
await mkdir(cache,{recursive:true})
process.env.TMP=process.env.TEMP=cache
const {build}=await import('vite')
await build({build:{rollupOptions:{output:{manualChunks(id){
  if (id.includes('/node_modules/three/'))return 'three'
  if (id.includes('/node_modules/n8ao/')||id.includes('/node_modules/postprocessing/'))return 'ao'
}}}}})
// Keep the optional comparison plates off the initial WebGL request path.
await cp('renders','dist/renders',{recursive:true,filter:path=>
  !path.includes('.') || /(?:compare\.html|\.webp|(?:before|after)-[a-z]+\.jpg|(?:colosseum|\.streets|\.pantheon|\.forum|\.baths)-Roma-(restored|ruins|previous)\.png)$/.test(path)})
