"""Engaged orders of the Flavian facade and marble figures in the upper arches."""
from .kit import *
from pathlib import Path
from mathutils import Euler

def volute(g,x,y,z,r,m):
    path=[]
    for i in range(36):
        t=1.5*pi-i*.314
        v=r*(1-i/40)
        path.append((x+v*cos(t),y,z+v*sin(t)))
    g.ellipsoid(m,x,y+.039,z,r,.082,r,12)
    g.tube(m,path,.032,6)
    g.ellipsoid(m,x,y-.035,z,.054,.044,.054,9)

def leaf(g,z,h,r,m):
    # Fluted surface composed of a rib, sinuses and lobes, curling over the bell.
    pts=[]
    for j in range(13):
        t=j/12
        w=.133*sqrt(max(.004,1-t**4))*(1+.22*cos(6*pi*t))
        for i in range(-3,4):
            u=i/3
            pts.append((w*u,-r-.133*t**3+.037*u*u-.018*cos(3*pi*u),
                        z+h*(t-.11*t**10-.053*abs(u))))
    g.skin(m,pts,[(k+i,k+i+1,k+i+8,k+i+7) for k in range(0,84,7) for i in range(6)])

def drum(g,mat,z,h,r,s,defect):
    # Cylindrical ashlar laid in horizontal courses. One irregular, recessed clamp scar.
    n=32
    pts=[]
    u=g.rng.choice((20,22,24,26))
    for i in range(n):
        a=tau*i/n
        for v,rad in [(z,r-.023),(z+.025,r),(z+h-.02,s),(z+h,s-.018)]:
            k=rad+g.rng.uniform(-.006,.006)*(2.2 if g.ruin else .55)
            pts.append((k*cos(a),k*sin(a),v))
    fs=[(4*i+k,4*((i+1)%n)+k,4*((i+1)%n)+k+1,4*i+k+1)
        for i in range(n) for k in range(3) if not (defect and u<=i<u+3 and k==1)]
    g.surface(mat,pts,[tuple(reversed(range(0,n*4,4))),tuple(range(3,n*4,4))])
    if not defect:
        g.skin(mat,pts,fs)
        return
    outer=[pts[u*4+1+j*4] for j in range(4)]+[pts[u*4+2+j*4] for j in reversed(range(4))]
    rings=[outer]
    scale=g.rng.uniform(.57,1.06)
    height=g.rng.uniform(.28,.741)
    for size,depth in [(.14,-.002),(.09,.034),(.073,.16)]:
        size*=scale
        ring=[]
        for i in range(8):
            t=(i-1.5)*pi/4-pi*.5
            a=(u+1.5)*tau/n+size*cos(t)/r
            rad=(r+s)*.5-depth
            ring.append((rad*cos(a),rad*sin(a),z+h*height+size*sin(t)*g.rng.uniform(.68,1.25)))
        rings.append(ring)
    rim=[u*4+1+j*4 for j in range(4)]+[u*4+2+j*4 for j in reversed(range(4))]
    fs.extend((rim[j],rim[(j+1)%8],len(pts)+(j+1)%8,len(pts)+j) for j in range(8))
    g.skin(mat,pts+rings[1],fs)
    for k in range(1,3):
        for j in range(8):g.quad(mat if k<2 else 'f_mortar',rings[k][j],rings[k][(j+1)%8],rings[k+1][(j+1)%8],rings[k+1][j])
    g.quad('f_black',*rings[-1])

def column(g,order,height):
    m='f_crema' if g.ruin else 'f_lapis'
    r=.532-.022*order
    g.block(m,0,0,0,r*2.53,r*2.55,.28)
    g.profile(m,[(.27,r*1.22),(.31,r*1.27),(.36,r*1.3),(.42,r*1.24),(.46,r*1.12),
                 (.49,r*1.12),(.53,r*1.03),(.57,r*1.11),(.62,r*1.12),(.67,r)])
    top=height-[.61,.826,1.14][order]
    for i in range(9):
        t,u=i/9,(i+1)/9
        def radius(v):return r*(1-.135*v+.026*sin(v*pi))
        drum(g,g.tint(),.67+t*(top-.67),(top-.67)/9-.004,radius(t),radius(u),g.ruin and g.rng.random()<.58)
    with g.at(z=top):
        g.profile(m,[(-.025,r*.87),(.034,r*.97),(.061,r*.99),(.093,r*.93),(.122,r*.873),
                     (.193,r*.876),(.214,r*1.014),(.245,r*1.021)])
        if order==0:
            g.profile(m,[(.23,.517),(.274,.539),(.327,.596),(.413,.646),(.457,.65)])
        elif order==1:
            g.profile(m,[(.23,.53),(.31,.604),(.46,.63),(.55,.621),(.66,.68)])
            for i in range(19):
                a=tau*i/19
                g.ellipsoid(m,.60*cos(a),.60*sin(a),.376,.059,.061,.091,6)
            for s in [-1,1]:volute(g,s*.493,-.562,.49,.204,m)
        else:
            g.profile(m,[(.22,.44),(.582,.47),(.852,.544),(.96,.637),(.99,.65)])
            for j in range(2):
                for i in range(9):
                    with g.at(angle=(i+.5*j-4)*.37):leaf(g,.14+.26*j,.54,.478+j*.033,m)
            for s in (-1,1):
                volute(g,s*.54,-.531,.862,.145,m)
                volute(g,s*.134,-.579,.871,.09,m)
            g.ellipsoid(m,0,-.648,.999,.099,.07,.091,8)
        h=height-top
        g.block(m,0,0,h-.176,1.398,1.361,.118,.015)
        g.block(m,0,0,h-.058,1.449,1.405,.058,.01)


# Drapery and anatomy after Oliver Laric's Three D Scans. These are analogues,
# not identifications of the lost works in the Flavian arches.
CASTS=[
    ('athena',(.42,.117,pi+.29),3.58),
    ('aule',(pi,0,pi+.28),3.34),
    ('zenobia',(0,0,-.27),3.46)
]

def statue(g,pose,level='full',*,stone='f_parian',plinth='f_alba',metal='f_copper'):
    name,angle,h=CASTS[pose]
    with np.load(Path(__file__).with_name(name+'-'+level+'.npz')) as scan:
        v=scan['v'] @ np.asarray(Euler(angle).to_matrix()).T
        v[:,2]-=v[:,2].min()
        v*=h/v[:,2].max()
        foot=v[v[:,2]<.19,:2]
        v[:,:2]-=(foot.min(axis=0)+foot.max(axis=0))*.5
        v[:,2]+=.169
        # The decimated casts contain a handful of coincident triangles.
        # Compare unordered indices but keep the original winding and face order.
        faces=scan['f']
        _,unique=np.unique(np.sort(faces,axis=1),axis=0,return_index=True)
        g.skin(stone,v.tolist(),faces[np.sort(unique)].tolist())
    # Add a mantle, forearm and a staff to the fragmentary right arm of Athena.
    if name=='athena':
        g.tube(stone,[(-.405,-.011,2.89),(-.515,-.046,2.63),(-.574,-.133,2.19),
                           (-.58,-.391,2.316),(-.612,-.688,2.618)],[.19,.173,.139,.126,.082],16)
        g.tube(stone,[(-.61,-.652,2.576),(-.607,-.698,2.708),(-.604,-.692,2.797)],[.081,.105,.071],14)
        for k in range(4):
            g.tube(stone,[(-.66,-.72,2.615+.042*k),(-.619,-.791,2.612+.042*k),(-.541,-.748,2.607+.042*k)],.026)
        g.cyl(metal,-.604,-.71,-.24,.029,4.02,14)
        g.cyl(stone,-.604,-.71,3.76,.098,.329,7,.004)
    if level=='full':
        g.block(plinth,0,0,0,1.41,1.36,.191,.021)
