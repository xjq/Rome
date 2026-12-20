"""Common sections and marble palette. Local floor z=0, front of temple at +Y."""
from coliseum.kit import LinkedMasonry, Mason
from geometry import *
from math import asin,acos
from coliseum.orders import statue,CASTS
from pathlib import Path
R=21.65
O=4.46
FLOOR=1.14
STYLE.update({
 'p_luna':('marble',(.997,.933,.80),3.77,.39,0),
 'p_ivory':('flavian/ivory',(1.04,.953,.83),2.1,.635,0),
 'p_ashlar':('flavian/tivoli',(.99,.882,.703),2.72,.764,0),
 'p_weather':('flavian/tivoli',(.692,.562,.427),2.46,.808,0),
 'p_pavonazzo':('pantheon/phrygia',(1,.962,.93),2.73,.326,0),
 'p_giallo':('pantheon/numidia',(.99,.89,.8),2.21,.342,0),
 'p_verde':('pantheon/verde',(.7,.83,.86),2.42,.298,0),
 'p_porfire':('pantheon/porphyry',(1,.849,.933),1.34,.309,0),
 'p_grey':('pantheon/granite',(.713,.772,.818),2.83,.529,0),
 'p_rose':('pantheon/granite',(1.34,.814,.692),3.17,.473,0),
 'p_dark':('pantheon/granite',(.253,.245,.243),2.72,.38,0),
 'p_floor':('pantheon/phrygia',(.923,.949,1),2.845,.284,0),
 'p_lime':('milk',(.93,.839,.683),5.2,.837,0),
 'p_chalk':('milk',(.807,.795,.769),4.7,.915,0),
 'p_plaster':('milk',(.677,.655,.626),5.1,.95,0),
 'p_brick':('flavian/fired',(.801,.796,.692),2.4,.897,0),
 'p_radial':('oxide',(.908,.805,.686),1.35,.91,0),
 'p_mortar':('plaster',(.261,.191,.144),2.122,.95,0),
 'p_copper':('flavian/porous',(.369,.17,.066),1.338,.416,.737),
 'p_gilt':('flavian/ivory',(1.05,.606,.159),1.94,.305,.733),
 'p_foil':('milk',(1.27,.764,.173),1.02,.381,.416),
 'p_azure':('milk',(.045,.174,.324),.93,.467,.075),
 'p_statuary':('plaster',(.964,.923,.834),2.64,.666,0),
 'p_bronze':('flavian/porous',(.102,.082,.038),1.382,.418,.663),
 'p_bronze2':('flavian/porous',(.253,.155,.066),1.824,.389,.592),
 'p_patina':('flavian/porous',(.059,.106,.084),1.37,.56,.511),
 'p_lead':('milk',(.234,.262,.284),2.32,.684,.469),
 'p_shade':('plaster',(.046,.043,.036),2.6,.943,0),
 'p_wood':('flavian/timber',(.324,.201,.142),2.14,.78,0)
})
class Rotunda(LinkedMasonry):
    prefix='Pantheon.'
    def objects(self,collection,name):
        obs=super().objects(collection,name)
        serif=Path('C:/Windows/Fonts/times.ttf')
        if serif.exists():
            font=bpy.data.fonts.load(str(serif),check_existing=True)
            for o in obs:
                if o.type=='FONT':
                    w=o.dimensions.x
                    o.data.font=font
                    o.data.bevel_depth=0
                    if o.data.size<.4:
                        o.data.resolution_u=2
                        o.data.extrude=.004
                    bpy.context.view_layer.update()
                    o.scale.x*=w/max(.01,o.dimensions.x)
        return obs

def panel(g,m,frame,x,y,z,w,h,t=.068,d=.078):
    """Inset with mitred outer moulding; face direction is local -Y."""
    g.box(m,x,y,z,w,d,h)
    for a in (-1,1):
        g.box(frame,x+a*(w-t)*.5,y-d*.46,z,t,d*1.25,h)
        g.box(frame,x,y-d*.46,z+(h-t)*(a+1)/2,w-2*t,d*1.25,t)
    if t>.08:
        for a in (-1,1):
            g.box('p_luna',x+a*(w-2.49*t)*.5,y-d*.441,z+t,t*.29,d*.62,h-2*t)
            g.box('p_luna',x,y-d*.441,z+h*.5+a*(h-2.49*t)*.5-t*.145,w-2*t,d*.62,.29*t)

def crown(g,x,y,z,w,d,h,segment=False,m='p_ivory',fill='p_giallo'):
    # Triangular or segmental pediment with a deep shadow under the projecting cyma.
    g.box(m,x,y,z-.132,w,d,.14)
    g.box(m,x,y,z-.239,w-.152,d*.81,.112)
    with g.at(x,y,z):
        n=20 if segment else 2
        line=[(w*(i/n-.5),h*(1-((2*i/n-1)**2 if segment else abs(2*i/n-1)))) for i in range(n+1)]
        for (a,b),(u,v) in zip(line,line[1:]):
            g.quad(fill,(a,-.1*d,0),(u,-.1*d,0),(u,-.1*d,v),(a,-.1*d,b))
            for dz,wd,ht in [(0,.72,.074),(.073,.88,.051),(.122,1,.066)]:
                g.beam(m,(a,0,b+dz),(u,0,v+dz),wd*d,ht)

def mould(g,z,r,h,depth,m='p_ivory',start=0,end=tau,n=192,outside=False):
    # Fillet, projecting corona, ovolo and cyma.
    for low,high,a,b in [(0,.14,.21,.21),(.14,.34,.18,.38),(.34,.55,.5,.5),
                           (.55,.83,.58,.928),(.83,1,1,1)]:
        s=1 if outside else -1
        g.band(m,0,0,z+h*low,r+s*depth*a+(0 if outside else depth+.06),
               depth+.06,h*(high-low),n,start=start,end=end,dr=s*depth*(b-a))

def cast(g,pose,x,y,z,h,rotation=0):
    scale=h/CASTS[pose][2]
    def sculpt(unit):
        statue(unit,pose,stone='p_statuary',plinth='p_luna',metal='p_bronze2')
    g.place('Analogue'+str(pose),sculpt,x,y,z,rotation,scale,scale,scale)
