from blocks import *
from streets import QUARTERS,walkways,roads,surface_z
from market import junctions,markets
from citizens import Citizen,resident_variant
from archaeology import traces
from forum import temple, court, hall
from roman_forum.plan import precinct, promenade
from thermae.plan import cut, visitors
import json
from pathlib import Path

DATA=Path(__file__).resolve().parents[1]/'data'
PLAN=json.loads((DATA/'city.json').read_text())
def dist(x,y,path):
    result=1e6
    for (a,b),(c,d) in zip(path,path[1:]):
        u,v=c-a,d-b
        t=np.clip(((x-a)*u+(y-b)*v)/(u*u+v*v),0,1)
        result=np.minimum(result,np.hypot(x-a-u*t,y-b-v*t))
    return result
def within(x,y):
    inside=np.zeros(x.shape,dtype=bool)
    for (a,b),(c,d) in zip(PLAN['walls'],PLAN['walls'][1:]):
        if b!=d:inside^=((y<b)!=(y<d)) & (x<a+(c-a)*(y-b)/(d-b))
    return inside

from precincts import terraces
def rectangle(x,y,a,b,h,w,d,angle):
    c,s=cos(radians(angle)),sin(radians(angle))
    return np.maximum(abs((x-a)*c+(y-b)*s)-w,abs((y-b)*c-(x-a)*s)-d)
def make_ground():
    src=np.array(json.loads((DATA/'terrain.json').read_text()),dtype=float)
    for _ in range(2):
        src=(4*src+sum(np.roll(src,i,j) for i in [-1,1] for j in [0,1]))/8
    src=np.maximum(src-6,13)
    xs=np.arange(-4096,4097,16)
    x,y=np.meshgrid(xs,xs)
    z=np.array([np.interp(xs,xs[::2],row) for row in src])
    z=np.array([np.interp(xs,xs[::2],row) for row in z.T]).T.copy()
    for t in terraces:
        fade=np.clip((rectangle(x,y,*t)-10)/59,0,1)
        z=t[2]+(z-t[2])*fade
    # Cut below the hypogeum without lowering the piazza.
    z[((x*.94+y*.342)/41)**2+((y*.94-x*.342)/27)**2<1.75]-=7.5
    shore=dist(x,y,PLAN['river'])
    z=5.7+(z-5.7)*np.clip((shore-36)/27,0,1)
    return np.round(cut(x,y,precinct(x,y,z)),2)
def sample(grid,x,y):
    u,v=np.clip(np.asarray(x)/16+256,0,511.99),np.clip(np.asarray(y)/16+256,0,511.99)
    a,b=u.astype(int),v.astype(int)
    i,j=u-a,v-b
    return ((1-i)*grid[b,a]+i*grid[b,a+1])*(1-j)+((1-i)*grid[b+1,a]+i*grid[b+1,a+1])*j

def landscape(grid):
    g=Builder()
    indices=list(range(0,144,2))+list(range(144,369))+list(range(370,513,2))
    n=len(indices)
    verts=[((i-256)*16,(j-256)*16,grid[j,i]) for j in indices for i in indices]
    faces=[(k,k+1,k+n+1,k+n) for j in range(n-1) for i in range(n-1) for k in [j*n+i]]
    # Dense precincts have compacted ground and paved lanes between building lots.
    x,y=np.array(verts).T[:2]
    urban=within(x,y)&(dist(x,y,PLAN['river'])>82)
    civic=(np.hypot(x,y)<112)|(rectangle(x,y,-428,166,20,335,144,-25)<0)
    for terr in terraces:
        if terr[0]!=0:civic|=rectangle(x,y,*terr)<-1
    for mat,mask in [('paving',civic),('vicus',urban&~civic),('earth',~(urban|civic))]:
        use=[f for f in faces if mask[f[0]]]
        ids=sorted(set(i for f in use for i in f))
        ref={idx:j for j,idx in enumerate(ids)}
        g.surface(mat,[verts[i] for i in ids],[(ref[a],ref[b],ref[c]) for p,q,r,s in use for a,b,c in [(p,q,r),(p,r,s)]])
    for x,y,w,d in [(0,6095,16000,4000),(0,-6095,16000,4000),(6095,0,4000,8192),(-6095,0,4000,8192)]:
        g.box('earth',x,y,-3,w,d,12)
    for a,b in zip(PLAN['river'],PLAN['river'][1:]):
        g.beam('river',(*a,7.55),(*b,7.55),93,1.16)
        g.cyl('river',*a,7.54,46.45,1.15,32)
    roads(g,grid,PLAN)
    return g

def civic(grid,ruin):
    g=Builder(ruin)
    junctions(g,grid)
    for x,y,a in [(-1275,250,-33),(-1120,56,-30),(-1800,1500,47),(-1390,-625,63),(-1410,-1050,2)]:
        with g.at(x,y,7,radians(a)):
            g.arcade('aged',0,0,0,147,9.5,9.4,9,3.3)
            g.box('road',0,0,9.4,149,10,.31)
            for s in [-1,1]:g.box('stone',0,s*4.87,9.58,150,.46,1.2)
    # Aurelian circuit, with towers at approximately one Roman actus.
    for (x,y),(u,v) in zip(PLAN['walls'],PLAN['walls'][1:]):
        steps=ceil(hypot(u-x,v-y)/31)
        for i in range(steps):
            p,q=[(x+(u-x)*j/steps,y+(v-y)*j/steps) for j in [i,i+1]]
            if ruin and (i%9 in (3,4) or g.rng.random()<.21):continue
            h,k=float(sample(grid,*p)),float(sample(grid,*q))
            g.beam('brick',(*p,h-3),(*q,k-3),3.87,10)
            g.beam('aged',(*p,h+7),(*q,k+7),4.31,.58)
            with g.at(*p,h-3,atan2(v-y,u-x)):
                g.box('brick',0,0,0,7.54,6.54,14)
                g.box('aged',0,0,13.71,8.2,7.2,.72)
                if not ruin:g.roof(0,0,14.4,7.6,6.6,2)
    # Palatine terraces, precincts near the Oppian Hill.
    with g.at(-464,-175,45,radians(-36)):
        court(g,119,64,10)
        for s in [-1,1]:
            with g.at(s*89,0):hall(g,43,111,19)
        with g.at(0,-67):hall(g,116,36,18)
    with g.at(158,273,42,radians(-25)):
        court(g,182,128,9)
        hall(g,93,41,17)
    with g.at(-809,287,44,radians(40)):temple(g,53,64,17,6,.94,'bronze')
    with g.at(-553,402,21,radians(39)):
        court(g,86,102,10)
        with g.at(0,28):temple(g,28,42,16,8,.62)
    with g.at(-395,339,21,radians(40)):
        court(g,106,89,9)
        with g.at(0,25):temple(g,36,37,17,8,.55)
    # Theatre of Marcellus, curved outer arcade and tiered cavea.
    with g.at(-1081,227,15,radians(110)):
        g.cyl('paving',0,0,0,68,.19,80)
        for j in range(30):
            a=pi+(j+.5)*pi/30
            with g.at(63*cos(a),63*sin(a),0,a+pi/2):
                if ruin and j>18:continue
                for k in range(2):
                    g.box('stone',-3.3,0,k*10,2.37,4,10)
                    g.arch('aged',0,0,k*10,4.38,4,5.7,2.11)
                    g.column(-3.3,-2,k*10,9,.49,'marble',k,0)
                    g.box('travertine',0,0,k*10+9.1,6.9,5,.98)
        if not ruin:
            for j in range(30):g.band('stone',0,0,0,19+j*1.42,1.46,2+j*.71,65,start=pi,end=tau)
            hall(g,107,19,18)
    # Meta Sudans and base of the Colossus.
    with g.at(-117,4,23):
        g.cyl('stone',0,0,0,8.21,1.2,40)
        if not ruin:
            g.cyl('pool',0,0,1.2,7.73,.26,40)
            g.cyl('brick',0,0,1.28,3.58,15.76,40,.59)
            g.cyl('marble',0,0,6,3.02,.64,40)
    return g

def placements(grid):
    rng=random.Random(312)
    out=[]
    for k,x,y,a,w,d,h in QUARTERS['lots']:
        # The doorway meets the street grade, even on uphill lots.
        X,Y=x+7*d*sin(a),y-7*d*cos(a)
        z=surface_z(grid,X,Y)+.009
        out.append([k,x,y,z,a,w,d,h])
        if hypot(x,y)<1550 and rng.random()<(.444 if hypot(x,y)<560 else .22):
            u=rng.uniform(-3,3)
            v=rng.uniform(1.77,2.39)
            px,py=X+u*cos(a)+v*sin(a),Y+u*sin(a)-v*cos(a)
            size=rng.uniform(.89,1.119)
            out.append([rng.choice([6,7,8,9]),px,py,surface_z(grid,px,py)+.09,a+rng.choice([pi/2,-pi/2]),size,size,size])
            if rng.random()<.36:
                px+=.91*cos(a)
                py+=.91*sin(a)
                out.append([rng.choice([6,7,8,9]),px,py,surface_z(grid,px,py)+.09,a+rng.choice([pi/2,-pi/2]),1,1,1])
    for x,y in QUARTERS['courts']:
        r=rng.uniform(.54,1.17)
        out.append([rng.choice([4,5,5]),x,y,surface_z(grid,x,y),rng.random()*tau,r,r,r])
    candidates=np.array([(rng.uniform(-3100,3100),rng.uniform(-2800,3200)) for i in range(5470)])
    x,y=candidates.T
    keep=~within(x,y)&(dist(x,y,PLAN['river'])>52)&(dist(x,y,PLAN['walls'])>12)
    keep&=np.minimum.reduce([dist(x,y,p) for p in PLAN['roads']])>6
    for x,y in candidates[keep]:
        r=rng.uniform(.53,1.43)
        out.append([rng.choice([4,4,5]),x,y,surface_z(grid,x,y),rng.random()*tau,r,r,r])
    for i in range(700):
        x,y=rng.uniform(-2600,-1830),rng.uniform(1270,1910)
        if abs(x+2149)<74 and y<1504:continue
        if x>-2050 and y<1580:continue
        if dist(x,y,PLAN['river'])<53:continue
        r=rng.uniform(.62,1.46)
        out.append([rng.choice([4,4,5]),x,y,float(sample(grid,x,y)),rng.random()*tau,r,r,r])
    for x0,y0,length,deg in [(-128,-129,170,8),(36,132,175,-21),(-245,-75,124,46),(-105,207,148,55),(-454,54,98,-32),(-540,318,90,44),(-1276,866,102,4),(8,-1057,180,-44),(16,-1425,159,-44)]:
        for j in range(round(length/10)):
            off=j*10-length*.5
            x=x0+off*cos(radians(deg))+rng.uniform(-1.2,1.2)
            y=y0+off*sin(radians(deg))+rng.uniform(-1.2,1.2)
            r=rng.uniform(.67,1.21)
            out.append([rng.choice([4,5]),x,y,float(sample(grid,x,y)),rng.random()*tau,r,r,r])
    # The two distant sites have local context, no invented continuous suburbs.
    for ox,oy,z,deg in [(23547.58,5361.83,82,23),(-16667.96,-14927.82,5,28)]:
        a=radians(deg)
        for _ in range(1860):
            u,v=rng.uniform(-650,650),rng.uniform(-385,600)
            if abs(u)<21 and -80<v<87:continue
            if ox<0 and (v>175 or (abs(u)<43 and abs(v)<145)):continue
            r=rng.uniform(.69,1.43)
            out.append([rng.choice([4,4,5]),ox+cos(a)*u-sin(a)*v,oy+sin(a)*u+cos(a)*v,z,a,r,r,r])
        if ox<0:
            for i in range(-23,16):
                for j in range(-7,5):
                    u,v=i*23,j*31-21
                    if abs(v+42)<15 or (abs(u)<59 and v>-50) or abs(u+324)<49 or (abs(u+184)<51 and abs(v+127)<37):continue
                    if rng.random()<.23:continue
                    out.append([rng.choice([0,2,3,12,13,14,16,17,19,22,25]),ox+cos(a)*u-sin(a)*v,oy+sin(a)*u+cos(a)*v,z,a,1.53,1.75,rng.uniform(.76,1)])
    for j in range(4):
        for i in range(26):
            u,v=(j-1.5)*25,i*5-65
            if j in [1,2]:continue
            a=radians(23)
            out.append([4 if i%4==0 else 5,23547.58+u*cos(a)-v*sin(a),5361.83+u*sin(a)+v*cos(a),82,a,1,1,rng.uniform(.7,1.26)])
    # Small groups of civilians provide scale. Stored once, omitted for the archaeological state.
    for i in range(187):
        a=rng.random()*tau
        d=rng.uniform(97.4,108.8)
        x,y=d*cos(a),(d-16)*sin(a)
        angle=radians(20)
        x,y=x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle)
        for j in range(rng.randrange(1,4)):
            r=rng.uniform(.87,1.13)
            out.append([rng.choice([6,6,6,7,8,9]),x+j*.89,y+rng.uniform(-.61,.61),23.08,a+rng.uniform(-1,1),r,r,r])
    # Keep market figures in the resident library, so each uses a full head and garment.
    for x,y in markets:
        for i,(u,v,a) in enumerate([(-3.35,7.24,.071),(2.81,7.36,-.12),(-1.6,-7.51,pi-.155),
                (-4.22,3.86,2.83),(-3.14,3.79,-2.71),(3.41,4.45,2.97),
                (1.64,-3.71,-1.11),(.22,-4.56,1.93),(-.81,-3.98,-1.79),(-1.98,1.96,-1.9),(2.18,.711,1.44)]):
            if i==2 and x==301:continue
            k=[6,7,6,7,8,9,8,7,9,6,7][i]
            r=[.998,.957,1.015,.944,1.069,.989,1.029,.963,.97,1.044,.942][i]
            out.append([k,x+u,y+v,surface_z(grid,x+u,y+v)+.012,a,r,r,r])
    promenade(out)
    visitors(out)
    return [[k,round(x,2),round(y,2),round(z,2),round(a,6),round(w,4),round(d,4),round(h,2)] for k,x,y,z,a,w,d,h in out]

def context_assets(sites,origin,ruin,export,out,native=False,streets=True):
    grid=make_ground()
    state='ruins' if ruin else 'restored'
    export(landscape(grid),'terrain')
    if streets:walkways(grid.tolist(),export,out)
    export(civic(grid,ruin),'civic-'+state)
    lots=placements(grid)
    excluded=traces(out,grid,sample,export,lots) if ruin else set()
    (out/'instances.json').write_text(json.dumps(lots,separators=(',',':')))
    (out/'height.json').write_text(json.dumps(grid.tolist(),separators=(',',':')))
    library={}
    for k in range(max(HOUSES)+1):
        for far in [True,False]:
            name=f'type-{k}-'+('far-' if far else '')+(state if k in HOUSES else 'shared')
            c=export(template(k,ruin,far),name)
            bpy.context.scene.collection.children.unlink(c)
            library[k,far]=c
        if k in range(6,10):
            c=export(Citizen(k-2),f'type-{k}-alt-shared')
            bpy.context.scene.collection.children.unlink(c)
            library[k,'alt']=c
    if not native:return
    instances=bpy.data.collections.new('Districts')
    bpy.context.scene.collection.children.link(instances)
    for i,(k,x,y,z,angle,w,d,h) in enumerate(lots):
        if i in excluded or (ruin and k in range(6,10)):continue
        obj=bpy.data.objects.new('Insula' if k in HOUSES else 'Tree' if k<6 else 'Civis',None)
        obj.instance_type='COLLECTION'
        rich=hypot(x,y)<510 or abs(x)>8000 or any(hypot(x-cx,y-cy)<185 for cx,cy,*_ in terraces)
        variant='alt' if k in range(6,10) and rich and resident_variant(x,y) else not rich
        obj.instance_collection=library[k,variant]
        obj.empty_display_size=.1
        obj.location=(x,y,z)
        obj.rotation_euler.z=angle
        obj.scale=(w,d,h)
        instances.objects.link(obj)
    print(len(lots),'placements',flush=True)
