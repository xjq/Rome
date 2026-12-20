"""Opus sectile, the six screened exedrae, high apse and eight aedicules."""
from .kit import *
from .orders import order,pilaster
from .sanctuary import mosaic,altar

def pavement(g):
    # 10 Roman feet per square surrounded by bands of three Roman feet.
    g.cyl('p_ivory',0,0,-1.065,28.32,1.042,192)
    pitch=3.848
    for i in range(-6,7):
        for j in range(-6,7):
            if hypot(i,j)*pitch>24.25:continue
            x,y=i*pitch,j*pitch
            disk=(i+j)%2==0
            with g.at(x,y,0,(i+2*j)*pi/2):
                g.box('p_floor',0,0,-.024,pitch-.008,pitch-.008,.019)
                outer='p_giallo' if disk else 'p_porfire'
                inner=('p_porfire' if i%2 else 'p_grey') if disk else ('p_pavonazzo' if i%2 else 'p_verde')
                g.box(outer,0,0,-.005,2.957,2.957,.004)
                if disk:g.cyl(inner,0,0,-.001,1.38,.003,72)
                else:g.box(inner,0,0,-.001,2.262,2.262,.003)
    g.band('p_verde',0,0,.003,21.534,.113,.003,192)
    for n,r in [(8,1.16),(14,2.215)]:
        for i in range(n):
            a=tau*(i+.5)/n
            x,y=r*cos(a),r*sin(a)
            g.band('p_bronze2',x,y,.002,.044,.012,.004,20)
            g.cyl('p_shade',x,y,.003,.032,.0017,20)
    for i in range(8):
        with g.at(angle=i*pi/4):
            g.box('p_giallo',0,23.996,-.025,10,5.24,.028)
            g.box('p_pavonazzo',0,24,-.01,8.99,4.689,.015)

def conch(g,y,z,r,m,gilded=False):
    # Half of a hemispherical vault, facing toward the central volume.
    pts=[(r*cos(pi*i/48)*cos(t),y+r*sin(pi*i/48)*cos(t),z+r*sin(t))
         for t in np.linspace(0,pi*.5,21) for i in range(49)]
    g.skin(m,pts,[(i,i+49,i+50,i+1) for i in range(49*20) if i%49<48])
    if gilded:mosaic(g,y,z,r)

def niche(g,k):
    axial=k in (0,4)
    end=12.812 if axial else 10.742
    if k==0:
        g.box('p_luna',0,24.15,10.725,9.32,5.91,2.097)
        panel(g,'p_porfire','p_luna',0,21.11,10.864,8.97,1.729,.165)
        for i in range(19):g.box('p_gilt',(i-9)*.426,20.954,11,.052,.04,1.421)
    elif k%2==0:
        g.band('p_pavonazzo',0,21.15,0,4.81,.347,end,60,start=0,end=pi)
        if k==4 and g.ruin:
            altar(g)
        else:
            for i in range(15):
                a=pi*(i+.5)/15
                with g.at(4.43*cos(a),21.15+4.43*sin(a),0,a-pi/2):
                    panel(g,'p_giallo' if i%2 else 'p_pavonazzo','p_verde',0,0,1.51,.927,8.294,.074)
                    panel(g,'p_porfire','p_giallo',0,-.085,.289,.894,1.139,.084)
            for z,d,h,m in [(0,.384,.29,'p_luna'),(1.429,.328,.083,'p_verde'),(1.503,.394,.114,'p_ivory'),
                     (9.772,.368,.22,'p_ivory'),(10.28,.362,.23,'p_ivory'),(end-.31,.385,.31,'p_ivory')]:
                g.band(m,0,21.15,z,4.644,d,h,48,start=0,end=pi)
        if k==4 and not g.ruin:
            with g.at(0,23):
                g.profile('p_luna',[(0,2.034),(.166,2.034),(.177,1.951),(.211,1.953),(.252,1.829)],64)
                g.cyl('p_porfire',0,0,.239,1.821,.898,64)
                g.profile('p_luna',[(1.101,1.827),(1.151,1.895),(1.23,1.922),
                           (1.26,1.944),(1.304,2.027),(1.447,2.027)],64)
                for z in (.313,1.039):g.band('p_gilt',0,0,z,1.836,.035,.039,64)
            cast(g,0,0,23,1.441,6.53)
        elif k!=4:
            panel(g,'p_dark' if g.ruin else 'p_giallo','p_bronze2',0,25.339,1,4.341,5.01,.148)
            g.block('p_porfire',0,24.026,0,3.7,1.128,1.12)
            g.block('p_ivory',0,24.026,1.12,3.86,1.26,.191)
    else:
        g.box('p_pavonazzo',0,25.746,.002,10.99,.77,end)
        for i in range(-2,3):
            panel(g,'p_giallo' if i%2 else 'p_floor','p_verde',i*1.877,25.271,.6,1.849,9.33,.116)
        g.block('p_luna',0,24.33,0,3.31,1.4,1.366)
        panel(g,'p_porfire','p_giallo',0,23.589,.121,2.88,1.055,.115)
        if g.ruin:
            panel(g,'p_wood','p_gilt',0,25.065,2.02,2.097,3.167,.091)
            g.box('p_gilt',0,24.917,2.55,.052,.052,2.034)
            g.box('p_gilt',0,24.917,3.97,1.168,.053,.055)
    if axial:
        g.arch('p_ivory',0,21.311,12.81,8.88,.53,0,4.405,36)
        g.radial_arch('p_pavonazzo',0,21.048,12.81,4.43,.35,.647,33)
        conch(g,21.15,12.807,4.435,'p_foil' if k==4 and g.ruin else 'p_chalk',k==4 and g.ruin)
        for s in (-1,1):
            order(g,s*4.965,20.371,.004,10.745,'p_rose' if g.ruin else 'p_porfire',True)
            g.box('p_luna',s*4.955,20.57,10.742,1.877,1.847,2.078)
            panel(g,'p_pavonazzo','p_giallo',s*4.955,19.58,11.099,1.825,1.31,.105)
            for height in (10.742,12.521):
                g.block('p_ivory',s*4.955,20.512,height,2.036,2.244,.318)
            if not k:g.box('p_pavonazzo',s*3.746,23.25,.004,1.875,4.364,12.793)
    else:
        col='p_giallo' if k%2 else 'p_pavonazzo'
        for s in (-1,1):
            order(g,s*1.672,21.123,.008,10.734,col,True)
            pilaster(g,s*4.917,20.941,.009,10.733,1.02,col)
        g.box('p_lime',0,23.958,10.717,10.015,5.704,.346)
        g.box('p_porfire',0,21.706,10.725,10.617,1.697,.182)
    for s in (-1,1):
        if k%2:
            with g.at(s*4.91,23.365,0,-s*.156):
                g.box('p_giallo',0,0,0,.38,4.84,end)

def shrine(g,k):
    # The small tabernacles occupy the piers between the eight large openings.
    with g.at(0,21.336):
        panel(g,'p_giallo','p_verde',0,0,.21,6.286,10.33,.114)
        for sign in (-1,1):
            panel(g,'p_pavonazzo','p_porfire',sign*2.449,-.11,1.793,1.134,6.426,.086)
            for z in (1.087,9.41):
                with g.at(sign*2.438,-.244,z):
                    g.ellipsoid('p_verde',0,0,0,.432,.051,.432,20)
                    g.ellipsoid('p_porfire',0,-.052,0,.343,.051,.343,20)
        g.block('p_ivory',0,-.759,0,4.064,1.625,.36)
        g.block('p_pavonazzo',0,-.78,.357,3.91,1.414,1.424)
        panel(g,'p_porfire','p_verde',0,-1.52,.479,3.31,1.162,.109)
        g.block('p_luna',0,-.762,1.72,4.16,1.74,.299)
        panel(g,'p_dark' if k%2 else 'p_porfire','p_verde',0,-.197,2.019,2.882,4.837,.127)
        for s in (-1,1):
            order(g,s*1.476,-1.21,2.017,4.565,'p_grey' if g.ruin else 'p_porfire')
        g.box('p_verde',0,-.764,6.56,3.859,1.572,.426)
        g.box('p_giallo',0,-.78,6.721,3.968,1.597,.173)
        crown(g,0,-.865,7.212,4.351,1.93,.899,k%2==0,'p_ivory','p_verde')
        g.box('p_ivory',0,-.803,2.012,1.58,1.207,.209)
        if not g.ruin or k in (0,3,4,7):
            cast(g,[1,2,0,2,1,0,2,0][k],0,-.916,2.215,3.28)
        else:
            panel(g,'p_wood','p_gilt',0,-.431,2.508,1.731,3.321,.105)
            g.box('p_gilt',0,-.565,3.04,.073,.09,2.222)
            g.box('p_gilt',0,-.567,4.617,1.06,.096,.074)

def attic(g):
    # A surviving strip of the antique pilastered scheme interrupts the later treatment.
    for k in range(32):
        if k%16 in (0,1,15):continue
        with g.at(angle=k*tau/32):
            old=not g.ruin or k in (11,12,13)
            if k%2:
                w=2.475 if old else 3.262
                panel(g,'p_pavonazzo' if old else 'p_giallo','p_verde',0,21.338,14.142,w,5.761,.161,.142)
                panel(g,'p_porfire' if old else 'p_pavonazzo','p_luna',0,21.19,14.438,w-.548,5.141,.115,.064)
                if old:
                    for sign in (-1,1):
                        pilaster(g,sign*1.541,21.216,14.024,6.091,.427,'p_porfire')
            else:
                # A deep blind window with a projecting sill, lintel and bronze screen.
                panel(g,'p_dark','p_verde',0,21.452,14.451,2.538,4.96,.226,.139)
                g.box('p_weather',0,21.355,14.542,2.074,.051,1.567)
                for s in (-1,1):g.box('p_luna',s*1.21,21.237,14.31,.26,.542,5.19)
                for z in (14.293,19.287):g.box('p_ivory',0,21.211,z,2.871,.732,.218)
                if old:
                    for i in range(-3,4):g.box('p_bronze2',i*.293,21.287,14.548,.056,.105,4.681)
                    for j in range(15):g.box('p_bronze2',0,21.278,14.648+j*.314,2.168,.115,.047)
                    for j in range(3):panel(g,'p_porfire','p_luna',(j-1)*.949,21.143,19.701,.863,.755)
                else:
                    crown(g,0,21.154,19.78,3.061,.674,.681,False,'p_ivory','p_verde')
    for side in (0,pi):
        with g.at(angle=side):
            panel(g,'p_pavonazzo','p_giallo',0,20.974,18.118,9.233,2.151,.135)
            for s in (-1,1):
                with g.at(angle=s*.269):
                    pilaster(g,0,21.131,13.248,7.121,.703,'p_verde')
                panel(g,'p_giallo','p_verde',s*3.58,20.861,18.373,1.675,1.592,.095)
                g.ellipsoid('p_porfire',s*3.58,20.743,19.171,.632,.053,.64,32)
            g.radial_arch('p_giallo',0,20.801,12.81,4.979,.224,.218,38)
    for i in range(144):
        with g.at(angle=tau*i/144):
            g.box('p_ivory',0,20.823,20.986,.421,.538,.275)
    mould(g,20.89,21.451,.762,1.09)
    g.band('p_porfire',0,0,20.584,21.73,.393,.318,192)

def interior(g):
    pavement(g)
    span=asin(4.444/R)
    for k in range(8):
        with g.at(angle=k*pi/4):
            g.band('p_pavonazzo',0,0,-.015,26.791,26.791-R,10.766,22,start=pi/2+span,end=pi*.75-span)
            niche(g,k)
        with g.at(angle=(k+.5)*pi/4):shrine(g,k)
    # Entablature is continuous over the six screened chapels, broken at the two axial arches.
    for i in (0,1):
        lo=pi/2+pi*i+span
        hi=pi*1.5+pi*i-span
        g.band('p_luna',0,0,10.729,26.95,5.3,10.921,96,start=lo,end=hi)
        for z,d,h,m in [(10.735,.744,.306,'p_ivory'),(11.01,.829,.123,'p_luna'),
            (11.131,.892,.213,'p_pavonazzo'),(11.341,.665,.864,'p_porfire'),
            (12.957,.153,.677,'p_giallo'),(13.587,.351,.203,'p_verde')]:
            g.band(m,0,0,z,21.739,d,h,96,start=lo,end=hi)
        mould(g,12.171,21.119,.829,1.071,'p_ivory',lo,hi,96)
        for j in range(40):
            with g.at(angle=lo+(hi-lo)*(j+.5)/40-pi/2):
                panel(g,'p_pavonazzo','p_luna',0,21.026,11.352,1.372,.811,.055)
                g.ellipsoid('p_verde',0,20.931,11.758,.316,.038,.31,12)
                g.ellipsoid('p_giallo',0,20.902,11.758,.194,.05,.192,12)
    g.band('p_chalk' if g.ruin else 'p_lime',0,0,R,27.938,4.946,8.961,196)
    attic(g)
