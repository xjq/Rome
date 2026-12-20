"""Travertine pavement, Via Sacra, rostra and civic memorials."""
from .kit import *
from market import fountain
from blocks import tree
from .plan import grade

def paving(g):
    rng=random.Random(1202)
    g.box('vicus',-3,0,-.653,233,165,.772)
    g.box('f_mortar',1,2,.114,114,41,.061)
    # Broken joints and individual chipped corners, in courses of unequal widths.
    y=-17.93
    while y<22.42:
        b=min(22.42-y,rng.uniform(.88,1.54))
        x=-54.963
        while x<57.43:
            a=min(57.43-x,rng.uniform(1.27,2.749))
            if 57.43-x-a<.398:a=57.43-x
            if not g.ruin or rng.random()>.116:
                z=rng.uniform(.234,.251)-(rng.uniform(0,.049) if g.ruin else 0)
                gap=.014 if not g.ruin else .023
                pts=[]
                for i,j in [(0,0),(1,0),(1,1),(0,1)]:
                    u,v=rng.uniform(.011,.093),rng.uniform(.011,.111)
                    if g.ruin:u*=2.57;v*=1.81
                    for p,q in ([(u,0),(0,v)] if i!=j else [(0,v),(u,0)]):
                        pts.append((x+i*a+(1-i*2)*(p+gap),y+j*b+(1-2*j)*(q+gap)))
                stone=[(u,v,.163) for u,v in pts]+[(u,v,z-.013) for u,v in pts]
                stone+=[(u+(x+a/2-u)*.016,v+(y+b/2-v)*.023,z) for u,v in pts]
                fs=[tuple(range(16,24))]+[(j+i,j+(i+1)%8,j+(i+1)%8+8,j+i+8) for j in (0,8) for i in range(8)]
                g.surface(rng.choice(['f_lapis','f_weather','aged','f_crema'] if g.ruin else ['f_crema','f_lapis','stone','f_lapis','marble']),stone,fs)
            x+=a
        y+=b
    for u,v,x,y,width in [(-68,-20.56,48,-20.56,5),(-39,28.54,103,15.693,5.76),
           (103,15.693,151,9.55,5.76),(151,9.55,213,11.739,5.76),(213,11.739,310,1,5.56),
           (310,1,351,-27,5.56),(49,-109,49,-18,5.34),(-64,-92,-64,-19,4.34)]:
        via(g,u,v,x,y,width)
    if g.ruin:
        for i in range(63):
            x=rng.uniform(-32,45)
            y=rng.choice([rng.uniform(-16.8,-10.9),rng.uniform(14,20)])
            with g.at(x,y,.212,rng.uniform(0,pi)):
                g.block('f_weather',0,0,0,rng.uniform(.32,1.772),rng.uniform(.41,1.282),rng.uniform(.072,.621),.12,True)

def via(g,u,v,x,y,w):
    length=hypot(x-u,y-v)
    n=ceil(length/1.73)
    with g.at(u,v,0,atan2(y-v,x-u)):
        for j in range(n):
            a=length*j/n
            b=length*(j+1)/n
            z=grade(u+(x-u)*j/n)
            h=grade(u+(x-u)*(j+1)/n)
            g.beam('fr_slate',(a,0,z-.146),(b+.007,0,h-.146),w,.17)
            for s in (-1,1):
                for dy,wd,dh,mat in [(w/2-.14,.257,.028,'gutter'),(w/2+.08,.382,.168,'f_crema')]:
                    g.beam(mat,(a,s*dy,z-.162),(b-.016,s*dy,h-.162),wd,dh+.166)
                if j%8==4:
                    for k in range(7):g.box('drain',a+.19+k*.075,s*(w*.5-.129),z+.061,.035,.247,.018)

def honor(g,h,m='p_rose',pose=1):
    plinth(g,0,0,0,3.826,3.666,2.38,'f_bond' if g.ruin else 'fr_marble')
    if g.ruin:return
    g.box('fr_green',0,-1.521,.717,1.564,.052,1.132)
    for k in range(7):g.box('fr_gold',0,-1.56,.916+.105*k,1.107-abs(k-4)*.071,.028,.022)
    column(g,0,0,2.379,h,m,False,'cor',1.15)
    g.block('fr_marble',0,0,h+2.378,2.21,2.071,.547,.062)
    cast(g,0,0,h+2.921,3.546,pose,'fr_bronze')

def platform(g,east):
    w=26.5 if east else 23.92
    height=2.588
    g.box('f_bond',0,0,.14,w,10.476,height-.16)
    face=-5.256
    for j in range(16):
        x=(j-7.5)*w/16
        g.block('f_weather' if g.ruin else 'fr_marble',x,face,.277,w/16-.014,.44,height-.434,.032,g.ruin)
        for t in (.888,1.767):
            g.box('fr_black',x,face-.246,t,.429,.161,.257)
            if not g.ruin:
                g.box('fr_green',x,face-.532,t-.019,.379,.814,.322)
                for k in range(3):
                    g.block('fr_bronze',x,face-.891-k*.093,t-.113+k*.131,.671-k*.126,.683,.101,.017)
    g.box('f_lapis',0,0,height-.126,w+.373,11.312,.242)
    for s in (-1,1):
        for j in range(11):
            g.box('f_weather' if g.ruin else 'marble',s*(w*.5+(10.5-j)*.342),-.371,.237+j*.223,.367,5.657,.235)
    if g.ruin:
        for i in range(5):g.block('f_umbria',(i-2)*4.97,2.61,height+.104,2.794,2.555,g.rng.uniform(.356,1.607),.071,True)
        return
    # One of the proposed late antique arrangements. The eastern row is conjectural.
    for i in range(5):
        with g.at((i-2)*4.936,2.774,height+.114):
            honor(g,12.664 if i==2 else 10.648,'p_rose' if east else 'p_grey',[1,0,1,2,1][i])
    for s in (-1,1):
        for i in range(6):
            x=s*(2.115+1.753*i)
            g.box('fr_green',x,-5.057,height+.11,.073,.076,1.174)
            g.ellipsoid('fr_gold',x,-5.058,height+1.324,.106,.094,.113,10)
            if i<5:
                for t in (.21,1.16):g.box('fr_bronze',x+s*.877,-5.057,height+t,1.776,.103,.091)
                for k in (-1,1):g.tube('fr_bronze',[(x,-5.046,height+.737+k*.461),(x+s*1.748,-5.046,height+.737-k*.461)],.033,6)
    g.block('fr_marble',0,-4.636,height+.117,2.207,1.836,1.052,.026)
    for t in range(3):g.box('fr_bronze',0,-5.586,height+.449+.19*t,1.615,.108,.036)

def sacred(g):
    # Low precinct of the Lacus Curtius, distinct from a functioning fountain.
    with g.at(-3.04,-4.53,.243,-.263):
        g.box('f_weather' if g.ruin else 'fr_marble',0,0,0,10.61,5.791,.194)
        for s in (-1,1):
            g.block('f_lapis',0,s*2.633,.192,10.659,.548,.387,.058,g.ruin)
            g.block('f_lapis',s*5.012,0,.192,.551,4.76,.383,.053)
        g.band('f_lapis',0,0,.191,1.27,.333,.67,36)
        g.cyl('fr_black',0,0,.202,.938,.021,40)
        for i in (-1,1):
            plinth(g,3.146*i,.41,.192,1.391,1.174,.861)
            if not g.ruin:
                g.cyl('fr_bronze',3.146*i,.41,1.04,.356,.267,22,.493)
    with g.at(12.036,30.314,.171):
        g.cyl('f_crema',0,0,0,1.962,.691,36)
        g.cyl('marble',0,0,.659,1.857,.202,36)
        if not g.ruin:
            for s in (-1,1):cast(g,s*.617,0,.851,2.13,2,'fr_bronze')
            g.band('fr_green',0,0,.81,1.812,.133,.712,30,start=-.18,end=pi+.18)
    for x,y,r,h in [(-60,14,1.948,2.361),(-65,-6,1.314,1.311)]:
        with g.at(x,y,.164):
            g.cyl('f_bond',0,0,0,r,h,32,r*.71)
            g.cyl('marble',0,0,h,r*.775,.144,32)
            if not g.ruin:
                g.cyl('fr_gold' if y<0 else 'fr_marble',0,0,h+.144,r*.419,2.172,32)
                for i in range(5):g.band('fr_bronze',0,0,h+.413+i*.38,r*.428,.052,.066,36)
    if g.ruin:
        with g.at(-26.41,-2.43,.217):
            for j in range(7):g.box('f_lapis',0,0,j*.235,7.851-j*.68,7.851-j*.68,.238)
            plinth(g,0,0,1.634,3.27,3.27,2.214,'aged')
            column(g,0,0,3.848,13.61,'marble',True)
    else:
        with g.at(20.14,4.561,.238,pi/2):
            plinth(g,0,0,0,3.942,4.18,2.258)
            cast(g,0,0,2.258,4.461,1,'fr_bronze')
        for i,(x,y) in enumerate([(-26,16),(-16,14.127),(8,13.39),(34,8.87),(42,15.11),(-31.53,-5.612)]):
            a=pi if y<0 else -.331
            with g.at(x,y,.235,a):
                plinth(g,0,0,0,1.818,1.854,1.523)
                cast(g,0,0,1.523,2.718,i%3,'fr_green' if i%2 else 'p_statuary')
        for x,y,a in [(31,26.84,0),(-33,34.69,0),(45,-34,pi/2),(-72,-4,pi/2)]:
            with g.at(x,y,.079,a):fountain(g)
    for i,(x,y) in enumerate([(5.522,-4.16),(7.29,-2.412),(-38.873,43.17),(-34.73,47.296),
                       (97,23.347),(93,-41.128),(95,-67.8),(-69.321,41.861)]):
        s=(.369,.477,.827,.626,.675,.7,.801,.889)[i]
        g.place('Grove'+str(i%3),lambda q:tree(q,4 if i in (0,1,2,6,8) else 5,False),x,y,.194,i*2.477,s,s,s)

def square(g):
    paving(g)
    with g.at(-50.732,4.374,0,pi/2):platform(g,False)
    with g.at(54.143,1.263,0,-pi/2):platform(g,True)
    for j in range(7):
        with g.at(-32.41+j*11.56,-13.371,.237,pi):
            honor(g,10.9+.46*(j%2),'p_grey' if j%3==1 else 'p_rose',j%3)
    sacred(g)
