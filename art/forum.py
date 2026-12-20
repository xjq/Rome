from temples import *
from amphitheatre import figure

def triumph(g,kind):
    # Scale by opening layout, avoiding a generic arch with a sealed facade.
    w,d,h,spans,txt={
      'constantine':(25.9,7.4,21,[(0,6.5,11.45),(-8.2,3.45,7.4),(8.2,3.45,7.4)],'IMP CAES FL CONSTANTINO MAXIMO'),
      'severus':(23.27,11.2,21,[(0,6.9,12),(-7.65,3.25,7.8),(7.65,3.25,7.8)],'IMP CAES L SEPTIMIO SEVERO PIO'),
      'titus':(13.5,4.75,15.4,[(0,5.35,8.3)],'SENATVS POPVLVSQVE ROMANVS')
    }[kind]
    m='aged' if g.ruin else 'marble'
    g.box('paving',0,0,-.16,w+6,d+10,.31)
    z=h*.704
    last=-w/2
    for x,span,rise in sorted(spans):
        width=x-span/2-last
        g.box(m,last+width/2,0,.14,width,d,z-.14)
        g.arch(m,x,0,0,span,d,rise-span/2,z-rise,19,'travertine')
        for s in (-1,1):g.box('travertine',x+s*(span/2+.41),0,rise-span/2-.21,1.26,d+.45,.33)
        last=x+span/2
    g.box(m,(w/2+last)/2,0,.14,w/2-last,d,z-.14)
    g.box(m,0,0,z,w,d,h-z)
    for a,b,c in [(0,.84,.35),(.67,.43,.31),(.7,1,.66),(.751,1.37,.29),(.947,.51,.39),(.97,1.03,.61)]:
        g.box('travertine',0,0,h*a,w+b,d+b,c)
    for side in [0,pi]:
        with g.at(angle=side):
            y=-d/2
            g.box('travertine',0,y-.14,h*.78,w*.434,.42,h*.155)
            lines={
                'constantine':[txt,'P F AVGVSTO S P Q R','QVOD INSTINCTV DIVINITATIS','MENTIS MAGNITVDINE CVM EXERCITV SVO'],
                'titus':[txt,'DIVO TITO DIVI VESPASIANI F','VESPASIANO AVGVSTO'],
                'severus':[txt,'PERTINACI AVG PATRI PATRIAE','ET IMP CAES M AVRELIO ANTONINO','SENATVS POPVLVSQVE ROMANVS']
            }
            for i,line in enumerate(lines[kind]):
                factor=.315 if kind!='titus' else .39
                g.label(line,0,y-.37,h*(.904-i*.031),h*.026,'bronze',w*factor*min(1,len(line)/28))
            for s in (-1,1):
                for x in [w*.184,w*.438]:
                    g.box(m,s*x,y-.62,0,1.61,1.87,h*.157)
                    g.box('travertine',s*x,y-.62,h*.15,1.77,1.92,.34)
                    g.column(s*x,y-.92,h*.16,h*.512,h*.024,'granite' if kind=='constantine' else m,2,2)
                    g.box('marble',s*x,y-.59,h*.671,1.94,2.2,h*.096)
                    if kind=='constantine':figure(g,s*x,y-.74,h*.764,2.94,'granite')
                if len(spans)>1:
                    center=abs(spans[1][0])
                    for k in [-1,1]:
                        x=s*center+k*1.25
                        if kind=='constantine':
                            g.ellipsoid('granite',x,y-.17,11.32,1.14,.17,1.14,19)
                            g.ellipsoid(m,x,y-.24,11.32,.985,.155,.985,18)
                            figure(g,x,y-.34,10.68,1.31,'travertine')
                        g.box('aged',x,y-.09,h*.775,2.29,.31,h*.148)
                        for j in range(3):figure(g,x+(j-1)*.62,y-.27,h*.79,1.93,m)
                    for j in range(8):g.box('granite',s*center+(j-3.5)*.57,y-.124,8.62,.44,.25,.59)
    if not g.ruin and kind!='constantine':
        g.box('bronze',0,0,h,6,2.7,.66)
        for j in range(4):
            x=(j-1.5)*1.35
            g.ellipsoid('bronze',x,0,h+1.9,.52,1.46,.73)
            g.ellipsoid('bronze',x,-1.17,h+2.69,.36,.52,.94)
            for s in [-1,1]:g.cyl('bronze',x,s*.82,h+.46,.135,1.52,7)
        figure(g,0,1.08,h+1.86,2.91)

def hall(g,w,d,h):
    g.box('stone',0,0,.1,w,d,.75)
    for side in [-1,1]:
        with g.at(0,side*(d/2-1),.85):
            if g.ruin:
                for i in range(int(w/5)):
                    g.box('aged',i*5-w/2+2,0,0,1.9,2,g.rng.uniform(.5,2.9))
                continue
            for j in range(2):
                g.arcade('travertine',0,0,j*h*.39,w,1.45,h*.39,round(w/5),1.44)
                g.box('marble',0,0,(j+1)*h*.39-.36,w+1,2.3,.46)
    if not g.ruin:
        for side in [-1,1]:
            g.box('lime',side*(w/2-.5),0,.83,1,d,h*.78)
        with g.at(angle=pi/2):
            g.roof(0,0,.88+h*.78,d,w+1,3.54)
            g.box('travertine',0,0,h*.776,d*.54,w,5.2)
            for j in range(16):
                for s in [-1,1]:g.box('shadow',s*d*.271,(j-7.5)*w/16,h*.78+2.37,.25,2.52,1.87)
            g.roof(0,0,h*.776+5.2,d*.58,w+1,3.59)

def court(g,w,d,h):
    g.box('paving',0,0,.01,w+5,d+5,.22)
    for side in [1,-1]:
        for x,y,l,a in [(side*w/2,0,d,0),(0,side*d/2,w,pi/2)]:
            with g.at(x,y,.23,a):
                n=round(l/4.6)
                for j in range(n):
                    f=g.rng.random() if g.ruin else 1
                    if f>.69:g.column(0,(j/n-.5)*l,0,h,.6,'marble',1,0)
                    else:g.cyl('stone',0,(j/n-.5)*l,0,.65,f*4,9)
                if not g.ruin:
                    g.box('stone',0,0,h,5,l+3,.97)
                    g.roof(0,0,h+.97,5.9,l+3,1.52)

def forum(g):
    from roman_forum import center
    center(g)
    # Venus and Roma on the Velian platform, aligned with Via Sacra.
    with g.at(373,-170,4.96,radians(70)):
        g.box('stone',0,0,-4.96,90,139,5.26)
        temple(g,46,104,17,10,.8,'bronze')
        for side in [-1,1]:
            for i in range(30):
                if g.ruin and i%4==0:continue
                g.column(side*41,i*4.42-64,.29,9,.56,'granite',1,0)
            if not g.ruin:g.box('travertine',side*41,0,9.27,2,134,1.27)

def trajan(g):
    g.box('paving',0,0,-.2,49,44,.41)
    for s in (-1,1):
        with g.at(s*29,-5,0,s*-pi/2):
            g.box('stone',0,0,0,29,22,1.4)
            if not g.ruin:
                g.box('lime',0,4,1.41,27,14,16)
                g.box('bronze',0,-3.1,1.4,5,.27,9.11)
                for j in range(6):g.column(j*4.88-12.2,-8.6,1.4,13.29,.87,'granite',2)
                g.box('marble',0,-7,14.7,29,8,2.64)
                g.roof(0,0,17.34,29,23,5.39)
                pediment(g,29,-11.6,17.34,5.39)
            else:
                for j in range(6):g.cyl('aged',j*4.88-12.2,-8.6,1.4,.87,1.3+j%3,9)
    for z,w,h,m in [(.16,6.87,1.26,'marble'),(1.4,5.72,4.27,'stone'),(5.6,6.45,.69,'marble')]:
        g.box(m,0,0,z,w,w,h)
    g.box('bronze',0,-2.88,1.44,1.62,.24,2.74)
    g.label('SENATVS POPVLVSQVE ROMANVS',0,-2.94,4.85,.35,'bronze',4.22)
    for z,r,h in [(6.29,2.42,.55),(6.82,2.19,.58),(7.39,1.92,26.77),(34.12,2.14,.51),(34.6,2.49,.57),(35.16,1.57,.44)]:
        g.cyl('aged' if g.ruin else 'marble',0,0,z,r,h,48)
    for i in range(23*48):
        t=tau*i/48
        u=t+tau/48
        z=7.35+26.4*i/(23*48)
        g.beam('travertine',(1.93*cos(t),1.93*sin(t),z),(1.93*cos(u),1.93*sin(u),z+.024),.14,.114)
        if i%2==0:
            g.ellipsoid('travertine',1.92*cos(t),1.92*sin(t),z+.59,.108,.116,.35,6)
    figure(g,0,0,35.61,3.91,'bronze' if not g.ruin else 'jade')
    with g.at(0,-61):hall(g,153,51,21.5)
    with g.at(0,-147):
        court(g,102,107,11)
        if not g.ruin:
            for s in (-1,1):
                for j in range(12):
                    g.box('marble',s*40,j*8.3-46,.24,2.3,2.3,2.3)
                    figure(g,s*40,j*8.3-46,2.54,3.37)

def maxentius(g):
    g.box('paving',0,0,-.36,103,70,.56)
    for i in [-1,0,1]:
        for side in [-1,1]:
            with g.at(i*25,side*23,.2):
                if g.ruin and side<0:continue
                m='brick' if g.ruin else 'stone'
                g.arch(m,0,0,0,21.5,18,13.56,2.1,24,'travertine')
                for x in [-12.01,12.01]:g.box(m,x,0,0,3.51,18,26.41)
                for x in [-8.5,0,8.5]:g.box(m,x,side*8.4,0,4,1.81,17.9)
                for z in [0,7.2,14.8]:g.box(m,0,side*8.4,z,21.7,1.8,2.61)
                if not g.ruin:g.column(-12,side*-10,0,21,1.32,'marble',2,1)
        if not g.ruin:
            g.arch('travertine',i*25,0,0,25,28,21,1.65,22)
    if not g.ruin:
        with g.at(angle=pi/2):g.roof(0,0,35.15,31,80,3.81)
        g.band('stone',-37,0,.12,14,1.5,24,40,start=pi/2,end=pi*1.5)
        figure(g,-41,0,.2,11.72,'marble')
