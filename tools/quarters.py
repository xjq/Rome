"""Reproducible street and parcel subdivision. Run outside Blender with Shapely 2.1."""
from pathlib import Path
import sys,json,math,random
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'art'),str(ROOT/'.cache/urban-py')]
from precincts import terraces
from shapely import Polygon,LineString,Point,box,union_all,orient_polygons,minimum_rotated_rectangle
from shapely.affinity import rotate,scale
from shapely.geometry import JOIN_STYLE
from shapely.ops import substring

def polygons(g):
    if g.is_empty:return
    if g.geom_type=='Polygon':
        yield g
    elif hasattr(g,'geoms'):
        for part in g.geoms:yield from polygons(part)
def lines(g):
    if g.geom_type=='LineString':
        if not g.is_empty:yield g
    elif hasattr(g,'geoms'):
        for k in g.geoms:yield from lines(k)

rng=random.Random(101903)
choose,uniform=rng.choice,rng.uniform
plan=json.loads((ROOT/'data/city.json').read_text())
def reserve(x,y,z,w,d,angle):
    return rotate(box(x-w,y-d,x+w,y+d),angle)
def road(coords,width):
    return LineString(coords).buffer(width/2,join_style=JOIN_STYLE.bevel,quad_segs=2)
district=Polygon(plan['walls']).buffer(-13,join_style=2)
protected=[reserve(*t).buffer(3.5,join_style=2) for t in terraces if t[0]!=0]
protected.extend([rotate(scale(Point(0,0).buffer(1,quad_segs=10),123,108),20),
                  reserve(1010,-207,43,302,25,12),reserve(-2142,1308,0,19,101,5),
                  road(plan['river'],139)])
streets=[road(line,8.4 if i in (1,2,4,5,7,10) else 6.7) for i,line in enumerate(plan['roads'])]
# Continuous secondary axes lead away from the major piazzas to neighbouring districts.
arteries=[
    [(-121,15),(-41,-108),(107,-96),(203,-58),(355,-60),(537,-117),(820,-246),(1020,-358),(1450,-586)],
    [(123,-46),(200,-194),(274,-370),(385,-531),(365,-713),(321,-898),(109,-1118)],
    [(18,-82),(-50,-262),(-46,-494),(-16,-628),(-4,-836)],
    [(114,102),(272,114),(479,137),(632,199)],
    [(227,312),(278,144),(301,65),(355,-60),(435,-204),(503,-438),(644,-703),(773,-1104)],
    [(-220,95),(-185,284),(-93,451),(-65,690),(-9,983),(75,1440),(237,2134)],
    [(71,359),(74,662),(-49,752),(-354,884),(-666,1018),(-988,1136),(-1350,1167),(-1798,1289)],
    [(-1030,203),(-1114,440),(-1281,665),(-1310,1050),(-1450,1455)],
    [(-1250,910),(-1022,892),(-751,864),(-612,810),(-469,627)],
    [(-828,262),(-970,476),(-1122,601),(-1352,628),(-1670,724)],
    [(-260,-477),(-497,-709),(-614,-854),(-668,-1073),(-781,-1282),(-1081,-1590)],
    [(-999,-319),(-670,-693),(-376,-864),(-120,-984),(95,-1031),(645,-973),(1130,-965)],
    [(-1674,-1383),(-932,-1488),(-446,-1453),(-222,-1412),(6,-1335)],
    [(469,107),(541,0),(537,-117),(580,-308),(1012,-662)],
    [(-187,599),(72,413),(283,325),(492,121),(666,45),(879,51),(1170,193),(1373,317)],
    [(-1701,1806),(-1170,1594),(-546,1632),(62,1450),(691,1337),(1222,1148)],
]
streets.extend(road(p,uniform(4.8,6.45)) for p in arteries)
for x,y,r in [(350,-60,13),(300,65,10),(537,-117,14),(-751,864,15),(-188,284,13),(-1114,440,18),(-46,-494,16)]:
    streets.append(Point(x,y).buffer(r,quad_segs=2))
buildable=district.difference(union_all(protected+streets))
hulls=[]
def divide(poly,level=0):
    if poly.area<208:return
    bounds=list(minimum_rotated_rectangle(poly).exterior.coords)
    size,angle=max((math.dist(a,b),math.atan2(b[1]-a[1],b[0]-a[0])) for a,b in zip(bounds,bounds[1:]))
    x,y=poly.centroid.coords[0]
    dense=math.hypot(x+265,y-120)<1240
    if level>20 or (size<uniform(56,86)*(1 if dense else 1.24) and poly.area<uniform(2380,3970)*(1 if dense else 1.45)):
        if poly.area>340 and not poly.buffer(-4.45).is_empty:
            hulls.append(orient_polygons(poly.simplify(.62,preserve_topology=True)))
        return
    angle+=math.radians(uniform(-9,9) if level%3 else uniform(-14,14))
    vx,vy=math.cos(angle),math.sin(angle)
    t=uniform(-.117,.117)*size
    x,y=x+vx*t,y+vy*t
    L=size*1.6
    width=uniform(5.1,7.8) if size>242 else uniform(3.7,5.2) if size>111 else uniform(2.95,4.31)
    cut=road([(x+vy*L,y-vx*L),(x-vy*L,y+vx*L)],width)
    for part in polygons(poly.difference(cut)):
        divide(part,level+1)

for piece in sorted(polygons(buildable),key=lambda p:p.area,reverse=True):divide(piece)
print('city blocks',len(hulls),flush=True)
rows=[]
plots=[]
yards=[]
area=built=0
def intervals(poly,a,b,depth):
    # Intersect parallel sections, trimming the row where another frontage already stands.
    length=math.dist(a,b)
    dx,dy=(b[0]-a[0])/length,(b[1]-a[1])/length
    def point(x,y):return a[0]+dx*x-dy*y,a[1]+dy*x+dx*y
    valid=LineString([(0,0),(length,0)])
    for y in (.036,depth*.49,depth):
        l=LineString([point(0,y),point(length,y)])
        hit=poly.intersection(l)
        pieces=[LineString([(l.project(Point(k.coords[0])),0),(l.project(Point(k.coords[-1])),0)]) for k in lines(hit)]
        if not pieces:return []
        valid=valid.intersection(union_all(pieces))
    return [(k.bounds[0],k.bounds[2],point) for k in lines(valid) if k.length>=6.5]
def build_block(poly):
    global built,area
    x,y=poly.centroid.coords[0]
    city=math.hypot(x+250,y-120)<1470
    walkway=uniform(1.15,1.71) if city else uniform(1.01,1.53)
    inside=poly.buffer(-walkway,join_style=2,mitre_limit=1.85)
    if inside.area<100:return
    pts=list(poly.exterior.coords)
    plots.append([round(walkway,2),[[round(x,2),round(y,2)] for x,y in pts[:-1]]])
    area+=poly.area
    style=choose([0,1,2] if city else [1,2,3])
    for contour in polygons(inside):
        corners=list(orient_polygons(contour).exterior.coords)
        available=contour
        edges=sorted(zip(corners,corners[1:]),key=lambda ab:math.dist(*ab),reverse=True)
        for a,b in edges:
            if math.dist(a,b)<6.55:continue
            angle=math.atan2(b[1]-a[1],b[0]-a[0])
            # Use full strips first, then fit shallow shops and short corner houses.
            for depth in [uniform(12.1,16.4),10.1,7.65]:
                ranges=intervals(available,a,b,depth)
                if ranges:break
            for lo,hi,point in ranges:
                n=max(1,round((hi-lo)/uniform(10.7,15.2)))
                inc=[uniform(.76,1.32) for _ in range(n)]
                widths=[(hi-lo)*d/sum(inc) for d in inc]
                start=lo
                last=None
                for step in widths:
                    w=step-uniform(.055,.255)
                    back=uniform(.05,1.79) if depth>10 else .05
                    front=uniform(.015,.29) if rng.random()<.9 else uniform(.31,.95)
                    d=depth-back-front
                    u=start+step*.5
                    start+=step
                    if w<5.66:continue
                    shape=Polygon([point(u+i*w*.5,q) for i,q in [(-1,front),(1,front),(1,depth-back),(-1,depth-back)]])
                    if not available.contains(shape):continue
                    pool=([1,3,10,11,12,14,15,17,18,19,20,21,23,24] if style==0 else
                          [0,1,3,10,11,12,14,15,16,18,19,20,21,23,24,25] if style==1 else
                          [0,2,3,12,13,14,15,16,17,18,19,21,22,23,24,25] if style==2 else
                          [0,2,12,13,14,16,17,19,21,22,23,25])
                    k=choose([j for j in pool if j!=last])
                    last=k
                    cx,cy=point(u,front+d/2)
                    rows.append([k,round(cx,3),round(cy,3),round(angle,6),round(w/12,4),round(d/14,4),round(uniform(.903,1.098),3)])
                    built+=w*d
                rect=Polygon([point(lo,0),point(hi,0),point(hi,depth+.045),point(lo,depth+.045)])
                available=available.difference(rect)
        # Isolated court trees are constrained to actual space inside the block.
        if available.area>110 and rng.random()<.64:
            core=available.buffer(-3.3,quad_segs=1)
            if not core.is_empty:
                pt=core.representative_point()
                yards.append([round(pt.x,2),round(pt.y,2)])
for poly in hulls:build_block(poly)
data={'schema':1,'lots':rows,'blocks':plots,'courts':yards,'axes':arteries}
(ROOT/'data/quarters.json').write_text(json.dumps(data,separators=(',',':')))
print(len(rows),'frontages',len(plots),'blocks',len(yards),'planted courts', round(100*built/area,2),'% of blocks roofed')
