import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js'
import { N8AOPass } from 'n8ao'
import {batchParts,finishStone} from './flavian'
import {dressSurface} from './finishes'
import {StreetLens} from './lens'
import {templeMaterial,limitCarvings} from './rotunda'
import {forumFloor} from './forum'
import {BathEffects,bathMaterial} from './thermae'
import {questProfile} from './quest'

export const vector = ([x,y,z]) => new T.Vector3(x,z,-y)
const residence = type=>type<4 || type>=10
export async function json(path) {
  const r = await fetch(path)
  if (!r.ok) throw new Error(path+' '+r.status)
  return r.json()
}
const gltf = new GLTFLoader()
const loadImage = new T.TextureLoader()
function limitTexture(tex,max) {
  const image=tex.image
  if(!image?.width||Math.max(image.width,image.height)<=max)return
  const scale=max/Math.max(image.width,image.height)
  const canvas=document.createElement('canvas')
  canvas.width=Math.max(1,Math.round(image.width*scale))
  canvas.height=Math.max(1,Math.round(image.height*scale))
  canvas.getContext('2d').drawImage(image,0,0,canvas.width,canvas.height)
  tex.image=canvas
  tex.needsUpdate=true
}
function weatherPaving(mat,wear) {
  // Break up repeated cobbles with a second, larger-scale aggregate texture.
  mat.onBeforeCompile=shader=>{
    shader.uniforms.weatherMap={value:wear}
    shader.fragmentShader='uniform sampler2D weatherMap;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      vec2 drift = mat2(.67,.74,-.74,.67) * vMapUv;
      vec3 patina = texture2D(weatherMap,drift*.27).rgb;
      float grit = texture2D(weatherMap,drift*.813).r;
      float stain = smoothstep(.08,.45,patina.g+.31*grit);
      diffuseColor.rgb *= mix(vec3(.62,.579,.52),vec3(1.21,1.19,1.16),stain);
      diffuseColor.rgb = mix(diffuseColor.rgb,patina*diffuse,.143);
    `)
  }
  mat.customProgramCacheKey=()=> 'road-wear'
}
async function palette(exposed,temple,quest) {
  const info = await json('/materials.json')
  // Secondary plaster and weather maps are shared across all instanced residences.
  const sources=[...Object.values(info),['sienna']]
  const maps = new Map()
  for (const [texture] of sources) {
    if (!texture || maps.has(texture)) continue
    const channels=texture.startsWith('flavian/')?['','_n','_r']:texture.startsWith('citizens/')?['']:['','_n']
    maps.set(texture,Promise.all(channels.map(async suffix => {
      const cutout=/^citizens\/(short|afro|bob|braid|brows)/.test(texture)
      const tex = await loadImage.loadAsync('/maps/'+texture+suffix+(cutout?'.png':'.jpg'))
      tex.wrapS = tex.wrapT = T.RepeatWrapping
      tex.anisotropy = quest?1:8
      tex.flipY = false
      if (!suffix) tex.colorSpace = T.SRGBColorSpace
      if (quest) limitTexture(tex,1024)
      return tex
    })))
  }
  const library = {}
  await Promise.all(Object.entries(info).map(async ([name,[tex,tint,,roughness,metalness]]) => {
    const [map,normalMap=null,roughnessMap=null] = tex ? await maps.get(tex) : [null,null]
    const materialType=name==='face_eyes'||name.startsWith('robe_')?T.MeshPhysicalMaterial:T.MeshStandardMaterial
    const mat = new materialType({name, map, normalMap, color: new T.Color(...tint), roughness, metalness,
      side:T.DoubleSide,roughnessMap,normalScale: new T.Vector2(.74,-.74)})
    if(name==='face_eyes'){
      mat.clearcoat=.78
      mat.clearcoatRoughness=.075
    }
    if(name.startsWith('robe_')){
      mat.sheen=.17
      mat.sheenColor.set(0xc8ab90)
      mat.sheenRoughness=.764
    }
    if(/^face_(short|afro|bob|braid|brows)/.test(name))mat.alphaTest=.266
    if(/^face_(young|middleage|old)/.test(name)){
      mat.emissiveMap=map
      mat.emissive.setRGB(.044,.026,.016)
      mat.roughness=.491
    }
    if(['soffit','candle','loft','veil','flax','madder','teal','horn'].includes(name)){
      mat.emissiveMap=map
      mat.emissive.copy(mat.color).multiplyScalar(name==='candle'?.369:name==='loft'?.16:.073)
    }
    dressSurface(mat,(await maps.get('sienna'))[0],(await maps.get('dirt'))[0])
    if(name.startsWith('f_')){
      finishStone(mat,(await maps.get('flavian/porous'))[0],exposed)
      mat.normalScale.set(.97,-.97)
    }
    if(name.startsWith('p_'))templeMaterial(mat,temple,(await maps.get('flavian/porous'))[0])
    if(name.startsWith('t_'))bathMaterial(mat,(await maps.get('sand'))[1])
    if(['via','vicus','walk','crepido','gutter'].includes(name)){
      weatherPaving(mat,(await maps.get('dirt'))[0])
      mat.normalScale.set(1.13,-1.13)
    }
    if (['pool','river'].includes(name)) {
      mat.normalMap = (await maps.get('sand'))[1]
      mat.normalScale.set(.15,-.15)
    }
    library[name] = mat
  }))
  return library
}

const lightProfiles = [
  {sun:[-468,274,109], tint:0xffe1bb, power:4.02, fog:0xd4d6cf, density:.00069, env:.29, exposure:1.03, sky:.79},
  {sun:[115,620,194], tint:0xfff4df, power:3.1, fog:0xced9dc, density:.00073, env:.66, exposure:1.07, sky:.78},
  {sun:[-513,143,168], tint:0xffae65, power:4.03, fog:0xedb58a, density:.00105, env:.24, exposure:1.18, sky:.49}
]

export class World {
  constructor(canvas,sites) {
    this.sites = sites
    this.quest = questProfile()
    this.forum=vector(sites.find(s=>s.id==='forum').origin)
    const temple=sites.find(s=>s.id==='pantheon')
    this.pantheon=vector(temple.origin)
    const yaw=temple.yaw*Math.PI/180
    this.rotundaAxes=[Math.cos(yaw),Math.sin(yaw)]
    this.scene = new T.Scene()
    this.camera = new T.PerspectiveCamera(46,1,.22,7200)
    this.camera.rotation.order = 'YXZ'
    this.rig = new T.Group()
    this.renderer = new T.WebGLRenderer({canvas,powerPreference:'high-performance',antialias:!this.quest,preserveDrawingBuffer:!this.quest})
    this.renderer.toneMapping = T.ACESFilmicToneMapping
    this.renderer.xr.enabled = true
    this.renderer.xr.setReferenceSpaceType('local-floor')
    this.renderer.xr.setFramebufferScaleFactor(this.quest?0.72:1)
    this.renderer.xr.setFoveation(this.quest?1:0)
    const shadows = this.renderer.shadowMap
    shadows.enabled = true
    shadows.type = this.quest?T.PCFShadowMap:T.PCFSoftShadowMap
    shadows.autoUpdate = false
    this.sun = new T.DirectionalLight()
    this.sun.castShadow = true
    this.sun.shadow.mapSize.setScalar(this.quest?1024:4096)
    Object.assign(this.sun.shadow.camera,{near:5,far:this.quest?720:1350,left:-225,right:225,top:225,bottom:-225})
    this.sun.shadow.camera.updateProjectionMatrix()
    this.sun.shadow.normalBias=.048
    this.sun.shadow.bias=-.000065
    this.sun.shadow.radius=2
    this.fill = new T.HemisphereLight(0xbfd6ff,0xe7b27d,.43)
    this.scene.add(this.sun,this.sun.target,this.fill)
    this.setLight(0)
    if(this.quest){
      this.composer=null
      this.lens={aperture:0}
    } else {
      this.composer = new EffectComposer(this.renderer)
      const ao = new N8AOPass(this.scene,this.camera,1,1)
      ao.configuration.halfRes = true
      ao.configuration.gammaCorrection = false
      ao.configuration.aoRadius = 4.2
      ao.configuration.intensity = 4.2
      ao.configuration.distanceFalloff = 1.4
      ao.setQualityMode('Medium')
      this.composer.addPass(ao)
      this.composer.addPass(new SMAAPass())
      this.lens=new StreetLens(ao,this.camera)
      this.composer.addPass(this.lens)
      this.composer.addPass(new OutputPass())
    }
    this.modelCache = new Map()
    this.tiles = new T.Group()
    this.static = new T.Group()
    this.scene.add(this.tiles,this.static)
    this.center = new T.Vector3(Infinity,0,0)
    this.state = 'restored'
    this.bathing=new BathEffects(this,sites.find(s=>s.id==='baths'))
    this.resize()
  }
  get presenting() {
    return this.renderer.xr.isPresenting
  }
  eye(target=new T.Vector3()) {
    return this.camera.getWorldPosition(target)
  }
  resize() {
    if(this.presenting)return
    const w=innerWidth,h=innerHeight
    this.renderer.setPixelRatio(this.quest?1:Math.min(devicePixelRatio,1.6,Math.sqrt(4e6/(w*h))))
    this.renderer.setSize(w,h,false)
    if(this.composer){
      this.composer.setPixelRatio(this.renderer.getPixelRatio())
      this.composer.setSize(w,h)
    }
    this.camera.aspect=w/h
    this.camera.updateProjectionMatrix()
  }
  setLight(i) {
    this.light=i
    const p=lightProfiles[i]
    this.sun.color.set(p.tint)
    this.sun.intensity=p.power
    this.scene.fog=new T.FogExp2(p.fog,p.density)
    this.scene.environmentIntensity=p.env
    this.scene.backgroundIntensity=p.sky
    this.scene.backgroundRotation.y=[.9,1.58,3.41][i]
    this.scene.environmentRotation.copy(this.scene.backgroundRotation)
    if(this.sky) {
      this.sky.material.uniforms.haze.value.copy(this.scene.fog.color)
      this.sky.material.uniforms.light.value=p.sky
      this.sky.rotation.y=this.scene.backgroundRotation.y
    }
    this.renderer.toneMappingExposure=p.exposure
    this.shadows()
  }
  shadows(target=this.sun.target.position) {
    const eye=this.eye()
    const temple=eye.distanceTo(this.pantheon)<143
    const close=this.height && Math.hypot(eye.x,eye.z)>134
      && eye.y-this.floor(eye.x,eye.z)<13
    const range=temple?(close?49:88):close?61:target.length()<140?127:225
    this.sun.shadow.bias=close?-.000008:-.000065
    this.sun.shadow.normalBias=close?.013:.048
    Object.assign(this.sun.shadow.camera,{left:-range,right:range,top:range,bottom:-range})
    this.sun.shadow.camera.updateProjectionMatrix()
    const center=close&&target.distanceTo(eye)>30?eye:target
    this.sun.target.position.copy(center)
    // The overhead opening casts the moving sun disc from the same shadow map as the portico.
    const sun=temple?[[-209,602,128],[64,623,209],[-437,193,41]][this.light]:lightProfiles[this.light].sun
    this.sun.position.copy(center).add(new T.Vector3(...sun))
    this.renderer.shadowMap.needsUpdate=true
  }
  async init() {
    const skyPromise = new HDRLoader().loadAsync('/maps/sky.hdr')
    this.exposed={value:0}
    this.mats = palette(this.exposed,this.pantheon,this.quest)
    const [sky,lots,height,terrain,excluded] = await Promise.all([skyPromise,json('/models/instances.json'),json('/models/height.json'),this.model('terrain'),json('/models/excluded.json')])
    this.excluded=new Set(excluded)
    this.pavements=await json('/models/pavements.json')
    sky.mapping=T.EquirectangularReflectionMapping
    this.scene.environment=sky
    this.sky=new T.Mesh(new T.SphereGeometry(5900,64,40),new T.ShaderMaterial({
      uniforms:{clouds:{value:sky},haze:{value:this.scene.fog.color.clone()},light:{value:1}},
      side:T.BackSide,depthWrite:false,
      vertexShader:`varying vec3 ray;
        void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader:`varying vec3 ray;
        uniform sampler2D clouds;
        uniform vec3 haze;
        uniform float light;
        void main(){
          vec3 d=normalize(ray);
          float elev=asin(clamp(d.y,-1.,1.));
          vec2 uv=vec2(atan(d.z,d.x)*.15915494+.5,.525+elev*.30);
          vec3 c=texture2D(clouds,uv).rgb*light*vec3(.69,.84,1.);
          float fall=smoothstep(-.014,.107,elev);
          gl_FragColor=vec4(mix(haze,c,fall),1.);
        }`
    }))
    this.sky.renderOrder=-1000
    this.scene.add(this.sky)
    this.setLight(this.light)
    this.lots=lots
    this.height=height
    this.scene.add(terrain)
    terrain.traverse(m=>{m.castShadow=false})
  }
  model(id) {
    if (!this.modelCache.has(id)) {
      const lod=id==='colosseum-restored'?this.model('statues-lod'):null
      this.modelCache.set(id,Promise.all([gltf.loadAsync('/models/'+id+'.glb'),this.mats,lod]).then(([{scene},materials,proxies])=>{
        scene.traverse(m=>{
          if (!m.isMesh) return
          const mat=materials[m.material.name]
          if (!mat) throw new Error('Unknown material '+m.material.name+' in '+id)
          m.material.dispose()
          m.material=mat
          m.castShadow=m.receiveShadow=true
          m.updateMatrix()
          m.matrixAutoUpdate=false
        })
        if(/^(colosseum|pantheon|forum|baths)-/.test(id))batchParts(scene,proxies)
        if(id==='baths-restored'||id==='baths-ruins'){
          this.bathing.water=materials.t_water
          if(id==='baths-restored')this.bathing.fitStaff(scene)
          scene.userData.bath=true
          if(id==='baths-restored'&&this.bathing.mist)scene.add(this.bathing.mist)
          scene.traverse(o=>{if(o.isMesh&&['t_glass','t_water','t_stream'].includes(o.material.name))o.castShadow=false})
        }
        if(id.startsWith('pantheon-'))limitCarvings(scene)
        return scene
      }).catch(e=>{this.modelCache.delete(id);throw e}))
    }
    return this.modelCache.get(id)
  }
  async districts(pos,state) {
    const groups=new Map()
    const matrix=new T.Matrix4(), q=new T.Quaternion(), yAxis=new T.Vector3(0,1,0)
    const position=new T.Vector3(),size=new T.Vector3()
    for(const [id,[type,x,y,z,a,w,d,h]] of this.lots.entries()) {
      if(state==='ruins' && this.excluded.has(id))continue
      const dist=(x-pos.x)**2+(y+pos.z)**2
      if(dist>(this.quest?980:2100)**2) continue
      const house=residence(type)
      const human=type>=6&&type<10
      if(human && (state==='ruins'||dist>(this.quest?210:354)**2))continue
      const near=dist<(human?(this.quest?46:73):house?(this.quest?108:198):(this.quest?190:335))**2
      const seed=Math.round(x*100)*31+Math.round(y*100)*43
      const variant=human&&((seed%7+7)%7)<3?'alt-':''
      const key='type-'+type+'-'+(near?variant:'far-')+(house?state:'shared')
      if(!groups.has(key))groups.set(key,[])
      groups.get(key).push([x,y,z,a,w,d,h])
    }
    const batch=new T.Group()
    await Promise.all([...groups].map(async([key,items])=>{
      const source=await this.model(key)
      source.traverse(o=>{
        if(!o.isMesh)return
        const mesh=new T.InstancedMesh(o.geometry,o.material,items.length)
        mesh.receiveShadow=true
        mesh.castShadow=!key.includes('far')
        for(let i=0;i<items.length;i++){
          const [x,y,z,a,w,d,h]=items[i]
          matrix.compose(position.set(x,z,-y),q.setFromAxisAngle(yAxis,a),size.set(w,h,d))
          mesh.setMatrixAt(i,matrix)
          const warmth=Math.sin(x*.137+y*.936)
          const v=.71+.43*Math.abs(Math.sin(11*x+19*y))
          mesh.setColorAt(i,new T.Color(v*(1+.085*warmth),v*.98,v*(.93-.114*warmth)))
        }
        batch.add(mesh)
      })
    }))
    return batch
  }
  async refresh(pos,state=this.state) {
    const token=Symbol()
    this.pending=token
    const near=this.sites.filter(s=>vector(s.origin).distanceTo(pos)<1900)
    const region=pos.x>10000?'villa':pos.x< -10000?'ostia':'rome'
    const tiles=this.pavements.filter(([,x,y,w])=>
      Math.hypot(Math.max(0,Math.abs(pos.x-x)-w/2),Math.max(0,Math.abs(pos.z+y)-w/2))<(this.quest?168:269))
    const [batch,survey,civic,walks,...objects]=await Promise.all([this.districts(pos,state),
      state==='ruins'?this.model('survey-'+region):null,
      Math.abs(pos.x)<5200 ? this.model('civic-'+state):null,Promise.all(tiles.map(([name])=>this.model(name))),...near.map(s=>{
        const far=s.id==='baths'&&vector(s.origin).distanceTo(pos)>480
        return this.model(s.id+(far?'-far-':'-')+state)
      })])
    if(this.pending!==token){
      batch.children.forEach(o=>o.dispose())
      return false
    }
    // Pavements are unique tile meshes. Keep only the active neighbourhood on the GPU.
    for(const [key,promise] of this.modelCache){
      if(!key.startsWith('pavement_')||tiles.some(([id])=>id===key))continue
      this.modelCache.delete(key)
      promise.then(o=>o.traverse(m=>m.geometry?.dispose()),()=>{})
    }
    this.static.clear()
    this.scene.remove(this.tiles)
    this.tiles.children.forEach(o=>o.dispose())
    this.tiles=batch
    this.scene.add(batch)
    if (civic)this.static.add(civic)
    if (survey)this.static.add(survey)
    for(const o of walks)this.static.add(o)
    objects.forEach((o,i)=>{
      const s=near[i]
      o.position.copy(vector(s.origin))
      o.rotation.y=T.MathUtils.degToRad(s.yaw)
      this.static.add(o)
    })
    this.state=state
    this.exposed.value=Number(state==='ruins')
    this.center.copy(pos)
    this.shadows(pos)
    this.pending=null
    return true
  }
  floor(x,z,eyeY=this.presenting?this.rig.position.y:this.camera.position.y) {
    const bath=this.bathing.axes.floor(x,z,eyeY)
    if(bath!==undefined)return bath
    if(Math.abs(x)>4095 || Math.abs(z)>4095)return x>20000?82:x< -14000?5:9
    if(Math.abs(x-this.forum.x)<330 && Math.abs(z-this.forum.z)<245){
      const level=forumFloor(x-this.forum.x,this.forum.z-z,this.state)
      if(level!==undefined)return this.forum.y+level
    }
    const dx=x-this.pantheon.x,dy=this.pantheon.z-z
    if(Math.abs(dx)<48&&Math.abs(dy)<103){
      const [c,s]=this.rotundaAxes
      const X=Math.abs(dx*c+dy*s),Y=dy*c-dx*s
      if(X*X+Y*Y<28.32**2||(X<17.281&&Y>22&&Y<49.71))return this.pantheon.y+1.14
      if(X<17.3&&Y>=49.71&&Y<52.01)return this.pantheon.y+.073+.179*Math.ceil((52.01-Y)/.459)
    }
    const east=x*.9396926-z*.3420201,north=-x*.3420201-z*.9396926
    if((east/38)**2+(north/22)**2<1)return 23-5.2
    if((east/95)**2+(north/79)**2<1)return 23.596
    const u=x/16+256,v=-z/16+256,a=Math.floor(u),b=Math.floor(v)
    const i=u-a,j=v-b,base=this.height[b][a]
    return base+Math.max(0,i-j)*(this.height[b][a+1]-base)+Math.max(0,j-i)*(this.height[b+1][a]-base)+
      Math.min(i,j)*(this.height[b+1][a+1]-base)
  }
  placeRig(position,target) {
    const grade=this.floor(position.x,position.z,position.y)
    this.rig.position.set(position.x,grade,position.z)
    this.rig.rotation.set(0,Math.atan2(position.x-target.x,position.z-target.z),0)
    this.camera.position.set(0,0,0)
    this.camera.quaternion.identity()
    this.shadows(target)
  }
  enterXR() {
    const eye=this.camera.position.clone()
    const yaw=this.camera.rotation.y
    this.rig.position.set(eye.x,this.floor(eye.x,eye.z),eye.z)
    this.rig.rotation.set(0,yaw,0)
    this.camera.position.set(0,0,0)
    this.camera.quaternion.identity()
    this.rig.add(this.camera)
    this.scene.add(this.rig)
    this.shadows(this.rig.position)
  }
  leaveXR() {
    const eye=this.camera.getWorldPosition(new T.Vector3())
    const rotation=new T.Euler().setFromQuaternion(this.camera.getWorldQuaternion(new T.Quaternion()),'YXZ')
    this.rig.remove(this.camera)
    this.scene.remove(this.rig)
    this.camera.position.copy(eye)
    this.camera.rotation.copy(rotation)
    this.resize()
  }
  render() {
    const pos=this.eye()
    this.sky.position.copy(pos)
    const height=pos.y-this.floor(pos.x,pos.z)
    const street=T.MathUtils.smoothstep(Math.hypot(pos.x,pos.z),106,146)*
      (1-T.MathUtils.smoothstep(height,3,15))
    this.fill.intensity=.43+.72*street
    this.renderer.toneMappingExposure=lightProfiles[this.light].exposure*(1+.116*street)
    this.scene.environmentIntensity=lightProfiles[this.light].env
    this.bathing.frame(pos)
    if(this.presenting||!this.composer)this.renderer.render(this.scene,this.camera)
    else this.composer.render()
  }
  photograph(longEdge) {
    try {
      if(longEdge) {
        const ratio=this.camera.aspect
        const w=Math.round(longEdge*Math.min(1,ratio)),h=Math.round(w/ratio)
        this.renderer.setPixelRatio(1)
        this.composer?.setPixelRatio(1)
        this.renderer.setSize(w,h,false)
        this.composer?.setSize(w,h)
      }
      this.render()
      return this.renderer.domElement.toDataURL('image/png')
    } finally {
      if(longEdge){this.resize();this.render()}
    }
  }
}
