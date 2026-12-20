"""Warm room, eight-bay rotunda and the smaller heated suites."""
from .kit import *
from .frigidarium import cross

def tepidarium(g):
    with g.at(0,-28):
        for s in (-1,1):
            with g.at(7.115*s,0,0,-s*pi/2):basin(g,11.08,5.95,.29,1.059,True)
            if g.ruin:
                ruin(g,s*11.96,0,2.954,21.113,16.65+3*s)
                for t in (-1,1):ruin(g,s*7.646,t*10.756,6.486,2.713,14.778-2*s*t)
                continue
            with g.at(s*11.68,0,0,-s*pi/2):
                g.box('f_bond',0,1.394,0,22.71,2.956,18.918)
                revet(g,0,-.14,0,21.456,6.435)
                course(g,0,-.147,6.398,22,.873,.742)
                for i in (-1,0,1):
                    plinth(g,i*6.118,-.891,1.125,1.49,1.519,1.014)
                    cast(g,i*6.118,-.891,2.149,3.657,i+1)
                    crown(g,i*6.118,-.867,6.082,4.13,.723,1.071,i==0)
                for x in (-9.131,-3.062,3.062,9.131):column(g,x,-.654,.081,6.397,'p_porfire')
                for x in (-6.401,0,6.401):
                    g.box('t_gold',x,-.133,7.133,6.372,.213,4.015)
            for t in (-1,1):
                g.box('p_luna',s*7.711,t*10.755,0,6.716,2.455,11.728)
                with g.at(s*7.711,t*9.496,0,0 if t==1 else pi):revet(g,0,0,.022,6.794,7.437,'p_giallo')
                column(g,s*9.881,t*8.714,.014,10.481,'p_rose')
                bench(g,s*6.384,t*7.822,0,3.417,s*t==1)
            with g.at(0,10.755*s,0,0 if s==1 else pi):
                g.arch('p_luna',0,0,0,8.711,2.452,6.275,1.158,24)
                g.radial_arch('p_giallo',0,-1.277,6.275,4.361,.37,.651,24)
        if g.ruin:return
        for j in range(4):
            with g.at(angle=j*pi/2):
                g.arch('t_shell',0,11.033,11.177,13.723,1.621,.182,1.211,24)
                for s in (-1,1):g.box('t_shell',s*9.163,11.033,11.124,4.61,1.635,8.369)
                course(g,0,10.514,10.434,22.571,2.041,.904)
                with g.at(0,10.228):window(g,13.719,.182,11.177)
        cross(g,22,22,11.379,7.969)
        g.box('t_shell',0,0,19.349,23.142,23.913,.625)
        tiled(g,24.06,24.31,19.965,3.467)
        g.box('t_braid',0,0,.001,7.2,18,.018)
        medallion(g,0,0,3.641)
        for s in (-1,1):labrum(g,s*3.312,s*6.512,.822)

def cupola(g,r,h,rise,small=False):
    # The exterior and the decorated soffit are separate surfaces, joined at the crown.
    n=48 if small else 96
    rows=14 if small else 26
    for j in range(rows):
        a,b=j*pi/(2*rows),(j+1)*pi/(2*rows)
        rad=r*cos(a);rr=max(.127,r*cos(b))
        z=h+rise*sin(a);dh=rise*(sin(b)-sin(a))
        g.band('lead' if small else 'fr_green',0,0,z+.61,rad+.734,.752,dh,n,dr=rr-rad)
        if j<rows-1:
            g.band('t_shell' if j%6 in (1,2,3) else 't_gold',0,0,z,rad+.033,.113,dh,n,dr=rr-rad)
        if j in (1,7,13,19):
            g.band('p_gilt',0,0,z-.067,rad+.08,.339,.166,n,dr=-.172*sin(a))
    g.cyl('p_giallo',0,0,h+rise-.097,r*.084,.916,36)
    for i in range(16 if small else 32):
        a=i*tau/(16 if small else 32)
        def pt(t):return ((r-.09)*cos(t)*cos(a),(r-.09)*cos(t)*sin(a),h+(rise-.085)*sin(t))
        g.tube('p_gilt',[pt(j*pi/(rows*2)) for j in range(rows)],.08 if small else .114,8)
        if not small:
            for j in (4,10,16):
                t=pi*j/(rows*2)
                x,y,z=pt(t)
                g.ellipsoid('p_giallo',x,y,z,.263,.263,.263,10)

def caldarium(g):
    _,_,r=plan['hot']
    for i in range(8):
        # North is the entrance. Seven apsidal bays contain the hot immersion baths.
        with g.at(angle=i*pi/4):
            if i:
                with g.at(0,16.792):basin(g,9.013,5.161,.398,1.011,True)
            if g.ruin:
                with g.at(7.036,16.991,0,-pi/8):
                    ruin(g,0,0,5.773,6.247,27.11 if i in (0,7) else g.rng.uniform(.411,2.904))
                if i:ruin(g,0,20.38,9.446,2.552,g.rng.uniform(.316,1.396))
                continue
            with g.at(7.027,16.967,0,-pi/8):
                g.box('f_bond',0,1.15,0,5.82,6.173,22.29)
                revet(g,0,-1.987,.043,5.826,9.911,'p_porfire')
                revet(g,0,-1.986,10.004,5.826,9.441,'t_mint')
                course(g,0,-2.079,9.866,5.856,.619,.745)
                column(g,0,-2.442,0,19.752,'p_rose')
                plinth(g,0,-4.294,.027,2.133,1.913,1.607,'p_verde')
                cast(g,0,-4.275,1.634,4.285,i%3)
            if i:
                g.box('p_luna',0,20.819,0,10,2.861,3.138)
                revet(g,0,19.346,0,9.81,2.889,'p_verde')
                g.arch('p_luna',0,20.64,3.121,9.681,2.781,11.332,2.51,27)
                with g.at(0,19.556):window(g,9.659,11.323,3.121)
                for t in (-1,1):
                    g.box('p_pavonazzo',t*5.887,19.167,0,2.117,5.692,20.522)
                    column(g,t*4.867,18.518,.51,13.916,'p_giallo')
                    g.box('p_luna',t*5.232,16.685,0,1.647,5.089,1.592)
            else:
                g.arch('p_luna',0,18.824,0,9.681,4.482,9.61,6.957,27)
                for t in (-1,1):g.box('p_luna',t*5.911,18.829,0,2.161,4.496,20.741)
                g.radial_arch('p_giallo',0,16.489,9.612,4.84,.419,.674,28)
            g.arch('t_gold',0,17.083,0,10.498,1.391,14.396,1.943,27)
            g.radial_arch('t_honey',0,16.311,14.393,5.249,.535,.828,27)
            g.box('f_bond',0,19.043,20.502,15.959,5.851,2.341)
    if g.ruin:
        g.band('f_bond',0,0,0,19.591,2.277,.432,66,start=2.26,end=tau+.867)
        g.cyl('f_weather',0,0,0,5.611,.022,64)
        return
    for z,m,d in [(19.742,'p_luna',.51),(20.246,'p_giallo',.357),(20.599,'t_gold',1.174),(21.77,'p_luna',.567),
                   (22.31,'p_gilt',.258),(22.563,'p_luna',.462)]:
        g.band(m,0,0,z,22.117,5.922 if m=='p_luna' else 5.518,d,96)
    cupola(g,r,22.914,16.561)
    for j in range(16):
        with g.at(angle=j*pi/8):
            medallion(g,0,9.247,1.592)
    for radius,width,mat in [(12.106,.272,'p_porfire'),(11.751,.332,'t_mint'),(7.034,.773,'t_braid')]:
        g.band(mat,0,0,.007,radius,width,.025,96)
    g.cyl('t_wave',0,0,.004,5.813,.021,96)
    g.band('p_porfire',0,0,.021,5.861,.653,.471,96)
    g.band('p_luna',0,0,.486,5.962,.863,.173,96)
    g.cyl('t_water',0,0,.391,5.246,.029,96)
    for s in (-1,1):
        labrum(g,s*8.369,-2.18)
        bench(g,9.882*s,5.661,pi/3*s,3.71,True)

def sweating(g):
    r=plan['steam'][2]
    # Door in the north quadrant and stone benches concentric with the wall.
    start,end=pi/2+.247,pi*2.5-.247
    g.band('f_bond',0,0,0,r+1.655,1.65,5.836 if g.ruin else 9.686,64,start=start,end=end)
    g.arch('f_bond' if g.ruin else 't_honey',0,r+.608,0,3.926,2,3.991,1.883 if g.ruin else 4.148,22)
    for i in range(3):
        g.band('f_weather' if g.ruin else 'p_rose',0,0,0,7.987-i*.722,.733,1.384-.432*i,64,start=start+.29,end=end-.29)
        g.band('p_luna',0,0,1.356-.432*i,7.996-i*.722,.804,.102,64,start=start+.29,end=end-.29)
    if g.ruin:return
    for z,m,b in [(0,'p_porfire',2.31),(2.3,'t_braid',.792),(3.084,'t_mint',3.23),(6.307,'p_giallo',.43),(6.73,'t_gold',2.032)]:
        g.band(m,0,0,z,r+.02,.157,b,64,start=start,end=end)
    for j in range(1,12):
        with g.at(angle=j*pi/6):column(g,0,7.536,1.448,7.304,'p_giallo')
    g.band('p_luna',0,0,8.744,9.801,2.462,.976,64)
    cupola(g,r,9.697,6.921,True)
    medallion(g,0,0,4.656)
    labrum(g,0,0,1.256)
    for a in (0,pi/2,pi,3*pi/2):
        with g.at(angle=a):
            g.cyl('fr_bronze',0,4.579,0,.347,.222,21)
            g.cyl('fr_bronze',0,4.579,.215,.177,.719,24,.261)
            g.cyl('fr_bronze',0,4.579,.906,.251,.227,24,.535)
            g.cyl('t_light',0,4.579,1.12,.484,.057,26)
