import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,statSync} from 'node:fs'
import {Raycaster,Vector3,DoubleSide} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {bathCoordinates} from '../src/thermae.js'
import {bathStaff} from '../src/attendants.js'
import {batchParts} from '../src/flavian.js'
import plan from '../data/thermae.json' with {type:'json'}

const site=JSON.parse(readFileSync('public/sites.json')).find(s=>s.id==='baths')
const axes=bathCoordinates(site)
const [cx,cy,cz]=plan.center
test('Thirteen bath positions align with both the site yaw and the correct walking deck',()=>{
  const poses=[site.view,site.close,site.inside,...Object.values(site.shots).map(s=>s.pose)]
  assert.equal(new Set(poses.map(p=>p.join())).size,13)
  for(const [i,[x,y,h]] of poses.entries()){
    const [a,b,z]=site.origin
    const [u,v,w]=axes.local(x+a,-b-y,z+h)
    const p=axes.position(u,v,w)
    assert.ok(p.distanceTo(new Vector3(a+x,z+h,-b-y))<1e-6)
    if(!i)continue
    const offset=p.y-axes.floor(p.x,p.z,p.y)
    assert.ok(offset>.49&&offset<1.86,'camera '+i+' is in a floor')
  }
  const p=axes.position(0,-39,-5.7)
  assert.ok(axes.floor(p.x,p.z,p.y+8)-axes.floor(p.x,p.z,p.y)>7.5)
  assert.equal(axes.floor(0,0,17),undefined)
  const terrain=JSON.parse(readFileSync('public/models/height.json'))
  const i=Math.floor(p.x/16)+256,j=Math.floor(-p.z/16)+256
  for(const row of [j,j+1])for(const col of [i,i+1])assert.ok(terrain[row][col]<site.z-7.7)
})
for(const era of ['restored','ruins']){
  test('Thermae '+era+' retains clear passages, service floors and state-specific roofs',async()=>{
    const restored=era==='restored'
    const blob=readFileSync('public/models/baths-'+era+'.glb')
    const doc=JSON.parse(blob.subarray(20,20+blob.readUInt32LE(12)))
    const parts=name=>doc.nodes.filter(n=>n.name?.startsWith('Thermae.'+name))
    assert.equal(parts('Attendant').filter(n=>n.name.includes('.face_eyes')).length,restored?10:0)
    if(!restored)assert.equal(parts('Attendant').length,0)
    assert.ok(statSync('public/models/baths-far-'+era+'.glb').size<blob.length*.14)
    const columns=parts('Shaftp_grey.').filter(({translation:[x,,z]})=>Math.abs(x-cx)<30&&Math.abs(-z-cy)<14)
    assert.equal(columns.length,restored?8:0)
    assert.equal(parts('Groin.t_gold').length,restored?3:0)
    const supports=parts('Pila.f_bond')
    assert.ok(restored?supports.length===837:supports.length>530&&supports.length<837)
    assert.equal(new Set(supports.map(n=>n.mesh)).size,1)
    assert.equal(parts('Tubulus.t_clay').length,144)
    for(const mat of ['t_glass','t_water','t_gold'])assert.equal(doc.materials.some(m=>m.name===mat),restored)
    const {scene}=await new GLTFLoader().parseAsync(blob.buffer.slice(blob.byteOffset,blob.byteOffset+blob.length),'')
    scene.traverse(o=>{if(o.isMesh)o.material.side=DoubleSide})
    scene.updateMatrixWorld()
    function first(u,v,z,du,dv,dz,far){
      const origin=new Vector3(cx+u,cz+z,-cy-v)
      const ray=new Raycaster(origin,new Vector3(du,dz,-dv).normalize(),.012,far)
      return ray.intersectObject(scene)[0]
    }
    assert.equal(first(3.028,26,1.63,0,-1,0,72)?.distance,undefined)
    assert.equal(first(37,-32.373,1.63,0,-1,0,4)?.distance,undefined)
    assert.equal(first(0,40,1,0,0,1,40)?.distance,undefined)
    const surface=first(0,40,2,0,0,-1,4)
    assert.equal(surface?.object.material.name,restored?'t_water':'f_weather')
    assert.ok(first(0,-39,-5.73,0,0,-1,3)?.distance>1.78)
    assert.ok(first(11.43,-45.638,-1.476,0,0,-1,1)?.distance>.45)
    if(restored){
      assert.equal(first(11.43,-45.638,-1.476,0,0,1,1)?.object.material.name,'t_mortar')
      const dome=first(0,-61,3,0,0,1,40)
      assert.ok(dome.distance>34&&dome.distance<38)
      const staff=scene.children.filter(o=>o.name.includes('Attendant'))
      const architecture=scene.children.filter(o=>!o.name.includes('Attendant'))
      const guests=JSON.parse(readFileSync('public/models/instances.json'))
        .filter(([type,,,z])=>type>=6&&type<10&&Math.abs(z-site.origin[2]-cz)<.05)
        .map(([,x,y,z])=>axes.local(x,-y,z))
      for(const [x,y] of guests){
        for(const sign of [-1,1])assert.ok(Math.hypot(x-3.312*sign,y+28-6.512*sign)>1.25,
          'visitor intersects a labrum in the tepidarium')
      }
      for(const role of ['Oil','Water','Linen','Comb']){
        const outfit=staff.filter(o=>o.name.includes('Attendant'+role))
        const eyes=outfit.filter(o=>o.material.name==='face_eyes')
        assert.ok(eyes.length>=2)
        assert.equal(new Set(eyes.map(o=>o.geometry)).size,1)
        // Local Y is height in metres. The street meshes omit skin normally hidden by long robes.
        const cloth=outfit.filter(o=>o.material.name.startsWith('robe_'))
        const hem=Math.min(...cloth.map(o=>o.geometry.boundingBox.min.y))
        assert.ok(hem>.52&&hem<.71,role+' should have an above-knee hem')
        const skin=outfit.find(o=>o.material.name.endsWith('_female_'+role)).geometry.attributes.position
        for(const side of [-1,1]){
          let knee=false,shoulder=false
          for(let j=0;j<skin.count;j++){
            const y=skin.getY(j),x=skin.getX(j)*side
            if(x>.04&&y>.43&&y<.52)knee=true
            if(x>.15&&y>1.36&&y<1.44)shoulder=true
          }
          assert.ok(knee&&shoulder,role+' needs both knees and shoulders for the sleeveless cut')
        }
        for(const actor of eyes){
          const {position}=actor
          const serving=new Vector3(0,1,.46).applyMatrix4(actor.matrixWorld)
          assert.ok(guests.every(([x,y])=>Math.hypot(serving.x-cx-x,-serving.z-cy-y)>.63),
            role+' needs clearance for the tray')
          const ray=new Raycaster(position.clone().add(new Vector3(0,2,0)),new Vector3(0,-1,0),0,3)
          const ground=ray.intersectObjects(architecture)[0]
          assert.ok(Math.abs(ground.distance-2)<.005,role+' must be on the walking surface')
          assert.notEqual(ground.object.material.name,'t_water')
        }
      }
      // Check that every hand, face and prop in the pair receives its actor's
      // motion even if the linked materials have a different order.
      batchParts(scene)
      const move=bathStaff(scene)
      const people=scene.children.filter(o=>o.name.includes('Attendant'))
      move(new Vector3(cx-22.16,cz+1.48,-cy+4.59),3)
      const gestures=()=>people.flatMap(o=>{
        const a=o.geometry.getAttribute('gesture')
        assert.equal(a.count,o.count)
        return Array.from({length:o.count},(_,i)=>a.getW(i)).filter(x=>x>0)
      })
      const near=gestures()
      assert.ok(near.length>20)
      assert.equal(new Set(near).size,2)
      move(new Vector3(cx-22.16,cz+1.48,-cy+4.59),5)
      assert.notDeepEqual(gestures(),near)
      move(new Vector3(cx-18,cz+1.48,-cy+4.59),5)
      assert.equal(gestures().length,0)
      move(new Vector3(cx,cz+1.48,-cy),4)
      assert.equal(gestures().length,0)
    }
  })
}
