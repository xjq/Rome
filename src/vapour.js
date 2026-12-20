import * as T from 'three'
import plan from '../data/thermae.json' with {type:'json'}

// Billboarded parcels rise, drift and thin above each hot basin.
// Low contrast and depth testing keep figures and architecture legible.
export function vapour(time){
  const anchors=[]
  function fountain(x,y,z,size,n){
    for(let j=0;j<n;j++){
      const a=(j+.25)*2.4
      anchors.push(x+Math.cos(a)*size*.37,y+Math.sin(a)*size*.37,z,size*(.81+.18*Math.cos(j)))
    }
  }
  fountain(0,plan.hot[1],.444,6.7,9)
  for(let j=1;j<8;j++)fountain(16.2*Math.sin(j*Math.PI/4),plan.hot[1]+16.2*Math.cos(j*Math.PI/4),.37,4.91,4)
  for(const s of [-1,1]){
    fountain(s*7.115,-28,.29,5.83,5)
    fountain(s*37,-39,.39,4.3,7)
  }
  const geo=new T.InstancedBufferGeometry()
  const panel=new T.PlaneGeometry(1,1)
  geo.setIndex(panel.index)
  geo.setAttribute('position',panel.attributes.position)
  geo.setAttribute('uv',panel.attributes.uv)
  geo.setAttribute('basin',new T.InstancedBufferAttribute(new Float32Array(anchors),4))
  geo.instanceCount=anchors.length/4
  const mat=new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:{tick:time,center:{value:new T.Vector3(...plan.center)}},
    vertexShader:`
      uniform float tick;
      uniform vec3 center;
      attribute vec4 basin;
      varying vec2 v;
      varying float opacity,phase;
      void main(){
        phase=float(gl_InstanceID)*1.417;
        float age=fract(tick*.087+phase);
        vec3 q=basin.xyz+center;
        q.z+=.15+age*1.92;
        q.x+=.67*sin(phase+age*3.15);
        vec4 eye=modelViewMatrix*vec4(q.x,q.z,-q.y,1.);
        opacity=sin(age*3.14159)*smoothstep(1.2,5.,-eye.z)*(1.-smoothstep(28.,62.,-eye.z));
        eye.xy+=position.xy*vec2(basin.w*(.87+age),1.21+age*1.93);
        v=uv;gl_Position=projectionMatrix*eye;
      }`,
    fragmentShader:`
      uniform float tick;
      varying vec2 v;
      varying float opacity,phase;
      float hash(vec2 p){return fract(sin(dot(p,vec2(17.38,71.12)))*4181.15);}
      float fb(vec2 p){
        vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
        return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
      }
      void main(){
        vec2 p=v*vec2(4.,2.)+vec2(phase+tick*.044,-tick*.116);
        float n=.58*fb(p)+.3*fb(2.2*p)+.12*fb(p*5.);
        float edge=1.-smoothstep(.08,.5,length(v-.5));
        gl_FragColor=vec4(.934,.892,.794,edge*opacity*smoothstep(.14,.81,n)*.172);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  })
  const mist=new T.Mesh(geo,mat)
  mist.name='Water vapour'
  mist.frustumCulled=false
  mist.renderOrder=4
  return mist
}
