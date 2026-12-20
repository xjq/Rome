"""Three-aisle portico, transitional block, inscription, open bronze leaves."""
from .kit import *
from .orders import order,pilaster
from .carving import modillion
from .interior import conch

def doors(g):
    # At the historic, open doorway both faces of each panelled leaf can be seen.
    for side in (-1,1):
        g.block('p_ashlar',2.727*side,27.27,0,.974,1.574,9.06)
        for k in range(4):
            g.box('p_ivory',side*(2.287+k*.134),28.272-k*.048,0,.16,.532,8.161)
        g.box('p_bronze',side*2.266,27.277,0,.195,.419,7.636)
        with g.at(side*2.174,27.302,.051,side*1.462):
            mid=-side*1.098
            g.box('p_patina' if g.ruin else 'p_bronze',mid,0,0,2.205,.138,7.448)
            for j in range(4):
                for s in (0,1):
                    with g.at(mid,0,.182+1.786*j,pi*s):
                        panel(g,'p_bronze','p_bronze2',0,-.088,0,1.944,1.723,.143,.111)
                        panel(g,'p_patina' if g.ruin else 'p_bronze2','p_bronze',0,-.171,.169,1.623,1.384,.089,.066)
                        for k in (-1,1):
                            for l in (-1,1):g.ellipsoid('p_bronze2',k*.88,-.218,.866+l*.756,.049,.029,.049,8)
            for k in range(19):
                g.ellipsoid('p_bronze2',mid-.974*side,.091,.165+k*.396,.052,.044,.052,10)
            g.cyl('p_bronze2',0,0,.002,.12,7.485,24)
    for z,h,w,d in [(7.49,.17,5.53,1.34),(7.661,.44,6.12,1.619),(8.102,.271,6.431,1.89),
                    (10.033,.236,5.886,1.891),(10.26,.473,6.478,2.159)]:
        g.box('p_ivory',0,27.652,z,w,d,h)
    for i in range(-6,7):
        g.cyl('p_bronze2',i*.364,27.85,8.352,.049,1.721,10)
        for z in (8.431,9.826):g.cyl('p_bronze',i*.364,27.85,z,.091,.121,10)
    for i in range(3):g.box('p_bronze',0,27.848,8.55+i*.61,4.772,.096,.086)
    g.box('p_luna',0,25.657,-.02,5.512,6.724,.036)
    g.box('p_luna',0,29.67,10.704,9.791,7.219,.934)

def transition(g):
    # Solid shoulders flank the entrance. On the porch side they open into two exedrae.
    m='p_weather' if g.ruin else 'p_ashlar'
    g.box('p_brick',0,27.84,11.612,32.88,8.847,12.26)
    g.box('p_ashlar',0,27.919,23.865,33.245,9.218,.427)
    g.roof(0,27.898,24.276,33.169,9.31,2.76,'p_lead' if g.ruin else 'p_copper','p_brick')
    for s in (-1,1):
        g.box(m,s*9.633,26.791,0,13.636,3.42,11.638)
        g.box(m,s*14.468,25.278,0,3.98,5.497,12.28)
        g.box(m,s*4.804,30.49,0,3.449,4.051,12.266)
        g.box(m,s*14.703,30.49,0,3.482,4.051,12.266)
        g.box(m,s*10.115,30.38,11.216,13.207,4.312,4.321)
        g.box(m,s*3.035,29.121,0,1.214,1.546,10.23)
        with g.at(s*4.798,32.532,0,pi):
            panel(g,'p_ivory','p_ashlar',0,0,.518,2.94,10.396,.121)
            pilaster(g,0,-.046,.054,14.257,1.452,'p_ivory')
            g.block('p_ashlar',0,-.087,.006,2.268,1.017,.64)
        with g.at(s*3.07,30.169,0,-s*pi/2):
            for k in range(5):
                g.block('p_ivory',0,0,k*2.121,4.294,.363,2.111,.018)
        g.box('p_ashlar',s*3.049,28.092,9.047,1.246,2.084,1.92)
        with g.at(s*9.746,32.405,0,pi):
            g.band(m,0,0,0,3.701,.526,8.047,44,start=0,end=pi)
            conch(g,0,8.018,3.177,'p_plaster' if g.ruin else 'p_chalk')
            g.arch(m,0,.194,8.01,6.351,.53,0,1.019,26)
            g.radial_arch('p_ashlar',0,-.131,8.01,3.174,.466,.289,27)
            g.band('p_ivory',0,0,7.814,3.331,.284,.219,48,start=0,end=pi)
            for side in (-1,1):
                pilaster(g,side*3.613,0,.006,14.294,1.375,'p_ashlar')
            if not g.ruin:
                g.block('p_luna',0,1.046,0,2.671,1.966,1.892)
                cast(g,1 if s<0 else 2,0,1.047,1.884,5.576)
        with g.at(s*16.413,27.81,0,s*pi/2):
            for j in range(4):
                for k in range(7):
                    g.block(m,(j-1.5)*2.282,0,k*2.036,2.268,.346,2.023,.034,g.ruin and (k+j)%3==0)
            for j in (-1,1):pilaster(g,j*3.74,-.133,0,14.3,1.183,m)
            for z in [14.25,17.372,22.487]:g.box('p_ivory',0,0,z,9.74,.722,.426)
    doors(g)
    for s in (-1,1):
        g.beam('p_ashlar',(s*16.497,32.575,20.348),(0,32.575,26.5),.647,.395)
        g.beam('p_ivory',(s*16.502,32.609,20.777),(0,32.609,26.926),.848,.186)

def roof(g):
    cap='p_lead' if g.ruin else 'p_copper'
    truss='p_wood' if g.ruin else 'p_bronze2'
    m='p_ashlar' if g.ruin else 'p_ivory'
    # Entablature only over the bearing lines, leaving a clear view up into the trusses.
    for z,w,d,h in [(14.291,32.893,1.756,.284),(14.567,33.083,1.883,.347),
                (14.903,33.235,2.047,.199),(15.098,33.46,2.268,.162),
                (15.248,33.001,2.043,1.136),(16.369,33.178,2.222,.192),
                (16.556,33.381,2.433,.112),(16.662,33.674,2.678,.364),
                (17.023,34.232,2.923,.186),(17.204,34.491,3.199,.198)]:
        g.box(m,0,46.994,z,w,d,h)
        for s in (-1,1):g.box(m,s*14.991,39.169,z,d,14.978,h)
    for s in (-1,1):
        g.box('p_ashlar',s*6.442,39.691,14.295,1.776,15.785,.932)
        g.box('p_ivory',s*6.442,39.691,15.22,1.989,15.805,.264)
    for j in range(8):
        y=32.961+j*1.847
        g.box(truss,0,y,16.739,31.816,.271,.469)
        for s in (-1,1):
            g.beam(truss,(15.519*s,y,17.02),(0,y,23.056),.297,.376)
            g.beam(truss,(s*6.441,y,15.45),(s*2.623,y,19.871),.184,.293)
            g.box(truss,6.441*s,y,15.447,.321,.272,5.156)
        g.box(truss,0,y,17.172,.272,.272,5.774)
    # Clad roof sits on a thin boarded deck, without a solid slab below it.
    for s in (-1,1):
        def rake(t,y,dz=0):return (s*17.384*t,y,23.848-6.476*t+dz)
        g.beam(truss,rake(0,40),rake(1,40),16.969,.142)
        for i in range(21):
            a,b=i/21,(i+1)/21
            g.beam(cap,rake(a,40,.135),rake(b,40,.135),17.063,.087)
            g.box(cap,s*17.384*b,40,23.848-6.476*b+.203,.065,17.063,.076)
        for i in range(28):
            y=32.314+i*.58
            g.beam(cap,rake(0,y,.21),rake(1,y,.21),.046,.038)
        # Raised cornices at the pitch and cut modillions with a second dentil band.
        for dz,d,h in [(-.491,.739,.168),(-.323,1.061,.291),(-.032,1.271,.212),(.178,1.382,.105)]:
            g.beam(m,rake(.002,48.099,dz),rake(1,48.099,dz),d,h)
        for i in range(30):
            t=(i+.51)/30
            with g.at(*rake(t,48.386,-.663)):g.box(m,0,0,0,.261,.617,.24)
        g.box(m,s*16.51,40.068,17.007,.698,16.927,.096)
        for j in range(27):
            g.place('ReliefBracket',modillion,s*16.201,32.315+j*.592,16.566,s*pi/2)
    g.surface(m,[(-17.23,47.995,17.35),(0,47.995,23.821),(17.23,47.995,17.35)],[(0,1,2)])
    g.box(m,0,48.486,17.007,33.86,.715,.096)
    for z,d,h in [(14.521,1.831,.048),(14.86,2.034,.051),(15.027,2.15,.054),
                  (16.388,2.284,.036),(16.428,2.369,.039),(16.671,2.577,.032)]:
        g.box(m,0,46.994,z,33.376,d,h)
    for i in range(-28,29):
        g.place('ReliefBracket',modillion,i*.592,48.207,16.566,pi)
    for j in range(9):
        half=15.78-j*1.697
        if half<=0:break
        g.box('p_weather' if g.ruin else 'p_ashlar',0,48.011,17.421+j*.609,half*2,.062,.018)
        for i in range(-6,7):
            x=(i+(j%2)*.5)*2.713
            if abs(x)<half-.97:g.box('p_weather' if g.ruin else 'p_ashlar',x,48.014,17.463+j*.609,.017,.058,.563)
    with g.at(0,48.039,0,pi):
        if not g.ruin:
            # Restrained gilt wreath and ribbons, conjectural treatment of the lost bronze.
            for i in range(62):
                a=tau*i/62
                g.ellipsoid('p_gilt',1.782*cos(a),-.168,20.308+1.762*sin(a),.176,.112,.187,9)
            for s in (-1,1):
                g.tube('p_gilt',[(s*(.17+j*.196),-.161,18.542+.531*sin(j*.246)) for j in range(33)],.061)
                for i in range(26):
                    g.ellipsoid('p_gilt',s*(2.147+i*.227),-.163,19.589-.043*i+.181*sin(.32*i),.208,.104,.148,8)
        else:
            for i in range(93):
                x=g.rng.uniform(-12.671,12.671)
                g.ellipsoid('p_mortar',x,-.019,g.rng.uniform(17.718,22.921-abs(x)*.38),.047,.027,.037,6)
    with g.at(angle=pi):
        g.label('M·AGRIPPA·L·F·COS·TERTIVM·FECIT',0,-48.043,15.817,1.452,'p_bronze' if g.ruin else 'p_bronze2',26.912)
        g.label('IMP·CAES·L·SEPTIMIVS·SEVERVS·PIVS·PERTINAX·AVG·ARABICVS·ADIABENICVS·PARTHICVS·MAXIMVS',0,-47.969,14.771,.212,'p_weather',25.394)
        g.label('ET·IMP·CAES·M·AVRELIVS·ANTONINVS·PIVS·FELIX·AVG·PANTHEVM·VETVSTATE·CORRVPTVM·CVM·OMNI·CVLTV·RESTITVERVNT',0,-47.969,14.591,.168,'p_weather',25.304)

def portico(g):
    g.box('p_ashlar',0,37.301,-1.208,34.562,24.601,1.179)
    for i in range(8):
        for j in range(4):
            x,y=(i-3.5)*4.279,34.313+j*4.187
            g.box('p_luna',x,y,-.04,4.27,4.181,.051)
            if i in (1,2,3,4,5,6):
                g.box('p_rose' if (i+j)%2 else 'p_grey',x,y,.011,3.719,3.67,.005)
                if (i+j)%2:g.cyl('p_luna',x,y,.016,1.421,.004,48)
                else:g.box('p_luna',x,y,.016,2.724,2.684,.004)
    for j in range(3):
        for i in (range(8) if j==0 else (0,2,5,7)):
            x=(i-3.5)*4.283
            rose=bool(j)
            if g.ruin and i==7:rose=not rose
            order(g,x,46.994-j*4.603,.016,14.303,'p_rose' if rose else 'p_grey')
    for i in range(6):
        g.box('p_ashlar',0,49.463+(5-i)*.459,-1.067,34.613,.498,(i+1)*.179)
    g.box('p_ivory',0,49.227,-.142,34.583,.529,.148)
    transition(g)
    roof(g)
