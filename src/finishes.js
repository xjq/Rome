// Stable material variation per building. gl_InstanceID changes as the viewer moves.
const render=['chalk','sandstone','ash','cinnabar','dust']
const clay=['terra_roof','weathered','umber','imbrex','cap_fired','cap_smoke','cap_sun','cap_dust']
const wood=['chestnut','oak','olivewood','sash','shade','rust','patina']
const masonry=['russet','basement']

// Limit the additional samples to the close-up cast and market stall.
function surfaceDetail(mat,grit,kind){
  mat.customProgramCacheKey=()=> 'closeup-v1-'+kind
  mat.onBeforeCompile=shader=>{
    shader.uniforms.wearMap={value:grit}
    shader.fragmentShader='uniform sampler2D wearMap;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      ${kind==='skin'?`
        vec3 tint=texture2D(wearMap,vMapUv*3.9).rgb;
        float skinTone=smoothstep(.018,.358,tint.r);
        diffuseColor.rgb*=mix(vec3(.979,.83,.801),vec3(1.046,1.077,1.062),skinTone);
      `:kind==='linen'?`
        float dye=texture2D(wearMap,vMapUv*.39).g;
        diffuseColor.rgb*=mix(vec3(.783,.749,.736),vec3(1.159,1.152,1.132),smoothstep(.035,.289,dye));
      `:`
        vec3 mottling=texture2D(wearMap,vMapUv*.853).rgb;
        float freckles=texture2D(wearMap,vMapUv*2.7).r;
        diffuseColor.rgb*=mix(vec3(.634,.294,.075),vec3(1.11,1.081,.989),smoothstep(.039,.134,mottling.g));
        diffuseColor.rgb*=.68+.32*smoothstep(.021,.089,freckles);
      `}
    `)
    if(kind==='skin'){
      shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>',`
        #include <roughnessmap_fragment>
        roughnessFactor=clamp(roughnessFactor+.17*(skinTone-.5),.352,.66);
      `)
    }
  }
}

export function dressSurface(mat,chip,grit){
  const name=mat.name
  if(name.startsWith('pear'))return surfaceDetail(mat,grit,'fruit')
  if(name.startsWith('robe_'))return surfaceDetail(mat,grit,'linen')
  if(/^face_(young|middleage|old)/.test(name))return surfaceDetail(mat,grit,'skin')
  const finish=render.includes(name)?'lime':clay.includes(name)?'roof':wood.includes(name)?'joinery':masonry.includes(name)?'stone':null
  if(!finish)return
  mat.customProgramCacheKey=()=> 'insula-v3-'+finish
  mat.onBeforeCompile=shader=>{
    shader.uniforms.chipMap={value:chip}
    shader.uniforms.gritMap={value:grit}
    const varying='varying vec3 vLocal; varying vec3 vOffset;\n'
    shader.vertexShader=varying+shader.vertexShader.replace('#include <uv_vertex>',`
      #include <uv_vertex>
      vec3 anchor = vec3(0.);
      #ifdef USE_INSTANCING
        anchor=instanceMatrix[3].xyz;
      #endif
      vLocal=position;
      // The offset stays constant on the entire wall, including the piers between windows.
      vOffset=fract(sin(vec3(dot(anchor.xz,vec2(.487,.1483)),dot(anchor.zx,vec2(.232,.171)),dot(anchor.xy,vec2(.2013,.074))))*721.123);
      vec2 shift=vOffset.xy+vec2(.38,.125)*step(.5,abs(normal.x));
      vMapUv=(vMapUv+shift)*(.916+.173*vOffset.z);
      vNormalMapUv=vMapUv;
    `)
    shader.fragmentShader=varying+'uniform sampler2D chipMap;uniform sampler2D gritMap;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      vec2 p=vMapUv;
      vec2 gr=mat2(.87,-.49,.49,.87)*p*.56+vOffset.zy;
      vec3 soil=texture2D(gritMap,gr).rgb;
      float grit=texture2D(gritMap,gr*3.927).r;
      float damp=smoothstep(.02,.42,soil.g*.88+grit*.395);
      float salt=smoothstep(.03,.49,texture2D(gritMap,p*vec2(2.63,.52)+vOffset.zx).r);
      float base=1.-smoothstep(.25,2.4,vLocal.y+soil.g*2.);
      ${finish==='lime'?`
        // Break up distinctive plaster damage with two independent, unaligned lime coats.
        vec3 other=texture2D(map,p*1.14+vec2(.43,.683)).rgb;
        diffuseColor.rgb=mix(diffuseColor.rgb,other*diffuse,.84*smoothstep(.095,.82,damp));
        vec3 chipped=texture2D(chipMap,p*.678+vOffset.zx).rgb;
        float wornLime=1.-smoothstep(.048,.21,soil.g*.8+.26*grit+.071*salt);
        diffuseColor.rgb=mix(diffuseColor.rgb,chipped*vec3(.83,.765,.693),.72*wornLime);
        diffuseColor.rgb*=mix(vec3(.697,.627,.576),vec3(1.17,1.15,1.138),damp);
        diffuseColor.rgb*=.94+.113*salt;
      `:finish==='roof'?`
        diffuseColor.rgb*=mix(vec3(.56,.492,.437),vec3(1.26,1.279,1.264),damp);
        diffuseColor.rgb*=mix(vec3(.846,.75,.671),vec3(1.184,1.314,1.39),vOffset.x);
      `:finish==='stone'?`
        diffuseColor.rgb*=.647+.57*damp+.124*salt;
        vec3 lime=texture2D(chipMap,p*.321+vOffset.xz).rgb;
        float smear=1.-smoothstep(.05,.166,soil.g+.265*grit+.044*salt);
        diffuseColor.rgb=mix(diffuseColor.rgb,lime*.721,.68*smear);
      `:`
        diffuseColor.rgb*=.784+.253*salt+.198*damp;
      `}
      diffuseColor.rgb*=1.-.344*base;
    `)
  }
}
