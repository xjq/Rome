"""Clothed adult street residents. The fitted CC0 fragments are local build inputs."""
from geometry import *
from pathlib import Path
import json

SOURCE=Path(__file__).resolve().parents[1]/'data/residents'
PEOPLE=json.loads((SOURCE/'index.json').read_text())
DYES={'oat':(.98,.85,.63),'madder':(.51,.081,.051),'indigo':(.114,.224,.277),
      'weld':(.934,.544,.16),'moss':(.273,.334,.218),'flax':(.795,.593,.331),
      'winecloth':(.343,.055,.047),'white':(1,.974,.88)}
for key,(r,g,b) in DYES.items():STYLE['robe_'+key]=('linen_weave',(r*1.84,g*1.47,b*1.061),.38,.933,0)
STYLE['hide']=('old_oak',(.375,.233,.146),.675,.68,0)
STYLE['buckle']=(None,(.482,.31,.115),1,.34,.79)
STYLE['umber_strand']=(None,(.029,.014,.008),1,.516,0)
STYLE['chestnut_strand']=(None,(.074,.034,.016),1,.484,0)
for p in PEOPLE:
    for key,source,tint,rough in [('skin',p['skin'],(.795,.643,.513),.49),('hair',p['hair'],(.978,.691,.512),.56),
            ('iris','eyes',(1,.94,.81),.156),('brow','brows',(.289,.186,.124),.75)]:
        STYLE['face_'+source]=('citizens/'+source,tint,1,rough,0)

def hairstyle(name):
    return name.startswith(('face_short','face_afro','face_bob','face_braid','face_brows'))

def complexion(name):
    return name.startswith(('face_young','face_middleage','face_old'))

def resident_variant(x,y):
    return (round(x*100)*31+round(y*100)*43)%7<3

def loft(g,material,rings,closed=True):
    n=len(rings[0])
    g.surface(material,[tuple(v) for ring in rings for v in ring],
        [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
         for i in range(len(rings)-1) for j in range(n if closed else n-1)])

def tube(g,key,centres,radii,n=10):
    rings=[]
    axis=np.array([1.,0,0])
    pts=np.asarray(centres)
    for i,(p,r) in enumerate(zip(pts,radii)):
        t=pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]
        t=t/max(1e-8,np.linalg.norm(t))
        if abs(np.dot(t,axis))>.99:axis=np.array([0.,0,1])
        v=np.cross(t,axis)
        v/=max(1e-8,np.linalg.norm(v))
        axis=np.cross(v,t)
        rings.append([p+(axis*cos(j*tau/n)+v*sin(j*tau/n))*r for j in range(n)])
    loft(g,key,rings)

def sandals(g,d,ankle_lace=True):
    for name in ('r-','l-'):
        # Layered leather sole, crossing straps and an ankle lace.
        x,y,z=d[name+'foot']
        for z0,z1,w in [(.001,.018,.063),(.018,.027,.059)]:
            loft(g,'hide',[[(x+cos(t)*w*(1-.119*sin(t)),y-.074+.14*sin(t),z2)
                    for t in [i*tau/32 for i in range(32)]] for z2 in (z0,z1)])
        for k in [-1,1]:
            tube(g,'hide',[(x+k*.048,y-.158,.018),(x+k*.04,y-.145,.051),
                           (x-k*.033,y-.092,.074),(x-k*.045,y-.069,.019)],[.009]*4)
        if ankle_lace:
            tube(g,'hide',[(x+.042*cos(t),y+.051*sin(t),.079+.003*cos(t*2)) for t in [i*tau/24 for i in range(25)]],[.009]*25)

def dress(g,d,id,female):
    cloth,trim=[('oat','madder'),('indigo','flax'),('weld','winecloth'),('flax','white'),
                ('moss','oat'),('madder','weld'),('oat','indigo'),('white','winecloth')][id]
    cloth='robe_'+cloth
    trim='robe_'+trim
    # Contours from hem to neck. Tighter folds produce the bloused volume over the belt.
    hem=.157 if female else .576
    width=.209 if female else .245
    rows=[(hem,.255,.201,.018),(hem+.012,.255,.201,.018),(hem+.038,.251,.198,.018),
          (hem+.044,.252,.197,.018),(.73,.221,.165,.014),(.91,.209,.152,.011),
          (1.006,.179,.137,.012),(1.049,.158,.121,.009),(1.065,.158,.121,.007),
          (1.046,.184,.142,.012),(1.069,.199,.148,.017),(1.13,.18,.141,.014),
          (1.212,.179,.145,.013),(1.314,.194,.153,.01),(1.369,width*.96,.135,.007),
          (1.41,width,.107,.006),(1.445,.188,.095,.006),(1.466,.111,.081,.004),
          (1.471,.092,.075,.004),(1.472,.071,.067,.002),(1.446,.059,.055,.002)]
    if female:rows[4:4]=[(.348,.243,.187,.018),(.496,.231,.181,.013),(.62,.221,.167,.012)]
    n=112
    def section(z,a,b,r):
        row=[]
        for j in range(n):
            t=j*tau/n
            phase=sin(z*7+t*3+id)*.71+id*1.25
            fold=r*(sin(t*15+phase)*.82+.42*sin(t*22-phase)+.16*cos(t*34+phase))
            sag=.012*cos(3*t+id)+.006*cos(7*t+z*5)+.008*sin(2*t+id)
            if z>1.44:sag-=max(0,-sin(t))**4*.034
            if 1.02<z<1.073:sag*=.39
            row.append(((a+fold)*cos(t),-.02+(b+fold)*sin(t),z+sag))
        return row
    rings=[section(*params) for params in rows]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        loft(g,trim if i in (1,len(rows)-3) else cloth,[a,b])
    # Woven vertical clavi run down the front and back, following the folds.
    for j in (n//4-9,n//4+9,3*n//4-9,3*n//4+9):
        loft(g,trim,[[(x*1.011,y*1.014,z) for x,y,z in ring[j-1:j+2]] for ring in rings[2:-3]],False)
        # Supple piping follows both sides of the woven bands and meets the neck trim.
        for edge in (j-1,j+1):
            seam=[(x*1.014,y*1.016,z) for x,y,z in (ring[edge] for ring in rings[2:-2])]
            tube(g,trim,seam,[.00145]*len(seam),5)
    tube(g,trim,rings[-2]+[rings[-2][0]],[.0023]*(n+1),6)
    loft(g,'hide',[section(z,.192,.149,.001) for z in (1.004,1.033,1.051)])
    g.box('buckle',0,-.172,1.017,.058,.014,.039)
    g.box('hide',0,-.18,1.024,.042,.009,.022)
    for name,sign in [('r-',-1),('l-',1)]:
        a,b,c=d[name+'arm']
        # Loose short sleeve. Rotation follows the anatomical shoulder and elbow.
        vec=b-a
        axis=vec/np.linalg.norm(vec)
        u=np.cross(axis,[0.,1.,0.]);u/=np.linalg.norm(u)
        v=np.cross(axis,u)
        rings=[]
        for t,r in [(-.21,.004),(-.166,.046),(-.064,.078),(.114,.092),(.37,.09),(.648,.095),(.775,.096),(.856,.097),(.88,.092),(.835,.075)]:
            ring=[]
            for j in range(54):
                ang=j*tau/54
                off=(u*cos(ang)+v*sin(ang))*(r+.003*sin(14*ang+t*2)+.006*sin(7*ang-t))
                ring.append(a+t*vec+off+np.array([0,0,.009*cos(ang*4)*max(.16,t)]))
            rings.append(ring)
        for i in range(len(rings)-1):loft(g,trim if i==6 else cloth,rings[i:i+2])
    sandals(g,d)
    if id in (1,3,5,6):
        # A woven palla runs from one hip over the opposite shoulder, then down the back.
        # Follow the tunic itself so that the folds touch the chest and leave both arms free.
        sign=1 if id in (1,6) else -1
        def front(z,x):
            d=.16 if z<1.34 else .156-max(0,z-1.34)*.59
            breadth=.185 if z<1.34 else .223
            return d*sqrt(max(.135,1-(x/breadth)**2))+.017
        panels=[]
        for j in range(41):
            s=j/40
            row=[]
            for i in range(21):
                t=i/20
                k=sin(t*pi*5+sin(s*7)*.49)*.006+.004*cos(t*18+s*13)
                x=sign*(-.163+.308*s+(.137-.047*s)*(t-.5))
                z=1.028+.393*s-.06*sin(pi*s)+.041*(.5-t)
                y=-.02-min(.17,max(front(z,x),.103))-.005-k
                row.append((x,y,z))
            panels.append(row)
        for j in range(1,25):
            s=j/24
            row=[]
            for i,(x,y,z) in enumerate(panels[40]):
                t=i/20
                row.append((x+sign*.01*sin(pi*s),-.02+(y+.02)*cos(pi*s),
                            z+.044*sin(pi*s)+.004*sin(t*17)*sin(pi*s)))
            panels.append(row)
        for j in range(39,-1,-1):
            panels.append([(x,-.04-y,z) for x,y,z in panels[j]])
        loft(g,trim,panels,False)
        for j in (1,18):
            loft(g,cloth,[[(x,y*1.008,z+.001) for x,y,z in row[j:j+2]] for row in panels],False)
        x,y,z=panels[35][11]
        g.ellipsoid('buckle',x,y-.01,z,.024,.013,.024,14)
    if id in (0,2,4,7):
        g.ellipsoid('hide',-.145,-.127,.962,.072,.049,.086,16)
        g.ellipsoid('buckle',-.146,-.173,.976,.009,.005,.009,10)

def hair_detail(g,d,id):
    """Follow the fitted hair surface with tapered fine strands and a few flyaways."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    if id not in (0,1,3,5,6,7):return
    tree=BVHTree.FromPolygons(d['hair_v'].tolist(),d['hair_q'].tolist())
    rng=random.Random(893+id)
    # Cast back onto the actual cut from a fan around the crown. Each lock
    # tapers into the base mesh. Split at holes instead of bridging the ears.
    eye=d['eyes_v'].mean(axis=0)
    root=Vector((eye[0]*.27,eye[1]*.354,1.638))
    for i in range(235 if id in (1,5,6) else 135):
        az=rng.uniform(0,tau)
        start=rng.uniform(.02,.72)
        fall=rng.uniform(.75,1.71)
        sweep=rng.uniform(-.08,.08)-.37*sin(az)
        lift=rng.uniform(.00046,.0047)
        width=rng.uniform(.00016,.00046)
        ribbon=[]
        for j in range(17):
            t=j/16
            a=az+sweep*t+.024*sin(7*t+az)
            b=start+t*fall
            direction=Vector((cos(a)*sin(b),sin(a)*sin(b),cos(b)))
            p,_,_,_=tree.ray_cast(root+direction*.228,-direction,.183)
            if p is None or (ribbon and (p-ribbon[-1][1]).length>.022):break
            ribbon.append((direction,p))
        if len(ribbon)<6:continue
        points=[]
        for j,(direction,p) in enumerate(ribbon):
            s=sin(pi*j/(len(ribbon)-1))
            c=p+direction*(lift*s-.00018)
            cross=direction.cross(ribbon[min(j+1,len(ribbon)-1)][1]-ribbon[max(j-1,0)][1]).normalized()
            points.append([tuple(c+cross*side*width*(.05+s)) for side in (-1,1)])
        loft(g,'chestnut_strand' if i%6==0 else 'umber_strand',points,False)
    for i in range(152):
        side=-1 if (id in (1,5,6) and i%5!=1) else rng.choice([-1,1])
        a=rng.uniform(-.033,.046)
        radius=rng.uniform(.00019,.00048)
        drop=rng.uniform(.049,.145)
        height=rng.uniform(1.704,1.752)
        arc=rng.uniform(.047,.123)
        pts=[]
        for j in range(19):
            t=j/18
            x=a+side*arc*sin(1.45*t)
            z=height-drop*t**1.55
            p,_,_,_=tree.ray_cast(Vector((x,-.38,z)),Vector((0,1,0)),.363)
            if p is None or p.y>-.047 or pts and abs(p.y-pts[-1][1])>.021:
                if pts:break
                continue
            pts.append((p.x,p.y-.0004-.0014*sin(pi*t),p.z))
        if len(pts)<5:continue
        tube(g,'chestnut_strand' if i%8==1 else 'umber_strand',pts,
             [radius*(.12+.9*sin(pi*j/(len(pts)-1))) for j in range(len(pts))],3)

class Citizen(Builder):
    def __init__(self,id):
        super().__init__(False,501+id)
        self.id=id
    def fit(self,d,person):
        dress(self,d,self.id,person['female'])
        hair_detail(self,d,self.id)

    def objects(self,collection,name):
        with np.load(SOURCE/(str(self.id)+'.npz')) as source:
            d=dict(source)
        person=PEOPLE[self.id].copy()
        self.fit(d,person)
        objs=super().objects(collection,name)
        import bmesh
        for ob in objs:
            if 'robe_' in ob.name:
                bm=bmesh.new()
                bm.from_mesh(ob.data)
                bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
                bm.to_mesh(ob.data)
                bm.free()
        for k,key in [('body',person['skin']),('eyes','eyes'),('hair',person['hair']),('brows',person.get('brows','brows'))]:
            m='face_'+key
            mesh=bpy.data.meshes.new(name+'.'+m)
            mesh.from_pydata(d[k+'_v'].tolist(),[],d[k+'_q'].tolist())
            mesh.update()
            mesh.materials.append(material(m))
            tex=mesh.uv_layers.new()
            tex.data.foreach_set('uv',d[k+'_uv'].ravel())
            obj=bpy.data.objects.new(mesh.name,mesh)
            collection.objects.link(obj)
            objs.append(obj)
        for obj in objs:
            obj.data.polygons.foreach_set('use_smooth',np.ones(len(obj.data.polygons),dtype=bool))
            obj.data.update()
        return objs
