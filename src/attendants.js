import * as T from 'three'

// Local axes after glTF conversion are Y up and Z forward. One animation vector
// per instance keeps the eyes, jewellery, hands and carried objects in step.
const posing=`
attribute vec4 gesture;
vec3 turnHead(vec3 v) {
  float yaw=gesture.x, pitch=gesture.y;
  v.yz=mat2(cos(pitch),sin(pitch),-sin(pitch),cos(pitch))*v.yz;
  v.xz=mat2(cos(yaw),-sin(yaw),sin(yaw),cos(yaw))*v.xz;
  return v;
}
`
const position=`
#include <begin_vertex>
vec3 neck=vec3(0.,1.484,.024);
float face=smoothstep(1.448,1.538,position.y);
transformed=mix(transformed,neck+turnHead(position-neck),face);
float aboveBelt=smoothstep(.97,1.32,position.y);
transformed.y+=gesture.z*aboveBelt;
transformed.z+=gesture.w*smoothstep(.66,1.03,position.y)
                *(.32+.68*smoothstep(.025,.173,position.z)*(1.-smoothstep(1.416,1.482,position.y)));
`
function animatedMaterial(base){
  const mat=base.clone()
  mat.customProgramCacheKey=()=> 'bath-gesture-'+base.customProgramCacheKey()
  mat.onBeforeCompile=(shader,renderer)=>{
    base.onBeforeCompile(shader,renderer)
    shader.vertexShader=posing+shader.vertexShader.replace('#include <begin_vertex>',position)
      .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
      objectNormal=mix(objectNormal,turnHead(objectNormal),smoothstep(1.448,1.538,position.y));`)
  }
  return mat
}

export function bathStaff(scene){
  const materials=new Map(), actors=new Map(),matrix=new T.Matrix4()
  scene.traverse(mesh=>{
    if(!mesh.isInstancedMesh||!mesh.name.includes('Attendant'))return
    const base=mesh.material
    if(!materials.has(base))materials.set(base,animatedMaterial(base))
    mesh.material=materials.get(base)
    const action=new T.InstancedBufferAttribute(new Float32Array(4*mesh.count),4)
    action.setUsage(T.DynamicDrawUsage)
    mesh.geometry.setAttribute('gesture',action)
    for(let i=0;i<mesh.count;i++){
      mesh.getMatrixAt(i,matrix)
      const key=matrix.elements.join()
      if(!actors.has(key)){
        const pos=new T.Vector3().setFromMatrixPosition(matrix)
        const forward=new T.Vector3().setFromMatrixColumn(matrix,2).normalize()
        actors.set(key,{pos,forward,phase:pos.x*.719+pos.z*1.31,parts:[],active:false})
      }
      actors.get(key).parts.push({action,i})
    }
  })
  return (eye,time)=>{
    for(const actor of actors.values()){
      const {pos,forward,phase,parts}=actor
      const x=eye.x-pos.x,z=eye.z-pos.z,range=Math.hypot(x,z)
      const near=(1-T.MathUtils.smoothstep(range,5,10))*(1-T.MathUtils.smoothstep(Math.abs(eye.y-pos.y-1.5),2,4))
      if(!near&&!actor.active)continue
      actor.active=near>0
      const angle=Math.atan2(x*forward.z-z*forward.x,x*forward.x+z*forward.z)
      // A visitor approaching from the front gets a small nod and an offer.
      const greet=near*(1-T.MathUtils.smoothstep(Math.abs(angle),.36,1.32))*(1-T.MathUtils.smoothstep(range,2,4.2))
      const breath=Math.sin(time*1.69+phase)
      const nod=Math.pow(.5+.5*Math.sin(time*.948+phase),14)
      const yaw=.038*near*Math.sin(time*.714+phase)+angle*.34*greet
      const pitch=near*(.022*breath+.077*greet*nod)
      const reach=greet*(.038+.017*nod)
      for(const {action,i} of parts){
        action.setXYZW(i,yaw,pitch,.004*near*breath,reach)
        action.needsUpdate=true
      }
    }
  }
}
