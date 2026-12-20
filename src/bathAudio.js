// All beds are synthesized locally. No recording, permission or network request.
const tau=2*Math.PI
function texture(ctx,seconds,generate){
  const buffer=ctx.createBuffer(2,Math.floor(seconds*ctx.sampleRate),ctx.sampleRate)
  for(let side=0;side<2;side++)generate(buffer.getChannelData(side),ctx.sampleRate,side)
  return buffer
}
function water(a,sr){
  let low=0,smoothed=0
  for(let i=0;i<a.length;i++){
    low+=.259*(Math.random()*2-1-low)
    smoothed+=.034*(low-smoothed)
    a[i]=(low-smoothed)*(.36+.057*Math.sin(tau*i/a.length*5))
  }
  for(let n=0;n<1260;n++){
    const start=Math.floor(Math.random()*a.length)
    const pitch=210+Math.random()**2*2091,life=.009+Math.random()*.049
    for(let i=0;i<life*sr;i++){
      const t=i/sr,age=t/life
      a[(start+i)%a.length]+=.057*Math.sin(tau*pitch*t*(1+.38*age))*Math.sin(Math.PI*age)**2
    }
  }
}
function voices(a,sr){
  // Quiet overlapping vowel resonances with independent breaths and intonation.
  for(let n=0;n<82;n++){
    const start=Math.floor(Math.random()*a.length)
    const pitch=87+Math.random()*113,life=.43+Math.random()*2.81
    let phase=0,vowel=0
    const rate=2+Math.random()*2.181
    for(let i=0;i<life*sr;i++){
      const t=i/sr,envelope=Math.sin(Math.PI*t/life)**2
      phase+=tau*pitch/sr*(1+.057*Math.sin(5*t)+.021*Math.sin(17*t+n))
      const syllable=Math.abs(Math.sin(rate*t*Math.PI))
      vowel+=.038*(Math.sin(phase*3)+.6*Math.sin(phase*5)+.57*Math.sin(phase*2)+.4*Math.sin(phase*8)-vowel)
      a[(start+i)%a.length]+=envelope*syllable*.058*(vowel+.23*(Math.random()-.5))
    }
  }
}
function hearth(a,sr){
  let rumble=0
  for(let i=0;i<a.length;i++){
    rumble+=.033*(Math.random()*2-1-rumble)
    a[i]=rumble
    if(Math.random()<.00047)for(let j=0;j<sr*.026;j++)
      a[(i+j)%a.length]+=.49*(Math.random()-.5)*Math.exp(-j/(sr*.003))
  }
}
export class BathAudio{
  enabled=false
  init(){
    const ctx=this.ctx=new AudioContext()
    const master=ctx.createGain()
    master.gain.value=.29
    master.connect(ctx.destination)
    const hall=ctx.createConvolver()
    hall.buffer=texture(ctx,2.93,a=>{
      for(let i=0;i<a.length;i++)a[i]=(Math.random()*2-1)*(1-i/a.length)**3.86
    })
    hall.connect(master)
    this.echo=ctx.createGain()
    this.echo.connect(hall)
    this.beds=[water,voices,hearth].map((fn,i)=>{
      const player=ctx.createBufferSource(),volume=ctx.createGain()
      player.buffer=texture(ctx,[7,12,9][i],fn)
      player.loop=true
      player.connect(volume)
      volume.gain.value=0
      volume.connect(master)
      volume.connect(this.echo)
      player.start()
      return volume
    })
  }
  async toggle(){
    if(!this.ctx)this.init()
    if(this.enabled){this.stop();return}
    this.enabled=true
    await this.ctx.resume()
  }
  stop(){
    this.enabled=false
    if(this.ctx?.state==='running')this.ctx.suspend()
  }
  update(u,v,h,restored){
    if(!this.enabled)return
    const t=this.ctx.currentTime
    if(t-this.last<.18&&this.wasRestored===restored)return
    this.last=t
    this.wasRestored=restored
    const cellar=h<-.08
    const garden=v< -88||Math.abs(u)>108
    const hall=!garden&&v<27&&Math.abs(u)<49
    const distance=Math.min(Math.hypot(u,v),Math.hypot(u,v-40),Math.hypot(u,v+61),Math.hypot(u,v+28))
    const near=Math.max(0,1-distance/48)
    const gain=Math.max(0,Math.min(1,(41-h)/28,(136-Math.abs(u))/21,(v+208)/18,(86-v)/22))
    const mix=cellar?[.04,0,.86]:[.036+.461*near,garden?.18:hall?.935:1.349,0]
    for(const [j,b] of this.beds.entries())b.gain.setTargetAtTime(restored?gain*mix[j]:0,t,.32)
    this.echo.gain.setTargetAtTime(hall?1.49:.167,t,.24)
  }
}
