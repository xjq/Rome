import * as T from 'three'

// Reassemble linked Blender parts as one GPU batch per geometry. No baked camera planes.
export function batchParts(root,proxies) {
  const groups = new Map()
  root.updateMatrixWorld(true)
  root.traverse(o=>{
    if(!o.isMesh)return
    const key=o.geometry.uuid + o.material.uuid
    if(!groups.has(key))groups.set(key,[])
    groups.get(key).push(o)
  })
  for (const parts of groups.values()) {
    const first=parts[0]
    if(parts.length<2)continue
    const pose=first.name.match(/Effigy(\d)/)?.[1]
    const proxy=pose && first.material.name==='f_parian' && proxies?.children.find(o=>o.name.includes('Distant'+pose)&&o.material.name==='f_parian')
    if(proxy) {
      // LOD selection is per arch. Keep the plinths and small attachments instanced.
      for(const p of parts){
        const lod=new T.LOD()
        lod.applyMatrix4(p.matrixWorld)
        for(const [geo,r] of [[first.geometry,0],[proxy.geometry,44]]){
          const cast=new T.Mesh(geo,first.material)
          cast.castShadow=cast.receiveShadow=true
          lod.addLevel(cast,r,.12)
        }
        root.add(lod)
        p.removeFromParent()
      }
      continue
    }
    const mesh=new T.InstancedMesh(first.geometry,first.material,parts.length)
    mesh.name=first.name
    mesh.castShadow=mesh.receiveShadow=true
    parts.forEach((p,i)=>{
      mesh.setMatrixAt(i,p.matrixWorld)
      const v=.88+.14*Math.abs(Math.sin(i*91.4))
      mesh.setColorAt(i,new T.Color(v,v,v))
      p.removeFromParent()
    })
    root.add(mesh)
  }
}

// Patina in world space, independent of repeated stone UVs. Local lamp pools under the deck.
const header=`
varying vec3 stonePosition;
uniform sampler2D grain;
uniform float exposed;
`
const vertex=`
#include <project_vertex>
vec4 stoneLocal = vec4(transformed,1.);
#ifdef USE_INSTANCING
  stoneLocal=instanceMatrix*stoneLocal;
#endif
stonePosition=(modelMatrix*stoneLocal).xyz;
`
const colour=`
#include <map_fragment>
vec2 surfaceUV=stonePosition.xz+vec2(.54,.78)*stonePosition.y;
vec3 granules=texture2D(grain,surfaceUV*.246).rgb;
float rain=texture2D(grain,surfaceUV*.056).g;
float dirt=clamp(.34+granules.g*1.54+rain*.84,.41,1.22);
diffuseColor.rgb*=mix(vec3(1.),vec3(dirt)*vec3(.995,.981,.97),.34+exposed*.6);
`
// Local East/North in the tilted arena. Keep the light sources inside the central passage.
const pools=`
float depth=(1.-smoothstep(22.65,23.48,stonePosition.y))*(1.-exposed);
if(depth>.001){
  vec2 point=mat2(.9396926,-.3420201,-.3420201,-.9396926)*stonePosition.xz;
  float d=dot(point/vec2(39.,23.),point/vec2(39.,23.));
  if(d<1.){
    vec3 n=inverseTransformDirection(normal,viewMatrix);
    vec3 norm=vec3(dot(n,vec3(.9396926,0.,-.3420201)),dot(n,vec3(-.3420201,0.,-.9396926)),n.y);
    float intensity=.098;
    for(int i=0;i<5;i++){
      vec3 ray=vec3(-19.06+float(i)*10.-point.x,sign(point.y)*1.79-point.y,20.47-stonePosition.y);
      float dist=dot(ray,ray);
      intensity+=(.45+max(dot(norm,normalize(ray)),0.))*5.6/(.23+dist);
      ray=vec3(-25.91+float(i)*10.-point.x,sign(point.y)*4.79-point.y,20.6-stonePosition.y);
      intensity+=(.41+max(dot(norm,normalize(ray)),0.))*5.1/(.22+dot(ray,ray));
    }
    vec3 warm=intensity*diffuseColor.rgb*vec3(1.,.475,.161);
    outgoingLight=mix(outgoingLight,outgoingLight*.06+warm+totalEmissiveRadiance,depth);
  }
}
`
export function finishStone(mat,grain,exposed) {
  if(mat.name==='f_flame'){
    mat.emissive.setRGB(1,.27,.04)
    mat.emissiveIntensity=7
  }
  mat.onBeforeCompile=shader=>{
    shader.uniforms.grain={value:grain}
    shader.uniforms.exposed=exposed
    shader.vertexShader='varying vec3 stonePosition;\n'+shader.vertexShader.replace('#include <project_vertex>',vertex)
    shader.fragmentShader=header+shader.fragmentShader.replace('#include <map_fragment>',colour)
      .replace('#include <opaque_fragment>',pools+'\n#include <opaque_fragment>')
    if(mat.roughnessMap && !mat.metalness)shader.fragmentShader=shader.fragmentShader.replace(
      '#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=.48+.52*roughnessFactor;')
    if(isStone)shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      diffuseColor.rgb=mix(diffuseColor.rgb,diffuse*vec3(.65,.569,.521),.44);
      float holes=texture2D(grain,(stonePosition.xz+vec2(.35,.87)*stonePosition.y)*.91).r;
      diffuseColor.rgb*=mix(.84-.44*exposed,1.03,smoothstep(.04,.19,holes));`)
  }
  const isStone=['f_crema','f_lapis','f_alba','f_weather'].includes(mat.name)
  mat.customProgramCacheKey=()=> 'flavian-'+isStone+'-'+!!mat.metalness
}
