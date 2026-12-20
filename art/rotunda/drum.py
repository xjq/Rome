"""External layered masonry and curved brick relieving arches."""
from .kit import *
def relieving(g,theta,z,span,w,rows=2):
    # Construct the extrados and intrados in cylindrical coordinates on the outer wall.
    def pt(a,r,delta):
        t=theta+r*cos(a)/28.13
        return ((28.13+delta)*cos(t),(28.13+delta)*sin(t),z+r*sin(a))
    n=round(8*span)
    for k in range(rows):
        for i in range(n):
            a=(i+.09)*pi/n
            b=(i+.91)*pi/n
            d=g.rng.uniform(.035,.091)
            r=span+k*w
            pts=[pt(t,v,u) for u in (-.11,d) for t,v in [(a,r),(b,r),(b,r+w-.017),(a,r+w-.017)]]
            g.surface(g.rng.choice(['p_radial','p_radial','p_brick','p_weather']),pts,
                [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

def drum(g):
    # Keep a true opening through the outer drum at the north passage.
    for z,h in [(0,11.849),(11.848,9.727),(21.574,9.026)]:
        gap=.14 if z==0 else 0
        m='p_brick' if g.ruin or z>12 else 'p_ashlar'
        g.band(m,0,0,z,28.13,1.951,h,256,start=pi/2+gap,end=pi*2.5-gap)
    for z,d,h,m in [(-.831,.472,1.375,'p_ashlar'),(.526,.29,.354,'p_weather'),
                    (11.418,.392,.496,'p_weather'),(20.862,.619,.676,'p_ashlar'),
                    (29.563,.733,1.032,'p_ashlar')]:
        gap=.149 if z<11 else 0
        mould(g,z,28.13,h,d,m,pi/2+gap,pi*2.5-gap,224,True)
    for i in range(16):
        t=pi/2+i*tau/16
        if i not in (0,1,15):
            if g.ruin:
                relieving(g,t,12.05,4.54,.434)
                relieving(g,t,3.14,3.697,.366)
            else:
                # Individually fitted revetment panels; the ancient finish is uncertain.
                for j in range(6):
                    mid=t+(j-2.5)*tau/96
                    for z,h in [(.86,10.544),(11.94,8.912)]:
                        g.band(g.rng.choice(['p_ivory','p_ashlar','p_ashlar']),0,0,z,28.165,.13,h,3,start=mid-.03238,end=mid+.03238)
                for j in range(2):
                    with g.at(angle=t+(j-.5)*pi/16-pi/2):
                        g.box('p_luna',0,28.16,.92,.732,.202,10.513)
                        g.box('p_ivory',0,28.21,10.961,1.062,.28,.441)
        relieving(g,t,21.586,4.821,.49)
        with g.at(28.19*cos(t),28.19*sin(t),21.638,t+pi/2):
            panel(g,'p_shade','p_weather',0,0,0,1.212,2.476,.137,.171)
            g.box('p_ashlar',0,0,2.41,1.536,.471,.13)
            for j in (-1,0,1):g.box('p_wood',j*.261,-.1,.14,.042,.05,2.18)
    for i in range(192):
        with g.at(angle=i*tau/192):
            for z in (29.564,20.944):g.box('p_weather' if g.ruin else 'p_ashlar',0,28.232,z,.317,.522,.342)
    # Rear rectangular attachment and high thermal windows of the south block.
    for s in (-1,1):
        g.box('p_brick',s*11.52,-26.48,-.93,2.418,6.882,20.31)
        g.box('p_ashlar',s*11.52,-26.48,18.857,2.613,7.132,.613)
    g.box('p_brick',0,-27.755,-.88,22.17,4.085,16.47)
    g.box('p_ashlar',0,-27.884,15.548,22.573,4.286,.461)
    for i in (-1,0,1):
        x=i*6.933
        g.arch('p_brick',x,-27.754,15.97,6.933,4.096,0,.516,20)
        g.radial_arch('p_radial',x,-29.861,15.965,3.164,.358,.32,28)
        g.box('p_dark',x,-28.94,15.88,6.943,1.015,3.685)
        for k in range(-5,6):
            g.box('p_bronze',x+.542*k,-29.479,15.987,.056,.08,sqrt(10.8-(.542*k)**2))
    g.box('p_lead',0,-27.64,19.918,22,4.711,.106)
