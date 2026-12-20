"""Amphitheatre masonry, reusable profiles and shared meshes. Metres, +Z up."""
from geometry import *
from mathutils import Vector
from math import floor

# Dedicated maps avoid applying the city's small-scale brick bond to the great piers.
STYLE.update({
  'f_lapis':('flavian/tivoli',(1,.88,.70),2.42,.79,0),
  'f_crema':('flavian/tivoli',(.90,.735,.55),2.05,.81,0),
  'f_weather':('flavian/tivoli',(.705,.54,.39),1.83,.88,0),
  'f_alba':('flavian/ivory',(.94,.92,.86),3.5,.64,0),
  'f_bond':('flavian/fired',(.79,.69,.635),2.08,.92,0),
  'f_umbria':('flavian/fired',(.47,.4,.325),1.93,.93,0),
  'f_core':('flavian/aggregate',(.73,.66,.57),2.25,.96,0),
  'f_tufa':('flavian/porous',(.87,.698,.497),2.48,.91,0),
  'f_vault':('flavian/porous',(.64,.52,.405),2.35,.96,0),
  'f_mortar':('flavian/porous',(.33,.267,.193),1.95,.96,0),
  'f_oak':('flavian/timber',(.63,.4,.22),1.8,.79,0),
  'f_board':('flavian/timber',(.98,.83,.635),2.57,.77,0),
  'f_patina':('flavian/porous',(.078,.139,.106),2.22,.54,.62),
  'f_copper':('flavian/porous',(.70,.347,.097),1.2,.39,.73),
  'f_rope':('bark',(.89,.69,.43),.4,.92,0),
  'f_iron':(None,(.048,.042,.036),1,.52,.72),
  'f_parian':('plaster',(.98,.946,.853),1.72,.74,0),
  'f_seat':('marble',(.83,.78,.68),2.23,.57,0),
  'f_red':('plaster',(.39,.02,.009),1.2,.87,0),
  'f_black':(None,(.041,.024,.014),1,1,0)
})

def angle_grid(a,b):
    p=np.linspace(0,tau,2049)
    arc=np.r_[0,np.cumsum(np.hypot(np.diff(a*np.cos(p)),np.diff(b*np.sin(p))))]
    return np.interp(np.linspace(0,arc[-1],161),arc,p)

# Same spokes at every depth, with four unnumbered axial bays.
ANGLES=angle_grid(92.65,76.65)
def theta(i):
    j=int(round(i*2))
    return ANGLES[j%160]+tau*(j//160)

def xy(r,t):return r*cos(t),(r-16)*sin(t)
def at_radius(r,t,z):return (*xy(r,t),z)
def bay(r,i):
    p,q=xy(r,theta(i-.5)),xy(r,theta(i+.5))
    return ((p[0]+q[0])*.5,(p[1]+q[1])*.5,atan2(q[1]-p[1],q[0]-p[0]),hypot(q[1]-p[1],q[0]-p[0]))

def roman(n):
    # Additive fours can be read on the surviving facade.
    s=''
    for k,t in [(50,'L'),(40,'XL'),(10,'X'),(5,'V'),(1,'I')]:
        s+=t*(n//k)
        n%=k
    return s

class Mason(Builder):
    def __init__(self,ruin=False,seed=71):
        super().__init__(ruin,seed)
        self.smooth={}
        self.offset={}
        self._round=False
    def surface(self,m,points,faces):
        if m in ('f_crema','f_lapis','f_weather','f_alba','f_tufa'):
            i=len(self.parts.get(m,((),()))[0])
            self.offset.setdefault(m,[]).append((i,len(points)))
        if self._round:
            start=len(self.parts.get(m,((),()))[1])
            self.smooth.setdefault(m,[]).append((start,len(faces)))
        super().surface(m,points,faces)
    def skin(self,m,pts,fs):
        self._round=True
        self.surface(m,pts,fs)
        self._round=False
    def objects(self,collection,name):
        result=super().objects(collection,name)
        for o in result:
            if o.type!='MESH':continue
            mat=o.data.materials[0].name
            if mat in self.offset:
                # Different quarry cuts for each block, while preserving continuous
                # UV coordinates across its bevels and hand-cut recesses.
                uv=o.data.uv_layers.active.data
                tex=np.empty((len(uv),2),np.float32)
                uv.foreach_get('uv',tex.ravel())
                idx=np.empty(len(uv),np.int32)
                o.data.loops.foreach_get('vertex_index',idx)
                ids=np.zeros(len(o.data.vertices),np.int32)
                ids[[i for i,n in self.offset[mat]]]=1
                seq=ids.cumsum()[idx]
                tex[:,0]+=(seq*.754877666)%1
                tex[:,1]+=(seq*.56984029)%1
                uv.foreach_set('uv',tex.ravel())
            if mat not in self.smooth:continue
            mask=np.zeros(len(o.data.polygons),dtype=np.bool_)
            for i,n in self.smooth[mat]:mask[i:i+n]=True
            o.data.polygons.foreach_set('use_smooth',mask)
            o.data.update()
        return result
    def tint(self):
        return self.rng.choice(('f_lapis','f_crema','f_weather','f_weather') if self.ruin else
                               ('f_lapis','f_lapis','f_lapis','f_crema'))
    def profile(self,m,contour,n=32,rough=0):
        """Turn an ordered sequence of (height,radius) pairs around Z."""
        pts=[]
        for z,r in contour:
            for i in range(n):
                a=tau*i/n
                v=r+(self.rng.uniform(-rough,rough) if rough else 0)
                pts.append((v*cos(a),v*sin(a),z))
        self.skin(m,pts,[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for k in range(0,len(pts)-n,n) for i in range(n)])
        self.surface(m,pts[:n]+pts[-n:],[tuple(reversed(range(n))),tuple(range(n,2*n))])
    def tube(self,m,path,r,n=7):
        """Circular-section beam along a polyline with transported cross sections."""
        path=[Vector(p) for p in path]
        pts=[]
        u=Vector((0,1,0))
        for i,p in enumerate(path):
            t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            if abs(u.dot(t))>.992:u=Vector((1,0,0))
            v=t.cross(u).normalized()
            u=v.cross(t).normalized()
            size=r if isinstance(r,(int,float)) else r[i]
            for j in range(n):pts.append(tuple(p+size*(u*cos(tau*j/n)+v*sin(tau*j/n))))
        self.skin(m,pts,[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for k in range(0,len(pts)-n,n) for i in range(n)])
        self.surface(m,pts[:n]+pts[-n:],[tuple(reversed(range(n))),tuple(range(n,2*n))])
    def block(self,m,x,y,z,w,d,h,wear=None,hole=False):
        """Individually hewn ashlar. Real recesses connect face, throat and cavity floor."""
        if min(w,d,h)<=.005:return
        rr=self.rng.uniform
        wear=(.051 if self.ruin else .012) if wear is None else wear
        b=min(wear,w*.088,h*.12,d*.1)
        pts=[]
        with self.at(x,y,z+h/2):
            for dep,shrink in [(-d/2,b),(-d/2+b,0),(d/2-b,0),(d/2,b)]:
                a,c=w/2-shrink,h/2-shrink
                for i,j,k,l in [(-1,-1,1,0),(1,-1,-1,0),(1,-1,0,1),(1,1,0,-1),(1,1,-1,0),(-1,1,1,0),(-1,1,0,-1),(-1,-1,0,1)]:
                    v=b*rr(.33,1.49)
                    pts.append((i*a+k*v,dep+rr(-.18,.18)*b,j*c+l*v))
            faces=[(k+i,k+8+i,k+8+(i+1)%8,k+(i+1)%8) for k in (0,8,16) for i in range(8)]
            faces.append(tuple(reversed(range(24,32))))
            if hole and min(w,h)>.33:
                cx,cz=rr(-.17,.17)*w,rr(-.16,.16)*h
                rad=rr(.059,.14)*min(w,h,1)
                for layer,(dep,scale) in enumerate([(-.501*d,1.35),(-d*.5+rad*.35,.92),(-d*.5+min(.24,d*.8),.71)]):
                    for i in range(8):
                        a=i*pi/4-5*pi/8
                        v=rad*scale*rr(.7,1.26)
                        pts.append((cx+cos(a)*v,dep,cz+sin(a)*v*.82))
                for k,j in [(0,32),(32,40),(40,48)]:
                    faces.extend((k+i,k+(i+1)%8,j+(i+1)%8,j+i) for i in range(8))
                self.quad('f_black',*pts[-8:])
            else:faces.append(tuple(range(8)))
            self.surface(m,pts,faces)
    def radial_arch(self,m,x,y,z,r,d,width,n=17,bevel=.017):
        """Extruded annular voussoirs in XZ with a moulded projecting archivolt."""
        with self.at(x,y,z):
            for i in range(n):
                gap=.006/r
                a,b=pi*i/n+gap,pi*(i+1)/n-gap
                notch=self.rng.uniform(.027,.146) if self.ruin and self.rng.random()<.18 else 0
                rings=[(r,d/2),(r,-d/2+bevel),(r+bevel,-d/2),(r+width*.56,-d/2),
                       (r+width*.6,-d/2-.038),(r+width*.76,-d/2-.038),
                       (r+width*.81,-d/2-.073),(r+width*.97,-d/2-.073),(r+width,-d/2-.046),(r+width,d/2)]
                pts=[]
                for j,(radius,depth) in enumerate(rings):
                    for ang in [a,b]:
                        erosion=notch if j in (1,2,3,4,5) and ang==a else 0
                        rough=self.rng.uniform(-.012,.012) if self.ruin else 0
                        pts.append(((radius+erosion*.31)*cos(ang),depth+erosion+rough,(radius+erosion*.31)*sin(ang)))
                k=len(pts)
                fs=[(u,(u+2)%k,(u+3)%k,u+1) for u in range(0,k,2)]
                fs.extend([tuple(range(0,k,2)),tuple(reversed(range(1,k,2)))])
                self.surface(m if m else self.tint(),pts,fs)
    def arch_shell(self,m,x,y,z,r,d,h,n=18):
        """Brick infill from extrados to cornice, no hidden flat wall in an opening."""
        self.arch(m,x,y,z,2*r,d,0,h-r,n)

class LinkedMasonry(Mason):
    prefix='Flavian.'
    def __init__(self,ruin):
        super().__init__(ruin)
        self.kit={}
        self.copies=[]
    def place(self,key,build,x=0,y=0,z=0,angle=0,sx=1,sy=1,sz=1):
        if key not in self.kit:
            g=Mason(self.ruin,1507+sum((i+1)*ord(c) for i,c in enumerate(key)))
            build(g)
            self.kit[key]=g
        world=Matrix.Translation(self.point(x,y,z)) @ Matrix.Rotation(angle+atan2(self.t[4],self.t[3]),4,'Z')
        self.copies.append((key,world @ Matrix.Diagonal((sx,sy,sz,1))))
    def objects(self,collection,name):
        result=super().objects(collection,name)
        pool={key:g.objects(collection,self.prefix+key) for key,g in self.kit.items()}
        used=set()
        for key,transform in self.copies:
            for master in pool[key]:
                obj=master
                if key in used:
                    obj=master.copy()
                    collection.objects.link(obj)
                obj.matrix_world=transform
                result.append(obj)
            used.add(key)
        bpy.context.view_layer.update()
        return result

class Amphitheatre(LinkedMasonry):
    pass
