import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {forumFloor} from '../src/forum.js'
import plan from '../data/forum.json' with {type:'json'}

const read=f=>JSON.parse(readFileSync(f))
const site=read('public/sites.json').find(s=>s.id==='forum')
const a=plan.angleDegrees*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
const local=(x,y)=>[x*c+y*s,y*c-x*s]
const level=(u,v)=>forumFloor(u*c-v*s,u*s+v*c)
test('Forum has eleven distinct views and clear headroom in the galleries and courtyard',()=>{
  const poses=[site.view,site.close,site.inside,...Object.values(site.shots).map(v=>v.pose)]
  assert.equal(new Set(poses.map(p=>p.slice(0,3).join())).size,11)
  for(const p of poses)assert.ok(p.length===6 && p.every(Number.isFinite))
  for(const p of poses.slice(1)){
    const h=forumFloor(...p.slice(0,2))
    if(h!==undefined)assert.ok(Math.abs(p[2]-h-1.85)<.08,JSON.stringify(p))
  }
  assert.equal(level(0,0),.25)
  assert.equal(level(-50,4),2.703)
  assert.equal(level(22,-32),1.02)
  assert.equal(level(132,-44.5),5.32)
  const approach=Array.from({length:25},(_,i)=>level(111.15+i*.36,-44.59))
  for(let i=1;i<approach.length;i++)assert.ok(approach[i]>approach[i-1] && approach[i]-approach[i-1]<.23)
  for(const {center:[u,v,h],podium,depth,yaw} of Object.values(plan.temples)){
    assert.equal(level(u,v),h+podium)
    const r=depth/2+plan.tread*1.5
    assert.ok(Math.abs(level(u+r*Math.sin(yaw),v-r*Math.cos(yaw))-(h+podium-podium/Math.round(podium/plan.riser)))<.001)
  }
})
test('Forum promenade has groups both on the square and in the raised Atrium Vestae',()=>{
  const [ox,oy,oz]=site.origin
  const people=read('public/models/instances.json').filter(([k])=>k>=6&&k<=9)
    .map(([,x,y,z])=>[...local(x-ox,y-oy),z-oz])
  assert.ok(people.filter(([u,v])=>Math.abs(u)<48&&Math.abs(v)<17).length>=40)
  assert.ok(people.filter(([u,v,h])=>u>132&&u<191&&Math.abs(v+44.6)<8&&Math.abs(h-5.31)<.03).length>=6)
})
for(const era of ['restored','ruins']){
  test('Forum '+era+' has state-specific basilica bays, fluted columns and shared sculpture meshes',()=>{
    const file=readFileSync('public/models/forum-'+era+'.glb')
    const {nodes}=JSON.parse(file.subarray(20,20+file.readUInt32LE(12)))
    const parts=name=>nodes.filter(n=>n.name?.startsWith('Forum.'+name))
    const restored=era==='restored'
    for(const tier of [0,1]){
      for(const [side,n] of [['North',16],['South',36]]){
        const bays=parts('Bay'+side+tier+'.fr_lime')
        assert.equal(bays.length,restored?n:0)
        if(restored)assert.equal(new Set(bays.map(x=>x.mesh)).size,1)
      }
    }
    const shafts=parts('Flutedmarble.').map(({translation:[x,,z]})=>local(x,-z))
    const castor=shafts.filter(([u,v])=>u>50&&u<90&&v< -29)
    assert.equal(castor.length,restored?28:3)
    assert.equal(parts('ionp_grey.marble').length,restored?20:8)
    assert.ok(parts('EffigyForum2p_statuary.marble').length>=(restored?22:6))
  })
}
