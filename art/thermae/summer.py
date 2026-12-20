"""Pleated short tunics for the adult Caracalla bath attendants, in metres."""
from math import pi, tau, sin, cos, exp, hypot
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from citizens import loft, tube, sandals

# Hem height, asymmetric drape, shoulder fastening(s), width of each clasp.
CUTS={
    'Linen':(.645,.035,(-1,1),.045),
    'Oil':(.683,-.045,(1,),.072),
    'Water':(.665,.027,(-1,),.076),
    'Comb':(.613,-.022,(-1,1),.06)
}

def tunic(g,d,role,fabric,trim):
    main,border='robe_'+fabric,'robe_'+trim
    hem,slant,shoulders,band=CUTS[role]
    points=d['body_v']
    faces=d['body_q']
    shoulder=points[faces,2].mean(1)>1.255
    tree=BVHTree.FromPolygons(points.tolist(),faces[shoulder].tolist())
    phase=g.id+.61*len(shoulders)
    # Each cross section carries its own width, depth, gathers and hem displacement.
    rows=[(hem,.243,.189,.013,1),(hem+.009,.244,.19,.013,1),
          (hem+.015,.245,.19,.013,1),(hem+.024,.244,.189,.013,1),
          (hem+.044,.242,.187,.013,1),(hem+.052,.241,.186,.013,.98),
          (.796,.227,.165,.013,.68),(.899,.207,.146,.01,.37),
          (.984,.171,.12,.009,.16),(1.036,.142,.103,.005,.06),
          (1.059,.14,.103,.004,.06),(1.084,.146,.108,.006,.12),
          (1.156,.148,.109,.009,.18),(1.208,.163,.127,.007,.12),
          (1.25,.169,.142,.006,0),(1.274,.168,.14,.005,0)]
    n=128
    def fold(t,z):
        drift=.71*sin(z*6+t*3+phase)
        return .67*sin(16*t+drift)+.31*cos(23*t-drift+phase)+.22*sin(37*t+2*z)
    def section(t,z,a,b,h,k):
        f=h*fold(t,z)
        sag=slant*cos(t)+.016*sin(3*t+phase)+.009*cos(7*t+z*4)
        return ((a+f)*cos(t),-.037+(b+f)*sin(t),z+sag*k)
    def ring(fn):
        return [fn(tau*j/n) for j in range(n)]
    def neckline(t):
        x,y,z=section(t,1.301,.166,.13,.003,0)
        gather=sum(exp(-((cos(t)-side*.678)/.285)**2) for side in shoulders)
        z+=.024*abs(sin(t))**3+.036*gather+.004*sin(t*6+phase)
        if len(shoulders)==1:z+=.013*shoulders[0]*cos(t)
        radial=Vector((x,y+.037,0))
        axis=radial.normalized()
        hit=tree.ray_cast(Vector((0,-.037,z)),axis,.21)
        if hit[0] is not None:
            dr=min(.022,max(0,radial.length-hit[3]-.009))*abs(sin(t))
            x-=axis.x*dr
            y-=axis.y*dr
        return np.array([x,y,z])
    rings=[ring(lambda t:section(t,*row)) for row in rows]
    rim=ring(neckline)
    base=rings[-1]
    for u in (.44,.74,.84,.96,1):
        rings.append([np.array(a)*(1-u)+b*u for a,b in zip(base,rim)])
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        material=border if j in (1,3,len(rings)-3) else main
        loft(g,material,[a,b])
    # Turned hem and narrow metallic threads at the two selvedges.
    loft(g,main,[[(x*.982,y*.98,z+.009) for x,y,z in rings[0]],rings[0]])
    loft(g,border,[rim,[(x*.944,y*.944,z-.002) for x,y,z in rim],
                   [(x*.54,y*.54-.016,z-.014) for x,y,z in rim]])
    # Continuous inner lining under the pleats, even at low camera angles.
    loft(g,main,[[(0,-.037,.807)]*n,[(x*.51,y*.51,z+.012) for x,y,z in rings[6]],rings[6]])
    for path in (rings[3],rings[4],rim):
        tube(g,'t_au',path+[path[0]],[.00145]*(n+1),6)
    # Woven key pattern follows the undulating hem and the flutes.
    for i in range(52):
        motif=[]
        for u,v in [(0,.78),(.81,.78),(.81,.225),(.305,.225),(.305,.495),(.553,.495)]:
            t=tau*(i+u)/52
            x,y,z=section(t,hem+.024+.02*v,.244,.189,.013,1)
            motif.append((x+.0025*cos(t),y+.0025*sin(t),z))
        tube(g,main,motif,[.00134]*len(motif),5)
    # Tied sash with two weighted ends.
    def waist(t,z):
        return (.157*cos(t),-.037+.119*sin(t),z+.005*sin(t+phase))
    sash=[ring(lambda t:waist(t,z)) for z in (1.026,1.033,1.065,1.071)]
    loft(g,border,sash)
    for line in (sash[0],sash[-1]):tube(g,'t_au',line+[line[0]],[.0021]*(n+1),7)
    side=shoulders[-1]
    for j in (-1,1):
        path=[]
        for i in range(25):
            t=i/24
            a=1.5*pi+.86*side+.161*t*side+j*(.04+.084*t)
            path.append(section(a,1.05-(.211+.025*j)*t,.158+.08*t,.121+.057*t,.004,0))
        tube(g,border,path,[.008]*25,8)
        g.ellipsoid('t_au',*path[-1],.008,.008,.012,10)
    knot=waist(1.5*pi+.86*side,1.049)
    g.ellipsoid('t_au',*knot,.022,.019,.021,16)
    # The strap fans into the neckline. Trace the shoulder from the inside
    # of each cross section to fit both the front and the back to its mesh.
    for side in shoulders:
        strap=[]
        for i in range(45):
            u=i/44
            row=[]
            for j in range(17):
                v=j/16-.5
                a=.748+.659*v
                front=neckline(1.5*pi+side*a)
                back=neckline(.5*pi-side*a)
                edge=front if u<.5 else back
                tip=min(1,min(u,1-u)*5.5)
                x=edge[0]*(1-tip)+side*(.111+band*v)*tip
                origin=Vector((x,-.028,1.351))
                start=np.arctan2(front[2]-1.351,-front[1]-.028)
                end=pi-np.arctan2(back[2]-1.351,back[1]+.028)
                angle=start+(end-start)*u
                direction=Vector((0,-cos(angle),sin(angle)))
                hit=tree.ray_cast(origin,direction,.242)[0]
                radius=(hit-origin).length if hit is not None else .09
                lift=.006+.0026*cos(v*6*pi+sin(u*4))
                radius=max(radius+lift,(1-tip)*(hypot(edge[1]+.028,edge[2]-1.351)+.001)+tip*.094)
                row.append(tuple(origin+direction*radius))
            strap.append(row)
        for j in range(16):
            loft(g,border if j in (0,1,14,15) else main,[row[j:j+2] for row in strap],False)
        for j in (0,16):tube(g,'t_au',[row[j] for row in strap],[.00158]*len(strap),7)
        x,y,z=strap[11][8]
        g.ellipsoid('t_au',x,y-.002,z,.015,.011,.016,20)
        g.ellipsoid('t_bead',x,y-.01,z+.004,.009,.005,.009,14)
        for j in range(10):
            a=tau*j/10
            g.ellipsoid('t_perl',x+.012*cos(a),y-.008+.005*sin(a),z+.003+.011*sin(a),.002,.002,.002,8)
    sandals(g,d,ankle_lace=False)
    laces(g,d)

def laces(g,d):
    # Wrap leather straps over the ankle using the actual stance of each leg.
    points,faces=d['body_v'],d['body_q']
    tree=BVHTree.FromPolygons(points.tolist(),faces[points[faces,2].mean(1)<.34].tolist())
    for leg in ('l-foot','r-foot'):
        x,y,_=d[leg]
        for s in (-1,1):
            strand=[(x+s*.049,y+.024,.017),(x+s*.044,y+.018,.052)]
            for i in range(65):
                u=i/64
                a=s*2.5*pi*u
                h=.074+.159*u
                axis=Vector((s*cos(a),-s*sin(a),0))
                at=Vector((x,y+.016*u,h))
                p=tree.ray_cast(at,axis,.13)[0]
                r=(p-at).length if p is not None else .034
                strand.append(tuple(at+axis*(r+.003)))
            tube(g,'hide',strand,[.0054]*len(strand),8)
            g.ellipsoid('t_au',*strand[-1],.006,.004,.006,10)
