"""Central hall, four plunge basins, eastern swimming court."""
from .kit import *
W,D,H=plan['hall']
B=W/3
SPRING=H-12

def cross(g,w,d,h,r,ornate=True):
    # Each web is a portion of a cylinder trimmed along the two diagonal groins.
    for j in range(4):
        with g.at(angle=j*pi/2):
            a,b=(w/2,d/2) if j%2==0 else (d/2,w/2)
            def p(t,k,lift=0):
                return a*sin(t),b*(abs(sin(t))+(1-abs(sin(t)))*k),h+r*cos(t)+lift
            for i in range(-24,24):
                t=i*pi/48;u=(i+1)*pi/48
                for k in range(4):
                    mat='t_shell'
                    if ornate and k in (0,3):mat='t_gold'
                    pts=[p(t,k/4),p(t,(k+1)/4),p(u,(k+1)/4),p(u,k/4)]
                    g.quad(mat,*dict.fromkeys(pts))
            if not ornate:continue
            for t in (.025,.93):
                g.tube('t_honey',[p(i*pi/60,t,-.06) for i in range(-30,31)],.162,9)
            for i in (-15,-9,-3,3,9,15):
                t=i*pi/48
                g.tube('p_giallo',[p(t,k,-.072) for k in (.06,.96)],.104,7)
                g.ellipsoid('p_foil',*p(t,.519,-.062),.439,.477,.252,12)
            g.tube('p_luna',[p(i*pi/72,0,-.12) for i in range(37)],.239,12)

def clerestory(g,w):
    # Screen and springer fill the opening below the curved end of the vault.
    r=(w-3.21)/2
    for s in (-1,1):g.box('t_shell',s*(r+.81),0,SPRING-.12,1.623,1.31,12.81)
    g.arch('t_shell',0,0,SPRING,r*2,1.31,.11,12.58-r,28)
    window(g,2*r,.116,SPRING)
    g.radial_arch('t_honey',0,-.664,SPRING+.1,r,.273,.621,27)
    course(g,0,0,SPRING-.543,w,1.59,.552,'p_luna')

def plunge(g):
    with g.at(0,18.94):
        basin(g,13.47,8.19,.164,1.172,True)
    if g.ruin:
        for s in (-1,1):ruin(g,s*5.597,24.06,7.96,2.17,12.73+2*s)
        g.arch('f_bond',0,24,0,3.51,2.28,6.262,2.69,21)
        return
    g.box('f_bond',0,25.918,0,B,1.81,18.631)
    g.box('tile',0,19.771,17.79,B,13.97,1.002)
    for j in (-1,0,1):
        x=j*5.117
        niche(g,x,22.979,1.812,4.136,6.673,j+1)
        for a in (-1,1):
            g.box('p_luna',x+a*2.282,24.16,0,.631,2.52,13.906)
        revet(g,x,22.961,0,4.562,1.811,'p_verde')
        g.box('t_shell',x,23.799,9.006,4.922,2.035,5.104)
        crown(g,x,22.636,9.033,4.37,.496,1.437,j!=0)
    for s in (-1,1):
        g.box('t_shell',s*8.223,23.748,0,3.07,2.248,14.137)
        g.box('p_luna',s*8.373,18.52,0,2.61,9.181,17.914)
        for a in (0,pi):
            with g.at(s*7.074,18.5,0,a+pi/2):revet(g,0,0,.061,7.566,5.841)
        column(g,s*6.707,14.866,.01,12.141,'p_rose')
    course(g,0,23,13.364,B,2.398,.948)
    g.box('p_giallo',0,19.623,14.236,B,10.26,3.752)

def pool_wall(g):
    # Y points away from the central nave. The three bay arch is open at grade.
    for i in (-1,0,1):
        with g.at(i*B,0):
            if i:plunge(g)
            if g.ruin:
                if i!=0:g.arch('f_bond',0,14.72,0,14.51,5.347,10.687,1.861,24,'f_umbria')
                continue
            g.arch('p_luna',0,14.071,0,14.55,3.707,10.336,3.289,27)
            g.radial_arch('t_honey',0,12.174,10.336,7.282,.432,.786,31)
            g.radial_arch('p_porfire',0,12.097,10.336,8.071,.372,.225,32)
            for s in (-1,1):
                g.box('p_luna',s*8.485,14.135,0,2.45,3.842,10.372)
                revet(g,s*8.451,12.13,.145,2.353,9.934,'p_porfire')
                g.cyl('p_giallo',s*7.367,12.224,.011,.463,10.317,32)
                g.ellipsoid('p_gilt',s*6.985,12.191,16.684,.956,.165,.956,24)
                g.ellipsoid('p_verde',s*6.985,12.005,16.684,.699,.097,.699,24)
            with g.at(0,12.79):clerestory(g,B)
            course(g,0,12.184,18.751,B,1.183,1.408,'p_pavonazzo')
            g.box('t_gold',0,11.547,19.074,B,.12,.556)
            for k in range(29):g.box('p_luna',(k-14)*B/29,11.446,18.681,.277,.409,.293)
    for i in range(4):
        x=(i-1.5)*B
        if g.ruin:
            ruin(g,x,15.183,4.829,6.641,g.rng.uniform(23.9,34.3))
            broken(g,x,10.464,.018,g.rng.uniform(.32,1.86),1.219)
        else:
            g.box('f_bond',x,15.919,0,4.371,7.947,23.887)
            column(g,x,10.584,.018,19.428,'p_grey',False,'cor',1.185)
            course(g,x,10.69,19.411,3.392,3.716,1.51,'p_luna')

def hall(g):
    for a in (0,pi):
        with g.at(angle=a):pool_wall(g)
        with g.at((29 if a==0 else -29),0,0,pi/2+a):
            if g.ruin:
                for s in (-1,1):ruin(g,s*9.383,0,6.924,4.671,20.61+3.73*s)
                g.arch('f_bond',0,0,0,12.8,4.571,8.841,1.913,26,'f_umbria')
                continue
            g.arch('p_luna',0,0,0,12.8,3.22,9.182,5.318,26)
            for s in (-1,1):
                g.box('t_shell',s*9.341,.522,0,5.95,3.302,20.941)
                revet(g,s*9.24,-1.154,9.15,5.51,9.512,'p_porfire')
                g.ellipsoid('p_gilt',s*8.665,-1.361,14.291,1.157,.193,1.157,28)
                revet(g,s*9.24,-1.151,0,5.51,8.931)
                plinth(g,s*8.786,-2.048,.029,2.339,2.318,1.692,'p_porfire')
                cast(g,s*8.786,-2.048,1.72,5.782,1+int(s))
                column(g,s*6.38,-1.553,0,9.18,'p_porfire')
            g.radial_arch('p_giallo',0,-1.697,9.182,6.4,.435,.733,29)
            g.box('t_gold',0,-1.659,17.376,20.42,.131,1.466)
            course(g,0,-1.683,18.871,23.97,1.28,1.086,'p_luna')
            clerestory(g,24)
    if g.ruin:
        for i in range(77):
            x=g.rng.uniform(-27,27);y=g.rng.choice([-1,1])*g.rng.uniform(7,10)
            g.block('f_weather',x,y,0,g.rng.uniform(.33,2.61),1.127,g.rng.uniform(.07,.443),.051,True)
        for i in (-1,1):g.box('t_wave',i*18.6,0,.001,7.53,5.418,.018)
        return
    for i in (-1,0,1):
        g.place('Groin',lambda q:cross(q,B,D,SPRING,12),i*B)
        for j in (-1,0,1):
            for k in (-1,0,1):
                x=i*B+j*B/3;y=k*6.453
                g.box('t_honey',x,y,.001,6.397,6.404,.008)
                g.box('p_dark',x,y,.009,5.846,5.842,.007)
                g.box('p_floor',x,y,.016,5.601,5.602,.004)
                g.place('SunDisc',lambda q:medallion(q,0,0,2.553),x,y)
        for a in (-1,1):
            g.box('t_braid',i*B,a*10.759,.001,B,1.912,.018)
    for side in (-1,1):
        for x in (-13.77,13.77):
            bench(g,x,8.614*side)
    # Low circular fountain, with a clear path to either side.
    g.cyl('p_verde',0,0,.045,2.664,.161,60)
    g.band('p_giallo',0,0,.198,2.518,.239,.422,60,dr=.144)
    g.cyl('t_water',0,0,.491,2.364,.026,60)
    labrum(g,0,0,1.63)
    for j in range(8):
        with g.at(angle=j*pi/4):jet(g,0,-1.79,1.9,.365,1.379)
    with g.at(angle=pi/2):tiled(g,32.871,64.38,33.621,4.264)
    g.box('f_bond',0,0,33.194,61.762,26.936,.534)

def natatio(g):
    _,y,w,d=plan['natatio']
    with g.at(0,y):basin(g,w,d,.098,1.321)
    if g.ruin:
        for j in range(7):ruin(g,(j-3)*8.697,55,3.164,3.786,g.rng.uniform(4,16.61))
        for i in range(6):
            ruin(g,(i-2.5)*8.697,56.55,5.564,1.565,g.rng.uniform(1.065,8.48))
        return
    g.box('f_bond',0,57,0,56,2.436,22.613)
    for j in range(6):
        with g.at((j-2.5)*8.697,0):
            for row in range(2):
                z=row*10.33
                niche(g,0,53.329,z+1.574,5.81,7.013,(j+row)%3,'p_verde' if j%2 else 'p_porfire')
                revet(g,0,53.287,z,5.754,1.573)
                crown(g,0,52.869,z+9.179,6.475,.912,1.091,bool((j+row)%2))
                for s in (-1,1):column(g,s*2.891,52.821,z,8.888,'p_rose' if row else 'p_grey')
            jet(g,0,51.226,1.467,1.322,1.468)
            g.box('t_honey',0,52.178,0,1.46,2.029,1.673)
    for j in range(7):
        x=(j-3)*8.697
        g.box('p_pavonazzo',x,54.459,0,3.424,3.02,21.823)
        if j in (1,3,5):
            column(g,x,51.979,0,20.643,'p_grey')
            course(g,x,52.582,20.526,3.752,4.262,1.35)
        for z in (1,11.36):revet(g,x,52.906,z,3.34,7.691,'p_porfire')
    for z in (10.089,20.625):course(g,0,54.884,z,55.56,4.826,1.497)
    for s in (-1,1):
        for j in range(4):column(g,s*27.475,27.74+j*7.852,0,13.29,'p_grey')
        course(g,s*27.475,39.5,13.258,2.422,26.017,1.207)
        bench(g,s*11,25.01)
        column(g,s*6.381,21.98,0,13.293,'p_rose')
    course(g,0,21.98,13.263,15.611,2.622,1.243)
    g.box('t_shell',0,20.986,14.469,16.424,10.835,3.289)
