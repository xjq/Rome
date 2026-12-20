from geometry import *
from rotunda import pantheon

def podium(g,w,d,h,n=5,m='stone'):
    for j in range(n):
        t=(n-1-j)*.69
        g.box(m,0,0,j*h/n,w+t,d+t,h/n+.008)

def pediment(g,width,y,z,h,front=-1,m='marble'):
    for i in [-1,1]:
        g.beam(m,(i*width/2,y,z),(0,y,z+h),.8,.43)
        g.beam('travertine',(i*width/2,y+front*.32,z-.32),(0,y+front*.32,z+h-.32),.34,.15)
    for j in range(-4,5):
        g.ellipsoid(m,width*j*.08,y,z+.42,h*.085,.2,h*(.31-.054*abs(j)),7)
    g.box(m,0,y,z-.34,width,.94,.38)

def temple(g,w,d,h,cols=6,loss=.66,top='tile'):
    m='aged' if g.ruin else 'marble'
    p=h*.21
    g.box('stone',0,0,0,w+1,d,p-.33)
    g.box(m,0,0,p-.33,w+1.4,d+.45,.33)
    for i in range(9):g.box(m,0,-d/2-(9-i)*.37,i*p/9,w*.82,.43,p/9)
    if not g.ruin:
        g.box('travertine',0,d*.07,p,w*.7,d*.63,h)
        g.box('bronze',0,-d*.247,p,w*.29,.35,h*.71)
        g.box('gold',0,-d*.25,p+h*.71,w*.36,.53,.3)
    else:
        for i in [-1,1]:g.box('brick',i*w*.34,d*.07,p,1.35,d*.6,h*g.rng.uniform(.12,.54))
    def shaft(x,y,survive):
        if not g.ruin or survive:g.column(x,y,p,h,h*.084,m,2,1)
        else:g.cyl(m,x,y,p,h*.083,g.rng.uniform(.38,2.35),10)
    for j in range(cols):
        x=(j/(cols-1)-.5)*w*.91
        shaft(x,-d*.45,j<round(cols*(1-loss)))
        shaft(x,d*.45,False)
    count=max(3,round(d/(w/cols)))
    for side in (-1,1):
        for i in range(1,count):shaft(side*w*.455,(i/count-.5)*d*.9,False)
    if g.ruin:
        n=round(cols*(1-loss))
        if n>=2:
            size=(n-1)/(cols-1)*w*.91
            g.box(m,-w*.455+size/2,-d*.45,p+h,size+1.9,2,h*.12)
        return
    for i,(v,delta,thick,mat) in enumerate([(0,.42,.05,m),(.05,0,.096,'stone'),(.146,1,.035,m)]):
        g.box(mat,0,0,p+h*(1+v),w+delta,d+delta,h*thick)
    z=p+1.181*h
    g.roof(0,0,z,w+1,d+.8,w*.193,top,'travertine')
    for sign in [-1,1]:pediment(g,w+1,sign*(d/2+.45),z,w*.193,sign)

def dome(g,x,y,z,r,h,mat='lead',hole=.4,n=64):
    top=np.arccos(hole/r)
    for j in range(14):
        a,b=top*j/14,top*(j+1)/14
        g.band(mat,x,y,z+h*sin(a),r*cos(a),min(.32,hole*.66),h*(sin(b)-sin(a)),n,dr=r*(cos(b)-cos(a)))
    if hole<.51:g.cyl(mat,x,y,z+h*sin(top)-.15,hole+.05,.3,n)

