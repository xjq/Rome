"""Stone relief at the Pantheon. All sections use the front normal -Y."""
from .kit import pi,tau,sin,cos,sqrt

def strip(g,m,rows):
    n=len(rows[0])
    g.skin(m,[p for row in rows for p in row],[(j+i,j+i+1,j+i+1+n,j+i+n)
        for j in range(0,n*(len(rows)-1),n) for i in range(n-1)])

def leaf(g,m,z,r,h,w,depth):
    """A folded tip and three pairs of projecting, separately lobed leaflets."""
    def pt(u,t,delta=0):
        turn=max(0,(t-.67)/.33)
        a=1.96*turn
        radius=r+depth*(.22*t*t+.57*t**4+.23*sin(a))
        return (w*u,-radius+.046*u*u-delta,z+h*(t-.35*turn**2))
    rows=[]
    for k in range(15):
        t=k/14
        width=.44-.15*sin(t*1.7*pi)
        if t>.71:width*=sqrt(max(.007,1-((t-.71)/.29)**2))
        line=[]
        for j in range(-5,6):
            v=j*.2
            line.append(pt(v*width,t-.023*v*v,.015*cos(3*pi*v)+.035*(1-abs(v))**4))
        rows.append(line)
    strip(g,m,rows)
    g.tube(m,[pt(0,k/14,.049) for k in range(15)],[.024-.00136*k for k in range(15)],6)
    for side in (-1,1):
        for j in range(3):
            base=.013+j*.166
            rows=[]
            for i in range(9):
                s=i/8
                reach=(.87+.16*j-.082*j*j)*s+.045
                width=.121*(.12+sin(pi*s)**.67)
                line=[]
                for k in range(-4,5):
                    v=k*.25
                    tip=1-.155*(abs(v)**2+sin(pi*2*v)**2)*s**2
                    u=side*(reach*tip-v*width*.98)
                    t=base+.42*s**.85*tip+width*v
                    line.append(pt(u,t,.026+.055*s-.024*v*v+.013*cos(2*pi*v)))
                rows.append(line[::side])
            strip(g,m,rows)
            g.tube(m,[row[4] for row in rows],[.016-.00155*k for k in range(9)],5)

def curl(g,m,sign,outer):
    """A tapered, fluted ribbon rising into each helix or corner volute."""
    r,cx,cz,end=(.147,.887,1.265,.973) if outer else (.101,.178,1.23,.864)
    d=1 if outer else -1
    path=[]
    for i in range(10):
        t=i/10
        path.append((.353+(cx-.353)*t**1.88,.746+(end-.746)*t,.714+(cz+r-.714)*(1-(1-t)**2),.08-.033*t))
    for j in range(33):
        t=j/32
        a=pi/2-t*3.35*pi
        rad=r*(1-.955*t)
        path.append((cx+d*rad*cos(a),end+.028*t,cz+rad*sin(a),.047-.031*t))
    rows=[]
    for i,(x,y,z,w) in enumerate(path):
        p,q=path[max(0,i-1)],path[min(len(path)-1,i+1)]
        dx,dz=q[0]-p[0],q[2]-p[2]
        scale=w/max(.001,sqrt(dx*dx+dz*dz))
        line=[]
        for u,relief in [(-1,-.48),(-.89,.59),(-.66,.64),(-.47,.26),(0,.06),(.47,.26),(.66,.64),(.89,.59),(1,-.48)]:
            line.append((sign*(x+dz*scale*u),-y-w*relief,z-dx*scale*u))
        rows.append(line[::sign])
    strip(g,m,rows)
    g.tube(m,[(sign*x,-y+.039,z) for x,y,z,w in path[:12]],[v[3]*.97 for v in path[:12]],7)
    g.ellipsoid(m,sign*cx,-end+.043,cz,r,.054,r,13)

def capital(g):
    m='p_weather' if g.ruin else 'p_ivory'
    g.profile(m,[(0,.655),(.027,.699),(.059,.726),(.103,.715),(.13,.665),(.36,.677),
                 (.85,.713),(1.147,.756),(1.329,.831),(1.418,.863)],56)
    # Continuous hollow-sided abacus. The top and underside are closed.
    profile=[(1.38,1.021),(1.416,1.058),(1.445,1.052),(1.461,1.018),(1.524,1.052),
             (1.582,1.111),(1.6,1.118),(1.608,1.127),(1.66,1.127)]
    pts=[]
    count=16
    for z,r in profile:
        for side in range(4):
            c,s=cos(side*pi/2),sin(side*pi/2)
            for j in range(count):
                u=j*2/count-1
                x,y=r*u,-r+.208*(1-u*u)
                pts.append((c*x-s*y,c*y+s*x,z))
    n=count*4
    fs=[(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j) for i in range(0,len(pts)-n,n) for j in range(n)]
    for start,sgn in [(0,-1),(len(pts)-n,1)]:
        center=len(pts)
        pts.append((0,0,pts[start][2]))
        fs.extend((center,start+i,start+(i+sgn)%n) for i in range(n))
    g.surface(m,pts,fs)

def foliage(g):
    m='p_weather' if g.ruin else 'p_ivory'
    # Upper row starts in the gaps of the first ring and springs up to the scrolls.
    for i in range(8):
        with g.at(angle=(i+.5)*pi/4):leaf(g,m,.146,.708,1.184,.294,.365)
        with g.at(angle=i*pi/4):leaf(g,m,.102,.749,.706,.287,.279)
    for j in range(4):
        with g.at(angle=j*pi/2):
            for sign in (-1,1):
                for outer in (True,False):curl(g,m,sign,outer)
                with g.at(sign*.359,-.79,.689,sign*.292):
                    g.profile(m,[(0,.071),(.138,.095),(.174,.115),(.196,.108),(.207,.118),(.229,.082)],14)
            g.tube(m,[(0,-.794,.786),(0,-.853,1.229),(0,-.967,1.504)],.031,7)
            for k in range(9):
                a=tau*k/9
                g.tube(m,[(t*.156*cos(a),-.937-.041*sin(t*pi),1.51+t*.156*sin(a)) for t in (.06,.37,.73,1)],
                       [.024,.047,.042,.007],7)
            g.ellipsoid(m,0,-.988,1.51,.061,.059,.061,10)

def modillion(g):
    """One repeat of the soffit including its corbel, rosette and egg-and-dart."""
    m='p_ashlar' if g.ruin else 'p_ivory'
    g.block(m,0,-.287,.358,.289,.561,.093,.012)
    g.block(m,0,-.245,.235,.234,.459,.153,.016)
    for side in (-1,1):
        path=[]
        for i in range(19):
            a=i*pi/9
            path.append((side*.111,-.418+.078*cos(a),.291+.076*sin(a)))
        g.tube(m,path,.019,6)
        g.tube(m,[(side*.105,-.413,.221),(side*.094,-.303,.221),
                  (side*.083,-.164,.183),(side*.079,-.045,.113)],.026,6)
    for i in range(5):
        g.tube(m,[((i-2)*.038,-.093-t*.32,.119+.126*t-.044*t*t) for t in (0,.28,.67,.93,1)],
               [.021,.024,.019,.027,.013],6)
    for j in range(3):
        x=(j-1)*.19733
        g.ellipsoid(m,x,-.055,.007,.064,.067,.091,10)
        g.tube(m,[(x-.087*cos(k*pi/12),-.071,.047-.133*sin(k*pi/12)) for k in range(13)],.015,5)
        g.tube(m,[(x+.097,-.091,-.082),(x+.097,-.096,.024),(x+.097,-.086,.089)],[.004,.017,.006],5)
    for j in range(7):
        a=j*tau/7
        g.tube(m,[(.296+t*.102*cos(a),-.32+t*.106*sin(a),.403-.026*sin(t*pi)) for t in (0,.45,.77,1)],
               [.009,.029,.021,.004],5)
    g.ellipsoid(m,.296,-.32,.367,.036,.04,.035,8)
