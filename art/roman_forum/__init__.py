"""The Forum Romanum. The arch of Severus remains an independent site."""
from .kit import Forum,pi,radians,course,cast,column
from .plan import angle
from .buildings import basilica
from .precincts import west,east,rear_streets
from .piazza import square

def augustus(g):
    # Conjectural triumphal crossing south of the sanctuary of Caesar.
    for s in (-1,1):
        for j in (3.314,7.14):
            g.block('f_crema',s*j,0,.168,1.583,3.976,.705,.06,g.ruin)
            if not g.ruin:
                g.box('fr_marble',s*j,0,.871,1.58,3.85,6.141)
                for v in (-1,1):column(g,s*j,v*1.906,.815,6.23,'marble',False,'dor')
        if not g.ruin:
            course(g,s*5.245,0,7.002,5.607,4.181,1.101)
            cast(g,s*5.024,0,8.125,2.951,1,'fr_bronze')
    if g.ruin:return
    g.arch('marble',0,0,.155,5.063,3.837,6.203,1.092,18,'f_lapis')
    for s in (-1,1):g.box('marble',s*3.31,0,7.877,1.583,3.832,2.116)
    course(g,0,0,9.931,8.387,4.081,1.132)
    g.box('fr_marble',0,0,11.038,8.146,3.871,1.764)
    g.label('S P Q R',0,-1.986,11.866,.639,'fr_bronze',4.446)
    course(g,0,0,12.797,8.401,4.261,.656)

def center(g):
    with g.at(angle=angle):
        square(g)
        with g.at(-8.173,-51.799,0,pi):basilica(g,True)
        with g.at(55,49.9,0,-.108):basilica(g,False)
        west(g)
        east(g)
        with g.at(69.17,-17.429,0,-pi/2):augustus(g)
        rear_streets(g)
