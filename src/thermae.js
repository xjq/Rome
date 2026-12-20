import * as T from 'three'
import {vapour} from './vapour.js'
import {bathStaff} from './attendants.js'
import {Reflector} from 'three/addons/objects/Reflector.js'
import plan from '../data/thermae.json' with {type:'json'}

export function bathCoordinates(site){
  const [x,y,z]=site.origin, [cx,cy,cz]=plan.center
  const a=site.yaw*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
  const local=(east,south,height)=>[(east-x)*c-(south+y)*s-cx,-(south+y)*c-(east-x)*s-cy,height-z-cz]
  const position=(u,v,h)=>new T.Vector3(x+(u+cx)*c-(v+cy)*s,z+h+cz,-y-(u+cx)*s-(v+cy)*c)
  function floor(east,south,eye){
    if(Math.abs(east-x)>247||Math.abs(south+y)>247)return
    const [u,v,h]=local(east,south,eye)
    const top=z+cz
    if(h<-.08){
      if(Math.abs(u)<40 && Math.abs(v-plan.tunnel[1])<4.7)return top+plan.tunnel[2]+.084
      if(Math.abs(u)<13.4 && v> -64 && v< -21)return top+plan.undercroft+.015
    }
    if(Math.abs(u)<111.5 && v>=-84 && v<62)return top+.018
    if(Math.abs(Math.abs(u)-plan.reading[0])<16 && Math.abs(v-plan.reading[1])<11.56)return top+.018
    if(Math.abs(u+cx)<167 && Math.abs(v+cy)<154)return top-.269
  }
  return {local,position,floor}
}

const clock={value:0},strength={value:0},mirror={value:null},matrix={value:new T.Matrix4()}
export function bathMaterial(mat,noise){
  if(mat.name==='t_glass'){
    mat.transparent=true
    mat.opacity=.092
    mat.depthWrite=false
  }
  if(mat.name==='t_light'){
    mat.emissive.setRGB(1,.253,.024);mat.emissiveIntensity=4.46
  }
  if(mat.name!=='t_water')return
  mat.normalMap=noise
  mat.normalScale.set(.24,-.24)
  mat.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,{bathTime:clock,poolStrength:strength,poolImage:mirror,poolMatrix:matrix})
    shader.vertexShader='varying vec3 stonePoint;\n'+shader.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      stonePoint=(modelMatrix*vec4(transformed,1.)).xyz;
    `)
    shader.fragmentShader=`
      varying vec3 stonePoint;
      uniform float bathTime,poolStrength;
      uniform sampler2D poolImage;
      uniform mat4 poolMatrix;
    `+shader.fragmentShader.replace('#include <normal_fragment_maps>',`
      vec2 poolUV=stonePoint.xz;
      vec2 ripple=(texture2D(normalMap,poolUV*.24+vec2(.013,.026)*bathTime).xy+
                   texture2D(normalMap,poolUV.yx*.49-vec2(.038,.017)*bathTime).yx-1.);
      ripple+=vec2(sin(poolUV.x*11.2+bathTime*1.2+sin(poolUV.y*5.3)),
                   cos(poolUV.y*13.184-bathTime*1.1+cos(poolUV.x*6.9)))*.096;
      normal=normalize(normal+mat3(viewMatrix)*vec3(ripple.x,0.,ripple.y)*.31);
    `).replace('#include <opaque_fragment>',`
      vec4 uvMirror=poolMatrix*vec4(stonePoint.x,-stonePoint.z,0.,1.);
      vec2 uvGlass=uvMirror.xy/max(.01,uvMirror.w)+ripple*vec2(.017,.039);
      vec3 bounce=texture2D(poolImage,clamp(uvGlass,.002,.998)).rgb;
      float grazing=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.);
      float amount=.155+.482*pow(grazing,1.65);
      outgoingLight=mix(outgoingLight*(.91+ripple.y*.31),min(bounce,vec3(5.)),poolStrength*amount);
      #include <opaque_fragment>
    `)
  }
  mat.customProgramCacheKey=()=> 'thermae-ripples'
}

// One projective reflection for the nearest pool group. Re-use it for stationary views.
export class BathEffects {
  constructor(world,site){
    this.axes=bathCoordinates(site)
    this.world=world
    this.last=new T.Matrix4()
    this.eye=new T.Vector3()
    if(!world.quest)this.mist=vapour(clock)
    this.fire=new T.PointLight(0xff9c47,0,13,1.5)
    this.fire.visible=false
    world.scene.add(this.fire)
  }
  fitStaff(scene){
    if(!this.world.quest&&!matchMedia('(prefers-reduced-motion: reduce)').matches)this.staff=bathStaff(scene)
  }
  frame(pos){
    const w=this.world
    const [u,v,h]=this.axes.local(pos.x,pos.z,pos.y)
    const inside=Math.abs(u)<115&&v>-85&&v<63
    const below=inside && h<-.08
    const restored=w.state==='restored'
    const heat=inside && Math.hypot(u,v+61)<22
    const near=inside&&h<17
    clock.value=performance.now()*.001
    if(restored&&this.staff){
      const [x,y,z]=plan.center
      this.staff(this.eye.set(u+x,h+z,-v-y),clock.value)
    }
    if(this.mist)this.mist.visible=near&&restored&&!below&&!w.presenting&&v<19
    const steam=near&&restored&&Math.hypot(Math.abs(u)-37,v+39)<8.9
    const hall=near&&restored&&!below&&Math.abs(v)<13&&Math.abs(u)<29
    const lamp=below&&v< -21
    if(lamp){
      const low=h> -3.2
      const flame=restored?1:.43
      this.fire.intensity=(low?5.4:76)*flame*(1+.058*Math.sin(clock.value*16.8))
      this.fire.color.setHex(restored?0xff913e:0xffcc92)
      this.fire.position.copy(this.axes.position(low?u:Math.round(u/12.246)*12.246,low?v-1.68:-37.23,low?-1.19:-6.11))
    }
    if(steam){
      this.fire.intensity=32+1.967*Math.sin(clock.value*5.38)
      this.fire.color.setHex(0xff9d48)
      this.fire.position.copy(this.axes.position(Math.sign(u)*37,-39,3.89))
      w.fill.intensity=.47
      w.scene.environmentIntensity=.065
    }
    // Bounce from the western entrance onto the faces in the shadow of the portico.
    if(hall){
      this.fire.position.copy(this.axes.position(-22.7,-5.83,3.32))
      this.fire.color.setHex(0xffe8cf)
      this.fire.intensity=7.8
    }
    this.fire.visible=lamp||steam||hall
    if(below){w.fill.intensity=.122;w.scene.environmentIntensity=.038}
    const reflect=near&&restored&&!below&&Math.abs(u)<32&&!w.quest&&!w.presenting
    strength.value=0
    if(reflect){
      const level=heat ? .42 : v>25 ? -.003 : v< -16 ? .189 : .064
      this.reflect(pos,level)
    }
    this.animated=near&&restored&&!w.quest
  }
  reflect(pos,level){
    const w=this.world
    const bath=w.static.children.find(o=>o.userData.bath)
    if(!bath)return
    if(!this.probe){
      this.probe=new Reflector(new T.PlaneGeometry(1,1),{textureWidth:832,textureHeight:468,multisample:0,clipBias:.001})
      this.probe.rotation.x=-Math.PI/2
      mirror.value=this.probe.getRenderTarget().texture
      matrix.value=this.probe.material.uniforms.textureMatrix.value
    }
    strength.value=1
    const probe=this.probe,cam=w.camera
    cam.updateMatrixWorld()
    const height=this.axes.position(0,0,level).y
    if(this.last.equals(cam.matrixWorld)&&this.fov===cam.fov&&this.aspect===cam.aspect&&
       this.sun===w.light&&height===probe.position.y)return
    this.last.copy(cam.matrixWorld)
    this.fov=cam.fov;this.aspect=cam.aspect;this.sun=w.light
    probe.position.y=height
    probe.updateMatrixWorld()
    const others=w.static.children.filter(o=>o!==bath&&o.visible)
    const update=w.renderer.shadowMap.needsUpdate
    w.renderer.shadowMap.needsUpdate=false
    others.forEach(o=>o.visible=false)
    w.tiles.visible=false
    this.water.visible=false
    try{probe.onBeforeRender(w.renderer,w.scene,cam)}
    finally{
      others.forEach(o=>o.visible=true)
      w.tiles.visible=true
      this.water.visible=true
      w.renderer.shadowMap.needsUpdate=update
    }
  }
}
