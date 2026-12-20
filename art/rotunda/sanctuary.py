"""Present-day apse. Separate choir fittings from the Roman masonry."""
from .kit import *
from .orders import pilaster

def mosaic(g,y,z,r):
    # Map the facets of each octagon and cross to the shell itself. The angular
    # width grows towards the apex while the number of ornaments decreases.
    octagon=[(cos(pi/8+i*pi/4)/cos(pi/8),sin(pi/8+i*pi/4)/cos(pi/8)) for i in range(8)]
    cross=[(-.32,-1),(.32,-1),(.32,-.32),(1,-.32),(1,.32),(.32,.32),
           (.32,1),(-.32,1),(-.32,.32),(-1,.32),(-1,-.32),(-.32,-.32)]
    for row,(n,t0,t1) in enumerate([(7,.018,.446),(5,.451,.873),(3,.878,1.306),(1,1.307,1.558)]):
        for i in range(n):
            def point(u,v,d):
                a=pi*(i+.5+.46*u)/n
                t=(t0+t1)*.5+v*(t1-t0)*.464
                rho=(r-d)*cos(t)
                return (rho*cos(a),y+rho*sin(a),z+(r-d)*sin(t))
            is_cross=(i+row)%2
            shape=cross if is_cross else octagon
            # Split long edges so even the outer rays clear the curved vault.
            border=[(u+(U-u)*t/4,v+(V-v)*t/4)
                    for (u,v),(U,V) in zip(shape,shape[1:]+shape[:1]) for t in range(4)]
            size=len(border)
            old=[point(x,v,.041) for x,v in border]
            for scale,d,m in [(.97,.083,'p_bronze2'),(.937,.097,'p_foil'),(.882,.062,'p_bronze'),
                              (.846,.089,'p_foil'),(.785,.082,'p_foil'),(.75,.043,'p_bronze2'),
                              (.56,.043,'p_azure'),(.31,.043,'p_azure'),(.008,.043,'p_azure')]:
                new=[point(x*scale,v*scale,d) for x,v in border]
                g.skin(m,old+new,[(k,(k+1)%size,(k+1)%size+size,k+size) for k in range(size)])
                old=new
            for k in range(8):
                a=tau*k/8
                reach=(.654 if k%2==0 else .365) if is_cross else .372
                ray=[point(b*reach*cos(a+c),b*reach*sin(a+c),d) for b,c,d in
                    [(0,0,.099),(.41,-.288,.079),(1,0,.091),(.41,.288,.079),(.38,0,.146)]]
                g.surface('p_foil',ray,[(k,(k+1)%4,4) for k in range(4)])
            if not is_cross:
                for sign in (-1,1):
                    def branch(t,extra=0):
                        a=.18+2.04*t
                        return point(sign*(.474+extra)*sin(a),-(.527+extra)*cos(a),.102)
                    g.tube('p_foil',[branch(k/12) for k in range(13)],.022,5)
                    for j in range(5):
                        t=j*.18
                        for s in (-1,1):
                            g.tube('p_foil',[branch(t),branch(t+.096,s*.078),branch(t+.193,s*.126)],
                                   [.014,.036,.006],5)

def seat(g):
    panel(g,'p_wood','p_wood',0,0,0,.729,2.51,.056,.155)
    for z,h in [(.671,1.361),(2.071,.336)]:panel(g,'p_wood','p_wood',0,-.087,z,.574,h,.053)
    g.box('p_wood',0,-.223,.459,.706,.589,.118)
    g.box('p_wood',0,-.085,2.43,.736,.242,.091)
    g.cyl('p_wood',-.349,-.115,.465,.057,2.032,14)
    for z in (.552,2.339,2.417):g.cyl('p_wood',-.349,-.115,z,.082,.06,16)
    g.radial_arch('p_wood',0,-.095,2.516,.299,.132,.069,16)
    for j in range(17):
        a=pi*j/16
        g.tube('p_wood',[(0,-.069,2.506),(.319*cos(a),-.091,2.508+.313*sin(a))],[.009,.035],7)
    for x in (-1,0,1):
        g.tube('p_wood',[(0,-.085,2.849),(x*.066,-.084,2.927),(x*.119,-.096,3.081-.107*abs(x))],
                    [.029,.049,.007],7)

def candle(g):
    g.profile('p_foil',[(0,.194),(.048,.199),(.071,.179),(.077,.136),(.102,.142),(.19,.131),
        (.272,.104),(.321,.121),(.361,.069),(.419,.094),(.463,.086),(.501,.139),(.539,.136),
        (.553,.086),(.596,.081),(.688,.052),(.719,.096),(.762,.088),(.784,.071),(.854,.059),
        (1.007,.041),(1.044,.072),(1.106,.077),(1.132,.12),(1.201,.145),(1.212,.198),
        (1.24,.2),(1.261,.09),(1.299,.081)],24)
    for j in range(8):
        a=j*pi/4
        with g.at(angle=a):
            g.tube('p_foil',[(0,-.15,.05),(0,-.124,.193),(0,-.111,.29),(0,-.122,.348)],
                   [.022,.037,.023,.041],7)
            g.tube('p_foil',[(0,-.08,.764),(0,-.067,.823),(0,-.041,1.039)],[.027,.021,.009],6)
    g.cyl('p_luna',0,0,1.273,.036,.418,18)
    g.cyl('p_wood',0,0,1.682,.005,.032,6)

def icon(g):
    # A small relief marks the location of the icon. The panel painting is omitted.
    panel(g,'p_giallo','p_verde',0,25.189,4.461,1.952,2.427,.189,.185)
    panel(g,'p_foil','p_foil',0,25.037,4.697,1.571,1.96,.14,.12)
    panel(g,'p_bronze2','p_foil',0,24.936,5.029,.887,1.276,.065)
    for x,z,r in [(-.089,5.986,.181),(.146,5.778,.119)]:
        g.ellipsoid('p_foil',x,24.846,z,r,.027,r,22)
        g.ellipsoid('p_wood',x,24.806,z-r*.107,r*.54,.043,r*.72,16)
        g.ellipsoid('p_foil',x,24.815,z-r*2.449,r*1.193,.068,r*1.543,16)
    for i in range(16):
        a=tau*i/16
        g.ellipsoid('p_foil',.226*cos(a),24.763,5.286+.123*sin(a),.031,.027,.026,8)

def sanctuary_wall(g):
    for z,r,d,h,m in [(0,4.51,.135,10.64,'p_floor'),(8.288,4.52,.205,.159,'p_verde'),
              (9.561,4.513,.211,.151,'p_verde'),(9.73,4.54,.263,.081,'p_luna'),
              (10.362,4.518,.325,.173,'p_luna'),(10.591,4.61,.44,.215,'p_ivory'),
              (10.806,4.568,.305,.346,'p_luna'),(11.152,4.514,.245,.931,'p_porfire'),
              (12.083,4.554,.364,.157,'p_luna'),(12.231,4.575,.435,.107,'p_luna'),
              (12.31,4.57,.591,.29,'p_ivory'),(12.592,4.61,.706,.219,'p_luna')]:
        g.band(m,0,21.15,z,r,d,h,72,start=0,end=pi)
    for j in range(4):
        a=(j-1.5)*pi/4
        with g.at(4.288*sin(a),21.15+4.288*cos(a),0,-a):
            pilaster(g,0,0,.01,10.664,.883,'p_giallo')
            for s in (-1,1):g.box('p_verde',s*.56,.023,.27,.089,.178,8.11)
    for i in range(35):
        a=pi*(i+.5)/35
        with g.at(3.971*cos(a),21.15+3.971*sin(a),12.33,a-pi/2):
            g.block('p_ivory',0,0,0,.147,.427,.267,.022)
            g.box('p_ivory',0,0,.205,.216,.534,.069)

def choir_platform(g):
    # The ends of the semicircle project beyond the straight central stair.
    for z,h,r,m in [(.007,.119,4.284,'p_luna'),(.126,.297,4.215,'p_porfire'),(.423,.069,4.252,'p_luna')]:
        g.band(m,0,21.125,z,r,r-3.194,h,68,start=0,end=pi)

def altar(g):
    sanctuary_wall(g)
    icon(g)
    choir_platform(g)
    for j in range(4):
        g.box('p_luna',0,22.873,j*.123,8.48-j*.443,6.32-j*.474,.125)
        g.box('p_porfire',0,19.814+j*.237,(j+1)*.123,.919,.244,.007)
    for i in range(17):
        a=pi*(i+.5)/17
        g.place('Choir',seat,3.951*cos(a),21.125+3.951*sin(a),.492,a-pi/2)
    g.block('p_luna',0,21.574,.491,4.347,1.29,.33)
    panel(g,'p_porfire','p_giallo',0,20.887,.784,4.263,.882,.103,.161)
    g.box('p_giallo',0,21.56,.781,4.233,1.347,.968)
    for z,d,w in [(1.629,1.364,4.489),(1.736,1.492,4.617),(1.857,.873,4.124)]:
        g.block('p_luna',0,21.571,z,w,d,.124)
    z=1.221
    g.tube('p_foil',[(.732*cos(tau*k/42),20.763,z+.277*sin(tau*k/42)) for k in range(43)],.033,7)
    for i in range(12):
        a=tau*i/12
        g.tube('p_foil',[(0,20.778,z),(.368*cos(a),20.771,z+.216*sin(a))],[.049,.008],7)
    for s in (-1,1):
        for j in range(3):g.place('Candle',candle,s*(.521+.525*j),21.578,1.978)
    with g.at(0,21.466,1.978):
        g.profile('p_foil',[(0,.172),(.143,.188),(.229,.12),(.291,.166),(.42,.071),(.648,.057),
                       (.871,.109),(1.157,.061),(1.348,.115),(1.445,.055)],18)
        g.box('p_foil',0,0,1.381,.073,.078,1.121)
        g.box('p_foil',0,0,2.08,.89,.084,.072)
        for x,z in [(0,2.51),(.43,2.112),(-.43,2.112)]:
            g.ellipsoid('p_foil',x,-.033,z,.082,.05,.077,10)
        for j in range(20):
            a=tau*j/20
            g.tube('p_foil',[(0,.027,2.117),(.309*cos(a),.027,2.117+.317*sin(a))],[.019,.002],5)
