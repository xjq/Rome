"""Metre-scale masonry reveals, fitted timber sashes and folded linen."""
from geometry import *

STYLE.update({
    'soffit':('milk',(.88,.736,.58),2.91,.94,0),
    'sash':('old_oak',(.56,.402,.25),1.161,.78,0),
    'shade':('old_oak',(.149,.133,.111),1.4,.9,0),
    'patina':('old_oak',(.256,.433,.37),1.98,.85,0),
    'rust':('old_oak',(.604,.231,.144),1.557,.791,0),
    'loft':('tufa',(.791,.64,.532),2.05,.895,0),
    'candle':('milk',(.93,.54,.219),2.556,.957,0),
    'veil':('linen_weave',(1.94,1.47,.94),.517,.94,0),
    'madder':('linen_weave',(.74,.235,.124),.562,.958,0),
    'flax':('linen_weave',(1.56,.928,.348),.46,.938,0),
    'teal':('linen_weave',(.311,.465,.418),.56,.899,0),
    'horn':('milk',(.573,.545,.439),.994,.47,0),
    'pin':(None,(.127,.088,.051),1,.49,.47),
})
def curtain(g,x,depth,bottom,h,w,cloth,side,full):
    rows=[]
    for j,s in enumerate((0,.135,.33,.485,.62,.76,.935,1)):
        tie=0 if full else (.56*max(0,1-abs(s-.404)*2.37)**2)
        row=[]
        for i in range(15):
            t=i/14
            f=1-s
            a=t*7*pi+sin(s*4+t)*.62
            y=depth+(.039+.019*f)*cos(a)*(1-tie)-.036*f
            u=x+side*w*(t*(1-tie)+.013*sin(5*t)*f)
            row.append((u,y,bottom+s*h+.023*cos(a)*f))
        rows+=row
    g.surface(cloth,rows,[(j*15+i,j*15+i+1,j*15+i+16,j*15+i+15) for j in range(7) for i in range(14)])
    if not full:g.box('sash',x+side*w*.245,depth-.061,bottom+h*.401,w*.535,.05,.049)

def aperture(g,u,z,w,h,pitch,base,ceiling,wall,wood,seed,front):
    """The exterior is four strips around an opening. Its jambs continue into a room."""
    left,right=u-w/2,u+w/2
    end=z+h
    def panel(x0,x1,z0,z1):
        if z1>z0:g.quad(wall,(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1))
    lo,hi=u-pitch*.5,u+pitch*.5
    panel(lo,left,base,ceiling)
    panel(right,hi,base,ceiling)
    panel(left,right,base,z)
    panel(left,right,end,ceiling)
    inside='candle' if seed%8 in (1,3) else 'soffit' if seed%3 else 'loft'
    d=.255+.033*(seed%4)
    # Angled, limewashed recess and room behind it.
    for x,s in ((left,-1),(right,1)):
        a,b=x+s*.068,x+s*.326
        g.quad('soffit',(x,0,z),(x,0,end),(a,d,end),(a,d,z))
        g.quad(inside,(a,d,z),(a,d,end),(b,1.386,end),(b,1.386,z))
        g.box(wood,x-s*.039,.127,z,.078,.121,h)
    for level in (z,end):
        g.quad('soffit' if level==z else 'sash',(left,0,level),(right,0,level),
               (right+.331,1.398,level),(left-.331,1.398,level))
        g.box('sash',u,.128,level-(.062 if level==end else 0),w,.128,.062)
    g.quad(inside,(left-.334,1.38,z),(right+.334,1.38,z),(right+.334,1.38,end),(left-.334,1.38,end))
    # Crossbar with a transom, or a lighter pair of muntins.
    style=seed%11
    if style in (0,2,4,6,8):
        g.box('sash',u,.072,z,.064,.085,h)
        g.box('sash',u,.073,z+h*(.694 if h<2 else .78),w,.089,.059)
        if style in (0,6):
            g.box('horn',u,.189,z+h*.695,w,.032,h*.303)
            for s in (-1,1):g.box('sash',u+s*w*.249,.105,z+h*.699,.031,.049,h*.289)
    elif style in (3,9):
        for j in range(1,6):
            g.box('pin',left+j*w/6,.084,z,.021,.023,h)
        for j in (1,3):g.box('pin',u,.066,z+h*j/4,w,.031,.018)
    if seed%7!=0:
        g.box('sash',u,d+.034,end-.076,w+.119,.051,.054)
        for s in (-1,1):
            if style in (1,3,10) and s==1:continue
            full=style in (0,5,7)
            size=(.51 if full else .23+((seed+s*3)%7)*.043)*w
            color=('veil','flax','teal','veil','madder','veil')[seed%6]
            curtain(g,u+s*w*.489,d+.142,z+.06,h-.121,size,color,-s,full)
    if front and seed%4==1:
        g.box('sash',u,.82,z+.034,w+.115,.279,.055)
        for k in (-1,1):
            g.cyl('claypot',u+w*.235*k,.768,z+.086,.079,.16,12,.121)
            g.cyl('claypot',u+w*.235*k,.768,z+.246,.121,.093,12,.066)

def shutters(g,u,z,w,h,seed,wood,front):
    if seed%5==1:return
    paint=(wood,'sash','patina','rust','sash',wood,'shade')[(seed//5)%7]
    for s in [-1,1]:
        closed=seed%13==3 or (seed%19==8 and s==1)
        tamper=((seed*17+s*37)%23)/23
        angle=pi if closed else -s*(.085+.92*tamper**3)
        with g.at(u+s*(w*.5+.019),-.078,z,angle):
            leaf=w*.494
            g.box(paint,s*leaf*.5,0,0,leaf,.066,h)
            y=.041 if closed else -.041
            for dz in [.174,h-.185]:
                g.box(wood,s*leaf*.5,y,dz,leaf-.018,.045,.09)
                if front:
                    g.box('pin',s*.12,y*1.715,dz+.024,.24,.021,.045)
                    g.cyl('pin',0,y,dz-.041,.023,.184,7)
            for j in (1,2):
                g.box('shade',s*leaf*j/3,y*.814,.002,.009,.006,h-.004)
