"""Section through the furnaces, service corridor, suspensura and tubuli."""
from .kit import *

def pillar(q):
    for i in range(15):
        k=.385 if i in (0,14) else .271
        q.box('t_mortar',0,0,i*.116,k-.035,k-.035,.02)
        q.block('t_clay' if i%3 else 'f_bond',0,0,i*.116+.019,k,k,.098,.009)

def flue(q):
    for i in range(5):
        z=i*.354
        for s in (-1,1):
            q.box('t_clay',s*.121,0,z,.028,.228,.347)
            q.box('t_clay',0,s*.1,z,.217,.029,.347)
    q.box('t_char',0,0,1.731,.207,.191,.012)

def underfloor(g):
    z=plan['undercroft']
    # Clear inspection aisles by the wall between the square brick stacks.
    for offset,rows in [(-53.118,20),(-28,11)]:
        with g.at(0,offset,z):
            g.box('t_char',0,0,-.347,27,rows*.986+1.829,.361)
            for i in range(-13,14):
                for j in range(rows):
                    if g.ruin and g.rng.random()<.179:continue
                    g.place('Pila',pillar,i*.91,(j-(rows-1)/2)*.97,0,g.rng.uniform(-.025,.025))
            for side in (-1,1):
                g.box('t_char',12.865*side,0,0,.545,rows*.975+1.65,1.792)
                for j in range(rows*2):
                    g.place('Tubulus',flue,side*12.473,(j-rows+.5)*.479,.017)
    g.box('t_char',0,-63.371,z,26,.43,1.783)
    g.box('t_char',0,-21.872,z,26,.43,1.738)
    # Brick risers behind the marble linings, exhausting above the service roofs.
    for s in (-1,1):
        g.box('f_bond',s*12.641,-31.667,-2.2,1.223,1.656,20.516)
        for j in range(10):
            g.place('Tubulus',flue,s*12.229,-31.67,j*1.76-.448)
        if not g.ruin:
            g.box('f_bond',s*12.481,-31.667,18.275,1.441,1.75,3.429)
            course(g,s*12.481,-31.667,21.554,1.475,1.77,.388,'f_umbria')
            g.box('t_char',s*12.481,-31.667,21.93,1.21,1.526,.017)

def hearth(g):
    g.arch('t_char',0,0,0,2.314,2.226,1.172,.964,28,'f_umbria')
    g.radial_arch('f_bond',0,-1.231,1.17,1.157,.483,.517,21)
    for side in (-1,1):
        g.box('f_umbria',side*1.679,0,0,1.051,2.336,3.279)
        g.box('t_char',side*1.296,1.061,0,.518,1.351,4.107)
        for j in range(6):g.block('f_bond',side*1.409,-1.312,j*.194,.52,.53,.191,.018)
    g.box('t_char',0,2.076,0,3.753,.683,5.186)
    g.box('f_umbria',0,0,3.259,3.91,2.417,1.331)
    g.box('t_char',0,-.53,.017,2.497,2.366,.217)
    if g.ruin:return
    g.cyl('fr_bronze',0,-1.268,3.049,1.092,1.706,40,.926)
    for z in (3.241,4.599):g.band('p_gilt',0,-1.268,z,1.109,.155,.092,40)
    g.cyl('fr_bronze',0,-1.268,4.731,.942,.344,40,.269)
    g.tube('p_copper',[(0,-1.268,5.048),(0,-1.268,5.342),(.483,-1.268,5.697),(1.523,-1.268,5.697)],.136,14)
    for j in range(11):
        a=j*.927
        g.tube('f_oak',[(-.897*cos(a),-.61-.51*sin(a),.291),(.817*cos(a),-.316+.641*sin(a),.484)],.124,10)
        g.cyl('t_light',.698*cos(a),-.475+.56*sin(a),.321,.243,.31+.817*(sin(j*2)**2),8,.019)

def service(g):
    x,y,z=plan['tunnel']
    with g.at(x,y,z):
        g.box('f_weather',0,0,-.317,79.925,9.421,.333)
        for i in range(40):
            for j in range(3):g.box('t_mortar',(i-19.5)*1.977,(j-1)*2.133,.015,1.961,2.115,.069)
        # Brick tunnel vault. The floor above remains intact.
        for i in range(28):
            def p(x,t):return (x,3.241*cos(t),3.142+3.053*sin(t))
            a=i*pi/28;b=(i+1)*pi/28
            g.quad('t_char',p(-40,a),p(40,a),p(40,b),p(-40,b))
        for i in range(-6,7):
            with g.at(i*6.123,0,0,pi/2):
                g.radial_arch('f_umbria',0,0,3.079,2.928,.584,.357,23)
                for side in (-1,1):g.box('f_bond',side*3.124,0,0,.439,.673,3.119)
        for side in (-1,1):
            g.box('t_char',side*39.187,0,0,.973,7.51,6.573)
            for j in range(-6,7):
                with g.at(j*6.123,side*3.894,0,0 if side>0 else pi):
                    if (j+side)%4==1:hearth(g)
                    else:
                        g.box('t_char',0,0,0,6.148,1.409,4.262)
                        if not g.ruin and j%2:
                            for i in range(7):
                                for k in range(5-i//3):
                                    xx=(i-3)*.21;zz=.209+k*.192
                                    g.tube('cedar',[(xx,-.74,zz),(xx,-1.628-g.rng.random()*.187,zz)],.092,9)
                    for t in (-1,1):g.box('f_umbria',t*2.745,.276,0,1.118,1.867,5.4)
            if not g.ruin:
                for h in (1.976,2.427):
                    g.tube('p_copper',[(-39,side*2.412,h),(39,side*2.412,h)],.129,16)
                    for j in range(-11,12):g.tube('fr_bronze',[(3.06*j-.06,side*2.412,h),(3.06*j+.06,side*2.412,h)],.167,12)
            for j in (-5,-1,3,5):
                g.box('fr_bronze',j*6.123,side*2.739,2.715,.417,.651,.095)
                g.cyl('t_light',j*6.123,side*2.536,2.804,.102,.284,12,.05)
    underfloor(g)
