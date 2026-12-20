"""Flavian Amphitheatre: one structure, two dated states."""
from .kit import *
from .facade import exterior
from .hypogeum import underground
from .cavea import ribs, podium, seats

def paving(g):
    g.band('paving',0,0,-.4,112,73.23,.47,240,96)
    for d in (99,108,111):g.band('f_crema' if g.ruin else 'granite',0,0,.069,d,.45,.019,240,d-16)
    for j in range(160):
        a,b=tau*j/160+.00007,tau*(j+1)/160-.00007
        g.band('f_tufa',0,0,.07,96,57.03,.269,2,80,a,b)
        g.band('f_crema',0,0,.337,95,56.016,.259,2,79,a,b)
    for i in range(80):
        if g.ruin and i not in (66,67,68,69,70):continue
        x,y,a,w=bay(110,i)
        with g.at(x,y,.08,a):
            g.block('f_lapis',0,0,0,1,.91,1.6,.085)
            g.block('f_crema',0,0,1.59,.87,.79,.23,.073)
    if g.ruin:
        for i in range(40,82):
            for r in [84.6,92.65]:
                x,y,a,w=bay(r,i+.5)
                with g.at(x,y,.6,a):
                    g.box('f_tufa',0,0,0,2.41,2.64,.016)
                    for s in [-1,1]:
                        g.box('f_iron',s*1.19,0,.011,.033,2.67,.012)
                        g.box('f_iron',0,s*1.309,.011,2.41,.033,.012)

def colosseum(g):
    paving(g)
    exterior(g)
    ribs(g)
    underground(g)
    podium(g)
    seats(g)
