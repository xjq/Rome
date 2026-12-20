import * as T from 'three'
import {vector} from './world'

export class Navigation {
  constructor(world,dirty) {
    this.world=world
    this.camera=world.camera
    this.dirty=dirty
    this.keys=new Set()
    this.pointers=new Map()
    this.stick={x:0,y:0}
    this.bind(world.renderer.domElement)
  }
  compose(site,view='view') {
    const shot=site.shots?.[view]
    const p=shot?.pose??site[view]
    const center=vector(site.origin)
    const target=vector(p.slice(3)).add(center)
    const position=vector(p).add(center)
    if (view==='view') {
      const expand=T.MathUtils.clamp(1.48/this.camera.aspect,1,2.5)
      position.sub(target).multiplyScalar(expand).add(target)
    }
    const grounded=shot?.ground??(['forum','baths'].includes(site.id) && view!=='view')
    let fov=shot?.fov??site.lenses?.[view]??46
    if(site.id==='baths'&&view==='service'&&this.camera.aspect<1.5){
      // Keep the two faces in frame in the narrow viewer and on phones.
      const half=T.MathUtils.degToRad(fov*.5)
      fov=Math.min(90,T.MathUtils.radToDeg(2*Math.atan(Math.tan(half)*1.5/this.camera.aspect)))
    }
    return {position,target,fov,grounded,aperture:shot?.aperture??0}
  }
  frame({position,target,fov,grounded,aperture}) {
    this.grounded=this.world.presenting?true:grounded
    this.world.lens.aperture=aperture
    if(this.world.presenting){
      this.world.placeRig(position,target)
      this.dirty()
      return
    }
    this.camera.position.copy(position)
    this.camera.lookAt(target)
    this.camera.fov=fov
    this.camera.updateProjectionMatrix()
    this.world.shadows(target)
    this.dirty()
  }
  bind(canvas) {
    window.addEventListener('keydown',e=>{
      if(e.ctrlKey||e.altKey||e.metaKey||e.target.matches('input'))return
      this.keys.add(e.code)
    })
    window.addEventListener('keyup',e=>this.keys.delete(e.code))
    window.addEventListener('blur',()=>this.keys.clear())
    canvas.addEventListener('pointerdown',e=>{
      canvas.setPointerCapture(e.pointerId)
      this.pointers.set(e.pointerId,e)
    })
    canvas.addEventListener('pointermove',e=>{
      if(this.world.presenting)return
      const old=this.pointers.get(e.pointerId)
      if (!old) return
      const dx=e.clientX-old.clientX,dy=e.clientY-old.clientY
      this.pointers.set(e.pointerId,e)
      if(this.pointers.size===2){
        const p=[...this.pointers.values()].find(a=>a.pointerId!==e.pointerId)
        const distance=a=>Math.hypot(p.clientX-a.clientX,p.clientY-a.clientY)
        this.camera.translateZ((distance(old)-distance(e))*.18)
      } else if(e.buttons===2||e.shiftKey){
        this.grounded=false
        this.camera.translateX(-dx*.11)
        this.camera.position.y+=dy*.11
      } else {
        this.camera.rotation.y-=dx*.003
        this.camera.rotation.x=T.MathUtils.clamp(this.camera.rotation.x-dy*.003,-1.556,1.556)
      }
      this.dirty()
    })
    canvas.addEventListener('lostpointercapture',e=>this.pointers.delete(e.pointerId))
    canvas.addEventListener('contextmenu',e=>e.preventDefault())
    canvas.addEventListener('wheel',e=>{
      e.preventDefault()
      if(this.world.presenting)return
      this.camera.translateZ(T.MathUtils.clamp(e.deltaY,-140,140)*(e.shiftKey?.25:.065))
      this.dirty()
    },{passive:false})
    const stick=document.querySelector('#stick')
    stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);stick.onpointermove(e)}
    stick.onpointermove=e=>{
      if(!stick.hasPointerCapture(e.pointerId))return
      const rect=stick.getBoundingClientRect()
      const d=new T.Vector2(e.clientX-rect.left-rect.width/2,e.clientY-rect.top-rect.height/2).divideScalar(32).clampLength(0,1)
      this.stick=d
      stick.firstElementChild.style.transform='translate('+d.x*29+'px,'+d.y*29+'px)'
    }
    stick.onlostpointercapture=()=>{this.stick={x:0,y:0};stick.firstElementChild.style.transform=''}
    for (const b of document.querySelectorAll('[data-move]')){
      b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);this.keys.add(b.dataset.move)}
      b.onlostpointercapture=()=>this.keys.delete(b.dataset.move)
    }
  }
  update(dt) {
    if(this.world.presenting)return
    const k=s=>Number(this.keys.has(s))
    const dx=k('KeyD')-k('KeyA')+this.stick.x,dy=k('KeyE')-k('KeyQ'),dz=k('KeyS')-k('KeyW')+this.stick.y
    if(dy)this.grounded=false
    const speed=(k('ShiftLeft')||k('ShiftRight')?(this.grounded?11:93):k('Space')?1.65:this.grounded?3.4:17)*dt
    if(dx||dy||dz) {
      this.camera.translateX(speed*dx)
      this.camera.translateZ(speed*dz)
      this.camera.position.y+=speed*dy
      this.dirty()
    }
    const p=this.camera.position
    const grade=this.world.floor(p.x,p.z)
    const minEye=this.world.bathing.axes.floor(p.x,p.z,p.y)!==undefined ? .49 : 1.72
    p.y=this.grounded?grade+1.85:T.MathUtils.clamp(p.y,grade+minEye,2800)
  }
}
