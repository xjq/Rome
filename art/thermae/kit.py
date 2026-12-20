"""Shared Roman orders, cut stone, vaults, opus sectile and water edges."""
from roman_forum.kit import *
from rotunda.kit import crown
from .plan import plan

class Baths(LinkedMasonry):
    prefix='Thermae.'

    def distant(self):
        """Keep the skyline and omit the basement when viewing from across Rome."""
        proxy=Builder(self.ruin)
        shell={'f_bond','f_umbria','f_lapis','p_luna','f_weather','t_shell','p_pavonazzo',
               'tile','lead','fr_green','grass','t_water','p_giallo','fr_lime','p_rose'}
        for mat,(pts,faces) in self.parts.items():
            if mat not in shell:continue
            points=np.asarray(pts)
            quads=np.asarray([f for f in faces if len(f)==4],dtype=np.int32)
            if not len(quads):continue
            p=points[quads]
            span=np.ptp(p,axis=1)
            keep=(p[:,:,2].max(axis=1)>-.21)&((span.max(axis=1)>2.1)|(mat in ('lead','fr_green')))
            if not keep.any():continue
            ids,idx=np.unique(quads[keep].ravel(),return_inverse=True)
            proxy.surface(mat,points[ids],idx.reshape(-1,4).tolist())
        for name,tf in self.copies:
            if name.startswith('Shaft') or name.startswith('dor'):
                x,y,z=tf.translation
                h=tf.to_scale().z*(13.5 if name.startswith('Shaft') else 10)
                proxy.cyl('p_grey',x,y,z-.45,h*.058,h+.45,8,h*.045)
        return proxy

STYLE.update({
 't_wave':('thermae/nereid',(1.04,1,.934),4.8,.388,0),
 't_braid':('thermae/braid',(1,.967,.942),3.6,.34,0),
 't_gold':('thermae/aureus',(.98,.887,.842),5.1,.39,.29),
 't_mint':('pantheon/verde',(.79,1.11,1.08),2.72,.31,0),
 't_water':(None,(.045,.321,.336),2,.092,.235),
 't_stream':(None,(.207,.69,.712),1,.194,.223),
 't_glass':(None,(.745,.88,.87),1,.212,.026),
 't_mortar':('flavian/aggregate',(.555,.418,.315),2.51,.852,0),
 't_char':('flavian/fired',(.283,.171,.126),2.45,.973,0),
 't_light':(None,(1,.41,.036),1,.77,.12),
 't_clay':('flavian/fired',(.836,.352,.176),2.91,.861,0),
 't_honey':('pantheon/numidia',(1.24,.855,.616),2.615,.379,0),
 't_shell':('milk',(.932,.808,.631),4.48,.778,0),
 't_parchment':('linen_weave',(.99,.792,.561),.81,.788,0)
})
def ruin(g,x,y,w,d,h,z=0):
    # Exposed brick skin with a broken aggregate core, irregular crown and putlog holes.
    n=max(2,ceil(w/1.42))
    g.box('f_bond',x,y,z,w,d,h*.87)
    for j in range(n):
        k=g.rng.uniform(.875,1.09)*h
        a=x+(j-(n-1)/2)*w/n
        g.block('f_umbria' if j%4==2 else 'f_bond',a,y,z+h*.858,w/n+.006,d,k-h*.858,.101,True)
        g.block('t_mortar',a,y,z+k-.041,w/n,d*.945,g.rng.uniform(.115,.486),.077,True)
    for j in range(1,int(h*.392)):
        for s in (-1,1):
            for i in range(int(w/2)):
                g.box('t_char',x+(i+.5)*2-w/2,y+s*d/2,z+j*2.114,.187,.056,.22)

    for s in (-1,1):
        for j in range(1,int(h/3.4)+1):
            g.box('f_umbria',x,y+s*d/2,z+j*2.742,w,.104,.18)
        if w>4.2 and h>6.5:
            count=max(1,round(w/5.281))
            for j in range(count):
                a=x+(j-(count-1)*.5)*w/count
                with g.at(a,y+s*d/2,z,0 if s<0 else pi):
                    radius=w/count*.342
                    g.radial_arch('f_umbria',0,-.161,3.416,radius,.478,.459,18)
                    for t in (-1,1):g.box('f_umbria',t*(radius+.226),-.161,0,.479,.478,3.431)
                    for t in (0,.17):g.block('f_weather',0,-.29,t,w/count-.1,.891,.175,.043,True)
        for j in range(int(w/1.26)):
            a=x+g.rng.uniform(-.47,.47)*w
            g.block('t_mortar' if j%2 else 'aged',a,y+s*(d/2+.34),z,.621+.289*cos(j),.694,.227+.146*sin(a),.063,True)

def slab(g,x,y,w,d,holes=(),m='p_pavonazzo',z=0):
    # Partition the deck around the actual pool voids. No floor spans the water.
    rects=[(x-w/2,y-d/2,x+w/2,y+d/2)]
    for a,b,c,d0 in holes:
        pieces=[]
        for l,t,r,f in rects:
            u,v=max(l,a-c/2),max(t,b-d0/2)
            q,j=min(r,a+c/2),min(f,b+d0/2)
            if q<=u or j<=v:pieces.append((l,t,r,f));continue
            pieces.extend([(l,t,u,f),(q,t,r,f),(u,t,q,v),(u,j,q,f)])
        rects=pieces
    for l,t,r,f in rects:
        g.box(m,(l+r)/2,(t+f)/2,z-.412,r-l,f-t,.412)

def bench(g,x,y,a=0,w=3.35,oil=False):
    with g.at(x,y,0,a):
        for s in (-1,1):
            g.block('p_rose',s*(w*.5-.42),0,.018,.211,.551,.419,.044)
            course(g,s*(w*.5-.42),0,.047,.263,.59,.142,'p_giallo')
        g.block('p_floor',0,0,.422,w,.724,.127,.042)
        if oil:
            for j in range(3):
                g.block('linen',-.519,-.01*j,.552+j*.039,1.493,.571-.023*j,.046,.024)
                g.box('madder',.119-j*.009,-.01*j,.593+j*.039,.028,.571-.023*j,.006)
                g.tube('linen',[(.232,-.291+.002*j,.574+j*.039),(.232,.281-.021*j,.574+j*.039)],.022,14)
            g.tube('canvas',[(-1.1,-.235,.729),(-1.1,.235,.729)],.125,18)
            pitcher(g,.866,.069,.556,.508)
            # Curved strigil with a pierced grip and a concave metal blade.
            g.tube('fr_bronze',[(.357,-.217,.581),(.581,-.217,.581)],.024,16)
            for a in (.381,.405,.545,.562):
                g.tube('p_foil',[(a,-.217,.581),(a+.012,-.217,.581)],.027,16)
            g.band('p_foil',.317,-.218,.566,.047,.012,.024,22)
            edge=[]
            for i in range(27):
                t=i/26
                u=.576+.393*t
                h=.583+.079*sin(pi*t)**1.4
                edge.extend([(u,-.216+.037*k,h+.013*abs(k)) for k in (-1,0,1)])
            g.skin('p_gilt',edge,[(i,i+1,i+4,i+3) for i in range(78) if i%3!=2])
            for k in (0,2):g.tube('p_foil',edge[k::3],.004,6)
            for z,r in [(.609,.081),(.735,.109),(.793,.112),(.812,.111),(.971,.039)]:
                g.band('t_honey',.866,.069,z,r,.008,.009,40)

def revet(g,x,y,z,w,h,mat='t_mint'):
    # Recessed marble panels on the -Y face.
    n=max(1,round(w/2.8))
    g.box('p_porfire',x,y,z,w,.161,h)
    for j in range(n):
        with g.at(x+(j+.5-n/2)*w/n,y-.1,z):
            b=w/n
            g.box('p_giallo',0,0,.099,b-.107,.071,h-.198)
            g.box('p_luna',0,-.036,.21,b-.257,.057,h-.42)
            g.box(mat if j%2==0 else 'p_pavonazzo',0,-.068,.302,b-.407,.043,h-.604)
    for a in (0,h-.171):g.box('p_luna',x,y-.08,z+a,w,.326,.172)

def niche(g,x,y,z,w,h,pose,mat='p_porfire'):
    with g.at(x,y,z):
        r=w*.369
        g.band(mat,0,-.027,0,r+.118,.152,h-r,24,start=0,end=pi)
        g.box('p_giallo',0,r*.48,0,w,r*.98,.24)
        g.radial_arch('p_giallo',0,0,h-r,r,.341,.282,17)
        # Ribbed half-dome in the recess.
        for j in range(16):
            a=pi*j/16;b=a+pi/16
            for i in range(8):
                def p(t,k):
                    ang=k*pi/16
                    return (r*cos(ang)*cos(t),r*cos(ang)*sin(t),h-r+r*sin(ang))
                g.quad('p_giallo' if j%2 else 'p_luna',p(a,i),p(a,i+1),p(b,i+1),p(b,i))
        for s in (-1,1):
            g.box('p_luna',s*(r+.135),.032,0,.29,.497,h-r)
        plinth(g,0,-.223,0,r*1.191,r*1.163,.816)
        cast(g,0,-.258,.811,h*.664,pose)
        course(g,0,0,h+.225,w,.811,.272,'p_luna')

def window(g,w,h,z,frame='p_gilt'):
    # Glazed semicircular window, set at Y=0. Mullions follow the actual arch.
    r=w*.5
    g.radial_arch('p_luna',0,0,z+h,r,.473,.363,25)
    if h>.01:g.box('t_glass',0,0,z,w,.025,h)
    for i in range(32):
        a=i*pi/32;b=(i+1)*pi/32
        g.quad('t_glass',(0,0,z+h),(r*cos(a),0,z+h+r*sin(a)),(r*cos(b),0,z+h+r*sin(b)))
    n=max(3,int(w/1.362))
    for j in range(1,n):
        x=(j/n-.5)*w
        t=.181 if j%3==0 else .085
        g.box(frame,x,0,z,t,t*1.5,h+sqrt(r*r-x*x))
    for j in range(ceil((r+h)/1.453)):
        q=j*1.453
        g.box(frame,0,0,z+q,2*sqrt(max(.001,r*r-max(0,q-h)**2)),.154,.091)
    for x in (-r/3,r/3):
        g.box('p_luna',x,0,z,.26,.394,h+r*.95)

def jet(g,x,y,z,length,drop):
    pts=[(x,y-length*i/17,z-drop*(i/17)**2) for i in range(18)]
    g.tube('p_gilt',[(x,y+.28,z),(x,y,z)],.093,14)
    g.tube('t_stream',pts,[.054-.018*j/18 for j in range(18)],8)
    for k in range(3):g.band('t_stream',x,y-length,z-drop,.113+k*.134,.024,.014,27,ry=.143+k*.144)

def basin(g,w,d,h=.339,deep=.985,spout=False):
    # The pool has a bed, coping and submerged stone stairs even when drained.
    m='f_weather' if g.ruin else 'p_luna'
    if g.ruin:
        g.box('f_weather',0,0,-deep-.127,w,d,.13)
    else:
        # Only the immersed face carries tesserae. The underside faces the furnace.
        g.box('t_mortar',0,0,-deep-.127,w,d,.12)
        g.quad('t_wave',(-w/2,-d/2,-deep+.003),(w/2,-d/2,-deep+.003),
               (w/2,d/2,-deep+.003),(-w/2,d/2,-deep+.003))
    for s in (-1,1):
        for z,b,top in [(-deep,.394,h+deep), (h-.047,.473,.087),(h+.039,.562,.105)]:
            g.box(m,0,s*(d-.37)/2,z,w,b,top)
            g.box(m,s*(w-.37)/2,0,z,b,d-.61,top)
        for j in range(4):
            g.box('p_weather' if g.ruin else 'p_floor',s*(w/2-.56-.332*j),0,-deep,.336,d-.76,(deep+h)*(.83-.206*j))
    if g.ruin:return
    g.box('t_water',0,0,h-.132,w-.731,d-.731,.031)
    for s in (-1,1):
        g.box('p_porfire',0,s*(d-.817)/2,h-.038,w-.793,.081,.081)
        g.box('p_porfire',s*(w-.817)/2,0,h-.038,.081,d-.787,.081)
    if spout:
        g.block('t_honey',0,d*.5-.127,h+.137,1.327,.584,1.145,.065)
        g.ellipsoid('p_gilt',0,d*.5-.49,h+.825,.217,.136,.241,16)
        jet(g,0,d*.5-.712,h+.806,.61,.911)

def labrum(g,x,y,k=1):
    if g.ruin:return
    g.cyl('p_porfire',x,y,0,.544*k,.161*k,40)
    g.cyl('p_giallo',x,y,.16*k,.453*k,.66*k,40,.255*k)
    g.cyl('p_rose',x,y,.819*k,.34*k,.296*k,52,1.09*k)
    g.band('p_rose',x,y,1.11*k,1.09*k,.124*k,.183*k,52,dr=.079*k)
    g.cyl('t_water',x,y,1.204*k,1.022*k,.023*k,52)
    g.cyl('p_gilt',x,y,1.192*k,.085*k,.362*k,20)
    with g.at(x,y,1.48*k):jet(g,0,0,0,.474*k,.252*k)

def medallion(g,x,y,r,z=.021):
    with g.at(x,y,z):
        for i,(f,m) in enumerate([(1,'p_porfire'),(.948,'p_luna'),(.898,'p_verde'),(.684,'t_honey'),(.629,'p_rose')]):
            g.cyl(m,0,0,i*.002,r*f,.006,64)
        for j in range(24):
            with g.at(angle=j*pi/12):
                g.quad('p_giallo' if j%2 else 'p_luna',(r*.7,0,.012),(.786*r,-.083*r,.012),(.885*r,0,.012),(.786*r,.083*r,.012))
        for j in range(12):
            with g.at(angle=j*pi/6):
                g.quad('p_luna' if j%2 else 'p_verde',(.03*r,0,.015),(.29*r,-.074*r,.015),(.61*r,0,.015),(.29*r,.074*r,.015))
