"""Secondary streets, Curia, rear colonnades and the cult precinct of Vesta."""
from .kit import *
from .buildings import precinct_temple
from .plan import grade
from blocks import tree
from market import fountain

def curia(g):
    m='f_bond' if g.ruin else 'fr_lime'
    w,d=20.62,27.79
    for j in range(6):g.box('f_lapis',0,-14.05-(5-j)*.52,j*.23,17.82,.579,.231)
    g.box('fr_marble',0,0,-.65,w+.763,d+.386,2.033)
    for j in range(7):g.box('f_crema',0,-16.73+j*.385,.084+j*.186,8.099,.396,.227)
    g.box(m,0,0,1.381,w,d,20.186)
    for side in (0,pi):
        with g.at(0,0,1.386,side):
            y=-d/2
            for x in (-6.02,0,6.02):grille(g,x,y-.071,11.923,3.656,5.789)
            door(g,0,y-.127,0,4.625,7.241,'fr_green')
            for s in (-1,1):
                for a in (3,9.61):g.box('f_crema',s*a,y-.128,.022,.587,.398,10.879)
                g.box('f_weather' if g.ruin else 'fr_marble',s*6.33,y-.021,0,6.938,.258,8.948)
                if not g.ruin:
                    for z in (.397,7.57):g.box('p_porfire',s*6.31,y-.186,z,6.362,.183,.687)
                    plinth(g,s*6.154,y-1.051,0,1.797,1.838,1.536)
                    cast(g,s*6.154,y-1.051,1.536,3.851,int(1+s),'fr_bronze')
    for s in (-1,1):
        for i in range(7):
            g.box(m,s*10.392,i*4.32-12.96,1.32,.446,.912,19.798)
        if not g.ruin:g.box('fr_red',s*10.34,0,1.32,.141,d,2.386)
    for z in (10.31,20.759):course(g,0,0,z,w+.658,d+.768,.803,'aged' if g.ruin else 'marble')
    tiled(g,21.86,28.78,21.56,4.728)
    if not g.ruin:
        for s in (-1,1):
            g.beam('fr_marble',(s*11,-14.496,21.495),(0,-14.496,26.224),.724,.485)
        g.ellipsoid('fr_gold',0,-14.469,23.618,1.111,.289,1.113,23)
        cast(g,0,-13.939,26.719,2.911,2,'fr_bronze')
        for i in range(6):column(g,(i-2.5)*3.731,-17.769,.164,9.971,'p_grey')
        course(g,0,-15.88,10.118,20.68,5.149,.835)
        g.label('SENATVS · POPVLVSQVE · ROMANVS',0,-18.485,10.481,.516,'fr_bronze',14.11)

def wing(g,w,d,h,n,arched=False,passage=False,steps=0):
    # A sequence of cells behind a sheltered walk.
    g.box('f_umbria' if g.ruin else 'f_crema',0,0,-5.93,w,d,6.05)
    b=w/n
    face=-d*.5
    for j in range(steps):
        g.box('f_weather' if g.ruin else 'f_lapis',0,face-.17-.35*j,-5.31,w,.36,5.418-.197*j)
    for i in range(n+1):
        x=i*b-w*.5
        if g.ruin:
            if i%6!=2:g.block('f_umbria',x,1,.12,.872,d-2.108,g.rng.uniform(.367,3.228),.083,True)
            if i<n and i%5!=3 and not (passage and i==n//2):g.block('f_bond',x+b*.5,d*.5,.12,b,.694,g.rng.uniform(.756,3.267),.064,True)
            if i%3==0:broken(g,x,face,.137,g.rng.uniform(.5,2.713),.416)
            continue
        if not arched:column(g,x,face,.117,h,'fr_marble',False,'dor')
        if i==n:continue
        if passage and i==n//2:
            g.arch('f_bond',0,1.828,.114,b,d-3.598,h-b/2-.53,.524,16,'f_lapis')
            continue
        g.box('fr_lime' if i%3 else 'f_bond',x+b*.5,1.828,.107,b,d-3.598,h)
        g.box('fr_red',x+b*.5,face+3.611,.116,b,.158,h*.337)
        if i%3!=1:door(g,x+b*.5,face+3.492,.121,min(b*.593,2.911),h*.624)
        else:grille(g,x+b*.5,face+3.502,h*.33,b*.54,h*.384)
    if g.ruin:return
    if arched:g.arcade('f_bond',0,face,.124,w,1.411,h,n,1.328,'f_crema')
    course(g,0,0,h+.086,w+.695,d+1.222,.612,'fr_marble')
    with g.at(angle=pi/2):tiled(g,d+1.386,w+.411,h+.678,d*.16)

def tabularium(g):
    with g.at(-136,3,0,pi/2):
        for j in range(12):
            for k in range(17):
                g.block('f_weather' if g.ruin else 'f_crema',(k-8)*5.19,-8.45,j*.891-.513,5.172,3.026,.892,.044,g.ruin and k%7==0)
        g.box('f_umbria',0,1,-4,88,16,14.258)
        course(g,0,0,10.08,89,21,1.176,'f_lapis')
        for j in range(2):
            h=9.443 if not j else 7.747
            z=11.217+j*10.216
            if g.ruin and j:
                g.box('f_bond',0,0,z,87,20,12.43)
                for i in range(13):grille(g,(i-6)*6.582,-10.082,z+3.04,2.238,4.918)
                with g.at(angle=pi/2):tiled(g,21,88,z+12.432,3.217)
                break
            g.arcade('f_crema',0,-9,z,85,2.107,h,11,2.323,'fr_marble')
            for k in range(12):column(g,(k-5.5)*85/11,-10.207,z,h,'f_lapis',False,'dor')
            g.box('f_bond',0,4,z,87,11,h)
            course(g,0,0,z+h,88,22,.827)
        if not g.ruin:
            with g.at(angle=pi/2):tiled(g,23,88,29.943,3.388)

def vesta(g):
    g.cyl('f_lapis',0,0,-1.37,8.816,1.461,60)
    for j in range(4):
        g.cyl('f_weather' if g.ruin else 'fr_marble',0,0,j*.245-.17,8.81-.216*j,.417,60)
    g.cyl('f_bond' if g.ruin else 'fr_lime',0,0,.978,7.823,1.717,60)
    g.cyl('marble',0,0,2.67,7.943,.274,64)
    for i in range(20):
        a=i*pi/10
        if not g.ruin or i in (4,5,6):column(g,6.796*cos(a),6.796*sin(a),2.927,7.863,'marble',True)
        else:broken(g,6.796*cos(a),6.796*sin(a),2.927,g.rng.uniform(.457,1.333),.427)
        if not g.ruin or 3<=i<=7:
            with g.at(angle=a-pi/2):g.box('f_lapis',0,4.833,2.927,.552,.37,7.876)
    a,b=(.97,2.135) if g.ruin else (0,tau)
    g.band('f_bond' if g.ruin else 'fr_lime',0,0,2.92,4.756,.76,7.871,60,start=a,end=b)
    for z,r,d,h,m in [(10.79,7.511,3.602,.361,'marble'),(11.15,7.451,2.995,.615,'fr_marble'),(11.75,7.789,3.61,.387,'marble')]:
        g.band(m,0,0,z,r,d,h,60,start=a,end=b)
    if g.ruin:return
    door(g,0,-4.771,2.957,2.917,5.371,'fr_bronze')
    for j in range(17):g.box('fr_marble',0,-8.025-(16-j)*.31,-1.1,3.74,.339,4.042-(16-j)*.22)
    # A raised smoke aperture above the conical roof.
    g.band('fr_green',0,0,12.118,7.99,.368,3.787,80,dr=-6.714)
    for i in range(40):
        a=tau*i/40
        g.beam('fr_bronze',(8*cos(a),8*sin(a),12.154),(1.295*cos(a),1.295*sin(a),15.934),.065,.047)
    g.band('fr_gold',0,0,15.883,1.449,.341,.265,40)

def basin(g,w,d):
    g.box('f_lapis',0,0,0,w,d,.343)
    g.box('fr_water' if not g.ruin else 'pool',0,0,.333,w-.42,d-.42,.093)
    for s in (-1,1):
        for z,t,h in [(.234,.36,.276),(.501,.46,.101)]:
            g.box('fr_marble',s*(w-.359)/2,0,z,t,d,h)
            g.box('fr_marble',0,s*(d-.359)/2,z,w-.571,t,h)

def vestals(g):
    g.box('f_bond',0,0,-6,83,49,6.036)
    g.box('vicus' if g.ruin else 'fr_marble',0,0,.024,65,22,.079)
    for s in (-1,1):
        with g.at(0,s*16.48,0,0 if s>0 else pi):wing(g,63,13.331,6.319,16)
        with g.at(s*36.52,0,0,-s*pi/2):wing(g,46,10.159,6.329,11,passage=s<0)
        for j in range(-5,6):
            x=j*5.321
            plinth(g,x,s*8.211,.097,1.47,1.397,1.168,'f_weather' if g.ruin else 'fr_marble')
            if not g.ruin or j%3==0:cast(g,x,s*8.211,1.265,2.061+(.101*j)% .31,2,'p_statuary',pi if s<0 else 0)
        for j in (-1,1):
            g.place('Cypress',lambda q:tree(q,5,False),j*24.22,s*5.695,.124,j,.727,.727,.917)
    for j in (-1,0,1):
        with g.at(j*17.491,0,.09):basin(g,11.54 if j else 15.221,6.91)
    # A later polygonal enclosure is still legible within the central basin.
    if g.ruin:g.band('f_umbria',0,0,.511,3.26,.372,.304,8)
    for j in range(24):
        h=.218*(j+1)
        g.box('f_lapis',-41.673-.361*(23-j),0,-5.137,.374,5.716,h)
    for s in (-1,1):
        g.box('f_bond',-45.728,s*3.221,-5.177,8.831,.756,5.281)
        g.box('marble',-45.728,s*3.221,.113,8.99,.942,.206)

def aedicule(g):
    # Small shrine beside the western approach to the Atrium Vestae.
    plinth(g,0,0,-.11,4.72,3.82,1.861,'f_weather' if g.ruin else 'fr_marble')
    for s in (-1,1):
        if g.ruin and s==1:broken(g,1.612,-1.294,1.751,.875,.263)
        else:column(g,s*1.612,-1.294,1.751,4.752,'p_rose')
    g.box('f_bond',0,1.184,1.751,3.675,.651,4.784 if not g.ruin else 1.035)
    if g.ruin:return
    cast(g,0,.073,1.751,3.162,2)
    course(g,0,0,6.502,4.521,3.936,.729)
    tiled(g,5.281,4.612,7.201,1.287)

def round_hall(g):
    g.cyl('f_bond',0,0,-3.787,10.183,4.31,52)
    for i in range(5):g.box('f_lapis',0,-10.832-.362*(4-i),-.411+i*.19,10.893,.46,.218)
    g.cyl('f_bond' if g.ruin else 'fr_lime',0,0,.517,9.986,12.459,60)
    for s in (-1,1):
        g.box('f_bond',s*11.23,1.51,-3,5.428,15.53,13.747)
        g.box('f_lapis',s*11.13,-6.81,-2.85,5.593,2.206,3.182)
        g.box('f_weather',s*11.241,1.508,-3,5.882,16.213,3.271)
        with g.at(s*13.913,1.397,0,s*pi/2):
            for k in range(3):
                x=(k-1)*4.762
                g.box('f_umbria' if g.ruin else 'fr_marble',x,-.059,.188,.673,.477,9.939)
                if k<2:grille(g,x+2.381,-.154,3.685,1.65,3.207)
            course(g,0,0,9.898,15.918,1,.995)
        for k in (-1,1):column(g,s*11.241+k*1.729,-6.732,.319,9.356,'p_grey')
        course(g,s*11.22,-6.18,9.598,5.649,2.594,1.078,'f_lapis')
        column(g,s*3.021,-10.637,.486,7.005,'p_porfire')
        with g.at(s*6.289,-7.526,.521,s*.665):grille(g,0,-.251,2.313,2.01,4.119)
    door(g,0,-10.024,.492,4.351,6.138,'fr_green')
    course(g,0,-10.387,7.489,7.732,1.976,.944)
    g.band('marble',0,0,12.48,10.427,1.042,.898,64)
    for j in range(12):
        a,b=j*pi/24,(j+1)*pi/24
        g.cyl('lead' if g.ruin else 'fr_green',0,0,13.376+6.234*sin(a),10.322*cos(a),6.234*(sin(b)-sin(a)),64,10.322*cos(b))
    if g.ruin:
        g.cyl('fr_lime',0,0,19.49,1.733,2.197,16)
        g.cyl('lead',0,0,21.62,2.105,1.913,24,.197)

def west(g):
    tabularium(g)
    precinct_temple(g,'Saturn',11.591,6,'ion','saturn','p_grey','SENATVS POPVLVSQVE ROMANVS',7)
    precinct_temple(g,'Vespasian',14.33,6,'cor','vespasian','marble','DIVO VESPASIANO AVGVSTO S P Q R',5)
    precinct_temple(g,'Concordia',12.294,8,'cor','platform','fr_marble','CONCORDIAE AVGVSTAE',5)
    with g.at(-111,-30.881,.037,pi/2):wing(g,22.829,11.73,7.492,5)
    with g.at(-81,58,0):wing(g,28,16,7.069,5,True)
    with g.at(-42,78,.523,-.278):wing(g,36.296,17.381,8.471,7,True)
    with g.at(-11.49,66.14,.183,radians(-21.56)):curia(g)

def east(g):
    precinct_temple(g,'Caesar',12.233,6,title='DIVO IVLIO')
    precinct_temple(g,'Castor',14.694,8,'cor','castor','marble','CASTORI ET POLLVCI',10)
    precinct_temple(g,'Antoninus',14.344,6,'cor','church','p_grey','DIVO ANTONINO ET DIVAE FAVSTINAE',6)
    with g.at(176.831,26.87,4.128,.044):round_hall(g)
    with g.at(112.519,-26.111,.998,-pi/2):vesta(g)
    with g.at(161.202,-44.593,5.203):vestals(g)
    with g.at(115.862,-37.364,.294,-pi/2):aedicule(g)
    if not g.ruin:
        with g.at(150.682,16.852,grade(150.682)-.04):fountain(g)
    with g.at(95.124,-52.282,.232):basin(g,10.842,11.08)
    with g.at(112.018,-5.677,.585,pi-.119):wing(g,26.338,12.939,6.386,5)
    with g.at(164.14,-9.84,4.095,pi+.036):wing(g,71.72,14.526,7.426,14,steps=16)
    with g.at(244.423,-25.961,5.021,pi):wing(g,72.285,31.451,10.913,14,True)
    with g.at(163.316,61.273,5.087,-.097):wing(g,50.78,16.71,10.15,10)
    with g.at(12,-101.31,.271,pi):wing(g,75.32,27.44,8.78,15,True)
    with g.at(62,-98.26,.301,pi):wing(g,21.563,19.682,7.287,4)

def rear_streets(g):
    # Conjectural frontage at the transition into the imperial fora.
    with g.at(46,93.6,3.23):wing(g,72,15.36,9.11,15,True,True,14)
    with g.at(119,93.2,4.01):wing(g,61,13.81,7.898,12,steps=14)
    with g.at(183,93.2,5.47):wing(g,52,14,9.961,10,True,steps=6)
    for i,(u,v,z) in enumerate([(5,84,0),(10,82,0),(25,78,0),(71,76,0),(83,73,0),
        (106,74,0),(112,77,.1),(117,71,.3),(150,76,2),(157,76,2.3),(185,78,3.6),
        (202,70,4.6),(205,57,4.9),(201,49,4.6),(198,43,4.4),(194,35,4.2),
        (145,-77,1.7),(151,-77,2),(185,-74,3.7),(195,-76,4.2),(210,-55,5)]):
        k=.778+(i*.137)% .52
        g.place('ForumPine'+str(i%2),lambda q:tree(q,4,False),u,v,z,i*2.372,k,k,k)
