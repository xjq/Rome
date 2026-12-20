import plan from '../data/forum.json' with {type:'json'}

// Inverse of the local-to-world transform in roman_forum.plan, in metres.
const angle=-plan.angleDegrees*Math.PI/180,c=Math.cos(angle),s=Math.sin(angle)
const temples=Object.values(plan.temples).map(({center,yaw,width,depth,podium})=>({
  center,w:width/2,d:depth/2,podium,cos:Math.cos(yaw),sin:Math.sin(yaw),steps:Math.round(podium/plan.riser)
}))
function templeFloor(u,v){
  for(const {center:[a,b,h],w,d,podium,cos,sin,steps} of temples){
    const x=Math.abs((u-a)*cos+(v-b)*sin)
    if(x>w)continue
    const y=(v-b)*cos-(u-a)*sin
    if(Math.abs(y)<=d)return h+podium
    if(x<=w*.742 && y< -d && y> -d-steps*plan.tread){
      const step=steps-Math.floor((-d-y)/plan.tread)
      return h+podium*step/steps
    }
  }
}
export function forumFloor(east,north,era='restored'){
  const u=east*c-north*s, v=east*s+north*c
  if(u< -123 || u>305 || v< -92 || v>81)return
  if(Math.abs(u+8.173)<50.5 && v> -76.3 && v< -25.58)
    return Math.min(1.02,.204*Math.ceil((-25.58-v)/.356))
  const dx=u-55,dy=v-49.9
  const x=dx*Math.cos(.108)-dy*Math.sin(.108),y=dy*Math.cos(.108)+dx*Math.sin(.108)
  if(Math.abs(x)<48 && y>=-22.6 && y<=21)return Math.min(.858,Math.ceil((y+22.61)/.356)*.1712)
  if(Math.abs(v+44.593)<23.1 && u>=119.61 && u<=202.8)return 5.32
  if(Math.abs(v+44.593)<2.86 && u>111 && u<119.61)return .066+.218*Math.ceil((u-111)/.361)
  if(Math.abs(u+50.732)<5.3 && Math.abs(v-4.374)<15.8)
    return Math.max(.26,Math.min(2.703,.24+.223*Math.ceil((15.761-Math.abs(v-4.374))/.342)))
  if(Math.abs(u-54.143)<5.25 && Math.abs(v-1.263)<17)
    return Math.max(.26,Math.min(2.703,.24+.223*Math.ceil((17.025-Math.abs(v-1.263))/.342)))
  const podium=templeFloor(u,v)
  if(podium!==undefined)return podium
  if(Math.hypot(u-112.519,v+26.111)<7.943)return 3.942
  if(era==='restored' && Math.abs(v+26.111)<1.87 && u>99.36 && u<104.6)
    return 3.94-.22*Math.max(0,Math.floor((104.65-u)/.31))
  // Raised portico on the south side of the ascending Via Sacra.
  const along=(u-164.14)*Math.cos(.036)+(v+9.84)*Math.sin(.036)
  const front=(v+9.84)*Math.cos(.036)-(u-164.14)*Math.sin(.036)-7.263
  if(Math.abs(along)<35.86 && front> -14.526 && front<5.6){
    const street=.269+5*Math.max(0,Math.min(1,(u-111)/98))
    return Math.max(street,4.215-.197*Math.max(0,Math.floor(front/.35)))
  }
  if(u>106 && u<210 && v>=4 && v<19)return .269+5*Math.max(0,Math.min(1,(u-111)/98))
  if(u> -55 && u<57 && v>=-21 && v<28)return .25
}
