"""Metre-scale geometry toolkit. Right-handed XY, north +Y, Z up."""
from math import pi,tau,sin,cos,sqrt,radians,hypot,atan2,ceil
from contextlib import contextmanager
import random
import bpy,numpy as np
from mathutils import Matrix

# name: (texture, scene-linear tint, tiling in metres, roughness, metalness)
STYLE={
 'stone':('stone',(1,.94,.82),5,.83,0),'aged':('block',(.94,.84,.71),5,.91,0),
 'darkstone':('ruin',(.85,.73,.62),4,.93,0),'travertine':('plaster',(1,.92,.76),5,.78,0),
 'lime':('plaster',(.88,.71,.5),3,.9,0),'ochre':('plaster',(.83,.46,.2),4,.86,0),
 'marble':('marble',(1,.96,.84),3,.5,0),'granite':('marble',(.43,.37,.31),2,.54,0),
 'brick':('brick',(1,.83,.7),3.1,.9,0),'tile':('tile',(1,.71,.53),4,.88,0),
 'earth':('ground',(.65,.72,.43),16,1,0),'grass':('ground',(.7,.83,.54),5,.99,0),
 'sand':('sand',(1,.84,.62),7,.92,0),'road':('road',(.85,.79,.71),4,.94,0),
 'paving':('paving',(1,.94,.84),6,.9,0),'gold':(None,(.85,.48,.105),2,.32,.67),
 'bronze':(None,(.195,.112,.058),2,.45,.54),'lead':('plaster',(.29,.29,.26),5,.67,.24),
 'cedar':('bark',(.43,.25,.13),3,.9,0),'shadow':(None,(.037,.024,.018),3,.99,0),
 'pine':('leaf',(.255,.32,.17),4,.95,0),'olive':('leaf',(.54,.57,.32),3,.94,0),
 'red':('plaster',(.56,.044,.018),4,.84,0),'linen':('plaster',(1,.85,.58),4,.87,0),
 'pool':(None,(.05,.33,.31),3,.23,.19),'river':(None,(.08,.225,.18),2,.28,.2),
 'jade':('marble',(.06,.14,.095),2,.33,0),'wine':('marble',(.4,.076,.043),3,.47,0),
 'terra':('dirt',(.85,.75,.59),11,.95,0),'skin':(None,(.49,.27,.14),1,.85,0)
}
def material(name):
    if name in bpy.data.materials:return bpy.data.materials[name]
    tex,color,scale,rough,metal=STYLE[name]
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return m

class Builder:
    def __init__(self,ruin=False,seed=230):
        self.ruin=ruin
        self.rng=random.Random(seed)
        self.t=(0,0,0,1,0)
        self.parts={}
        self.labels=[]
    def point(self,x,y,z):
        a,b,h,c,s=self.t
        return (a+c*x-s*y,b+s*x+c*y,h+z)
    @contextmanager
    def at(self,x=0,y=0,z=0,angle=0):
        t=self.t
        c,s=cos(angle),sin(angle)
        self.t=(*self.point(x,y,z),t[3]*c-t[4]*s,t[4]*c+t[3]*s)
        try: yield self
        finally:self.t=t
    def surface(self,m,points,faces):
        verts,polys=self.parts.setdefault(m,([],[]))
        n=len(verts)
        a,b,h,c,s=self.t
        verts.extend((a+c*x-s*y,b+s*x+c*y,h+z) for x,y,z in points)
        polys.extend(tuple(n+i for i in face) for face in faces)
    def quad(self,m,*pts):
        self.surface(m,pts,[range(len(pts))])
    def box(self,m,x,y,z,w,d,h):
        # z is always the bottom
        if min(w,d,h)<=.0001:return
        u,v=w*.5,d*.5
        self.surface(m,[(x+i*u,y+j*v,k) for k in (z,z+h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def beam(self,m,a,b,width,h):
        x,y,z=a
        u,v,w=b
        dx,dy=u-x,v-y
        L=hypot(dx,dy)
        if L<.001:return
        with self.at((x+u)/2,(y+v)/2,z,atan2(dy,dx)):
            self.surface(m,[(i*L*.5,j*width*.5,k+(w-z)*(i+1)/2) for k in (0,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def cyl(self,m,x,y,z,r,h,n=16,top=None,ry=None):
        top=r if top is None else max(.01,top)
        f=1 if ry is None else ry/r
        self.surface(m,[(x+u*cos(tau*i/n),y+u*f*sin(tau*i/n),k) for u,k in ((r,z),(top,z+h)) for i in range(n)],
            [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))])
    def band(self,m,x,y,z,r,d,h,n=64,ry=None,start=0,end=tau,dr=0):
        # Annular strip, with optional taper or elliptical section.
        ry=r if ry is None else ry
        pts=[]
        for i in range(n+1):
            a=start+(end-start)*i/n
            for t,v in [(0,0),(dr,h),(dr-d,h),(-d,0)]:pts.append((x+(r+t)*cos(a),y+(ry+t)*sin(a),z+v))
        fs=[(i+j,i+j+4,i+(j+1)%4+4,i+(j+1)%4) for i in range(0,n*4,4) for j in range(4)]
        k=n*4
        if end-start<tau-.001:fs.extend([(0,1,2,3),(k+3,k+2,k+1,k)])
        self.surface(m,pts,fs)
    def ellipsoid(self,m,x,y,z,w,d,h,n=9,jitter=0):
        pts=[]
        rings=max(4,n//2)
        for j in range(rings+1):
            v=pi*(j/rings-.5)*.996
            for i in range(n):
                a=i*tau/n
                f=1+self.rng.uniform(-jitter,jitter)
                pts.append((x+w*cos(a)*cos(v)*f,y+d*sin(a)*cos(v)*f,z+h*sin(v)*f))
        self.surface(m,pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(rings) for i in range(n)])
    def arch(self,m,x,y,z,span,depth,rise,cap=.65,n=12,trim=None):
        # Open below springing. True intrados through full depth and radial voussoirs.
        r=span/2
        with self.at(x,y,z+rise):
            p=[]
            for i in range(n+1):
                a=pi*i/n
                p+= [(r*cos(a),v,h) for v,h in [(-depth/2,r*sin(a)),(-depth/2,r+cap),(depth/2,r+cap),(depth/2,r*sin(a))]]
            faces=[(k+j,k+(j+1)%4,k+(j+1)%4+4,k+j+4) for k in range(0,n*4,4) for j in range(4)]
            self.surface(m,p,faces+[(3,2,1,0),tuple(range(4*n,4*n+4))])
            if trim:
                t=min(.6,cap*.75)
                for i in range(n):
                    a,b=pi*i/n+.003,pi*(i+1)/n-.003
                    for side in (-1,1):
                        u=depth/2
                        self.surface(trim,[(v*cos(theta),side*e,v*sin(theta)) for e in (u-.035,u+.115) for v,theta in ((r,a),(r+t,a),(r+t,b),(r,b))],
                            [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)] if side==1 else
                            [(3,2,1,0),(5,6,7,4),(1,5,4,0),(2,6,5,1),(3,7,6,2),(0,4,7,3)])
    def arcade(self,m,x,y,z,length,depth,height,count,pier,trim=None):
        b=length/count
        r=(b-pier)/2
        cap=min(height*.16,.85)
        for i in range(count+1):
            u=x-length/2+i*b
            self.box(m,u,y,z,pier,depth,height)
            if i<count:self.arch(m,u+b/2,y,z,b-pier,depth,height-r-cap,cap,12,trim)
    def column(self,x,y,z,h,r=None,m='marble',order=2,detail=1):
        r=r or h*.09
        n=16 if detail else 8
        if self.ruin and order==-1:
            self.cyl(m,x,y,z,r,h,9,r*.86)
            return
        self.box(m,x,y,z,r*2.55,r*2.55,h*.042)
        self.cyl(m,x,y,z+h*.04,r*1.24,h*.044,n,r)
        self.cyl(m,x,y,z+h*.08,r,h*.805,n,r*.84)
        self.cyl(m,x,y,z+h*.877,r*.94,h*.084,n,r*(1.25 if order else 1.16))
        self.box(m,x,y,z+h*.957,r*2.62,r*2.62,h*.043)
        if detail:
            for v,rr in [(.066,1.21),(.095,1.05),(.852,.9),(.876,1.02),(.939,1.25)]:
                self.cyl(m,x,y,z+h*v,r*rr,h*.016,n)
            if order>0:
                for a in range(4):
                    t=tau*(a+.5)/4
                    self.cyl(m,x+cos(t)*r*1.27,y+sin(t)*r*1.27,z+h*.917,r*.39,h*.048,8,r*.47)
            if order>1 and detail>1:
                for a in range(12):
                    t=tau*a/12
                    self.cyl(m,x+cos(t)*r*.955,y+sin(t)*r*.955,z+h*.877,r*.17,h*.061,6,r*.27)
    def roof(self,x,y,z,w,d,h,mat='tile',gable='lime'):
        self.surface(gable,[(x+a,y+b,z+c) for b in (-d/2,d/2) for a,c in [(-w/2,0),(w/2,0),(0,h)]],
            [(0,1,2),(3,5,4),(0,3,4,1)])
        for s in (-1,1): self.beam(mat,(x+s*w*.52,y,z),(x,y,z+h),d+.55,.28)
        self.box(mat,x,y,z+h,.45,d+.76,.28)
    def label(self,txt,x,y,z,size,m='bronze',width=None):
        self.labels.append((txt,self.point(x,y,z),atan2(self.t[4],self.t[3]),size,m,width))
    def objects(self,collection,name):
        result=[]
        for key,(verts,polys) in self.parts.items():
            mesh=bpy.data.meshes.new(name+'.'+key)
            mesh.from_pydata(verts,[],polys)
            mesh.update()
            if key.startswith('pear') or key in ('pomum','baked','claypot','veil','teal','madder','flax'):
                mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
            mesh.materials.append(material(key))
            obj=bpy.data.objects.new(mesh.name,mesh)
            collection.objects.link(obj)
            # Box projection by face normal, coordinates in metres, before site rotation.
            uv=mesh.uv_layers.new()
            normals=np.empty((len(polys),3),np.float32)
            mesh.polygons.foreach_get('normal',normals.ravel())
            counts=np.empty(len(polys),np.int32)
            mesh.polygons.foreach_get('loop_total',counts)
            idx=np.empty(len(mesh.loops),np.int32)
            mesh.loops.foreach_get('vertex_index',idx)
            pos=np.asarray(verts,dtype=np.float32)[idx]
            norm=np.repeat(normals,counts,axis=0)
            axis=abs(norm).argmax(axis=1)
            val=np.column_stack((np.where(axis==0,pos[:,1],pos[:,0]),np.where(axis==2,pos[:,1],pos[:,2])))
            if key=='tile':
                val[:,1]=np.where(abs(norm[:,1])>abs(norm[:,0]),pos[:,1],pos[:,0])
                val[:,0]=np.where(abs(norm[:,1])>abs(norm[:,0]),pos[:,0],pos[:,1])
            if key in ('terra_roof','weathered','umber','imbrex'):
                # Ridge direction and drainage vary with the slope of each facet.
                nx,ny=norm[:,0],norm[:,1]
                across=np.where(abs(nx)>abs(ny),pos[:,1],pos[:,0])
                down=np.where(abs(nx)>abs(ny),pos[:,0]*np.sign(nx),pos[:,1]*np.sign(ny))
                val[axis==2,0]=across[axis==2]
                val[axis==2,1]=(-down/np.maximum(.6,abs(norm[:,2])))[axis==2]
            val/=STYLE[key][2]
            uv.data.foreach_set('uv',val.astype(np.float32).ravel())
            result.append(obj)
        for text,xyz,angle,size,key,width in self.labels:
            c=bpy.data.curves.new('Inscription','FONT')
            c.body=text
            c.size=size
            c.align_x='CENTER'
            c.align_y='CENTER'
            c.extrude=.027
            c.resolution_u=3
            c.materials.append(material(key))
            obj=bpy.data.objects.new(name+'.titulus',c)
            collection.objects.link(obj)
            obj.location=xyz
            obj.rotation_euler=(pi/2,0,angle)
            bpy.context.view_layer.update()
            if width:obj.scale.x=width/max(.01,obj.dimensions.x)
            result.append(obj)
        return result
