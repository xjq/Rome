"""Hand-scale implements, built at the origin of each attendant's palms."""
from math import sin,cos,pi,tau
from citizens import loft,tube

def turn(g,m,profile,n=40):
    loft(g,m,[[(r*cos(j*tau/n),r*sin(j*tau/n),z) for j in range(n)] for z,r in profile])

def towel(g,w,d,h,cloth,trim):
    # Rounded hem, the soft dip between the hands, double stripe and knotted fringe.
    def sample(x,y,z):
        return (x*w,y*d+.0024*sin(x*14+z),z*h+.0026*sin(9*x+2*y)+.0096*(cos(6*x)-1)*y*y)
    def section(x):
        return [sample(x,y,z) for y,z in [(-.44,.01),(.44,.01),(.48,.055),(.5,.24),
                (.5,.65),(.493,.83),(.474,.945),(.432,1),(-.432,1),(-.474,.945),(-.499,.8),
                (-.502,.41),(-.496,.239),(-.486,.125),(-.472,.068)]]
    rows=[section(x) for x in [-.49,-.48,-.47,-.46,-.44,-.42,-.39,-.372,-.32,-.27,-.21,
                               -.14,-.07,0,.07,.14,.21,.27,.32,.372,.39,.42,.44,.46,.47,.48,.49]]
    for j in range(len(rows)-1):
        k=min(j,len(rows)-2-j)
        loft(g,trim if k in (2,4,6) else cloth,rows[j:j+2])
    for s in (-1,1):
        end=section(s*.49)
        centre=sample(.501*s,0,.5)
        loft(g,cloth,[end,[centre]*len(end)])
        for j in range(25):
            x=s*.5
            y=(j-12)*.036
            tube(g,cloth,[sample(x,y,.35),sample(x+s*.012,y,.25),sample(x+s*.016,y+.008,-.039+.11*sin(j))],
                 [.0014,.0012,.0008],5)

def linens(g):
    for i,(w,cloth,trim) in enumerate([(.473,'robe_oat','robe_rose'),(.449,'robe_white','robe_lagoon'),
                                       (.431,'robe_white','robe_lagoon')]):
        with g.at(.007*sin(i*4),.006*i,i*.042,.033*cos(i*4)):
            towel(g,w,.275-.009*i,.045,cloth,trim)
    for j in (-1,1):
        y=j*.055
        for mat,a,b,r in [('robe_oat',-.158,.158,.052),('robe_rose',.115,.131,.053),('robe_rose',-.135,-.119,.053)]:
            tube(g,mat,[(a,y,.176),(b,y,.176)],[r,r],30)
        for s in (-1,1):
            spiral=[(s*.158,y+.00221*a*cos(a),.176+.00221*a*sin(a)) for a in [k*.27 for k in range(80)]]
            tube(g,'robe_white',spiral,[.0078]*len(spiral),7)

def tray(g):
    turn(g,'bronze',[(0,.001),(0,.179),(.003,.193),(.027,.229),(.034,.234),(.038,.232),
                     (.038,.226),(.034,.224),(.013,.193),(.009,.181),(.009,.001)],64)
    turn(g,'t_au',[(.021,.221),(.024,.226),(.027,.23),(.029,.229)],64)
    for j in range(56):
        a=tau*j/56
        g.ellipsoid('t_au',.232*cos(a),.232*sin(a),.034,.0027,.0027,.0034,7)

def flask(g,r,h,m):
    turn(g,m,[(z*h,w*r) for z,w in [(0,.02),(0,.59),(.033,.62),(.075,.56),(.126,.54),(.24,.781),
         (.426,.995),(.502,1),(.574,.95),(.649,.789),(.723,.377),(.779,.267),(.908,.274),
         (.923,.395),(.96,.442),(.981,.38),(.978,.167),(.87,.149)]])
    for z,w in [(.393,.993),(.423,1.01),(.551,.993),(.586,.945),(.906,.322)]:
        g.band('t_au',0,0,h*z,w*r,.002,.004,32)
    g.cyl('hide',0,0,h*.952,r*.188,h*.069,18,r*.23)
    g.ellipsoid('t_au',0,0,h*1.022,r*.254,r*.254,r*.153,16)
    for s in (-1,1):
        path=[(r*s*x,0,h*z) for x,z in [(.915,.566),(1.131,.61),(1.234,.693),
              (1.182,.768),(.94,.812),(.255,.826)]]
        tube(g,'t_au',path,[r*.118]*len(path),9)
    for j in range(14):
        with g.at(angle=tau*j/14):g.ellipsoid('t_au',0,r,.491*h,.0025,.0018,.006,8)

def petals(g,r,z):
    for j in range(21):
        a=j*2.39
        radius=r*((j+1)/21)**.5
        with g.at(cos(a)*radius,sin(a)*radius,z,a*3.6):
            g.ellipsoid('robe_rose' if j%4 else 'robe_oat',0,0,0,.009,.015,.0024,9)

def unguents(g):
    tray(g)
    for x,y,r,h,m in [(-.074,.049,.059,.254,'t_bead'),(.062,.08,.045,.193,'terra'),
                       (.127,-.02,.043,.139,'t_perl')]:
        with g.at(x,y,.009,x*6):flask(g,r,h,m)
    with g.at(-.029,-.084,.009):
        turn(g,'t_au',[(0,.019),(.006,.037),(.052,.081),(.055,.08),(.055,.074),(.018,.034)])
        g.cyl('t_perl',0,0,.018,.033,.029,32,.069)
        petals(g,.057,.048)

def washbowl(g):
    turn(g,'bronze',[(0,.003),(0,.147),(.009,.152),(.022,.15),(.029,.153),(.054,.193),
        (.096,.215),(.131,.22),(.138,.229),(.148,.229),(.15,.219),(.143,.214),(.098,.207),(.076,.197)],64)
    for z,r in [(.015,.153),(.108,.221),(.121,.222),(.142,.231)]:g.band('t_au',0,0,z,r,.004,.005,56)
    for s in (-1,1):
        path=[(s*(.206+.076*sin(a)),.076*cos(a),.106+.014*sin(a)) for a in [pi*i/20 for i in range(21)]]
        tube(g,'t_au',path,[.007]*len(path),10)
    g.cyl('t_rinse',0,0,.104,.215,.018,52)
    petals(g,.181,.124)

def combs(g):
    tray(g)
    with g.at(-.039,.018,.012,.09):towel(g,.264,.164,.058,'robe_white','robe_rose')
    with g.at(-.052,.013,.068,-.25):
        g.box('buckle',0,0,0,.154,.03,.01)
        for j in range(25):g.box('buckle',(j-12)*.006,.029,0,.0033,.052,.008)
        for j in range(13):g.box('buckle',(j-6)*.012,-.026,0,.005,.051,.008)
        g.box('t_au',0,0,.01,.151,.004,.001)
    with g.at(.129,-.042,.01,.2):flask(g,.035,.164,'t_bead')
    for j in (-1,1):
        tube(g,'t_au',[(-.101,-.107+.009*j,.018),(.086,-.11+.009*j,.018)],[.003,.001],8)
        g.ellipsoid('t_perl',-.104,-.107+.009*j,.018,.007,.007,.007,12)
