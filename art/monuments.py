from forum import *

from thermae import baths

def castle(g):
    ru=g.ruin
    m='brick' if ru else 'travertine'
    podium(g,89,89,2)
    if not ru:
        g.box('stone',0,0,2,88,88,10.5)
        g.box('marble',0,0,12.45,90,90,1.14)
        for j in range(4):
            with g.at(angle=j*pi/2):
                for i in range(-7,8):
                    if i==0:continue
                    g.box('travertine',i*5.6,-44,2,1.11,.89,10.5)
                    figure(g,i*5.6,-42,13.59,3.4,'marble')
        g.box('bronze',0,-44.11,2,5,.22,8.9)
    else:
        for j in range(4):
            with g.at(angle=j*pi/2):
                g.box('brick',0,-45,1,93,5,11.6)
                g.box('stone',0,-45,12.58,93,5.5,.66)
                with g.at(45,45,0,pi/4):
                    g.box('brick',0,0,0,21,23,15.1)
                    g.box('stone',0,0,15,22,24,.72)
                for i in range(28):g.box('brick',i*3-40,-47,13.23,1.81,.88,1.26)
    g.cyl(m,0,0,1.9,32.42,32.67,88)
    for z in [13,14.53,29.7,32.4,34.4]:g.band('aged' if ru else 'marble',0,0,z,33.15,1.45,.59,88)
    for i in range(64):
        a=tau*i/64
        with g.at(32.4*cos(a),32.4*sin(a),0,a+pi/2):
            if ru:
                g.box('brick',0,0,34.6,2.12,1.37,1.54)
                g.box('stone',0,0,31.2,1.13,2,2.19)
                if i%4==0:g.box('shadow',0,-.07,19,1.06,.35,2.73)
            else:g.column(0,0,14.42,15.25,1,'marble',2,1)
    if not ru:
        g.cyl('grass',0,0,34.82,30.9,11,80,11)
        for i in range(31):
            a=i*tau/31
            g.ellipsoid('pine',24*cos(a),24*sin(a),40,1.48,1.55,5.89,9,.13)
        g.cyl('marble',0,0,45.68,8.21,7,32)
        g.cyl('gold',0,0,52.69,8.67,3.44,32,2)
        figure(g,0,0,56.1,5.8,'bronze')
    else:
        for x,y,z,w,d in [(0,3,35,39,36),(0,6,44,26,25),(3,6,51,16,14)]:
            g.box('lime',x,y,z,w,d,8)
            g.roof(x,y,z+8,w,d,2.52)
            for j in range(-2,3):g.box('shadow',x+w*j/6,y-d*.5,z+2,1.84,.24,2.94)
        figure(g,3,6,62,4.68,'jade')
    with g.at(0,-123,-7,pi/2):
        g.arcade('aged',0,0,0,156,11,9,10,3.38,'stone')
        g.box('road',0,0,8.95,156,11,.31)
        for s in [-1,1]:
            g.box('marble',0,5.44*s,9.2,156,.54,1.05)
            for j in range(-4,5):
                g.box('stone',j*15.6,s*5.1,9.2,1.85,1.74,2.3)
                if ru:figure(g,j*15.6,s*5.1,11.49,2.7,'marble')

def circus(g):
    g.box('grass' if g.ruin else 'sand',-8,0,-.22,555,114,.39)
    g.cyl('grass' if g.ruin else 'sand',239,0,-.26,56,.42,48)
    for s in [-1,1]:
        with g.at(0,s*51):
            if g.ruin:
                g.box('aged',98,0,0,237,5,1)
                continue
            for j in range(17):g.box('stone',-13,j*s*1.03,.05,510,1.1,1.82+j*.72)
            g.arcade('travertine',-13,s*18,0,510,3.2,14,74,1.84)
            g.box('tile',-13,s*18,14,514,9,.69)
    for j in range(15):
        g.band('brick' if g.ruin else 'stone',239,0,0,51+j,1.1,(1.7+j*.74)*(.14 if g.ruin else 1),46,start=-pi/2,end=pi/2)
    if not g.ruin:
        g.box('marble',0,0,.18,359,7,1.4)
        for s in [-1,1]:
            for j in range(3):g.cyl('gold',s*(172+j*3),0,1.5,1.41,6.31,16,.17)
        g.cyl('wine',0,0,1.5,3,25,4,1.42)
        g.cyl('gold',0,0,26.5,1.42,3,4,0)
        with g.at(-271,0,0,pi/2):g.arcade('stone',0,0,0,111,9,15,12,2)

def aqua(g):
    for i in range(-38,40):
        with g.at(i*7.5,0,-i*.022):
            if g.ruin and 4<abs(i)%13<9:
                g.box('brick',0,0,-11,2.1,2.4,12+g.rng.random()*5)
                continue
            g.box('brick',0,0,-13,2.17,2.42,28)
            g.box('stone',0,0,10.57,2.64,2.84,.46)
            g.arch('brick',3.75,0,0,5.4,2.39,11,1.35,14,'brick')
            g.box('aged',3.75,0,15,7.53,2.76,.88)
            for s in [-1,1]:g.box('brick',3.75,s*.97,15.88,7.54,.5,1.89)
            if not g.ruin:g.box('stone',3.75,0,17.77,7.53,2.69,.48)

def villa(g):
    g.box('grass',0,165,-1.5,1500,1600,1.53)
    g.box('marble',0,0,0,21.6,106,.3)
    g.box('pool',0,-.4,.26,19.59,105,.24)
    g.cyl('marble',0,52,.01,10.84,.3,48)
    g.cyl('pool',0,52,.31,9.8,.191,48)
    for side in [-1,1]:
        for i in range(22):
            y=i*4.7-50
            if g.ruin and (side==1 or i%6==1):continue
            g.column(12.36*side,y,.12,5.33,.38,'marble',2,1)
        if not g.ruin:g.box('marble',12.36*side,0,5.41,1.19,104,.66)
    for j in range(11):
        a=j*pi/10
        g.column(12.38*cos(a),52+12.38*sin(a),.16,5.28,.35,'marble',2,2)
        if j==10:break
        a+=pi/20
        with g.at(12.24*cos(a),52+12.24*sin(a),0,a+pi/2):
            if j%2:
                g.arch('marble',0,0,.02,3.78,.82,5.4,.36,12)
            else:g.box('marble',0,0,5.4,4.28,1.08,.53)
            figure(g,0,0,.05,3.1,'marble')
    g.band('brick',0,-57,0,15,2,10,32,start=pi,end=tau)
    for j in range(10):
        a,b=j*pi/20,(j+1)*pi/20
        g.band('brick' if g.ruin else 'stone',0,-57,10+11*sin(a),15*cos(a),.78,11*(sin(b)-sin(a)),32,start=pi,end=tau,dr=15*(cos(b)-cos(a)))
    # Convert surveyed offsets in east/north back to Canopus-local axes.
    with g.at(angle=radians(-23)):
        with g.at(-16,429,0,radians(18)):
            g.cyl('pool',0,0,.06,20,.26,64)
            g.cyl('paving',0,0,.26,13,.41,64)
            g.band('brick',0,0,0,23,1.25,6,60,start=.1,end=6.04)
            for j in range(32):
                a=tau*j/32
                if not g.ruin or j<14:g.column(18.8*cos(a),18.8*sin(a),.35,5.8,.39,'marble',1,0)
            court(g,11,10,4)
        with g.at(-164,382,0,radians(-3)):
            court(g,203,86,7)
            g.box('pool',0,0,.32,105,24,.2)
        with g.at(-42,160,0,radians(22)):hall(g,50,66,14)
        with g.at(56,329):court(g,64,88,9)

def ostia(g):
    g.box('grass',0,0,-1.5,2100,1550,1.54)
    g.box('road',-112,-42,.04,1120,8,.26)
    g.box('river',-160,238,.05,1800,87,.29)
    g.cyl('paving',0,0,.09,36,.37,64)
    for j in range(23):
        g.band('aged' if g.ruin else 'marble',0,0,.2,11+j*.99,1.03,1+j*.53,56,start=pi,end=tau)
    for i in range(25):
        a=pi+(i+.5)*pi/25
        with g.at(35*cos(a),35*sin(a),0,a+pi/2):
            g.box('brick',-2.2,0,0,1.45,3,10.7)
            if not g.ruin or i%6<3:g.arch('brick',0,0,0,3.06,3,6.4,2.93)
    if not g.ruin:
        g.box('brick',0,15,0,53,5,14.12)
        for j in range(-7,8):g.column(j*3.36,11,.44,12,.74,'marble',2,1)
        g.box('travertine',0,11,12.44,51,3.2,2)
    with g.at(0,85):court(g,73,96,7)
    with g.at(-324,-5):temple(g,21,32,11)
    with g.at(-324,-68):court(g,55,77,8)
    with g.at(-184,-127):hall(g,61,41,14)

MODELS=dict(forum=forum,pantheon=pantheon,maxentius=maxentius,trajan=trajan,baths=baths,
    castle=castle,circus=circus,aqua=aqua,villa=villa,ostia=ostia)
for name in ('constantine','severus','titus'):MODELS[name]=lambda g,key=name:triumph(g,key)
