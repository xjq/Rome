"""Baths of Caracalla. Local Y runs from the hot rotunda to the swimming court."""
from .kit import Baths,slab,plan,pi
from .frigidarium import hall,natatio,B
from .heated import tepidarium,caldarium,sweating
from .social import wings
from .hypocaust import service
from .attendants import attendants

def baths(g):
    with g.at(*plan['center']):
        # The excavated basement is isolated from the garden and upper storey.
        slab(g,-13,-54,335,308,[(0,-11,223,146)],'grass',-.295)
        pools=[plan['natatio']]+[(s*B,t*18.94,13.47,8.19) for s in (-1,1) for t in (-1,1)]
        pools.extend((s*7.115,-28,5.95,11.08) for s in (-1,1))
        mat='f_weather' if g.ruin else 'p_pavonazzo'
        slab(g,0,-11,223,146,[*pools,(0,-61,46,46)],mat)
        with g.at(*plan['hot'][:2]):
            g.cyl(mat,0,0,-.41,14.452,.409,96)
            for j in range(8):
                with g.at(angle=j*pi/4):
                    if j:
                        for a in (-1,1):
                            g.quad(mat,(a*4.473,13.306,-.002),(a*5.54,13.306,-.002),(a*9.56,23.059,-.002),(a*4.473,23.059,-.002))
                        g.box(mat,0,21.182,-.436,9.013,3.684,.425)
                    else:
                        g.quad(mat,(-5.38,12.86,-.004),(5.38,12.86,-.004),(9.558,23.056,-.004),(-9.558,23.056,-.004))
            # The supporting slab above the furnace and the brick pillars.
            g.box('t_char',0,20.821,-.491,30,5.146,.447)
            g.box('t_char',0,11.041,-.428,27,15.327,.171)
            # Fill the corners outside the octagon.
            for i in range(4):
                with g.at(angle=i*pi/2):
                    g.quad(mat,(9.44,23,-.013),(23,9.44,-.013),(23,23,-.013))
            caldarium(g)
        hall(g)
        natatio(g)
        tepidarium(g)
        for s in (-1,1):
            with g.at(s*plan['steam'][0],plan['steam'][1]):sweating(g)
        wings(g)
        service(g)
        attendants(g)
