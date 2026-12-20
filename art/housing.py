"""Street-facing tabernae, insulae and courtyard wings. Front=-Y, bay 12 × 14 m."""
from geometry import *
from windows import aperture,shutters
from tiles import pantiles
from citizens import tube
STYLE.update({
    'chalk':('milk',(1.079,1,.86),3.9,.91,0),
    'sandstone':('milk',(.93,.673,.419),4.75,.85,0),
    'cinnabar':('oxide',(.885,.674,.532),4.05,.84,0),
    'dust':('calcite',(.85,.77,.68),9.86,.92,0),
    'ash':('milk',(.711,.672,.571),5.19,.94,0),
    'russet':('brick',(.826,.67,.595),3.2,.859,0),
    'basement':('block',(.56,.486,.403),3.47,.97,0),
    'chestnut':('flavian/timber',(.385,.218,.13),1.65,.78,0),
    'olivewood':('flavian/timber',(.139,.198,.13),1.74,.778,0),
    'oak':('flavian/timber',(.715,.46,.267),1.93,.813,0),
    'imbrex':('clay',(.89,.69,.48),3.6,.87,0),
    'umber':('umber_tile',(.84,.76,.628),5.97,.92,0),
    'weathered':('umber_tile',(.972,.901,.886),6.2,.89,0),
    'terra_roof':('tile',(.795,.741,.62),5.52,.89,0),
    'claypot':('oxide',(.857,.532,.328),1.63,.715,0),
    'saffron':('plaster',(.97,.528,.114),2.3,.86,0),
    'canvas':('plaster',(.912,.799,.599),2.9,.92,0),
    'woad':('plaster',(.116,.242,.287),2.1,.93,0),
    'interior':('tufa',(.518,.439,.388),2.73,.99,0),
    'baked':('milk',(.927,.537,.194),.958,.914,0),
    'pomum':('oxide',(.711,.382,.209),.248,.51,0),
    'pear':('milk',(.727,.729,.173),.309,.61,0),
})
# Storeys, frontage bays, render, roof shape, ground floor, upper feature.
HOUSES={
 0:(3,4,'chalk','ridge','shop','gallery'),
 1:(5,5,'russet','hip','arch','shutter'),
 2:(2,3,'dust','cross','door','loggia'),
 3:(4,4,'sandstone','terrace','shop','project'),
 10:(4,3,'ash','ridge','arch','gallery'),
 11:(5,4,'dust','step','shop','project'),
 12:(3,3,'cinnabar','hip','shop','shutter'),
 13:(1,4,'dust','court','shop','plain'),
 14:(2,4,'sandstone','ridge','arch','shutter'),
 15:(4,5,'chalk','cross','door','loggia'),
 16:(2,3,'ash','terrace','door','gallery'),
 17:(3,4,'chalk','court','shop','shutter'),
 18:(5,5,'sandstone','hip','shop','gallery'),
 19:(3,3,'dust','step','arch','plain'),
 20:(4,4,'russet','ridge','shop','loggia'),
 21:(3,5,'ash','terrace','arch','project'),
 22:(1,3,'sandstone','ridge','shop','plain'),
 23:(2,3,'chalk','hip','door','project'),
 24:(4,4,'dust','court','arch','gallery'),
 25:(2,4,'russet','step','shop','shutter')
}
def pitcher(g,x,y,z,h):
    # Wheel-thrown profile, rolled lip, hollow mouth and recurved strap handles.
    with g.at(x,y,z):
        profile=[(0,.092),(.023,.102),(.047,.088),(.174,.138),(.344,.205),(.494,.214),
                 (.573,.206),(.67,.16),(.747,.093),(.783,.071),(.911,.069),(.957,.081),
                 (.962,.092),(.991,.093),(1,.088),(1,.066),(.967,.06),(.769,.054)]
        n=22 if h<.68 else 36
        verts=[(h*r*cos(i*tau/n),h*r*sin(i*tau/n),h*q) for q,r in profile for i in range(n)]
        g.surface('claypot',verts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                        for j in range(len(profile)-1) for i in range(n)])
        g.cyl('shadow',0,0,h*.768,.059*h,.006,14)
        for side in (-1,1):
            curve=[]
            for i in range(15):
                t=i/14
                curve.append((side*h*(.062+.099*t+.092*sin(pi*t)),0,h*(.937-.298*t+.039*sin(2*pi*t))))
            tube(g,'claypot',curve,[h*(.018+.009*cos(i*pi/14)**6) for i in range(15)],8)
        if h>.59:
            for z0,r,thickness in [(.017,.103,.007),(.803,.072,.006),(.891,.07,.006)]:
                g.cyl('rust',0,0,z0*h,r*h,thickness,24)

def cover(g,h,shape,m,wall,far):
    # Separate suspended eaves, exposed ends, continuous ridge caps.
    w,d=6.056,7.278
    rise=g.rng.uniform(1.37,2.55)
    def pitch(x0,x1,y0,y1,z,r,hip=0):
        x=(x0+x1)/2
        y=(y0+y1)/2
        ridge=[(x0+hip,y,z+r),(x1-hip,y,z+r)]
        for j,b in enumerate([y0,y1]):
            g.quad(m,(x0,b,z),(x1,b,z),ridge[1],ridge[0]) if j==0 else g.quad(m,(x1,b,z),(x0,b,z),ridge[0],ridge[1])
            g.box('chestnut',x,b,z-.154,x1-x0,.19,.148)
        for i,a in enumerate((x0,x1)):
            g.quad(m if hip else wall,(a,y0,z-.006),ridge[i],(a,y1,z-.006))
            if hip:
                for b in (y0,y1):g.beam(m,(a,b,z),ridge[i],.155,.099)
        g.box(m,x,y,z+r-.037,x1-x0-2*hip+.098,.22,.137)
        if not far:
            pantiles(g,x0,x1,y0,y1,z,r,hip,round(z*1097+x0*479+r*521))
    if shape=='cross':
        with g.at(angle=pi/2):pitch(-d,d,-w,w,h,1.06*rise)
    elif shape=='terrace':
        g.box('paving',0,0,h-.07,12,14,.15)
        for i in (-1,1):
            g.box(wall,i*5.895,0,h,.21,14,.57)
            g.box(wall,0,i*6.89,h,11.71,.22,.57)
        g.box(wall,-1.27,2.21,h,8.94,7.86,2.18)
        pitch(-5.95,3.47,-1.98,6.45,h+2.18,1.1,1.29)
        g.box('chestnut',-2.76,-1.75,h+.06,1.35,.14,1.95)
        if not far:
            for x in (-4.9,-.96,3.12):g.box('chestnut',x,-5.63,h,.119,.119,2.09)
            for i in range(13):g.box('oak',-4.92+i*.667,-3.66,h+2.08,.143,4.3,.137)
            g.box('chestnut',-.91,-5.64,h+1.97,8.45,.135,.123)
    elif shape=='court':
        # Four inward-sloping wings around a roof opening.
        for s in (-1,1):
            g.beam(m,(0,s*d,h+1.22),(0,s*2.51,h+.066),12.112,.194)
            g.beam(m,(s*w,0,h+1.22),(s*2.2,0,h+.066),5.042,.194)
            g.box(wall,0,s*6.89,h,12,.21,1.24)
            g.box(wall,s*5.866,0,h,.27,13.7,1.22)
            g.box('stone',0,s*6.89,h+1.14,12,.338,.13)
        g.box('interior',0,0,h-.049,5,5.31,.06)
    elif shape=='step':
        g.box(wall,2.59,0,h-.01,6.747,14,1.587)
        pitch(-w,-.707,-d,d,h,rise*.67)
        pitch(-.842,w,-d,d,h+1.55,rise*.813,1.52)
    else:pitch(-w,w,-d,d,h,rise,0 if shape=='ridge' else 3.19)
    if not far and shape in ('ridge','hip','cross','step') and g.rng.random()<.34:
        g.box('russet',2.367,1.92,h,.79,.77,rise+1.85)
        g.box('stone',2.367,1.92,h+rise+1.8,.984,.94,.18)

def planting(g,u,z):
    """A few shaded sills carry herb pots with trailing foliage."""
    g.box('claypot',u,-.269,z,.624,.267,.233)
    g.box('claypot',u,-.269,z+.207,.67,.303,.058)
    for j in range(6):
        g.ellipsoid('olive' if j%3 else 'pine',u+g.rng.uniform(-.28,.28),-.358,z+g.rng.uniform(.26,.48),
                    .125,.14,.149,5,.34)
    for j in range(5):
        g.ellipsoid('olive',u+.13*sin(2*j),-.42,z+.211-.104*j,.122-j*.012,.082,.151,5,.26)

def awning(g,x,z,w,cloth):
    # Segmented linen with a hanging hem, timber stays and iron-like pegs.
    for i in range(6):
        u=x+w*((i+.5)/6-.5)
        m='canvas' if i in (0,5) else cloth
        for a,b,c,d in ((-.14,z,-.93,z-.358),(-.93,z-.358,-1.81,z-.531)):
            g.beam(m,(u,a,b),(u,c,d),w/6+.002,.039)
        g.box(m,u,-1.802,z-.711,w/6-.007,.038,.192)
    for s in (-1,1):
        u=x+s*(w*.5-.085)
        g.beam('chestnut',(u,-.1,z-1.32),(u,-1.78,z-.573),.067,.086)
    g.box('oak',x,-1.761,z-.61,w+.133,.072,.081)

def stall(g,w,j,kind,cloth,wood,accent):
    x=(j+.5)*w-6
    with g.at(x,-7,.04):
        opening=w-.562
        # Recessed ground floors have real thresholds, walls and soffits.
        g.box('basement',0,.71,-5,w-.005,1.556,5.284)
        g.box('stone',0,-.162,.197,opening+.183,.45,.155)
        g.box('basement',0,-.331,-.716,opening+.28,.624,.916)
        for s in (-1,1):
            g.box('russet',s*(w/2-.141),.67,.276,.282,1.47,3.39)
            g.box('stone',s*(w/2-.151),-.019,.204,.311,.36,.453)
        if kind=='arch':
            r=opening*.5
            g.arch('russet',0,.597,0,opening,1.293,3.355-r,.36,12,'stone')
            for s in (-1,1):g.box('stone',s*(w/2-.133),-.039,3.21-r,.456,.437,.146)
        else:
            g.box('chestnut',0,-.038,3.04,w-.29,.28,.239)
            g.box(accent,0,.511,3.25,opening+.12,1.29,.5)
        g.box('loft' if j%3 else 'candle',0,1.244,.238,opening+.02,.08,3.18)
        if j and kind!='door':
            g.box('sash',0,.976,1.813,opening-.094,.309,.063)
            for i in range(3):
                v=(i-1)*opening*.271
                g.cyl('claypot',v,.925,1.876,.094,.211,12,.151)
                g.cyl('claypot',v,.925,2.087,.15,.14,12,.075)
            g.box('sash',0,1.136,2.596,opening-.113,.16,.097)
        if j==0 or (kind=='door' and j%2==0):
            for i in range(8):
                u=opening*((i+.5)/8-.5)
                g.box(wood,u,.123,.325,opening/8-.014,.141,2.662)
            for z in (.541,1.36,2.719):g.box('chestnut',0,.024,z,opening*.96,.077,.126)
            for s in (-1,1):g.cyl('bronze',s*.104,-.037,1.46,.055,.122,8)
        elif kind!='door':
            if kind=='shop' and (j%2 or g.rng.random()<.5):awning(g,0,3.024,w-.185,cloth)
            g.box('russet',0,.17,.25,opening-.266,.78,.88)
            g.box('stone',0,.155,1.12,opening-.188,.881,.114)
            if j%2:
                for a in [-.19,.147]:pitcher(g,a*opening,.189,1.234,g.rng.uniform(.43,.72))
                pitcher(g,.29*opening,-.763,.124,.836)
            else:
                for i in range(4):g.box('oak',0,.722,1.45+i*.332,opening-.154,.33,.06)
                for i in range(5):
                    g.ellipsoid('baked',(.5+i-2.5)*.266,.04,1.327,.134,.215,.095,6,.13)
        else:
            g.box(wood,0,.197,.34,opening,.146,1.36)
            g.box('stone',0,.176,1.661,opening,.51,.101)

def apartment(g,key,far):
    floors,n,wall,shape,trade,upper=HOUSES[key]
    wood=('chestnut','olivewood','oak','chestnut')[key%4]
    accent=('sandstone','russet','chalk','cinnabar','dust')[key%5]
    cloth=('cinnabar','canvas','saffron','woad','canvas')[key%5]
    h=3.77+(floors-1)*3.06
    if g.ruin:
        for i,(x,y,w,d) in enumerate([(0,-6.71,12,.59),(-5.74,0,.51,13),(5.74,0,.51,13),(0,6.71,12,.59)]):
            rise=g.rng.uniform(.4,1.35)+(.45*floors if (key+i)%4==0 else .02)
            g.box('russet',x,y,-4.8,w,d,4.8+rise)
            if not far:g.box('basement',x,y,rise-.012,w+.023,d+.039,.117)
        if not far:
            for j in range(n-1):g.box('brick',-6+(j+1)*12/n,-4,-2.1,.42,5.311,2.1+g.rng.uniform(.57,2))
            g.box('stone',0,0,-3,11.7,13.32,3.11)
            for j in range(12):
                g.ellipsoid('basement',g.rng.uniform(-5,5),g.rng.uniform(-6,6),.13,g.rng.uniform(.154,.32),.236,.282,6,.19)
        return
    cover(g,h,shape,'terra_roof weathered imbrex umber'.split()[key%4],wall,far)
    if far:
        g.box(wall,0,0,-5,12,14,h+5)
    else:
        g.box('basement',0,.685,-6,12,12.63,6.674)
        g.box('russet',0,.681,.667,12,12.63,3.125)
        # Upper storeys have real openings on all four elevations.
        g.box('stone',0,0,3.57,12.133,14.28,.243)
        g.box(wood,0,0,h-.28,12.154,14.27,.186)
        for i in range(n):stall(g,12/n,i,trade,cloth,wood,accent)
        if floors>2:
            for z in [3.983,h-.535]:g.box(accent,0,-6.989,z,12,.111,.186)
            for x in (-5.841,5.841):g.box(accent,x,-6.985,3.865,.26,.159,h-4.055)
    for side,(x,y,count,angle,length) in enumerate(((0,-7,n,0,12),(6,0,4,pi/2,14),(0,7,n,pi,12),(-6,0,4,-pi/2,14))):
        with g.at(x,y,0,angle):
            if far:
                for j in range(count):
                    u=length*((j+.5)/count-.5)
                    for f in range(floors):
                        a,b=(.516,1.422) if f else (.955,2.79)
                        z=4.56+3.06*(f-1) if f else .19
                        tone=['loft','shade','sash','soffit','loft','flax'][(key*3+j*7+f*5+side)%6]
                        g.quad(tone,(u-a,-.061,z),(u+a,-.061,z),(u+a,-.061,z+b),(u-a,-.061,z+b))
                continue
            for f in range(1 if side==0 else 0,floors):
                gallery=side==0 and ((upper=='gallery' and f==1) or (upper=='loggia' and f==floors-1) or (upper=='project' and f==2))
                for j in range(count):
                    u=length*((j+.5)/count-.5)
                    base=3.8+3.06*(f-1) if f else .21
                    z=base+(.136 if gallery else .859)
                    height=2.409 if gallery else 1.524
                    width=.942+((key+f)%3)*.159
                    if side%2:
                        if j==3 and key%3==1:
                            if f:g.quad(wall,(u-length/count/2,0,base),(u+length/count/2,0,base),
                                        (u+length/count/2,0,base+3.06),(u-length/count/2,0,base+3.06))
                            continue
                        if f==0:width,z,height=1.71,.264,2.596
                        elif j%2==1 and key%3==2:z+=.51;height*=.69
                    if f:
                        seed=key*137+f*53+side*23+j*79
                        aperture(g,u,z,width,height,length/count,base,base+3.06,wall,wood,seed,side==0)
                        shutters(g,u,z,width,height,seed,wood,side==0)
                        if (key+j*17+side*7+f*5)%13==1 and not gallery:planting(g,u,z)
                        g.box('stone' if key%2 else wood,u,-.082,z-.11,width+.263,.359,.115)
                        g.box('sash',u,-.064,z+height,width+.285,.219,.126)
                        if side==0 and not gallery and (j+key)%2:
                            for s in (-1,1):g.box('soffit',u+s*(width*.5+.037),-.063,z,.104,.139,height)
                    else:
                        # Timber ground-floor doors and their masonry frames.
                        for p in range(7):
                            g.box(wood,u+width*((p+.5)/7-.5),-.062,z,width/7-.009,.097,height)
                        for p in (.291,height*.61,height-.313):
                            g.box('sash',u,-.143,z+p,width,.07,.105)
                            for dx in (-.424,.424):g.box('pin',u+width*dx,-.189,z+p+.038,.034,.036,.036)
                        for s in (-1,1):g.box('soffit',u+s*(width/2+.064),-.048,z,.128,.192,height)
                        g.box('chestnut',u,-.082,z+height,width+.268,.248,.164)
                        g.box('stone',u,-.136,z-.16,width+.324,.495,.165)
                        g.box('basement',u,-.161,z-.774,width+.293,.436,.619)
                        if j==1 and key%2==0 and side%2:awning(g,u,3.069,width+1.08,cloth)
                if f and side%2 and (key%4==1 or f==1):
                    g.box(accent,0,-.065,base-.067,13.977,.169,.211)
                if gallery:
                    z=3.8+3.06*(f-1)
                    w=5.84 if upper=='project' else 11.74
                    g.box(wood,0,-.616,z,w,1.314,.197)
                    for i in range(ceil(w/1.49)):
                        u=(i+.5)*w/ceil(w/1.49)-w*.5
                        g.beam('chestnut',(u,0,z-.631),(u,-1.139,z-.084),.129,.168)
                    for i in range(ceil(w/.461)+1):
                        u=i*w/ceil(w/.461)-w*.5
                        g.box(wood,u,-1.198,z+.161,.069,.084,.962)
                    g.box('oak',0,-1.198,z+1.091,w+.1,.129,.098)
                    for s in [-1,1]:g.box(wood,s*w/2,-.603,z+1.091,.105,1.23,.098)
                    if upper=='loggia':
                        for i in range(5):g.box(wood,(i-2)*2.88,-1.176,z,.148,.159,2.826)
                        g.beam('weathered',(0,-.07,z+3.07),(0,-1.481,z+2.69),w+.244,.184)
                    if key in (0,3,10,15,18,20,24):
                        for j in range(3):
                            cloth2=[cloth,'canvas','woad'][j]
                            with g.at((j-1)*1.082,-1.312,z+1.16):
                                drop=(1.287,.948,1.528)[j]
                                for t in range(9):
                                    q=t*.091-.39
                                    g.quad(cloth2,(q,0,0),(q,-.091-.042*(t%2),-drop),
                                           (q+.091,-.091-.042*((t+1)%2),-drop),(q+.091,0,0))
                                g.box(cloth2,0,.061,0,.84,.197,.032)
