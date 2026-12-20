import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'

export const apertures=[0,11,8,5.6,4,2.8,2]
export const apertureLabel=value=>value?'f/'+value:'关闭'

// Reuse the AO beauty pass's depth attachment, including when taking a high-res photo.
// With a vertical FOV, the sensor height is the common dimension in portrait and landscape.
export class StreetLens extends ShaderPass {
  constructor(ao,camera){
    super({
      name:'StreetLens',
      uniforms:{tDiffuse:{value:null},zMap:{value:null},nearZ:{value:0},farZ:{value:0},
        focal:{value:0},fNumber:{value:0},groupFocus:{value:false}},
      vertexShader:`
        varying vec2 vUv;
        void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}
      `,
      fragmentShader:`
        varying vec2 vUv;
        uniform sampler2D tDiffuse;
        uniform highp sampler2D zMap;
        uniform bool groupFocus;
        uniform float nearZ,farZ,focal,fNumber;
        float distanceAt(vec2 uv){
          float z=texture2D(zMap,uv).x;
          return nearZ*farZ/(farZ-(farZ-nearZ)*z);
        }
        void main(){
          vec2 size=vec2(textureSize(tDiffuse,0));
          // Median suppresses isolated hairs and thin meshes crossing the focal point.
          float a=distanceAt(vec2(.496,.50)), b=distanceAt(vec2(.50)), c=distanceAt(vec2(.504,.50));
          float focus=clamp(a,min(b,c),max(b,c));
          // For two people, meter both sides of the frame as well as the gap.
          if(groupFocus){
            float dx=min(.39,.39*size.y/size.x);
            float left=distanceAt(vec2(.5-dx,.54)),right=distanceAt(vec2(.5+dx,.54));
            focus=clamp(focus,min(left,right),max(left,right));
          }
          float depth=distanceAt(vUv);
          float scale=.5*size.y*focal*focal/(.02025*fNumber*max(focus-focal,.1));
          float coc=scale*(1.-focus/depth);
          float radius=min(abs(coc),min(13.,size.y*.009));
          vec4 base=texture2D(tDiffuse,vUv);
          if(radius<.57){gl_FragColor=base;return;}
          vec3 sum=base.rgb;
          float weight=1.;
          vec2 dir=vec2(1.,0.);
          for(int i=0;i<28;i++){
            float r=radius*sqrt((float(i)+.5)/28.);
            vec2 uv=vUv+(dir*r)/size;
            float d=distanceAt(uv);
            float sampleCoc=scale*(1.-focus/d);
            // A distant blur circle must not draw sharp faces or frame edges out into the sky.
            float w=coc>0.?smoothstep(-.35,.55,sampleCoc-r*.68):1.;
            sum+=texture2D(tDiffuse,uv).rgb*w;
            weight+=w;
            dir=mat2(-.737369,.67549,-.67549,-.737369)*dir;
          }
          gl_FragColor=vec4(mix(base.rgb,sum/weight,smoothstep(.57,1.31,radius)),base.a);
        }
      `
    })
    this.ao=ao
    this.camera=camera
    this.aperture=0
  }
  set aperture(value){
    this.uniforms.fNumber.value=apertures.includes(value)?value:0
    this.enabled=this.aperture>0
  }
  get aperture(){return this.uniforms.fNumber.value}
  set groupFocus(value){this.uniforms.groupFocus.value=value}
  render(...args){
    this.uniforms.zMap.value=this.ao.beautyRenderTarget.depthTexture
    this.uniforms.nearZ.value=this.camera.near
    this.uniforms.farZ.value=this.camera.far
    this.uniforms.focal.value=.010125/Math.tan(Math.PI*this.camera.fov/360)
    super.render(...args)
  }
}
