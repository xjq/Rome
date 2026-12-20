import {Group,LOD} from 'three'

// The bell and abacus remain present at every distance. The undercut foliage
// and the brackets share two GPU batches that disappear beyond the precinct.
export function limitCarvings(root) {
  const details=new Group()
  for(const o of [...root.children])
    if(o.isInstancedMesh && /^Pantheon\.?Relief/.test(o.name))details.add(o)
  if(!details.children.length)return
  const lod=new LOD()
  lod.name='Pantheon ornament'
  lod.addLevel(details,0)
  lod.addLevel(new Group(),159,.12)
  root.add(lod)
}

// Shared by linked stone profiles and the continuous rotunda surfaces.
// The actual aperture casts the solar disc via the sun's ordinary shadow map.
export function templeMaterial(mat,center,grain){
  mat.normalScale.setScalar(mat.name==='p_statuary'?.11:mat.metalness>.3?.174:.361)
  mat.normalScale.y*=-1
  mat.envMapIntensity=mat.roughness<.51?.42:.79
  mat.customProgramCacheKey=()=> 'rotunda-light-v1'
  mat.onBeforeCompile=shader=>{
    shader.uniforms.templeCenter={value:center}
    shader.uniforms.templeWear={value:grain}
    const header='varying vec3 localTemple; uniform vec3 templeCenter;\n'
    shader.vertexShader=header+shader.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      vec4 stone=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        stone=instanceMatrix*stone;
      #endif
      localTemple=(modelMatrix*stone).xyz-templeCenter-vec3(0.,1.14,0.);
    `)
    shader.fragmentShader=header+'uniform sampler2D templeWear;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      vec3 pT=localTemple;
      float rT=length(pT.xz);
      float hall=(1.-smoothstep(25.65,27.9,rT))*(1.-smoothstep(21.73,22.9,length(vec3(pT.x,max(0.,pT.y-21.65),pT.z))));
      vec2 cut=(pT.xz+.741*pT.y*vec2(.61,.99));
      float stain=smoothstep(.021,.264,texture2D(templeWear,cut*.034).g);
      diffuseColor.rgb*=mix(.72+.41*stain,.91+.123*stain,hall);
    `).replace('#include <roughnessmap_fragment>',`
      #include <roughnessmap_fragment>
      #ifdef USE_ROUGHNESSMAP
        roughnessFactor=.49+.43*texture2D(roughnessMap,vRoughnessMapUv).g-.28*metalness;
      #endif
    `).replace('#include <aomap_fragment>',`
      #include <aomap_fragment>
      // Approximate diffuse skylight from a circular opening. Reduce environment
      // reflection under the vault and fall off into the sides of the recesses.
      vec3 nT=inverseTransformDirection(normal,viewMatrix);
      vec3 ray=vec3(0.,43.3,0.)-pT;
      float ceiling=smoothstep(12.,33.,pT.y);
      float skySide=clamp(.25+.75*dot(nT,normalize(ray)),0.,1.);
      float reach=1.-smoothstep(1.,24.,length(ray));
      float bounce=(.24+.52*skySide+.19*ceiling+.25*reach)*(1.-.52*smoothstep(19.,25.,rT));
      reflectedLight.indirectDiffuse*=mix(vec3(1.),vec3(1.03,.968,.89)*bounce,hall);
      reflectedLight.indirectSpecular*=1.-(.83-.69*metalness)*hall;
      reflectedLight.indirectDiffuse+=diffuseColor.rgb*hall*vec3(1.,.853,.69)*
        (.127*ceiling+.14*skySide+.74*reach*(.41+skySide));
      // Reflection of the bright sky through the oculus on polished opus sectile.
      vec3 mirror=reflect(-inverseTransformDirection(normalize(vViewPosition),viewMatrix),nT);
      float miss=length(pT.xz+mirror.xz*ray.y/max(mirror.y,.001));
      reflectedLight.indirectSpecular+=hall*step(.01,mirror.y)*(1.-smoothstep(2.68,7.6,miss))*
        (1.-smoothstep(.27,.56,roughnessFactor))*vec3(.194,.211,.244);
    `)
  }
}
