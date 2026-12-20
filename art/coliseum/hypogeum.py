"""Late imperial stage machinery and surviving substructures, both in the same frame."""
from .kit import *

BED=-5.42
LONG=(-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5,22.5)

def wall_bay(g):
    # Small connecting arched openings interrupt the spine walls.
    h=5.36 if g.ruin else 5.56
    for s in [-1,1]:
        a=h-g.rng.uniform(.25,1.63) if g.ruin else h
        g.box('f_bond',s*1.605,0,0,1.8,.635,a)
        for j in [-1,1]:
            g.box('f_umbria',s*1.017,j*.349,0,.519,.279,2.41)
            g.block(g.tint(),s*1.017,j*.329,2.28,.64,.41,.19)
            if g.ruin:
                for k in range(5):
                    g.ellipsoid('f_core',s*g.rng.uniform(.81,2.38),j*.1,a,g.rng.uniform(.19,.5),.28,.25,7,.29)
    g.arch_shell('f_bond',0,0,2.429,.709,.64,1.16,16)
    g.radial_arch('f_umbria',0,0,2.429,.709,.803,.295,13)
    if not g.ruin:
        g.box('f_umbria',0,0,3.566,1.475,.636,h-3.56)
        g.box('f_lapis',0,0,h-.14,5,.839,.14)
    else:
        g.box('f_core',0,0,3.583,1.54,.602,g.rng.uniform(.25,.95))

def wheel(g):
    # Vertical capstan, complete windlass binding and overhead guide ropes.
    g.block('f_crema',0,0,0,.77,.76,.26)
    g.cyl('f_oak',0,0,.22,.138,5.22,24)
    for z in [.27,1.19,1.82,5.18]:
        g.cyl('f_iron',0,0,z,.175,.115,24)
        for i in range(8):
            a=tau*i/8
            g.ellipsoid('f_copper',.177*cos(a),.177*sin(a),z+.058,.019,.019,.019,6)
    g.cyl('f_board',0,0,1.36,.23,.34,16)
    g.tube('f_rope',[(.242*cos(t),.242*sin(t),1.354+t*.0087) for t in np.linspace(0,12*pi,145)],.026,7)
    for a in [0,pi/2]:
        with g.at(angle=a):
            g.box('f_oak',0,0,1.067,1.77,.077,.089)
            for s in (-1,1):
                g.tube('f_board',[(s*.594,0,1.11),(s*.893,0,1.11)],.056,12)
                g.box('f_iron',s*.582,0,1.049,.059,.113,.121)
    for z in (1.31,1.709):g.cyl('f_iron',0,0,z,.281,.043,24)
    g.tube('f_rope',[(.228,.036,1.55),(.41,0,4.91),(.53,0,5.019),(1.44,0,5.021),(1.51,0,.687)],.024,7)

def lift(g):
    for s in [-1,1]:
        for j in [-1,1]:
            g.box('f_oak',s*.86,j*.751,0,.15,.151,5.55)
            for z in [.22,2.65,4.91]:g.box('f_iron',s*.86,j*.751,z,.16,.16,.105)
        g.box('f_board',0,s*.758,5.14,1.91,.165,.265)
        g.box('f_oak',s*.742,0,.127,.103,1.59,.157)
    for j in range(8):g.box('f_board',(j-3.5)*.193,0,.28,.187,1.37,.098)
    for s in [-1,1]:
        g.box('f_oak',s*.684,0,1.26,.1,1.41,.097)
        for j in [-1,1]:g.box('f_board',s*.701,j*.612,.336,.087,.09,.939)
    g.box('f_iron',0,0,5.31,1.88,.085,.087)
    g.tube('f_rope',[(-.72,0,.344),(-.72,0,5.266),(.72,0,5.266),(.72,0,.344)],.029,7)

def lamp(g):
    g.box('f_iron',0,0,0,.22,.45,.061)
    g.profile('f_copper',[(.052,.071),(.095,.149),(.143,.148),(.177,.059)],16)
    g.ellipsoid('f_flame',0,0,.235,.042,.041,.107,9,.14)

STYLE['f_flame']=(None,(1,.374,.044),1,.79,0)

def underground(g):
    g.cyl('f_mortar',0,0,BED-.43,39.36,.413,128,ry=23.36)
    # Paved central gallery, with a drainage channel along the eastern edge.
    for i in range(-24,25):
        for s in [-1,1]:
            g.block('f_tufa',i*1.51,s*1.071,BED-.09,1.501,2.095,.153,.022)
        if not g.ruin and i%2==0:
            g.box('f_oak',i*1.51,0,-.191,.253,5.18,.318)
    for s in [-1,1]:
        if not g.ruin:
            for i in range(5):
                g.place('Sconce',lamp,-25.91+10*i,s*4.89,-2.711)
        for j in range(3):
            for i in range(-12,13):
                g.block('f_tufa',i*2.08,s*(4.018+j*2.98),BED-.09,2.067,2.458,.111,.018)
        for j in range(4):
            y=s*(2.538+2.98*j)
            count=[14,14,12,12][j]
            for k in range(count):
                x=5*(k-(count-1)/2)
                g.place('Spine%d'%((j+k)%4 if g.ruin else 0),wall_bay,x,y,BED)
            if not g.ruin and j<3:
                for i,x in enumerate(LONG):
                    g.place('Platform',lift,x,y+1.48*s,BED,angle=0 if s>0 else pi)
                    g.place('Capstan',wheel,x-1.79*s,y+1.48*s,BED,angle=0 if s>0 else pi)
                    if not j and i%2==1:
                        g.place('Sconce',lamp,x-1.56,s*1.906,-2.83)
        # Four outer galleries on each side of the straight passages.
        for j in range(3):
            r=32+j*2.02
            for b in range(30):
                t1=pi*(b+.06)/30
                t2=pi*(b+1)/30
                if abs(cos(t1))>.9 or b in (8,21):continue
                h=g.rng.uniform(3.3,5.66) if g.ruin else 5.57
                a1,a2=(t1,t2) if s>0 else (tau-t2,tau-t1)
                g.band('f_bond' if j!=1 else 'f_umbria',0,0,BED,r,.57,h,4,
                       ry=14.63+2.62*j,start=a1,end=a2)
                if g.ruin:
                    for k in range(7):
                        t=a1+(a2-a1)*k/7
                        g.ellipsoid('f_core',(r-.29)*cos(t),(14.31+2.62*j)*sin(t),BED+h,.38,.31,.239,7,.33)
    # Peripheral wall and separating ribs. The modern raised path is represented only in ruins.
    g.band('f_bond',0,0,BED,39.16,1.07,6.014,160,23.16)
    for i in range(64):
        t=i*tau/64
        with g.at(*xy(37.67,t),BED,t+pi/2):
            g.box('f_tufa',0,0,0,1.06,1.17,5.69)
            for z in [1.4,3.72,5.57]:g.box('f_crema',0,0,z,1.18,1.27,.207)
    if not g.ruin:
        # Deck, beams, timber hatch covers and a thin finishing layer of sand.
        for i in range(-24,25):
            x=i*1.52
            depth=43.61*sqrt(max(.01,1-(x/38)**2))
            g.box('f_oak',x,0,.071,1.48,depth,.263)
            g.box('f_board',x,0,-.16,.181,depth,.242)
        g.cyl('sand',0,0,.336,38.2,.282,160,ry=22.2)
        for s in [-1,1]:
            for j in range(3):
                y=s*(4.018+j*2.98)
                for x in LONG:
                    # Narrow joint around a sand-covered hinged panel.
                    for side in (-1,1):
                        g.box('f_oak',x+side*.818,y,.615,.021,1.49,.009)
                        g.box('f_oak',x,y+side*.728,.616,1.64,.019,.008)
                        g.box('f_iron',x+side*.53,y+.71,.621,.113,.168,.011)
    else:
        for s in [-1,1]:
            for j in range(21):
                x=j*2.24-22.4
                g.block('f_umbria',x,s*8.7,BED,1.12,5.54,g.rng.uniform(.39,2.7))
        for j in range(31):
            x=23.1+j*.47
            depth=44*sqrt(max(.012,1-(x/38)**2))
            g.box('f_board',x,0,.026,.465,depth,.303)
            g.box('sand',x,0,.325,.472,depth,.281)
        for s in [-1,1]:
            for i in range(8):g.box('f_iron',23,s*(.13+i*2.12),.565,.071,.08,1.067)
            for z in [.82,1.55]:g.box('f_oak',23,s*7.53,z,.096,15.12,.106)
        # Reconstructed visitor walkway on the lower, central axis.
        for u in range(223):
            x=(u-111)*.246
            g.box('f_board',x,0,BED+.053,.239,1.96,.143)
            for s in [-1,1]:g.cyl('f_iron',x,s*.821,BED+.192,.015,.009,6)
        for s in [-1,1]:
            for j in range(25):g.box('f_iron',-27+j*2.25,s*.92,BED+.2,.052,.052,1.02)
            g.box('f_iron',0,s*.92,BED+1.21,54.26,.075,.07)
