"""Clothed adult bath staff. Coordinates in metres, looking along local -Y."""
from math import cos, sin, pi, tau, sqrt
import numpy as np
from citizens import Citizen, PEOPLE, STYLE, SOURCE, hair_detail, tube
from .summer import tunic
from .plan import CALDARIUM_OIL
from .implements import linens, unguents, washbowl, combs

# Source, tunic, embroidery, gaze, inclination, hand spacing, reach, wrist height, service.
ROLES={
    'Linen':(1,'white','lagoon',-.097,.079,.152,.337,1.092,linens),
    'Oil':(6,'rose','oat',.194,.125,.133,.33,1.136,unguents),
    'Water':(1,'lagoon','flax',.21,.165,.102,.348,1.145,washbowl),
    'Comb':(5,'oat','winecloth',-.27,.17,.137,.323,1.116,combs)
}
STYLE.update({
    'robe_lagoon':('linen_weave',(.067,.386,.394),.31,.89,0),
    'robe_rose':('linen_weave',(.712,.129,.101),.36,.87,0),
    't_perl':(None,(.974,.887,.709),1,.23,.15),
    't_au':(None,(.939,.524,.153),1,.27,.77),
    't_bead':(None,(.014,.262,.24),1,.214,.23),
    't_rinse':(None,(.039,.144,.127),1,.13,.29),
    't_lash':(None,(.031,.013,.009),1,.72,0),
    'face_braid_auburn':('citizens/braid01',(1.99,.886,.406),1,.54,0),
    'face_brows_fine':('citizens/brows',(.465,.29,.203),1,.78,0)
})
for role,(src,*_) in ROLES.items():
    name='face_'+PEOPLE[src]['skin']
    tex,_,scale,rough,metal=STYLE[name]
    tint={'Linen':(1.025,.816,.731),'Oil':(1.514,1.33,1.248),
          'Water':(.92,.637,.505),'Comb':(1.036,.779,.62)}[role]
    STYLE[name+'_'+role]=(tex,tint,scale,rough,metal)

def unit(v):
    return v/np.linalg.norm(v)

def ease(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)

def frame(direction,across):
    u=unit(direction)
    v=unit(np.cross(u,across))
    return np.array([u,np.cross(v,u),v])

def pose_arms(d,spacing,reach,height):
    # Two-bone IK. Preserve the fitted limb lengths and use the same wrists as
    # anchors for both props. Infer the palm axes from the actual posed fingers.
    p=d['body_v']
    weights=d['shoulder_weight']
    for sign,key in [(-1,'r-arm'),(1,'l-arm')]:
        select=sign*weights>0
        top,elbow,wrist=d[key]
        upper=elbow-top
        lower=wrist-elbow
        end=np.array([spacing*sign,-reach,height])
        axis=unit(end-top)
        side=unit(np.cross(axis,[0,0,-sign]))
        length=np.linalg.norm(end-top)
        a=np.linalg.norm(upper)
        along=(a*a-lower@lower+length**2)/(2*length)
        bend=unit(np.cross(axis,side)*(-sign)+side*.42)
        joint=top+axis*along+bend*sqrt(a*a-along*along)
        d[key]=np.array([top,joint,end])
        points=p[select]
        t=points-wrist
        tip=t[t@unit(lower)>.047]
        forward,thumb,_=np.linalg.svd(tip,full_matrices=False)[2]
        if forward@lower<0:forward=-forward
        if (tip@thumb).min()+(tip@thumb).max()<0:thumb=-thumb
        palm=frame(forward,thumb)
        flat=frame(np.array([-sign*.24,-1.,.028]),[sign,0,0])
        hand=t@palm.T
        # Rest the dish on open palms instead of pressing the fingertips through it.
        hand[:,2]*=.82
        held=end+hand@flat
        def rotate(u,v):
            common=unit(np.cross(u,v))
            return frame(u,common).T@frame(v,common)
        q=points-elbow
        elbow_mix=ease((q@unit(unit(upper)+unit(lower))+.055)/.11)[:,None]
        fitted=joint+q@rotate(upper,joint-top)*(1-elbow_mix)+q@rotate(lower,end-joint)*elbow_mix
        turn=ease((t@unit(lower)+.086)/.102)[:,None]
        posed=fitted+(held-fitted)*turn
        p[select]=points+(posed-points)*abs(weights[select,None])

def portrait(g,d,role,yaw,tilt,colour):
    # Deform the face, fitted brows, eyes and hair together, around the neck.
    old={1:-.27,6:-.2,5:.21}[g.id]
    eye=d['eyes_v'].mean(0)
    def spin(a):
        return np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
    pivot=eye-[eye[0],eye[1]+.024,.136]
    down=np.array([[1,0,0],[0,cos(tilt),sin(tilt)],[0,-sin(tilt),cos(tilt)]])
    to_local=spin(-old)
    pose=down@spin(yaw)
    centre=(eye-pivot)@to_local
    centre[0]=0
    width={'Linen':.964,'Water':1.006,'Oil':.971,'Comb':.989}[role]
    for key in ('body','brows','eyes','hair'):
        pts=d[key+'_v']
        mask=pts[:,2]>1.375
        xyz=(pts[mask]-eye)@to_local
        x,y,z=xyz.T
        # A relaxed smile, with a softer falloff across the cheek.
        front=ease((.02-y)/.034)
        lip=np.exp(-((abs(x)-.026)/.016)**2-((z+.057)/.022)**2)*front
        z+=lip*(.0075 if role in ('Linen','Oil') else .0064)
        z+=.0022*np.exp(-(x/.0066)**2-((z+.059)/.011)**2)*front
        y+=lip*.0019
        x*=width-.118*ease((-z-.039)/.057)
        x*=1+.16*front*np.exp(-((z+.056)/.014)**2)
        x*=1-.1*np.exp(-(x/.016)**2-((z+.034)/.012)**2)*front
        y-=np.exp(-((z+.079)/.032)**2)*front*(.003 if role=='Linen' else .0007)
        y-=np.exp(-((abs(x)-.039)/.02)**2-((z+.024)/.021)**2)*front*.0029
        if key=='brows':
            z[:]=.0158+(z-.012)*.82+.0023*np.exp(-((abs(x)-.04)/.015)**2)+.002*ease((.04-abs(x))/.023)
            y-=.003
        if key=='hair':
            sweep=ease((.064-y)/.073)*ease((.085-abs(x))/.02)
            if role=='Oil':
                z+=sweep*.049*ease((.115-z)/.094)
                y-=sweep*.003
            else:
                z+=sweep*(.035 if role=='Comb' else .017)*ease((.072-z)/.05)
        turned=(xyz+centre)@pose+pivot
        pts[mask]+=(turned-pts[mask])*ease((pts[mask,2:]-1.439)/.08)
    # Keep the tails outside the fabric when the head turns.
    hair=d['hair_v']
    hair[:,1]+=.065*ease((1.51-hair[:,2])/.267)
    hair_detail(g,d,g.id)
    def point(x,y,z):
        return tuple((centre+[width*x,y,z])@pose+pivot)
    for side in (-1,1):
        # Tapered lashes follow the upper lid from the inner canthus outwards.
        path=[]
        radii=[]
        for i in range(37):
            t=i/36
            x=side*(.019+.027*t)*(.96 if g.id==6 else 1)
            y=-.0061-.0037*sin(pi*t)+.0014*(t-.5)
            z=.0004+.0006*t+.0042*sin(pi*t)-(.00087*t if g.id==5 else 0)
            path.append(point(x,y,z))
            radii.append(.00018+.0005*sin(pi*t)**.65)
            length=(.002+.0038*t)*g.rng.uniform(.83,1.09)
            tube(g,'t_lash',[path[-1],point(x+.27*length*side,y-length*.54,z+.0004),
                 point(x+.59*length*side,y-.87*length,z+.43*length)], [.00022,.00014,.000036],4)
        tube(g,'t_lash',path,radii,6)
    if role=='Oil':
        # A coiled chignon behind the crown with two interwoven strands.
        x,y,z=point(0,.154,.093)
        g.ellipsoid('umber_strand',x,y,z,.067,.065,.048,30)
        for j in range(3):
            path=[]
            for a in np.linspace(.1,6*pi,131):
                u=a*6+j*tau/3
                r=.071-.0009*a+.0034*cos(u)
                path.append((x+r*cos(a),y+r*sin(a),z-.016+.0028*a+.004*sin(u)))
            tube(g,'chestnut_strand' if j==2 else 'umber_strand',path,[.0067]*len(path),8)
        tube(g,'t_au',[(x-.076,y,z-.032),(x+.08,y,z+.035)],[.0016,.0025],8)
        g.ellipsoid('t_perl',x+.081,y,z+.036,.008,.008,.008,12)
    # Drop earrings and coiled gold wires originate at the lobes.
    for s in (-1,1):
        x,y,z=point(s*(.078 if g.id==6 else .081),.074,-.043)
        g.ellipsoid('t_au',x,y,z,.0052,.005,.005,12)
        loop=[(x+s*.004*sin(a),y+.008*sin(a),z-.01+.011*cos(a)) for a in np.linspace(0,tau,21)]
        tube(g,'t_au',loop,[.0011]*21,6)
        g.ellipsoid('t_perl' if g.id!=6 else 't_bead',x,y,z-.024,.0056,.0056,.0084,16)
    # Follow the hair cap rather than a fixed circle, then weave three crossing cords.
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tree=BVHTree.FromPolygons(d['hair_v'].tolist(),d['hair_q'].tolist())
    waves=[]
    for a in np.linspace(-1.71,1.71,87):
        centreline=Vector(point(0,.081,.02))
        direction=Vector(point(.099*sin(a),.081-.124*cos(a),.008+.097*cos(a)))-centreline
        direction.normalize()
        hit=tree.ray_cast(centreline+direction*.161,-direction,.113)[0]
        if hit is None:
            hit=centreline+direction*(.092+.008*cos(a))
        waves.append(np.asarray(hit)+np.asarray(direction)*.003)
    for _ in range(4):
        waves[1:-1]=[(a+2*b+c)*.25 for a,b,c in zip(waves,waves[1:],waves[2:])]
    for j in range(3):
        path=[]
        for i,v in enumerate(waves):
            a=i*.877+j*tau/3
            path.append(v+[.0017*sin(a),-.002*cos(a),.0024*sin(a)])
        tube(g,colour if j==1 else 't_au',path,[.00185]*len(path),7)
    for i in range(7,len(waves)-5,9):
        g.ellipsoid('t_perl',*waves[i],.0034,.0034,.0037,10)

class Attendant(Citizen):
    def __init__(self,role):
        super().__init__(ROLES[role][0])
        self.role=role

    def fit(self,d,person):
        _,fabric,trim,yaw,tilt,spacing,reach,height,service=ROLES[self.role]
        person['skin']+='_'+self.role
        if self.role=='Linen':person['hair']='braid_auburn'
        person['brows']='brows_fine'
        with np.load(SOURCE/f'baths-{self.id}.npz') as source:
            d.update(source)
        pose_arms(d,spacing,reach,height)
        portrait(self,d,self.role,yaw,tilt,'robe_'+trim)
        tunic(self,d,self.role,fabric,trim)
        with self.at(0,-reach-.088,height+.022):
            service(self)

# Bath coordinates relative to the frigidarium. Never put a stand on a pool lip.
STATIONS=[
    ('Linen',-20.12,-4.05,.026,-1.238,.962),
    ('Oil',-19.91,-4.904,.032,-1.97,.963),
    ('Water',.012,-23.81,.019,-2.69,.943),
    ('Comb',37.65,48.08,.016,.47,.951),
    ('Linen',-16.34,27.91,0,-1.23,.932),
    ('Oil',*CALDARIUM_OIL,.001,.69,.965),
    ('Water',-.593,-51.544,.034,-2.247,.975),
    ('Linen',39.86,-36.947,.03,-2.21,.954),
    ('Comb',-41.968,38.651,.028,-1.61,.921),
    ('Oil',49.401,35.97,.016,.434,.937),
]

def attendants(g):
    if g.ruin:return
    for role,x,y,z,yaw,size in STATIONS:
        part='Attendant'+role
        if part not in g.kit:g.kit[part]=Attendant(role)
        g.place(part,None,x,y,z,yaw,size,size,size)
