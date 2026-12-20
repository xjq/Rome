import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {DoubleSide,Vector3,Raycaster,PerspectiveCamera} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {batchParts} from '../src/flavian.js'
import {limitCarvings} from '../src/rotunda.js'

const site=JSON.parse(readFileSync('public/sites.json')).find(x=>x.id==='pantheon')
test('Pantheon has eleven distinct photography positions and a centred upward camera',()=>{
  const shots=[site.view,site.close,site.inside,...Object.values(site.shots).map(s=>s.pose)]
  assert.equal(new Set(shots.map(s=>s.slice(0,3).join())).size,11)
  for(const s of shots)assert.ok(s.length===6&&s.every(Number.isFinite))
  const p=site.shots.oculus.pose
  assert.ok(Math.hypot(p[0],p[1],p[3],p[4])<.15&&p[5]>43)
})
for(const era of ['restored','ruins']){
  test('Pantheon '+era+' has aligned rear ranks, five coffer courses, clear portal and open oculus',async()=>{
    const blob=readFileSync('public/models/pantheon-'+era+'.glb')
    const doc=JSON.parse(blob.subarray(20,20+blob.readUInt32LE(12)))
    const ids=key=>doc.nodes.filter(o=>o.name?.startsWith('Pantheon.'+key))
    const shafts=ids('Monolith.')
    const columns=shafts.filter(o=>o.translation[2]<-32)
    assert.equal(shafts.length-columns.length,16) // paired smaller supports of the eight shrines
    assert.equal(columns.length,16)
    for(let row=0;row<3;row++){
      const rank=columns.filter(o=>Math.abs(o.translation[2]+46.994-row*4.603)<.01)
      const expected=row?[0,2,5,7]:[0,1,2,3,4,5,6,7]
      assert.equal(rank.length,expected.length)
      for(const i of expected)assert.ok(rank.some(o=>Math.abs(o.translation[0]-(i-3.5)*4.283)<.001))
    }
    for(let j=0;j<5;j++){
      const set=ids('Coffer'+j+'.p_chalk')
      assert.equal(set.length,28)
      assert.equal(new Set(set.map(o=>o.mesh)).size,1)
      assert.equal(new Set(set.map(o=>o.rotation.join())).size,28)
    }
    assert.equal(ids('Reed.').length,16)
    const leaf=ids('ReliefAcanthus.')
    assert.equal(leaf.length,48)
    assert.equal(new Set(leaf.map(o=>o.mesh)).size,1)
    assert.equal(ids('ReliefBracket.').length,111)
    assert.equal(ids('Candle.p_foil').length,era==='ruins'?6:0)
    assert.equal(ids('Choir.p_wood').length,era==='ruins'?17:0)
    assert.equal(doc.materials.some(m=>m.name==='p_azure'),era==='ruins')
    const {scene}=await new GLTFLoader().parseAsync(blob.buffer.slice(blob.byteOffset,blob.byteOffset+blob.length),'')
    scene.traverse(o=>{if(o.isMesh)o.material.side=DoubleSide})
    scene.updateMatrixWorld()
    const hit=(x,y,z,dy,dz,far)=>new Raycaster(new Vector3(x,y,z),new Vector3(0,dy,dz),0,far).intersectObject(scene)[0]
    for(const x of [-4.41,0,4.41])assert.equal(hit(x,2.91,0,1,0,52)?.distance,undefined)
    for(const x of [-4.5,4.5])assert.ok(hit(x,2.91,0,1,0,52)?.distance>39)
    for(const x of [-1,0,1])assert.equal(hit(x,2.87,-54,0,1,54)?.distance,undefined)
    assert.ok(hit(0,2.87,0,-1,0,3)?.distance>1.7)
    batchParts(scene)
    limitCarvings(scene)
    const lod=scene.getObjectByName('Pantheon ornament')
    assert.deepEqual(lod.levels[0].object.children.map(o=>o.count).sort((a,b)=>a-b),[48,111])
    scene.position.set(site.origin[0],site.origin[2],-site.origin[1])
    scene.updateMatrixWorld()
    const cam=new PerspectiveCamera()
    for(const distance of [40,300,60]){
      cam.position.copy(scene.position)
      cam.position.z+=distance
      cam.updateMatrixWorld()
      lod.update(cam)
      assert.equal(lod.levels[0].object.visible,distance<159)
    }
  })
}
