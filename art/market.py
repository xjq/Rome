"""Street furniture and stalls at selected neighbourhood junctions."""
from geometry import *
from housing import pitcher
from citizens import loft,tube
from streets import surface_z

STYLE.update({
    'pear_ripe':('milk',(.96,.655,.138),.176,.55,0),
    'pear_green':('milk',(.455,.599,.085),.226,.64,0),
    'pear_russet':('milk',(.663,.408,.106),.184,.69,0),
    'fruit_leaf':('leaf',(.313,.334,.065),.109,.72,0)
})

def fountain(g):
    # Open travertine trough, iron clamps, projecting mask and a narrow lip.
    for i in range(3):
        g.box('basement' if i==0 else 'stone',0,0,-.54+.31*i,4.37-.396*i,2.96-.365*i,.329)
    g.box('pool',0,0,.814,2.886,1.583,.035)
    for s in (-1,1):
        g.box('aged',s*1.603,0,.36,.346,2.18,.721)
        g.box('travertine',s*1.61,0,1.059,.376,2.242,.111)
        g.box('aged',0,s*.934,.356,2.897,.336,.727)
        g.box('travertine',0,s*.934,1.063,2.885,.378,.107)
        for dx in (-1.19,1.19):
            g.box('lead',dx,s*1.103,.574,.119,.032,.521)
    g.box('stone',0,.981,1.127,.945,.782,1.509)
    g.box('travertine',0,.965,2.62,1.164,.915,.215)
    g.box('aged',0,.977,2.833,1.036,.816,.189)
    g.ellipsoid('stone',0,.551,2.091,.37,.284,.404,14,.08)
    for s in (-1,1):
        g.ellipsoid('aged',s*.139,.316,2.175,.091,.05,.06,9)
        g.ellipsoid('stone',s*.208,.391,2.005,.097,.055,.093,8)
    g.ellipsoid('aged',0,.285,2.077,.082,.119,.101,9)
    g.beam('bronze',(0,.332,1.917),(0,.092,1.917),.12,.113)
    for i in range(10):
        def p(t):return (0,.121-.54*t,1.973-1.125*t*t)
        g.beam('pool',p(i/10),p((i+1)/10),.036,.048)
    pitcher(g,-1.529,-1.355,.354,.72)

def produce(g,fruit,x,y,z,r):
    if fruit=='baked':
        g.ellipsoid(fruit,x,y,z,r,r*.871,r*.727,14,.026)
        return
    pear=fruit=='pear'
    # A slightly bent neck, a shallow stem dimple and a five-lobed base.
    profile=[(-.864,.081),(-.92,.344),(-.769,.666),(-.536,.898),(-.181,1),
             (.141,.959),(.38,.842),(.544,.714),(.719,.604),(.893,.552),
             (1.033,.444),(1.107,.268),(1.084,.102),(1.041,0)]
    rows=[]
    angle=g.rng.uniform(-1.16,1.16)
    phase=g.rng.uniform(0,tau)
    # Keep cosmetic changes independent of the layout RNG used by the other stalls.
    rng=random.Random(round(phase*1e6))
    if pear:
        fruit=rng.choice(['pear','pear','pear_ripe','pear_green','pear_russet','pear_ripe'])
    length=rng.uniform(1.075,1.38) if pear else rng.uniform(.78,.9)
    lean=rng.uniform(-.16,.22) if pear else .025
    def place(x0,y0,h):
        u=y0*cos(angle)+h*sin(angle)
        return (x+r*(x0*cos(phase)-u*sin(phase)),y+r*(x0*sin(phase)+u*cos(phase)),z+r*(h*cos(angle)-y0*sin(angle)))
    for s,w in profile:
        row=[]
        for i in range(18):
            a=tau*i/18
            m=w*(1+.032*cos(5*a+phase)+.019*sin(3*a-1.7*s))
            if not pear and s>0:m*=1+.45*s**2
            h=s*length
            row.append(place(m*cos(a),m*sin(a)+lean*h*h,h))
        rows.append(row)
    loft(g,fruit,rows)
    h=1.041*length
    stem=[place(.131*t*t,lean*h*h+.106*t,h+.419*t) for t in (0,.36,.68,1)]
    tube(g,'chestnut',stem,[.0029,.0024,.002,.0016],6)
    if rng.random()<.29:
        leaf=[]
        for i in range(9):
            t=i/8
            leaf.append([place(.049-.818*t,lean*h*h+.061+.186*j*sin(pi*t),
                        h+.239+.091*sin(4*t)-.219*t*t+.059*abs(j)*sin(pi*t)) for j in (-1,0,1)])
        loft(g,'fruit_leaf',leaf,False)

def booth(g,cloth,variant):
    # Slightly sagging canvas with woven stripes over a timber table.
    for s in (-1,1):
        for t in (-1,1):
            g.box('chestnut',s*1.919,t*.974,-.61,.109,.123,3.162)
            g.box('oak',s*1.66,t*.499,-.43,.095,.094,1.378)
        g.box('chestnut',0,s*.96,2.413,4.06,.127,.117)
        g.box('oak',0,s*.515,.628,3.657,.089,.101)
        g.beam('chestnut',(s*1.93,.959,1.952),(s*1.401,.966,2.386),.085,.094)
    for i in range(9):
        x=(i-4)*.503
        col='canvas' if i%3==0 else cloth
        for s in (-1,1):
            g.beam(col,(x,0,3.05),(x,s*.573,2.741),.506,.036)
            g.beam(col,(x,s*.573,2.741),(x,s*1.238,2.409),.506,.036)
            g.box(col,x,s*1.238,2.157,.501,.03,.259)
    for i in range(6):g.box('oak',0,(i-2.5)*.191,.901,3.614,.188,.076)
    for j in range(4):
        x=(j-1.5)*.85
        if (variant+j)%3==1:
            for s in (-.206,.147):pitcher(g,x+s,g.rng.uniform(-.21,.21),.975,g.rng.uniform(.433,.725))
        else:
            for s in (-1,1):
                g.box('chestnut',x,s*.348,.977,.772,.045,.159)
                g.box('chestnut',x+s*.369,0,.977,.05,.718,.165)
            # Loosely fill the gaps in the bottom layer. Leave some pockets bare.
            scatter=random.Random(17+round(x*100)+variant*1803)
            pockets=scatter.sample(range(20),14)
            for i in range(44):
                fruit=['baked','pomum','pear'][(variant+j)%3]
                cols=5 if i<30 else 4
                row=i if i<30 else pockets[i-30]
                px=x+(row%cols-(cols-1)*.5)*.122+g.rng.uniform(-.013,.013)
                py=(row//cols-(2.5 if i<30 else 2))*.104+g.rng.uniform(-.013,.013)
                pz=1.048+.087*(i>=30)+g.rng.uniform(-.01,.009)
                r=g.rng.uniform(.047,.061)
                if i>=30:produce(g,fruit,px,py,pz,r)
                else:g.ellipsoid(fruit,px,py,pz,r,r*.953,r,12,.047)
    for i in range(3):pitcher(g,1.478+i*.447,-.897,-.014,.561+.169*i)

markets=[(350,-60),(301,65),(537,-117),(-751,864),(-188,284),(-1114,440),(-46,-494)]

def junctions(g,terrain):
    grid=terrain.tolist()
    for x,y in markets:
        with g.at(x,y+1.8,surface_z(grid,x,y+1.8),pi/2):
            if g.ruin:g.box('aged',0,0,-.69,3.512,2.271,1.013)
            else:fountain(g)
        if g.ruin:continue
        for j,(u,v,a) in enumerate([(-3,6.51,.071),(3.21,6.61,-.12),(-2.01,-6.785,pi-.155)]):
            if j==2 and x==301:continue
            with g.at(x+u,y+v,surface_z(grid,x+u,y+v),a):
                booth(g,['cinnabar','woad','saffron'][j],j)
    # Crossing stones with wheel gaps on the east approach, following the local grade.
    for x in (173,209,256,335,389):
        y=14+(x-179)*109/261 if x>=179 else 14+(x-179)*44/137
        a=atan2(109,261) if x>=179 else atan2(44,137)
        for i in (-3,-2,-1,0,1,2,3):
            d=i*1.14
            u,v=x-sin(a)*d,y+cos(a)*d
            with g.at(u,v,surface_z(grid,u,v)-.126,a):
                g.box('basement',0,0,0,.581,.671,.294)
                g.box('crepido',0,0,.287,.542,.647,.053)
