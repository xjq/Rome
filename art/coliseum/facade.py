from .orders import *

LEVELS=[(0,10.6,0,7.05,2.35),(10.6,11.34,1.51,6.45,2.1),(21.94,11.37,1.57,6.4,2.11)]
WIDTH=6.665

def masonry(g,j):
    _,h,pod,opening,ent=LEVELS[j]
    crown=h-ent
    spring=pod+opening-2.1
    # Ashlar courses, split at the centre line of the pier shared by adjacent bays.
    for side in [-1,1]:
        x=side*(WIDTH/2+2.1)*.5
        width=WIDTH/2-2.1
        for row in range(8):
            dz=spring/8
            g.block(g.tint(),x,0,row*dz,width+.031,2.70,dz-.006,hole=g.ruin and g.rng.random()<.53)
        for v,w,d,k in [(-.26,.02,.08,.081),(-.178,.157,.22,.115),(-.063,.238,.285,.11)]:
            g.box('f_crema',x,0,spring+v,width+w,2.7+d,k)
    if j:
        g.block(g.tint(),0,0,0,4.19,2.66,pod-.165)
        g.box('f_lapis',0,-.049,pod-.17,4.31,2.85,.171)
        g.block('f_crema',-WIDTH/2,-1.45,0,1.379,.887,pod-.145)
        g.box('f_lapis',-WIDTH/2,-1.45,pod-.145,1.55,1.12,.145)
    # Cut stones fan out from the spring to the rectangular architrave.
    g.radial_arch(None,0,0,spring,2.1,2.856,.446,17)
    # A recessed mortar bed prevents daylight leaking between the stones.
    g.arch_shell('f_mortar',0,0,spring,2.125,2.314,crown-spring-.01,17)
    angles=sorted(set([pi*i/17 for i in range(18)]+[atan2(crown-spring,WIDTH/2),pi-atan2(crown-spring,WIDTH/2)]))
    for left,right in zip(angles,angles[1:]):
        pts=[]
        for a in [left+.0016,right-.0016]:
            r=min((crown-spring)/max(1e-7,sin(a)),(WIDTH/2+.026)/max(1e-7,abs(cos(a))))
            for length,v in [(2.538,-1.348),(r,-1.348),(r,1.34),(2.538,1.34)]:
                pts.append((length*cos(a),v,spring+length*sin(a)))
        material=g.tint()
        faces=[(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]
        if g.ruin and g.rng.random()<.24:
            front=[Vector(pts[k]) for k in (0,1,5,4)]
            rim=[p.lerp(front[(i+1)%4],v) for i,p in enumerate(front) for v in (0,.5)]
            center=sum(rim,Vector())*.125
            points=rim[:]
            for f,d in ((.103,.001),(.083,.044),(.052,.13)):
                points.extend(center+(p-center).normalized()*f*g.rng.uniform(.68,1.28)+Vector((0,d,0)) for p in rim)
            g.surface(material,points,[(k+i,k+(i+1)%8,k+8+(i+1)%8,k+8+i) for k in (0,8,16) for i in range(8)])
            g.quad('f_black',*points[-8:])
        else:faces.append((0,1,5,4))
        g.surface(material,pts,faces)
    # Split projecting fascia, frieze and cornice. Small dentils on the upper orders.
    z=crown
    for a,b,d in [(0,.086,3.83),(.086,.171,3.88),(.171,.212,3.97),(.212,.277,4.09),
                  (.277,.325,4.26),(.325,.635,3.66),(.635,.702,3.9),(.702,.751,4.03),
                  (.751,.82,3.92),(.82,.873,4.21),(.873,.956,4.33),(.956,1,4.48)]:
        for u in range(2):
            g.block(g.tint(),(u-.5)*WIDTH/2,0,z+ent*a,WIDTH/2+.088,d,ent*(b-a)-.003,.012 if not g.ruin else .022)
    if j:
        for u in range(14):
            if g.ruin and g.rng.random()<.14:continue
            g.box('f_crema',(u-6.5)*WIDTH/14,-2.014,z+ent*.748,.239,.308,.169)

def clipeus(g):
    # Bronze repoussé shield, raised bosses and two rings of rivets.
    for rad,d,mat in [(1.42,.105,'f_patina'),(1.31,.163,'f_copper'),(1.2,.199,'f_patina'),(1.14,.25,'f_copper'),(.48,.347,'f_patina'),(.31,.428,'f_copper')]:
        g.ellipsoid(mat,0,0,0,rad,d,rad,28)
    for i in range(24):
        t=tau*i/24
        g.ellipsoid('f_copper',1.361*cos(t),-.097,1.361*sin(t),.047,.046,.047,6)
        g.tube('f_patina',[(r*cos(t),-.23+.082*(r-.51),r*sin(t)) for r in (.54,1.07)],.02,5)

def attic(g,window):
    # Upper wall steps back above the third entablature.
    for k in range(17):
        count=3 if k%2 else 4
        z=.76*k
        if window and 5<=k<10:
            for s in [-1,1]:g.block(g.tint(),s*(WIDTH+1.8)*.25,0,z,(WIDTH-1.8)/2+.065,2.51,.755,hole=g.ruin and g.rng.random()<.21)
        else:
            for b in range(count):
                w=WIDTH/count
                g.block(g.tint(),(b-(count-1)/2)*w,0,z,w+.006,2.51,.755,hole=g.ruin and g.rng.random()<.155)
    if window:
        for z in (3.622,7.61):g.block('f_crema',0,-1.31,z,2.39,.51,.189)
    for j in range(15):
        g.block(g.tint(),-WIDTH/2,-1.36,.46+j*.791,1.08,.446,.788,hole=g.ruin and g.rng.random()<.16)
    for z,w,d,h in [(0,1.58,.9,.33),(.32,1.39,.65,.195),(12.29,1.21,.62,.15),(12.44,1.58,.82,.49)]:
        g.box('f_lapis',-WIDTH/2,-1.36,z,w,d,h)
    for z,d,h in [(0,3.44,.32),(.33,3.19,.26),(9.12,2.79,.215),(9.36,3.06,.197),
                  (12.88,3.52,.32),(13.22,3.77,.19),(13.43,4.1,.45),(13.89,4.44,.24),(14.15,3.39,.36)]:
        g.block(g.tint(),0,0,z,WIDTH+.148,d,h)
    for i in [-1,0,1]:
        x=WIDTH*i/3
        for z,w,d,h in [(9.49,.64,.89,.27),(9.76,.77,1.27,.35),(10.1,.86,1.46,.28)]:
            g.block('f_crema',x,-1.52,z,w,d,h)
        if not g.ruin:
            g.cyl('f_oak',x,-1.994,10.36,.108,10.11,10,.081)
            for level in [11,14.19,19.98]:g.cyl('f_iron',x,-1.994,level,.131,.168,10)

def stern(g):
    # Radial brick buttress on the eastern break, openings on its inner return.
    for z,h,w,d in [(0,5,12,12),(5,32,9,9),(37,10.7,6,7)]:
        g.box('f_bond',0,4,z,w,d,h)
    g.surface('f_bond',[(-17,y,0) for y in (-.5,7)]+[(-2,y,h) for h in (0,47.6) for y in (-.5,7)],
              [(0,2,4),(1,5,3),(0,4,5,1),(2,3,5,4),(0,1,3,2)])
    for j in range(4):
        with g.at(0,8.5,1+j*8.8,pi/2):
            g.box('f_umbria',0,0,0,2.47,9,5)
            g.arch('f_bond',0,0,0,2.5,9,5,.82,12,'f_crema')

def fabric(g,i,t,k):
    # Shallow catenary of each triangular strip, with foot ropes and radial stays.
    def point(frac,v):
        a=t+(k-t)*frac
        d=21*v
        return (*xy(94.66-d,a),52-5.48*v-1.21*sin(pi*v)-.32*sin(pi*v)*abs(sin(frac*2*pi)))
    for n in range(2):
        for u in range(4):
            for j in range(7):
                pts=[point(n*.5+.496*(u+di)/4,(j+dj)/7) for di,dj in ((0,0),(1,0),(1,1),(0,1))]
                g.quad('linen',*pts)
        g.tube('f_rope',[point(.5*n,j/7) for j in range(8)],.043,5)
        g.tube('f_rope',[point(.5*n,1),point(.5*n+.5,1)],.072,5)

def exterior(g):
    base=.6
    for i in range(80):
        x,y,a,w=bay(92.65,i)
        # A complete four-storey northern screen, plus filled masonry and repair bays.
        if g.ruin and not 2<=i<=39:continue
        with g.at(x,y,base,a):
            if g.ruin and i==2:
                stern(g)
                continue
            for j,(z,h,pod,_,ent) in enumerate(LEVELS):
                if g.ruin and i>=37 and j>39-i:continue
                if g.ruin and i>36:
                    g.arcade('f_bond',0,0,z,w,3,h,1,2.5,'f_crema')
                    g.box('f_lapis',0,0,z+h-.59,w+.21,3.64,.59)
                    continue
                g.place('Arcade%d.%d'%(j,i%(3 if g.ruin else 2)),lambda unit:masonry(unit,j),z=z,sx=w/WIDTH)
                g.place('Order%d.%d'%(j,i%3 if g.ruin else 0),lambda unit:column(unit,j,h-pod-ent),-w/2,-1.376,z+pod)
                if g.ruin and i<=4:
                    g.box('f_bond',0,-.958,z,w-.1,.23,h-.4)
                elif j==0 and i%20:
                    number=(i+19-i//20-1)%76+1
                    g.block('f_crema',0,-1.369,7.591,2.23,.077,.591,.011)
                    g.label(roman(number),0,-1.416,7.894,.485,'f_mortar' if g.ruin else 'bronze')
                elif j and not g.ruin and i not in (20,60):
                    g.block('f_lapis',0,-.475,z+pod,1.586,1.456,.496,.031)
                    pose=(i+j+1)%3
                    g.place('Effigy%d'%pose,lambda unit:statue(unit,pose),0,-.491,z+pod+.494,angle=.18*sin(i*1.76+j))
            if not g.ruin or i<=36:
                g.place('Attic%d'%(i%4),lambda unit:attic(unit,i%2==0),z=33.31,sx=w/WIDTH)
                if i%2 and not g.ruin:g.place('Shield',clipeus,0,-1.305,39.01)
        if not g.ruin and (4<=i<36 or 48<=i<57):fabric(g,i,theta(i-.5),theta(i+.5))
