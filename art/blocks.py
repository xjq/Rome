from geometry import *

from housing import HOUSES,apartment
from citizens import Citizen

def tree(g,style,far):
    def foliage(x,y,z,w,d,h):
        # A crown with small irregular outer sprays rather than a silhouette card.
        for i in range(19):
            a=g.rng.random()*tau
            b=g.rng.uniform(-1.2,1.4)
            u,v,t=x+w*cos(a)*cos(b),y+d*sin(a)*cos(b),z+h*sin(b)
            r=g.rng.uniform(.28,.56)
            g.ellipsoid('olive' if b>.56 else 'pine',u,v,t,w*r,d*r,h*r,6,.39)
    if style==4:
        g.cyl('cedar',0,0,-1,.32,10.3,7,.2)
        if far:
            g.ellipsoid('pine',0,0,10.5,4.5,4.5,2.6,10,.23)
            return
        for j in range(9):
            a=j*2.4
            x,y=2.87*cos(a),2.87*sin(a)
            g.beam('cedar',(0,0,5.9),(x,y,9.32),.22,.27)
            foliage(x,y,9.55+g.rng.random(),1.94,2.12,1.37)
        foliage(0,0,11.84,2.46,2.54,1.28)
    else:
        g.cyl('cedar',0,0,-1,.19,6.4,6)
        if far:g.cyl('pine',0,0,.5,1.44,11,6,.08)
        else:
            for i in range(5):
                r=1.28-i*.139
                foliage(0,0,2.95+1.72*i,r*.84,r*.84,1.96)

def template(style,ruin,far):
    g=Builder(ruin,671+style)
    if style in HOUSES:apartment(g,style,far)
    elif style<6:tree(g,style,far)
    elif not far:return Citizen(style-6)
    else:
        from amphitheatre import figure
        figure(g,0,0,0,1.72,['linen','red','ochre','lime'][style-6],True)
    return g
