"""Local U follows the square to the southeast, V points towards the Curia."""
from math import sin,cos,radians,pi
import numpy as np
import random
import json
from pathlib import Path
DATA=Path(__file__).resolve().parents[2]/'data'
site=next(i for i in json.loads((DATA/'sites.json').read_text(encoding='utf8')) if i['id']=='forum')
plan=json.loads((DATA/'forum.json').read_text(encoding='utf8'))
angle=radians(plan['angleDegrees'])
ox,oy,oz=round((site['lon']-12.49223)*82990,2),round((site['lat']-41.89021)*111080,2),site['z']
C,S=cos(angle),sin(angle)

def local(x,y):
    return ((x-ox)*C+(y-oy)*S,(y-oy)*C-(x-ox)*S)
def grade(u):
    return .245+5*max(0,min(1,(u-111)/98))
def precinct(x,y,z):
    u,v=local(x,y)
    # Ease the old terrain into the stone surface along the street ascending the Velia.
    outside=np.maximum(np.maximum(-121-u,u-206),np.maximum(v-79,-87-v))
    a=np.clip((outside-4)/25,0,1)
    h=oz+5*np.clip((u-111)/98,0,1)
    return z*a+h*(1-a)
def promenade(lots):
    # Remove only the previous line of trees through the Senate building.
    lots[:]=[lot for lot in lots if not (lot[0] in (4,5) and -13<local(*lot[1:3])[0]<6 and 47<local(*lot[1:3])[1]<87)]
    rng=random.Random(364)
    def person(u,v,z,a):
        r=rng.uniform(.889,1.088)
        lots.append([rng.randrange(6,10),ox+u*C-v*S,oy+u*S+v*C,oz+z,angle+a,r,r,r])
    # Pairs in conversation and people listening to the rostra.
    for i,(x,y,n) in enumerate([(-37,3,6),(-31,6,5),(-28,10,4),(-22,-3,2),(-18,18,3),(-10,8,3),
        (1,15,3),(6,5,2),(15,1,4),(30,7,3),(36,-5,4),(42,2,4),(-25,-9,3),(15,-8,2),
        (5,-10,2),(-38,17,2),(-35,31,3),(-16,40,3),(19,28,2),(86,-17,2),(90,-36,3)]):
        for j in range(n):
            a=2*pi*j/n+i*.674
            r=.814+.172*(n-2)
            person(x+r*cos(a),y+r*sin(a),.251,a-pi/2+(.138 if j%2 else -.251))
    for start,stop,y,m,step in [(-39,95,25.025,-.09,4),(-49,44,-20.33,0,5),(104,151,15.3,-.107,4),(152,211,9.4,.039,6)]:
        for u in range(start,stop,step):
            v=y+(u-(start if start>0 else 0))*m+rng.uniform(-1.058,1.048)
            if u in (-23,13,21,25,140,144) or 44<u<64 and v<0:continue
            person(u,v,grade(u)+.031,rng.choice([pi/2,-pi/2])+m)
    for i in range(16):
        u=(i-7.5)*6
        if i%5 not in (0,4):
            person(55+u*cos(.108)-.108*15.45,49.9-u*sin(.108)-cos(.108)*15.45,.863,pi)
    for j in range(12):
        if j not in (7,8,9,10):person(-52+j*7.91,-30.583,1.032,rng.choice([1.46,-1.476]))
    for y in (-5.04,-1.44,7.17):person(-48.675,y,2.711,1.53)
    for u,v in [(141,-38.2),(143,-38.6),(156,-51),(167,-38.525),(173,-39.03),(186.4,-43.122)]:
        person(u,v,5.305,rng.random()*2*pi)
