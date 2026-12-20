"""Shared low-detail sculpture for other sites. The amphitheatre has its own library."""
from geometry import *

def figure(g,x,y,z,h,m='bronze',human=False):
    """Draped figure with contrapposto, folded robe, head and arms."""
    body='skin' if human else m
    with g.at(x,y,z):
        for s in [-1,1]:
            g.cyl(body,s*h*.062,0,0,h*.034,h*.31,6,h*.048)
            g.ellipsoid('cedar' if human else m,s*h*.062,-.033*h,.03*h,.042*h,.083*h,.034*h,6)
        pts=[]
        for k,(z0,r,dx) in enumerate([(.135,.145,-.02),(.34,.129,.007),(.59,.091,.022),(.72,.126,0),(.806,.154,0),(.84,.077,0)]):
            for i in range(16):
                t=tau*i/16+.13*k
                d=r*(1.055 if i%2 else .945)
                pts.append(((dx+d*cos(t))*h,.69*d*sin(t)*h,(z0+.015*sin(t*2))*h))
        g.surface(m,pts,[(16*j+i,j*16+(i+1)%16,(j+1)*16+(i+1)%16,(j+1)*16+i) for j in range(5) for i in range(16)])
        g.cyl(body,0,0,h*.825,h*.036,h*.075,7)
        g.ellipsoid(body,0,-.014*h,h*.928,h*.059,h*.069,h*.077,9)
        g.ellipsoid('cedar' if human else m,0,.002*h,h*.962,h*.067,h*.071,h*.051,8,.075)
        g.ellipsoid(body,0,-.079*h,h*.922,h*.013,h*.02,h*.018,6)
        for s in [-1,1]:
            g.ellipsoid(m,s*h*.137,0,h*.715,h*.048,h*.066,h*.108,7)
            g.beam(body,(s*h*.148,0,h*.62),(s*h*.056,-h*.084,h*(.72 if s==1 else .56)),.052*h,.062*h)
            g.ellipsoid(body,s*h*.056,-h*.084,h*(.745 if s==1 else .56),.033*h,.039*h,.04*h,6)
