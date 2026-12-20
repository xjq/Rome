import * as T from 'three'
import {xrSessionInit} from './quest'

const SNAP=Math.PI/6
const DEAD=.18

function stick(pad) {
  if(!pad)return {x:0,y:0}
  const x=pad.axes.length>2?pad.axes[2]:pad.axes[0]||0
  const y=pad.axes.length>3?pad.axes[3]:pad.axes[1]||0
  return {x:Math.abs(x)<DEAD?0:x,y:Math.abs(y)<DEAD?0:y}
}

function pressed(pad,i) {
  return !!pad?.buttons[i]?.pressed
}

function rayHit(world,origin,direction) {
  const point=origin.clone()
  const step=direction.clone().normalize().multiplyScalar(.55)
  for(let i=0;i<90;i++){
    point.add(step)
    const grade=world.floor(point.x,point.z)
    if(point.y<=grade+.04){
      point.y=grade
      return point
    }
    if(point.y>world.floor(origin.x,origin.z)+80)break
  }
  return null
}

export class XRVisit {
  constructor(world,nav,actions) {
    this.world=world
    this.nav=nav
    this.actions=actions
    this.snapReady=true
    this.held={a:false,b:false,x:false,y:false,stick:false}
    this.pending=null
    this.trigger=false
    this.marker=new T.Mesh(
      new T.RingGeometry(.28,.42,28),
      new T.MeshBasicMaterial({color:0xffe1a0,transparent:true,opacity:.9,side:T.DoubleSide})
    )
    this.marker.rotation.x=-Math.PI/2
    this.marker.visible=false
    world.scene.add(this.marker)
    this.rays=[0,1].map(i=>{
      const controller=world.renderer.xr.getController(i)
      const line=new T.Line(
        new T.BufferGeometry().setFromPoints([new T.Vector3(),new T.Vector3(0,0,-1)]),
        new T.LineBasicMaterial({color:0xffe1a0})
      )
      line.scale.z=6
      line.visible=false
      controller.add(line)
      world.rig.add(controller)
      return {controller,line}
    })
    world.renderer.xr.addEventListener('sessionstart',()=>this.start())
    world.renderer.xr.addEventListener('sessionend',()=>this.stop())
  }
  get presenting() {
    return this.world.renderer.xr.isPresenting
  }
  async bindButton(button) {
    if(!button)return
    if(!window.isSecureContext){
      button.hidden=false
      button.textContent='VR 需要 HTTPS'
      button.onclick=()=>{location.href=location.href.replace(/^http:/,'https:')}
      return
    }
    if(!navigator.xr){
      button.hidden=true
      return
    }
    let supported=false
    try { supported=await navigator.xr.isSessionSupported('immersive-vr') }
    catch { supported=false }
    button.hidden=!supported
    if(!supported)return
    button.textContent='进入 VR'
    button.onclick=async()=>{
      const session=this.world.renderer.xr.getSession()
      if(session){await session.end();return}
      try {
        const next=await navigator.xr.requestSession('immersive-vr',xrSessionInit())
        await this.world.renderer.xr.setSession(next)
      } catch(err) {
        console.warn(err)
        button.textContent='无法进入 VR'
      }
    }
  }
  start() {
    this.world.enterXR()
    this.nav.grounded=true
    document.documentElement.classList.add('xr')
    const button=document.querySelector('#vr')
    if(button)button.textContent='退出 VR'
    this.actions.redraw()
  }
  stop() {
    this.world.leaveXR()
    this.marker.visible=false
    this.pending=null
    this.trigger=false
    document.documentElement.classList.remove('xr')
    const button=document.querySelector('#vr')
    if(button)button.textContent='进入 VR'
    this.actions.redraw()
  }
  pulse(name,down,fn) {
    if(down&&!this.held[name])fn()
    this.held[name]=down
  }
  update(dt) {
    if(!this.presenting)return
    const session=this.world.renderer.xr.getSession()
    const rig=this.world.rig
    const yaw=new T.Euler().setFromQuaternion(this.world.camera.getWorldQuaternion(new T.Quaternion()),'YXZ').y
    let moveX=0,moveZ=0,fly=0,turn=0,trigger=false,hit=null
    for(const source of session?.inputSources||[]){
      const pad=source.gamepad
      const axes=stick(pad)
      if(source.handedness==='left'){
        moveX+=axes.x
        moveZ+=axes.y
        if(pressed(pad,1))fly+=-axes.y
        this.pulse('x',pressed(pad,4),()=>this.actions.era())
        this.pulse('y',pressed(pad,5),()=>this.actions.streets())
        this.pulse('stick',pressed(pad,3),()=>this.actions.reset())
      }
      if(source.handedness==='right'){
        turn+=axes.x
        if(pressed(pad,1))fly+=-axes.y
        this.pulse('a',pressed(pad,4),()=>this.actions.next())
        this.pulse('b',pressed(pad,5),()=>this.actions.prev())
        trigger=pressed(pad,0)
        this.rays[1].line.visible=trigger
        if(trigger){
          const origin=new T.Vector3()
          const direction=new T.Vector3(0,0,-1)
          this.rays[1].controller.getWorldPosition(origin)
          direction.applyQuaternion(this.rays[1].controller.getWorldQuaternion(new T.Quaternion()))
          hit=rayHit(this.world,origin,direction)
        }
      }
    }
    if(hit){
      this.pending=hit
      this.marker.position.copy(hit).setY(hit.y+.03)
      this.marker.visible=true
    } else if(!trigger) {
      this.marker.visible=false
    }
    if(this.trigger&&!trigger&&this.pending){
      rig.position.x=this.pending.x
      rig.position.z=this.pending.z
      this.nav.grounded=true
      this.pending=null
      this.marker.visible=false
    }
    this.trigger=trigger
    if(Math.abs(turn)>.7){
      if(this.snapReady){
        rig.rotation.y-=Math.sign(turn)*SNAP
        this.snapReady=false
      }
    } else this.snapReady=true
    const speed=(this.nav.grounded?2.35:7.4)*dt
    if(moveX||moveZ||fly){
      if(fly)this.nav.grounded=false
      rig.position.x+=Math.sin(yaw)*-moveZ*speed+Math.cos(yaw)*moveX*speed
      rig.position.z+=Math.cos(yaw)*-moveZ*speed-Math.sin(yaw)*moveX*speed
      rig.position.y+=fly*speed
    }
    const grade=this.world.floor(rig.position.x,rig.position.z)
    rig.position.y=this.nav.grounded?grade:T.MathUtils.clamp(rig.position.y,grade,2800)
    this.actions.redraw()
  }
}
