"""The Pantheon in two states, sharing the datum, columns, sphere and threshold."""
from .kit import Rotunda,FLOOR
from .interior import interior
from .dome import vault
from .portico import portico
from .drum import drum
from geometry import pi

def pantheon(g):
    g.box('p_ashlar' if not g.ruin else 'vicus',0,32,-.38,86,144,.49)
    if not g.ruin:
        for s in (-1,1):
            for i in range(21):
                g.column(s*39,8+i*4.3,.09,8,.51,'p_ivory',1,0)
            g.box('p_ashlar',s*39,51,8.09,5,91,1.1)
            g.roof(s*39,51,9.19,5.3,91,1.3)
    with g.at(z=FLOOR):
        interior(g)
        vault(g)
        drum(g)
        portico(g)
