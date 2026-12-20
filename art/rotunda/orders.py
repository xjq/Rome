"""Turned monoliths, fluted interior order and carved four-sided capitals."""
from .kit import *
from .carving import capital, foliage

def acanthus(g,m,z,r,h,w,angle):
    with g.at(angle=angle):
        pts=[]
        for k in range(17):
            t=k/16
            breadth=w*sqrt(max(.001,1-t**3))*(1+.185*cos(t*8*pi))
            for i in range(-5,6):
                u=i/5
                pts.append((u*breadth,-r-.227*t**3+.069*u*u-.022*cos(u*pi*4)-.045*(1-abs(u))**6,
                            z+h*(t-.155*t**10-.088*abs(u))))
        g.skin(m,pts,[(i,i+1,i+12,i+11) for i in range(176) if i%11<10])
        g.tube(m,[pts[i*11+5] for i in range(16)],[.026-.0014*i for i in range(16)],5)

def shaft(g,m,flutes):
    # 40 Roman foot shaft, ca. 73 to 64 cm radius with a gentle entasis.
    n=168 if flutes else 64
    levels=[(0,.756),(.079,.766),(.117,.75),(.184,.731)]
    levels +=[(.243+11.35*t,.731-.093*t+.023*sin(pi*t)) for t in (i/12 for i in range(13))]
    levels.extend([(11.68,.651),(11.726,.721),(11.788,.721),(11.846,.644)])
    verts=[]
    for i,(z,r) in enumerate(levels):
        for k in range(n):
            a=tau*k/n
            flute=sin(pi*(k%7)/6)**.77 if k%7<6 else 0
            rr=r-(.053*flute if flutes and 3<i<len(levels)-4 else 0)
            verts.append((cos(a)*rr,sin(a)*rr,z))
    g.skin(m,verts,[(j+i,j+(i+1)%n,j+n+(i+1)%n,j+n+i) for j in range(0,len(verts)-n,n) for i in range(n)])

def foot(g):
    g.block('p_ivory',0,0,0,2.056,2.056,.227,.017)
    g.profile('p_ivory',[(.217,.937),(.247,1.008),(.306,1.017),(.398,.96),(.41,.886),
        (.444,.875),(.478,.829),(.55,.814),(.567,.844),(.603,.859),
        (.648,.927),(.712,.903),(.739,.818),(.792,.808),(.822,.764)],52)

def order(g,x,y,z,h,m,fluted=False,angle=0):
    size=h/14.322
    for key,fn,dz in [('Base',foot,0),('Reed.'+m if fluted else 'Monolith.'+m,lambda q:shaft(q,m,fluted),.82),
                      ('Corinthian',capital,12.662),('ReliefAcanthus',foliage,12.662)]:
        g.place(key,fn,x,y,z+dz*size,angle,size,size,size)

def pilaster(g,x,y,z,h,w,m):
    g.box(m,x,y,z,w,.459,h)
    for k in range(9):
        g.box(m,x+(k-4)*w*.107,y-.25,z+.51,w*.031,.064,h-1.61)
    for height,scale,length in [(0,1.26,.252),(.25,1.139,.178),(h-1,1.099,.24),(h-.772,1.157,.531),(h-.267,1.34,.272)]:
        g.block('p_ivory',x,y,z+height,w*scale,.636,length,.019)
    for i in range(5):
        with g.at(x+w*.196*(i-2),y-.134,z+h-.836):
            acanthus(g,'p_ivory',0,.183,.55,.113,0)
