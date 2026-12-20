"""Shared masonry, roof and statuary for the Forum Romanum, in metres."""
from geometry import *
from coliseum.kit import LinkedMasonry
from coliseum.orders import statue,CASTS
from rotunda.orders import foot,capital
from housing import pitcher

class Forum(LinkedMasonry):
    prefix='Forum.'

STYLE.update({
    'fr_lime':('milk',(.992,.893,.717),3.57,.842,0),
    'fr_red':('milk',(.44,.067,.032),2.74,.864,0),
    'fr_black':('pantheon/granite',(.129,.14,.148),2.88,.65,0),
    'fr_pine':('flavian/timber',(.51,.295,.155),2.09,.788,0),
    'fr_green':('flavian/porous',(.09,.19,.157),1.09,.486,.59),
    'fr_gold':('milk',(1.016,.563,.128),1.13,.357,.666),
    'fr_bronze':('milk',(.48,.247,.099),1.58,.438,.61),
    'fr_slate':('basalt',(.512,.51,.523),3.71,.76,0),
    'fr_marble':('pantheon/phrygia',(1,.955,.84),3.57,.51,0),
    'fr_water':('milk',(.061,.374,.326),2.85,.171,.287),
    'fr_cotta':('milk',(.612,.157,.064),2.51,.854,0)
})

def course(g,x,y,z,w,d,h,m='marble'):
    for dh,b,t in [(0,.12,.24),(.24,0,.39),(.63,.27,.16),(.79,.46,.21)]:
        g.box(m,x,y,z+h*dh,w+b,d+b,h*t+.002)

def carving(g):
    m='f_weather' if g.ruin else 'marble'
    for ring in range(2):
        for j in range(8):
            with g.at(angle=(j+.5*ring)*pi/4):
                g.tube(m,[(0,-.691,.158+ring*.245),(0,-.761,.461+ring*.346),
                        (0,-.859,.612+ring*.38),(0,-.995,.586+ring*.379)],
                        [.054,.164,.173,.018],8)
                for s in (-1,1):
                    g.tube(m,[(0,-.737,.205+ring*.31),(s*.138,-.78,.34+ring*.335),(s*.244,-.835,.421+ring*.36)],
                            [.071,.096,.009],6)
    for j in range(4):
        with g.at(angle=j*pi/2):
            for s in (-1,1):
                g.tube(m,[(s*.37,-.661,.75),(s*.51,-.773,1.151),(s*.78,-.921,1.376),
                          (s*.994,-.98,1.37),(s*1.045,-.972,1.204),(s*.934,-.954,1.117),
                          (s*.87,-.955,1.21),(s*.934,-.982,1.262)],[.11,.123,.078,.071,.062,.056,.04,.031],7)
            g.ellipsoid(m,0,-.918,1.491,.117,.103,.11,9)

def column(g,x,y,z,h,m='marble',fluted=False,order='cor',ratio=1):
    # Shafts, abaci and carved details are separately shared across all buildings.
    k=h/14.322
    s=k*ratio
    if order=='cor':
        g.place('Base',foot,x,y,z,0,s,s,k)
        def post(q):
            n=96 if fluted else 32
            pts=[]
            for level,r in [(0,.772),(.067,.779),(.193,.743),(3.47,.732),(7.832,.702),
                          (11.64,.654),(11.699,.72),(11.771,.72),(11.846,.661)]:
                for i in range(n):
                    v=r-(.06 if fluted and i%4 in (1,2) and .1<level<11.65 else 0)
                    pts.append((v*cos(tau*i/n),v*sin(tau*i/n),level))
            q.skin(m,pts,[(a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i) for a in range(0,len(pts)-n,n) for i in range(n)])
        g.place(('Fluted' if fluted else 'Shaft')+m,post,x,y,z+k*.82,0,s,s,k)
        for name,fn in [('Abacus',capital),('Acanthus',carving)]:
            g.place(name,fn,x,y,z+12.662*k,0,s,s,k)
    else:
        def ionic(q):
            q.column(0,0,0,10,.636,m,1 if order=='ion' else 0,1)
            if order=='ion':
                for sign in (-1,1):
                    for face in (-1,1):
                        with q.at(sign*.655,face*.596,9.495):
                            q.ellipsoid('marble',0,0,0,.295,.197,.291,12)
                            q.tube('marble',[(cos(t*.34)*(.277-.0068*t),face*.154,sin(t*.34)*(.277-.0068*t)) for t in range(34)],.046,6)
        g.place(order+m,ionic,x,y,z,0,h*.1*ratio,h*.1*ratio,h*.1)

def cast(g,x,y,z,h,pose=1,m='p_statuary',a=0):
    s=h/(CASTS[pose][2]+.169)
    def carved(q):
        statue(q,pose,'mid',stone=m,metal='fr_bronze')
        q.block('marble',0,0,0,1.39,1.318,.182,.028)
    g.place('EffigyForum'+str(pose)+m,carved,x,y,z,a,s,s,s)

def plinth(g,x,y,z,w,d,h,m='fr_marble'):
    g.block('f_crema',x,y,z,w,d,h*.146,.032)
    g.block('marble',x,y,z+h*.146,w*.923,d*.923,h*.083,.021)
    g.block(m,x,y,z+h*.228,w*.818,d*.818,h*.594,.032,g.ruin)
    course(g,x,y,z+h*.817,w*.845,d*.845,h*.183,'aged' if g.ruin else 'marble')

def broken(g,x,y,z,h,r,m='f_weather'):
    with g.at(x,y,z):
        g.block('f_lapis',0,0,0,r*2.57,r*2.57,.226,.056,True)
        g.cyl('aged',0,0,.212,1.15*r,.144,20)
        n=15
        pts=[]
        tilt=g.rng.uniform(-.28,.28)
        for row in range(3):
            for k in range(n):
                a=k*tau/n
                rad=r*(1 if row<2 else g.rng.uniform(.767,.984))
                top=max(.426,h+tilt*sin(a)+g.rng.uniform(-.119,.118))
                pts.append((rad*cos(a),rad*sin(a),[.342,max(.37,h-.41),top][row]))
        g.surface(m,pts,[(i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n) for i in (0,n) for j in range(n)]+[tuple(range(2*n,3*n))])

def tiled(g,w,d,z,rise,mat='tile'):
    g.roof(0,0,z,w,d,rise,mat,'fr_lime')
    # Convex tile caps, ridge and projecting eaves cast a fine shadow at grazing angles.
    count=ceil(d/.537)
    for side in (-1,1):
        for j in range(count):
            y=(j+.5-count*.5)*d/count
            g.beam('fr_cotta' if mat=='tile' else mat,(side*w*.518,y,z+.291),(0,y,z+rise+.291),.086,.061)
        g.box('marble',side*w*.511,0,z-.118,.344,d+.66,.245)
    g.box(mat,0,0,z+rise+.23,.431,d+.62,.207)

def door(g,x,y,z,w,h,m='fr_pine'):
    g.box('f_black',x,y,z,w,.196,h)
    for s in (-1,1):
        pos=x+s*w*.247
        g.box(m,pos,y-.113,z,w*.485,.119,h-.019)
        for j in range(3):
            v=z+h*(.053+.314*j)
            g.box('fr_bronze',pos,y-.178,v,w*.415,.046,h*.266)
            g.box(m,pos,y-.208,v+.066,w*.374,.042,h*.263-.116)
        g.box('fr_marble',x+s*(w*.5+.1),y-.119,z,.241,.491,h+.247)
        g.ellipsoid('fr_gold',x+s*.132,y-.251,z+h*.445,.094,.061,.097,8)
    course(g,x,y-.097,z+h,w+.57,.589,.343)

def grille(g,x,y,z,w,h):
    g.box('fr_black',x,y,z,w,.157,h)
    for i in range(-2,3):g.box('fr_bronze',x+i*w*.179,y-.103,z,.042,.063,h)
    for i in range(1,5):g.box('fr_pine',x,y-.137,z+i*h/5,w,.062,.065)
    for s in (-1,1):
        g.box('marble',x+s*w*.5,y-.069,z,.153,.217,h)
        g.box('marble',x,y-.107,z+(h if s>0 else -.14),w+.413,.394,.168)
