import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,existsSync,statSync} from 'node:fs'
import {resolve} from 'node:path'

const read=f=>JSON.parse(readFileSync(f,'utf8'))
const sites=read('public/sites.json')
const catalog=read('data/sites.json')
const styles=read('public/materials.json')
const lots=read('public/models/instances.json')
const house=k=>k<4||k>=10
function modelFile(id) {
  const buf=readFileSync('public/models/'+id+'.glb')
  return JSON.parse(buf.subarray(20,20+buf.readUInt32LE(12)))
}
test('Colosseum gallery, depths and Flavian surface channels',()=>{
  const s=sites.find(s=>s.id==='colosseum')
  assert.equal(Object.keys(s.shots).length,8)
  for(const {pose,fov,name} of Object.values(s.shots)){
    assert.ok(name.length && fov>=20 && fov<=90)
    assert.equal(pose.length,6)
    assert.ok(pose.every(Number.isFinite))
    assert.ok(Math.hypot(...pose.slice(0,3).map((v,i)=>v-pose[i+3]))>.5)
  }
  for(const key of ['hypogeum','winch'])assert.ok(s.shots[key].pose[2]<-3)
  for(const key of Object.keys(read('public/maps/flavian/sources.json'))){
    const channels=['tivoli','ivory'].includes(key)?['','_n','_r','_ao','_h']:['','_n','_r']
    for(const suffix of channels)assert.ok(statSync('public/maps/flavian/'+key+suffix+'.jpg').size>1000)
  }
})
test('the two amphitheatres share the underground plan, with period-specific upper rings and equipment',()=>{
  const restored=modelFile('colosseum-restored'),ruins=modelFile('colosseum-ruins')
  const parts=(doc,type,material)=>doc.nodes.filter(n=>n.name?.startsWith('Flavian.'+type)&&
    doc.materials[doc.meshes[n.mesh].primitives[0].material].name===material)
  const spine=doc=>parts(doc,'Spine','f_bond').map(o=>o.translation).sort()
  assert.equal(spine(restored).length,104)
  assert.deepEqual(spine(restored),spine(ruins))
  assert.equal(parts(restored,'Arcade','f_lapis').length,240)
  assert.equal(parts(ruins,'Arcade','f_lapis').length,102)
  for(const [type,mat,n] of [['Effigy','f_parian',156],['Capstan','f_oak',60],['Platform','f_oak',60],['Shield','f_patina',40]]){
    assert.equal(parts(restored,type,mat).length,n,type)
    assert.equal(parts(ruins,type,mat).length,0,type)
  }
  const lod=modelFile('statues-lod')
  const casts=parts(lod,'Distant','f_parian')
  assert.equal(casts.length,3)
  for(const o of casts)assert.ok(lod.accessors[lod.meshes[o.mesh].primitives[0].indices].count/3<10000)
  assert.ok(glb('statues-lod')>19000)
})
function glb(name) {
  const path=resolve('public/models',name+'.glb')
  const buf=readFileSync(path)
  assert.equal(buf.toString('ascii',0,4),'glTF')
  assert.equal(buf.readUInt32LE(4),2)
  assert.equal(buf.readUInt32LE(8),buf.length)
  const doc=JSON.parse(buf.subarray(20,20+buf.readUInt32LE(12)))
  for(const material of doc.materials)assert.ok(styles[material.name],name+' / '+material.name)
  assert.ok(doc.meshes.length)
  let triangles=0
  for(const mesh of doc.meshes)for(const p of mesh.primitives){
    const xyz=doc.accessors[p.attributes.POSITION]
    assert.ok(xyz.min.concat(xyz.max).every(Number.isFinite))
    assert.ok(p.attributes.TEXCOORD_0!==undefined || !styles[doc.materials[p.material].name][0])
    triangles+=doc.accessors[p.indices].count/3
  }
  return triangles
}

test('geodetic catalog and browser anchors stay in sync',()=>{
  assert.equal(new Set(sites.map(s=>s.id)).size,sites.length)
  assert.deepEqual(sites.map(({origin,...fields})=>fields),catalog)
  for(const s of sites) {
    const [x,y,z]=s.origin
    assert.ok(Math.abs(x-(s.lon-12.49223)*82990)<.01)
    assert.ok(Math.abs(y-(s.lat-41.89021)*111080)<.01)
    assert.equal(z,s.z)
    for(const k of ['view','inside','close']){
      assert.equal(s[k].length,6)
      assert.ok(s[k].every(Number.isFinite))
    }
  }
})
test('both geometry states, linked maps and browser stills exist',()=>{
  for(const [texture] of Object.values(styles))if(texture){
    if(texture.startsWith('citizens/')){
      const alpha=/^citizens\/(short|afro|bob|braid|brows)/.test(texture)
      assert.ok(statSync('public/maps/'+texture+(alpha?'.png':'.jpg')).size>1024)
      continue
    }
    for(const suffix of ['.jpg','_n.jpg'])assert.ok(existsSync('public/maps/'+texture+suffix),texture)
  }
  for(const s of sites) {
    for(const era of ['restored','ruins']){
      const name=s.id+'-'+era
      assert.ok(glb(name)>40,name)
      assert.ok(statSync('public/preview/'+name+'.webp').size>1000)
    }
    assert.notDeepEqual(readFileSync('public/models/'+s.id+'-restored.glb'),readFileSync('public/models/'+s.id+'-ruins.glb'))
  }
})
test('urban placement data references valid near and far meshes',()=>{
  for(const name of ['terrain','civic-restored','civic-ruins'])glb(name)
  const keys=new Set()
  for(const row of lots){
    assert.equal(row.length,8)
    assert.ok(row.every(Number.isFinite))
    assert.ok(row.slice(5).every(v=>v>0))
    const k=row[0]
    for(const state of house(k)?['restored','ruins']:['shared']){
      keys.add('type-'+k+'-'+state)
      keys.add('type-'+k+'-far-'+state)
      if(k>=6&&k<10)keys.add('type-'+k+'-alt-shared')
    }
  }
  keys.forEach(glb)
  assert.equal(read('public/models/height.json').length,513)
})
test('street blocks, foundations and streamed paving share the city coordinate system',()=>{
  const q=read('data/quarters.json')
  const homes=lots.filter(([k,x,y])=>house(k)&&Math.hypot(x,y)<5000)
  assert.equal(homes.length,q.lots.length)
  assert.ok(homes.length>30000&&q.blocks.length>4000&&q.courts.length>1500)
  assert.ok(new Set(homes.map(([k])=>k)).size>=20)
  assert.ok(homes.filter(([,x,y])=>Math.hypot(x,y)<400).length>900)
  const grid=read('public/models/height.json')
  for(const [i,[k,x,y,z,a,w,d,h]] of homes.entries()){
    const expected=q.lots[i]
    assert.equal(k,expected[0])
    assert.ok([x,y,a,w,d,h].every((v,j)=>Math.abs(v-expected[j+1])<.006))
    const u=(x+7*d*Math.sin(a))/16+256,v=(y-7*d*Math.cos(a))/16+256
    const col=Math.floor(u),row=Math.floor(v),s=u-col,t=v-row
    const grade=(1-Math.max(s,t))*grid[row][col]+Math.max(0,s-t)*grid[row][col+1]+
      Math.max(0,t-s)*grid[row+1][col]+Math.min(s,t)*grid[row+1][col+1]
    assert.ok(Math.abs(grade+.009-z)<.02,'doorway at '+x+', '+y)
  }
  const tiles=read('public/models/pavements.json')
  const ids=new Set(tiles.map(([id])=>id))
  assert.equal(ids.size,tiles.length)
  for(const [id,x,y,w] of tiles){
    assert.equal(id,'pavement_'+x/w+'_'+y/w)
    assert.ok(glb(id)>0)
  }
  for(const [,[first]] of q.blocks){
    const [x,y]=first
    assert.ok(ids.has('pavement_'+Math.round(x/576)+'_'+Math.round(y/576)))
  }
  for(const [id,names] of [['terrain',['via','vicus']],['pavement_0_0',['walk','crepido','gutter','drain']]]){
    const materials=modelFile(id).materials.map(m=>m.name)
    for(const key of names)assert.ok(materials.includes(key),id+' / '+key)
  }
})
test('street photography covers both eras from six pedestrian and three high viewpoints',()=>{
  const {shots}=read('data/streets.json')
  assert.equal(Object.keys(shots).length,9)
  assert.equal(Object.values(shots).filter(s=>s.ground).length,6)
  for(const [key,{pose,fov}] of Object.entries(shots)){
    assert.ok(pose.length===6&&pose.every(Number.isFinite)&&fov>=20&&fov<=90)
    for(const era of ['restored','ruins'])
      assert.ok(statSync('public/preview/street-'+key+'-'+era+'.webp').size>1000)
  }
})
test('street drains meet the road surface',()=>{
  // Test actual exported coordinates, including the Z-up to Y-up conversion.
  const id='pavement_0_0'
  const buf=readFileSync('public/models/'+id+'.glb')
  const doc=modelFile(id)
  const grid=read('public/models/height.json')
  const binary=28+buf.readUInt32LE(12)
  const gutter=doc.meshes.flatMap(m=>m.primitives).find(p=>doc.materials[p.material].name==='gutter')
  const attr=doc.accessors[gutter.attributes.POSITION]
  const view=doc.bufferViews[attr.bufferView]
  const offset=binary+(view.byteOffset??0)+(attr.byteOffset??0)
  assert.equal(attr.componentType,5126)
  let buried=0,lip=0
  for(let i=0;i<attr.count;i++){
    const p=offset+i*(view.byteStride??12)
    const u=buf.readFloatLE(p)/16+256,v=-buf.readFloatLE(p+8)/16+256
    const x=Math.floor(u),y=Math.floor(v),a=u-x,b=v-y
    const grade=(1-Math.max(a,b))*grid[y][x]+Math.max(0,a-b)*grid[y][x+1]+
      Math.max(0,b-a)*grid[y+1][x]+Math.min(a,b)*grid[y+1][x+1]
    const h=buf.readFloatLE(p+4)-grade
    if(h<-.02)buried++
    if(h>.03)lip++
    assert.ok(Math.abs(h)<.06)
  }
  assert.ok(buried>attr.count*.08&&lip>attr.count*.2)
})
test('market stalls include a mix of ripe and green pears with leaves',()=>{
  const keys=modelFile('civic-restored').materials.map(m=>m.name)
  for(const name of ['pear','pear_ripe','pear_green','pear_russet','fruit_leaf'])assert.ok(keys.includes(name),name)
})
test('near residents use fitted UV meshes, hair and woven clothing in eight variations',()=>{
  const people=read('data/residents/index.json')
  assert.equal(people.length,8)
  for(const [i,{skin,hair}] of people.entries()){
    const name='type-'+(6+i%4)+'-'+(i>=4?'alt-':'')+'shared'
    const doc=modelFile(name)
    const keys=doc.materials.map(m=>m.name)
    for(const key of ['face_'+skin,'face_'+hair,'face_eyes','face_brows','hide','buckle'])
      assert.ok(keys.includes(key),name+' / '+key)
    assert.ok(keys.filter(k=>k.startsWith('robe_')).length>=2)
    assert.ok(glb(name)>20000)
    assert.ok(glb('type-'+(6+i%4)+'-far-shared')<2000)
  }
  assert.ok(!modelFile('civic-restored').materials.some(m=>m.name==='skin'))
  const shops=lots.filter(([k,x,y])=>k>=6&&k<10&&Math.hypot(x-350,y+60)<15)
  assert.ok(shops.length>=11)
})
test('upper floors have recessed windows, sloping roofs have individual cover tiles',()=>{
  for(const k of new Set(lots.filter(([k])=>house(k)).map(([k])=>k))){
    const names=modelFile('type-'+k+'-restored').materials.map(m=>m.name)
    if(![13,22].includes(k)){
      for(const key of ['soffit','sash','veil'])assert.ok(names.includes(key),'house '+k+' / '+key)
    }
    if(![13,17,24].includes(k))assert.ok(names.some(n=>n.startsWith('cap_')))
  }
})
test('mapped remains are attributed, partitioned and do not replace trees',()=>{
  const collection=read('public/survey.geojson')
  assert.match(collection.attribution,/OpenStreetMap/)
  assert.equal(new Set(collection.features.map(f=>f.properties.way)).size,collection.features.length)
  for(const zone of ['rome','villa','ostia']){
    assert.ok(collection.features.some(f=>f.properties.region===zone))
    assert.ok(glb('survey-'+zone)>0)
  }
  for(const i of read('public/models/excluded.json'))assert.ok(house(lots[i][0]))
})
