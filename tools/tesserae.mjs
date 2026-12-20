// Procedural stone inlay, evaluated once at each tessera centre, with chipped mortar joints.
import {chromium} from 'playwright-core'
import {writeFile,mkdir} from 'node:fs/promises'
const folder='public/maps/thermae'
await mkdir(folder,{recursive:true})
const browser=await chromium.launch({channel:'chrome',executablePath:process.env.CHROME})
try{
  const page=await browser.newPage()
  for(const name of ['nereid','braid','aureus']){
    const maps=await page.evaluate(name=>{
      const size=1536,N=192,cell=size/N
      const canvas=document.createElement('canvas')
      canvas.width=canvas.height=size
      const c=canvas.getContext('2d',{willReadFrequently:true})
      const [milk,ink,jade,rust,gold,blue]=['#f1dfbc','#24242a','#315653','#a34929','#dfaa48','#20536a']
      const floor=name==='nereid',vault=name==='aureus'
      c.scale(cell,cell)
      c.fillStyle=vault?'#cb933b':milk
      c.fillRect(0,0,N,N)
      c.translate(96,96)
      function arc(x,y,r,color,w=1,a=0,b=2*Math.PI){
        c.beginPath();c.arc(x,y,r,a,b);c.strokeStyle=color;c.lineWidth=w;c.stroke()
      }
      const shape=(path,color)=>{c.fillStyle=color;c.fill(new Path2D(path))}
      function repeat(n,fn){
        c.save()
        for(let i=0;i<n;i++){fn(i);c.rotate(Math.PI*2/n)}
        c.restore()
      }
      function frame(r,col,t){c.lineWidth=t;c.strokeStyle=col;c.strokeRect(-r,-r,2*r,2*r)}
      frame(95,ink,3);frame(91,vault?milk:rust,2)
      if(floor){
        frame(86,ink,2)
        for(const [r,w,k] of [[82,3,ink],[78,2,ink],[70,2,ink],[66,3,jade],[27,3,ink],[23,2,rust]])arc(0,0,r,k,w)
        repeat(32,()=>{arc(74,0,4,ink,2,Math.PI,2*Math.PI);arc(74,4,2,ink,2,0,Math.PI)})
        repeat(4,()=>{
          shape('M -8 -57 Q 6 -65 17 -59 L 26 -60 L 23 -57 Q 30 -55 25 -50 L 32 -46 Q 31 -43 23 -46 Q 17 -42 8 -45 Q 4 -39 7 -35 Q -2 -36 -3 -47 C -11 -50 -23 -48 -24 -41 Q -21 -34 -26 -29 Q -28 -35 -34 -36 Q -31 -40 -27 -42 Q -26 -53 -15 -55 L -21 -61 Q -13 -62 -8 -57',ink)
          shape('M-15 -51 Q 0 -56 16 -48 Q 8 -46 -1 -49 L -2 -51',milk)
          arc(20,-53,1,milk,1.7)
          for(let j=0;j<3;j++)arc(33+j*4,-40+j*5,1.1,j%2?jade:ink,1.7)
          c.save();c.translate(69,69)
          repeat(4,()=>shape('M0 0 Q-12 -4 -8 -12 Q-1 -10 0 0',jade));c.restore()
        })
        repeat(10,()=>shape('M 0 0 Q -6 -12 0 -21 Q 6 -12 0 0',rust))
      }else{
        const line=vault?blue:ink
        repeat(4,()=>{
          for(let j=-3;j<3;j++){
            const x=j*26
            arc(x+6.5,-80,6.5,line,4,Math.PI,2*Math.PI)
            arc(x+19.5,-80,6.5,line,4,0,Math.PI)
            arc(x+6.5,-80,6.5,vault?milk:rust,2,0,Math.PI)
            arc(x+19.5,-80,6.5,vault?milk:rust,2,Math.PI,2*Math.PI)
          }
          c.save();c.translate(59,59);c.rotate(.785)
          repeat(4,()=>shape('M0 0 Q10 -7 0 -18 Q-10 -7 0 0',line));c.restore()
        })
        frame(70,line,3);frame(66,milk,2)
        repeat(8,i=>{
          arc(0,-36,27,line,6);arc(0,-36,27,milk,2)
          shape('M0 -13 Q -20 -36 0 -58 Q20 -36 0 -13',i%2?rust:jade)
          shape('M0 -16 Q-9 -41 0 -54 Q8 -41 0 -16',i%2?gold:milk)
        })
        arc(0,0,16,line,5);arc(0,0,12,milk,4);arc(0,0,7,rust,8)
      }
      const input=c.getImageData(0,0,size,size).data
      const out=c.createImageData(size,size),norm=c.createImageData(size,size),heights=new Float32Array(size*size)
      let seed=83
      function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
      for(let j=0;j<N;j++)for(let i=0;i<N;i++){
        const u=i*cell,v=j*cell,source=((v+4)*size+u+4)*4
        const tone=.79+.33*rand(),lift=.75+rand()*.23,tx=rand()*.14-.07,ty=rand()*.14-.07
        for(let y=0;y<cell;y++)for(let x=0;x<cell;x++){
          const p=(v+y)*size+u+x
          const e=Math.min(.99,Math.min(x,y,cell-x,cell-y)*.77+rand()*.29)
          const k=tone*(.924+rand()*.152)
          for(let a=0;a<3;a++)out.data[p*4+a]=(1-e)*(92-a*8)+k*e*input[source+a]
          out.data[p*4+3]=255
          heights[p]=(lift+tx*x/8+ty*y/8+rand()*.046)*e
        }
      }
      const len=heights.length
      for(let i=0;i<len;i++){
        const x=(heights[(len+i-1)%len]-heights[(i+1)%len])*.61,y=(heights[(i+size)%len]-heights[(len+i-size)%len])*.61
        const s=127/Math.hypot(x,y,1)
        norm.data.set([128+x*s,128+y*s,128+s,255],4*i)
      }
      return [out,norm].map(m=>{c.putImageData(m,0,0);return canvas.toDataURL('image/jpeg',.93).split(',')[1]})
    },name)
    for(let i=0;i<2;i++)await writeFile(folder+'/'+name+['','_n'][i]+'.jpg',Buffer.from(maps[i],'base64'))
  }
}finally{await browser.close()}
