"""Buildings around the market square. Local façades look towards -Y."""
from .kit import *
from .plan import plan

def precinct_temple(g,name,h,n,style='cor',state='platform',m='marble',title='',flanks=0):
    site=plan['temples'][name]
    with g.at(*site['center'],site['yaw']):
        temple(g,site['width'],site['depth'],site['podium'],h,n,style,state,m,title,flanks)

def temple(g,w,d,p,h,n,style,state,m,title,flanks):
    old=g.ruin
    g.box('f_bond' if old else 'f_crema',0,0,-4,w,d,p+3.69)
    course(g,0,0,p-.333,w+.066,d+.066,.337,'aged' if old else 'marble')
    steps=round(p/plan['riser'])
    for i in range(steps):
        g.box('f_weather' if old else 'fr_marble',0,-d/2-(steps-i-.5)*plan['tread'],-2.648,w*.742,.372,(i+1)*p/steps+2.654)
    for s in (-1,1):
        g.block('f_weather' if old else 'f_lapis',s*w*.426,-d/2-steps*.16,-.1,w*.151,steps*.35,p+.59,.075,old)
        if not old:plinth(g,s*w*.423,-d/2-steps*.22,p+.42,w*.119,w*.119,1.392)
    pitch=(w-3)/(n-1)
    y=-d*.5+1.397
    line=[((i-(n-1)*.5)*pitch,y) for i in range(n)]
    flanks=flanks or max(3,round((d-2.8)/pitch))
    aisle=(d-2.794)/flanks
    for side in (-1,1):
        for i in range(1,flanks+1):
            line.append((side*(w-3)*.5,y+i*aisle))
    existing={'saturn':set(range(n))|{n,n+flanks},'castor':{n+flanks+i for i in (1,2,3)},
              'vespasian':{n-2,n-1,n+flanks},'church':set(range(n))|{n,n+1,n+flanks,n+flanks+1}}.get(state,set())
    for i,(a,b) in enumerate(line):
        if old and i not in existing:
            if i<n or state!='platform' and i%3==1:broken(g,a,b,p,g.rng.uniform(.42,1.49),h*.051)
        else:column(g,a,b,p,h,m,style=='cor' and m=='marble',style)
    z=p+h
    if old:
        if state=='castor':
            course(g,(w-3)*.5,y+2*aisle,z,2.381,aisle*2+2.035,2.346,'f_weather')
        if state in ('saturn','church','vespasian'):
            length=w if state!='vespasian' else pitch+2.138
            x=(w-length)*.5 if state=='vespasian' else 0
            course(g,x,y,z,length,2.331,h*.167,'f_lapis')
            for s in ((1,) if state=='vespasian' else (-1,1)):
                count=2 if state=='church' else 1
                course(g,s*(w-3)/2,y+aisle*count/2,z+.005,2.241,aisle*count+1.987,h*.165,'f_weather')
            if title and state!='vespasian':g.label(title,0,y-1.263,z+.071*h,.461,'fr_black',w*.919)
        if state=='church':
            # San Lorenzo in Miranda rises behind the preserved ancient portico.
            g.box('f_bond',0,4,p,w*.819,d*.707,19.02)
            g.box('f_crema',0,-d*.225,p,w*.855,1.136,18.57)
            door(g,0,-d*.225-.634,p+3,3.963,6.762)
            for a in (-.34,-.205,.205,.34):
                for j in (0,1):g.box('f_lapis',w*a,-d*.225-.693,p+1+j*9,.719,.546,8.972)
            course(g,0,-d*.225,p+10.04,w*.913,1.743,.953)
            grille(g,0,-d*.225-.682,p+12,2.761,4.96)
            tiled(g,w*.84,d*.739,p+18.457,3.337)
            g.box('bronze',0,0,p+21.78,.105,.113,2.61)
            g.box('bronze',0,0,p+23.42,1.279,.118,.108)
        elif state!='saturn':
            for s in (-1,1):
                for j in range(4):
                    g.block('f_umbria',s*w*.326,(j-1)*d*.156,p,1.38,d*.154,g.rng.uniform(.426,2.267),.1,True)
        return
    front=-d*.199
    for s in (-1,1):
        with g.at(s*w/2,0,0,s*pi/2):
            for j in range(flanks):
                x=((j+.5)/flanks-.5)*d
                g.block('f_lapis' if j%3 else 'fr_marble',x,-.068,.491,d/flanks-.029,.244,p-.999,.028)
            g.box('fr_marble',0,-.119,.184,d,.311,.341)
            g.box('marble',0,-.124,p-.567,d,.308,.236)
    body=w*.681
    g.box('fr_lime',0,d*.105,p,body,d*.61,h)
    for s in (-1,1):
        g.box('fr_marble',s*body*.505,d*.105,p,.361,d*.615,h*.217)
        for i in range(6):
            g.box('marble',s*body*.514,front+(i+.2)*d*.116,p,.489,.77,h)
    door(g,0,front-.156,p,body*.33,h*.73,'fr_bronze')
    for a in (-1,1):
        column(g,a*body*.443,front-.198,p,h,'fr_marble',False,style)
        cast(g,a*w*.424,-d*.5-steps*.22,p+1.812,2.78,0 if a>0 else 1,'fr_bronze')
    for t,b,ht,col in [(0,-.427,.038,'fr_marble'),(.038,.123,.02,'marble'),(.058,-.132,.07,'fr_lime'),
                      (.128,.303,.023,'marble'),(.151,.712,.015,'fr_marble')]:
        g.box(col,0,0,z+t*h,w+b,d+b,h*ht+.003)
    if title:g.label(title,0,-d*.5+.033,z+.093*h,.574,'fr_bronze',w*.853)
    for i in range(int(w/.406)):
        g.box('marble',(i+.5-int(w/.406)/2)*.406,-d*.5-.132,z+.127*h,.238,.243,.183)
    top=z+h*.166
    rise=w*.201
    tiled(g,w+.44,d+.553,top,rise,'tile' if state!='saturn' else 'fr_green')
    for j in (0,1):
        with g.at(angle=pi*j):
            y=-d*.5-.365
            for s in (-1,1):
                for dz,dth,m1 in [(-.28,.492,'marble'),(.078,.641,'fr_marble')]:
                    g.beam(m1,(s*w*.52,y,top+dz),(0,y,top+rise+dz),dth,.282)
            g.box('marble',0,y,top-.125,w+.839,.96,.367)
            for i in range(-3,4):
                cast(g,i*w*.102,y-.076,top+.24,(1-.222*abs(i))*rise*.78,(i+2)%3,'marble')
            for i in (-1,1):g.ellipsoid('fr_gold',i*w*.509,y,top+.637,.251,.292,.478,11)
    cast(g,0,-d*.5,top+rise+.317,2.624,0,'fr_bronze')

def pier(g,h,order):
    g.block('fr_marble',0,0,0,1.613,1.896,.45,.041)
    g.box('fr_lime',0,0,.44,1.288,1.439,h-.514)
    for z in (.474,h*.595,h-.264):
        g.box('marble',0,0,z,1.489,1.652,.226)
    g.column(0,-.786,.43,h-.44,.398,'fr_marble' if order else 'marble',order,1)
    g.box('fr_marble',0,0,h-.183,1.646,2.357,.284)

def screen(g,w,n,level,julia):
    b=w/n
    h=6.58 if not level else 5.979
    r=(b-1.288)*.5
    for j in range(n+1):
        x=j*b-w/2
        g.place('Pier'+str(level),lambda q:pier(q,h,level),x,0,0)
        if j==n:break
        def head(q):
            spring=h-r-.711
            q.arch('fr_lime',0,0,0,2*r,1.45,spring,.711,16)
            q.radial_arch('fr_marble',0,-.766,spring,r,.184,.426,15)
            q.block('marble',0,-.88,h-.817,.407,.338,.619,.034)
            if level:
                for k in range(9):
                    q.cyl('marble',(k-4)*(b-1.41)/9,-.46,0,.081,.991,9,.047)
                q.box('fr_marble',0,-.46,.946,b-1.27,.36,.153)
        g.place('Bay'+('South' if julia else 'North')+str(level),head,x+b*.5,0,0)
    course(g,0,-.19,h,w+1.85,2.113,.753)
    g.box('fr_red' if not julia else 'fr_marble',0,-1.308,h+.266,w+1.819,.14,.222)

def shop(g,x,y,b,i):
    g.box('fr_red' if i%3 else 'fr_black',x,y,.01,b-.03,.932,4.526)
    g.box('fr_lime',x,y,4.526,b,.942,2.775)
    for s in (-1,1):
        g.box('fr_marble',x+s*(b-.7)/2,y-.469,0,.56,.347,6.529)
    if i%5 in (0,4):
        door(g,x,y-.49,.016,b*.528,3.747)
    else:
        g.box('f_black',x,y-.465,0,b*.702,.18,3.812)
        g.box('fr_pine',x,y-.726,0,b*.64,.602,1.014)
        g.box('fr_marble',x,y-.731,1.005,b*.69,.892,.112)
        for j in range(8):g.box('f_board',x+(j-3.5)*b*.077,y-1.047,.041,b*.07,.075,.937)
        for j in range(4):pitcher(g,x+(j-1.5)*.591,y-.838,1.119,.413+.274*((j+i)%3))
        for j in range(8):
            a=x+(j-3.5)*b*.09
            col='canvas' if j%3==0 else ['fr_red','ochre','madder','fr_green'][i%4]
            g.beam(col,(a,y-.447,4.181),(a,y-3.393,3.115),b*.091,.059)
            g.box(col,a,y-3.397,2.847,b*.09,.045,.273)
        for s in (-1,1):g.beam('fr_pine',(x+s*b*.334,y-.454,1.902),(x+s*b*.334,y-3.381,3.099),.091,.092)
    if i%3!=2:g.label(['ARGENTARIVS','LIBRI','VINVM','TABERNA','OLEVM'][i%5],x,y-.56,4.995,.403,'fr_red',b*.637)

def basilica(g,julia):
    w,d,n=(101,49,18) if julia else (96,42,16)
    level=1.019 if julia else .856
    g.box('f_umbria',0,0,-2,w,d,level+1.908)
    for j in range(5):
        g.box('aged' if g.ruin else 'fr_marble',0,-d*.5-(4-j)*.356,j*level/5-.059,w,.586,level/5+.059)
    with g.at(z=level):
        for i in range(n):
            x=((i+.5)/n-.5)*w
            for j in range(9):
                shade=('f_lapis','f_weather','f_crema','aged') if g.ruin else ('fr_marble','marble','p_giallo','p_pavonazzo')
                g.box(g.rng.choice(shade),x,((j+.5)/9-.5)*d,-.112,w/n-.022,d/9-.017,.113)
                if not g.ruin and julia and j in (3,4,5):
                    g.box('p_porfire' if (j+i)%2 else 'p_verde',x,((j+.5)/9-.5)*d,.001,w/n-.28,d/9-.28,.006)
                    g.box('fr_marble',x,((j+.5)/9-.5)*d,.007,w/n-.692,d/9-.692,.004)
        if g.ruin:
            for side in (-1,1):
                for j in range(n+1):
                    x=(j/n-.5)*(w-2)
                    y=side*(d/2-1.21)
                    if julia and j>=n-2 and side==-1:
                        g.block('f_bond',x,y,0,1.692,2.43,5.71,.09,True)
                        if j<n:g.arch('f_umbria',x+(w-2)/n*.5,y,0,(w-2)/n-1.66,2.39,2.859,.751,15,'f_bond')
                    else:g.block('f_weather',x,y,.002,1.859,2.147,g.rng.uniform(.219,1.28),.085,True)
                    if j in (0,n):continue
                    broken(g,x,side*9.013,0,g.rng.uniform(.38,2.997),.698,'p_grey')
                    if not julia or side==1:
                        g.block('f_umbria',x,y-side*4.481,0,.839,8.837,g.rng.uniform(.341,1.981),.109,True)
            return
        face=1.336-d/2
        for j in (0,1):
            with g.at(0,face,j*7.333):screen(g,w-2,n,j,julia)
            if julia:
                with g.at(0,-face,j*7.333,pi):screen(g,w-2,n,j,julia)
        if not julia:
            for i in range(n):
                shop(g,(i+.5-n/2)*w/n,face+6.88,w/n,i)
            g.box('fr_lime',0,face+6.88,7.26,w,1.008,7.334)
            g.box('fr_red',0,d*.5-.629,0,w,1.18,3.03)
            g.box('fr_lime',0,d*.5-.629,3,w,1.18,11.57)
        for s in (-1,1):
            with g.at(s*(w*.5-.975),0,0,s*pi/2):
                for j in (0,1):
                    h=7.342 if not j else 6.761
                    g.arcade('fr_lime',0,0,j*7.331,d-3.161,1.576,h,8,1.228,'marble')
                    course(g,0,0,j*7.331+h-.291,d-1.605,1.798,.469)
            for y in (9.06,d/2-4.719):
                g.box('fr_marble',0,s*y,7.07,w,7.593,.311)
                if y==9.06:
                    for i in range(n-1):
                        for j in range(2):
                            column(g,(i+1-n*.5)*(w-2)/n,s*y,7.359*j,7.34 if j==0 else 6.73,
                                   'fr_marble' if julia else 'p_rose',False,'dor')
        # The gallery above the side aisles has a coffered soffit and a clear central nave.
        for s in (-1,1):
            g.box('fr_lime',0,s*15.07,7.11,w,5.755,.261)
            g.box('fr_marble',0,s*(d/2-1.487),7.05,w,2.929,.32)
            for i in range(n):
                x=((i+.5)/n-.5)*w
                for k in range(3):
                    y=s*(d/2-2.269-k*1.966)
                    g.box('fr_pine',x,y,6.921,w/n,1.967,.15)
                    for a in (-1,1):
                        g.box('f_board',x+a*w/n*.25,y,6.843,w/n*.449,1.668,.077)
                        g.box('fr_bronze',x+a*w/n*.25,y,6.798,w/n*.343,1.218,.051)
            for i in range(n+1):
                g.box('fr_pine',(i/n-.5)*w,s*(d/2-4.279),6.756,.226,6.176,.279)
        g.box('fr_lime',0,0,13.979,w,d,.632)
        with g.at(angle=pi/2):tiled(g,d,w,14.612,4.547)
        g.box('fr_lime',0,0,16.17,w-10,18.54,6.563)
        for s in (-1,1):
            with g.at(0,s*9.297,0,pi if s==1 else 0):
                for j in range(n-2):
                    x=(j-(n-3)/2)*(w-10)/(n-2)
                    grille(g,x,0,18.142,2.48,3.037)
                    g.box('fr_red',x+2.207,-.021,17.406,.284,.21,4.949)
                course(g,0,0,22.157,w-9,.675,.617)
        with g.at(angle=pi/2):tiled(g,19.66,w-9,22.759,3.356)
        if not julia:
            for k in range(1,n,2):
                x=(k/n-.5)*(w-2)
                plinth(g,x,face-.374,14.294,1.726,1.453,.991)
                cast(g,x,face-.374,15.284,2.968,k%3,'fr_bronze')
