"""Paired vestibules, palaestrae, unctorium, libraries and the outer gardens."""
from .kit import *
from .frigidarium import cross
from blocks import tree
from market import booth

def wall(g,w,h,span=0,d=1.442):
    if span:
        for s in (-1,1):
            x=s*(w+span)*.25
            if g.ruin:ruin(g,x,0,(w-span)*.5,d,g.rng.uniform(.23,.916)*h)
            else:
                g.box('t_shell',x,0,0,(w-span)*.5,d,h)
                revet(g,x,-d/2,.009,(w-span)*.5,4.61)
        if not g.ruin:
            spring=min(h-span/2-1.037,6.76)
            g.arch('t_shell',0,0,0,span,d,spring,h-spring-span/2,21)
            g.radial_arch('p_giallo',0,-d*.5,spring,span/2,.399,.46,23)
            for t in (-1,1):column(g,t*(span/2+.38),-d*.5,0,spring,'p_rose')
    elif g.ruin:
        for i in range(4):ruin(g,(i-1.5)*w*.25,0,w*.25,d,g.rng.uniform(.217,.83)*h)
    else:g.box('f_bond',0,0,0,w,d,h)
    if not g.ruin:course(g,0,0,h-.477,w,d+.449,.562)

def lockers(g,n):
    # Deep, open cubbies built from individual boards, linen bundles and oil jugs.
    g.box('p_porfire',0,.552,.552,n*.931,.323,3.538)
    for i in range(n+1):
        x=(i-n/2)*.931
        g.box('t_honey',x,0,.537,.121,.862,3.579)
        if i==n:continue
        for k in range(4):
            u=x+.459;z=.713+k*.851
            if (i+3*k)%6==0:pitcher(g,u,.014,z,.554)
            if (i+k*2)%5==1:
                for j in range(3):g.block('linen' if j!=1 else 'madder',u,-.092,z+j*.086,.608,.541,.094,.034)
    for k in range(5):g.box('p_floor',0,0,.58+k*.851,n*.931+.163,.916,.142)
    g.box('p_giallo',0,.05,0,n*.931+.169,.841,.578)
    course(g,0,0,4.096,n*.931,.773,.323,'p_luna')
    for j in (-1,1):bench(g,j*n*.209,-1.069,0,n*.382)

def changing(g):
    for s in (-1,1):
        with g.at(s*14.5,0,0,-s*pi/2):wall(g,28,13.25,7.66)
        with g.at(0,s*13.91,0,0 if s==1 else pi):
            wall(g,30,13.251,6.315)
            if not g.ruin:
                for j in (-1,1):
                    with g.at(j*8.775,-1.54):lockers(g,10)
        if g.ruin:continue
        for t in (-1,1):
            column(g,s*8.442,t*8.535,0,9.14,'p_grey')
            with g.at(s*13.118,t*9.43,0,-s*pi/2):lockers(g,8)
        with g.at(0,s*8.54,9.115):course(g,0,0,0,18,1.214,.732)
    if g.ruin:
        g.box('t_braid',-6,3,.005,8.117,7.71,.016)
        g.block('t_braid',6.17,-6.639,.003,3.735,3.791,.054,.023,True)
        for j in range(18):
            g.block('f_weather',4.3+j*.24,-5.28+.221*sin(j),.027,.311,.437,.103+.058*sin(4*j),.036,True)
        broken(g,4.863,-5.96,.032,.904,.396)
        broken(g,-8.442,8.535,.011,1.911,.579)
        return
    g.box('t_braid',0,0,.006,27,25,.011)
    medallion(g,0,0,4.14)
    for i in range(4):
        with g.at(angle=i*pi/2):
            g.box('p_luna',0,11.469,9.776,28.4,5.719,.69)
            with g.at(0,8.451):
                window(g,11.454,.127,9.797)
                g.arch('t_shell',0,0,0,11.456,.713,9.94,1.319)
                for s in (-1,1):g.box('p_luna',s*7.412,0,9.828,3.392,.747,7.187)
    cross(g,17,17,9.897,6.997,False)
    g.box('p_luna',0,0,16.904,18.643,18.651,1.062)
    tiled(g,19.332,19.228,17.949,2.412)
    for s in (-1,1):
        g.box('tile',s*11.78,0,13.329,6.477,29.576,.514)
        g.box('tile',0,s*11.62,13.329,18.214,6.839,.514)
        bench(g,5.642,s*6.692,0,3.61,True)
    labrum(g,-5.473,-6.491)

def gym(g):
    for i in range(4):
        with g.at(angle=i*pi/2):
            w,r=(36,20) if i%2==0 else (40,18)
            count=10 if i%2 else 9
            for j in range(count):
                x=(j/count-.5)*w
                if g.ruin:
                    broken(g,x,r,.003,g.rng.uniform(.283,2.145),.564)
                else:
                    column(g,x,r,0,10.986,'p_rose')
                    if j%3==1:
                        plinth(g,x+2,r+.165,0,1.418,1.551,1.236)
                        cast(g,x+2,r+.165,1.233,2.949,(i+j)%3)
            with g.at(0,r+6):wall(g,w+12,14.348,8.62)
            g.box('t_wave' if not g.ruin else 'p_weather',0,r+2.362,.002,w+4,5.86,.016)
            if g.ruin:continue
            for j in (-1,1):bench(g,j*10.212,r+4.613,0,4.922)
            course(g,0,r+2.853,10.976,w+6.457,6.917,1.107)
            with g.at(0,r+2.996,12.057,pi/2):tiled(g,7.793,w+7.288,0,1.91)
            g.box('p_verde',0,r-1.275,.009,w-2,.758,.025)
    g.box('grass' if g.ruin else 'sand',0,0,.004,32.998,36.971,.022)
    if g.ruin:return
    for a in (0,pi):
        with g.at(angle=a):
            for j in range(4):
                g.ellipsoid('f_oak',11.437+j*.536,12.473,.23,.224,.219,.231,17)
                for s in (-1,1):
                    g.ellipsoid('p_grey',10+j*.562,14.367+s*.206,.138,.164,.148,.139,15)
                g.tube('fr_bronze',[(10+j*.562,14.13,.132),(10+j*.562,14.586,.132)],.041,10)

def reading(g):
    slab(g,0,0,32.2,23.1,m='p_pavonazzo' if not g.ruin else 'f_weather')
    for i in range(3):
        with g.at(angle=pi/2*(i+1)):
            r,n=(15.66,5) if i!=1 else (11.023,7)
            with g.at(0,r):
                wall(g,n*4.417,14.861)
                if g.ruin:continue
                for j in range(n):
                    x=(j-(n-1)/2)*4.417
                    for k in range(2):
                        z=1.18+5.384*k
                        g.box('fr_pine',x,-.871,z,2.899,.314,3.703)
                        for s in (-1,1):g.box('t_honey',x+s*1.52,-1.123,z,.272,.933,3.78)
                        for t in range(6):
                            g.box('p_rose',x,-1.172,z+.708*t,2.969,.931,.105)
                            if t==5:continue
                            for l in range(6):
                                if g.rng.random()<.28:continue
                                y=g.rng.uniform(-1.882,-1.484)
                                g.tube('t_parchment',[(x+(l-2.5)*.406,y,z+.262+t*.708),(x+(l-2.5)*.406,-.912,z+.262+t*.708)],.151,9)
                        crown(g,x,-1.197,z+4.041,3.216,.852,.748,k==0)
                    column(g,x-2.207,-1.012,0,11.795,'p_rose')
                course(g,0,-.749,11.771,n*4.416,1.439,.798)
    if g.ruin:return
    for j in range(7):column(g,(j-3)*5.103,10.691,0,12.028,'p_grey')
    course(g,0,10.748,12.021,32.341,1.795,2.431)
    with g.at(angle=pi/2):tiled(g,24.431,33.217,14.651,3.891)
    g.box('t_shell',0,0,14.251,32.861,23.611,.481)
    medallion(g,0,0,5.371)
    for x in (-8.382,8.382):
        for y in (-4.052,3.47):
            bench(g,x,y,0,4.315)
            g.box('fr_pine',x,y+1.131,.815,4.03,1.229,.114)
            for t in (-1,1):g.box('fr_pine',x+t*1.737,y+1.134,0,.223,1.077,.821)
            for k in range(4):g.tube('t_parchment',[(x+k*.259,y+.782,1.021),(x+k*.259,y+1.445,1.021)],.089,12)

def south_front(g,s):
    # Projecting sun rooms either side of the hot rotunda. Open walks face the garden.
    for x,y,w,d in [(36,-54,20,11),(56,-62,19,19),(85,-56,38,8)]:
        with g.at(s*x,y):
            if g.ruin:
                for a in (-1,1):ruin(g,a*(w/2-1),0,1.93,d,g.rng.uniform(2.3,7.61))
                ruin(g,0,-d/2,w,1.511,1.016)
                continue
            for a in (-1,1):
                with g.at(a*w*.5,0,0,-a*pi/2):wall(g,d,11.862,d*.474)
            with g.at(0,d*.5):wall(g,w,11.862,6.43)
            n=round(w/5)
            g.arcade('p_luna',0,-d*.5,0,w,1.441,11.521,n,1.017,'p_giallo')
            for i in range(n+1):column(g,i*w/n-w*.5,-d*.5-.715,0,8.875,'p_rose')
            course(g,0,0,11.521,w+1.465,d+1.881,.736)
            with g.at(angle=pi/2):tiled(g,d+1.93,w+1.532,12.224,2.73)
    for x,y,w,d in [(85,-71,36,17),(34,-72,16,16)]:
        x*=s
        g.box('grass',x,y,0,w,d,.04)
        for j in range(5):
            u=x+(j-2)*w*.181
            g.place('GardenCypress',lambda q:tree(q,5,False),u,y+4,0,j,.693,.693,.848)
        for side in (-1,1):
            g.box('f_lapis',x,y+side*d/2,0,w,.349,.324)
            g.box('f_lapis',x+side*w/2,y,0,.349,d,.324)
        if not g.ruin:
            with g.at(x,y-2,.044):basin(g,w*.675,4.451,.224,.579)
    if not g.ruin:
        for i in range(6):
            x=s*(28+i*14.471)
            plinth(g,x,-82,0,1.728,1.881,1.441)
            cast(g,x,-82,1.443,2.952,i%3)

def gardens(g):
    for s in (-1,1):
        south_front(g,s)
        with g.at(s*plan['reading'][0],plan['reading'][1]):reading(g)
        with g.at(s*140,-60,-.28,-s*pi/2):
            g.band('f_bond',0,0,0,33,3,6.416 if g.ruin else 12.24,53,start=0,end=pi)
            for j in range(17):
                a=pi*j/16
                if g.ruin:broken(g,27*cos(a),27*sin(a),0,.897,.626)
                else:column(g,27*cos(a),27*sin(a),0,10.873,'p_grey')
            if not g.ruin:g.band('p_luna',0,0,10.841,33.436,7.397,1.773,59,start=0,end=pi)
        for y in (-155,-115,64):
            g.box('paving',s*66,y,-.291,134,6.31,.022)
            for i in range(9):
                u=s*(27+13*i)
                k=.791+i%4*.151
                g.place('GardenPine'+str(i%2),lambda q:tree(q,4,False),u,y-6.631,-.31,i*2.345,k,k,k)
        g.box('paving',s*98,-110,-.287,5.876,125,.024)
        if not g.ruin:
            for j in range(4):
                with g.at(s*(84+j*6.696),-159.911,-.263,pi):booth(g,'madder' if j%2 else 'canvas',j)
            with g.at(s*135,-22,-.299,pi/2):
                for i in range(29):column(g,(i-14)*6.594,0,0,9.14,'p_grey',False,'dor')
                course(g,0,0,9.117,187.31,4.614,1.12)
    for j in range(9):
        g.box('f_bond' if g.ruin else 'p_luna',0,-169-j*1.123,-.36,142,1.179,.54+.471*j)
    with g.at(0,-187,-.29):
        g.arcade('f_bond',0,0,0,142,14.246,10.33,21,2.186,'f_umbria')
        if not g.ruin:g.box('tile',0,0,10.305,145,15.343,.634)

def wings(g):
    for s in (-1,1):
        with g.at(s*plan['changing'][0],plan['changing'][1]):changing(g)
        with g.at(s*plan['gym'][0],plan['gym'][1]):gym(g)
        with g.at(s*37.26,0):
            for t in (-1,1):
                with g.at(0,t*16,0,0 if t>0 else pi):wall(g,15.739,17.752,8.446)
            if not g.ruin:
                g.box('t_wave',0,0,.004,13.748,31,.019)
                g.box('p_luna',0,0,17.673,15.792,33.618,.545)
                tiled(g,16.531,34,18.179,3.046)
                for t in (-1,1):bench(g,0,10.193*t,0,4.168,True)
        for x,y,w,d in [(84,41,47,27),(100,1,15,53),(78,-39,60,26),(21,-26,14,14)]:
            with g.at(s*x,y):
                for j in range(4):
                    with g.at(angle=j*pi/2):
                        l,b=(w,d) if j%2==0 else (d,w)
                        with g.at(0,b/2):wall(g,l,12.063,min(7.5,l*.421))
                if not g.ruin:
                    g.box('t_braid',0,0,.003,w-.986,d-.985,.017)
                    g.box('t_shell',0,0,11.911,w,d,.411)
                    with g.at(angle=pi/2):tiled(g,d+.756,w+.976,12.287,d*.13)
    gardens(g)
