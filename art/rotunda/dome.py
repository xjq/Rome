"""The exposed dome, coffered hemisphere and open oculus share one axis."""
from .kit import *

# Radial angles of diminishing courses, leaving a plain field below the oculus.
COURSES=(0,.237,.466,.687,.883,1.061)
def point(a,t,r):
    return (r*cos(t)*cos(a),r*cos(t)*sin(a),R+r*sin(t))

def coffer(g,j):
    lo,hi=COURSES[j:j+2]
    steps=3 if j==4 else 4
    width=tau/28
    def p(u,v,d):
        return point(width*u,lo+(hi-lo)*v,R+d)
    def rim(s,d):
        # The recess is biased toward the springing for a viewer on the pavement.
        a,b=s*.94,1-s*1.06
        x,y=s*.82,1-s*1.18
        corners=[(a,x),(a,y),(b,y),(b,x)]
        return [p(u+(U-u)*t/5,v+(V-v)*t/5,d)
                for (u,v),(U,V) in zip(corners,corners[1:]+corners[:1]) for t in range(5)]
    old=rim(0,0)
    def reveal(s,d,m):
        nonlocal old
        new=rim(s,d)
        g.surface(m,old+new,[(k,(k+1)%20,(k+1)%20+20,k+20) for k in range(20)])
        old=new
    face='p_chalk' if g.ruin else 'p_lime'
    depth=0
    gap=.085 if j<4 else .102
    for i in range(steps):
        reveal(gap+i*.058,depth,face)
        depth+=(.249-.024*j)*(1-i*.107)
        reveal(gap+i*.058+.012,depth,'p_plaster' if g.ruin else 'p_chalk')
    c=gap+(steps-1)*.058+.012
    # A curved coffer back rather than one large twisted polygon.
    g.skin(face,[p(c*.94+(1-2*c)*i/5,c*.82+(1-2*c)*k/5,depth) for k in range(6) for i in range(6)],
           [(i,i+6,i+7,i+1) for i in range(30) if i%6!=5])

def vault(g):
    for row in range(5):
        for i in range(28):
            g.place('Coffer'+str(row),lambda q:coffer(q,row),angle=(i+.5)*tau/28)
    n=140
    outer='p_lead' if g.ruin else 'p_copper'
    for inside,lo,r,m in [(True,COURSES[-1],R,'p_chalk' if g.ruin else 'p_lime'),(False,.303,23.14,outer)]:
        stop=acos(O/r)
        # Match the half-bay azimuth of the last row.
        pts=[point(tau*i/n+pi/28,lo+(stop-lo)*j/22,r) for j in range(23) for i in range(n)]
        fs=[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+n+i) for k in range(0,n*22,n) for i in range(n)]
        g.skin(m,pts,[f[::-1] for f in fs] if inside else fs)
    # Rolled/standing seams run from the drum to the metal collar.
    for i in range(84):
        a=tau*i/84
        stop=acos((4.52 if i%2==0 else 8.5)/23.14)
        g.tube(outer,[point(a,.506+(stop-.506)*j/20,23.146) for j in range(21)],.041,5)
    for t in (.69,.835,.976,1.122,1.239):
        g.band(outer,0,0,R+23.14*sin(t),23.14*cos(t)+.053,.091,.066,168,dr=-.066*sin(t)/cos(t))
    # Seal the annular throat but leave a clear 8.92 m aperture.
    z=R+sqrt(R*R-O*O)
    top=R+sqrt(23.14**2-O*O)
    g.band('p_bronze2',0,0,z-.009,O+.24,.24,top-z+.04,140)
    for dz,w,h in [(-.063,.192,.084),(.02,.32,.101),(.121,.25,.056),(top-z,.416,.11)]:
        g.band('p_patina' if g.ruin else 'p_gilt',0,0,z+dz,O+w,w,h,140)
    for j in range(7):
        r=26.81-.849*j
        z=30.59+j*.648
        # Solid external haunches must never protrude through the internal coffers.
        bed=sqrt(23.14**2-(z+.7-R)**2)-.08
        g.band('p_brick' if g.ruin else 'p_ashlar',0,0,z,r,r-bed,.631,168)
        g.band(outer,0,0,z+.611,r+.033,r-bed+.063,.071,168)
        for i in range(84):
            a=tau*(i+j*.5)/84
            with g.at((r-.45)*cos(a),(r-.45)*sin(a),z+.679,a):
                g.box(outer,0,0,0,1.02,.053,.027)
