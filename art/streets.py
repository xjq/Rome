"""Terrain-conforming block edges and paving for Rome, in the same XY frame as houses."""
from geometry import *
from pathlib import Path
import json
from collections import defaultdict
DATA=Path(__file__).resolve().parents[1]/'data'
QUARTERS=json.loads((DATA/'quarters.json').read_text())
STYLE.update({
    'via':('basalt',(.421,.427,.417),3.41,.88,0),
    'vicus':('vicus',(.746,.701,.622),3.23,.831,0),
    'gutter':('vicus',(.331,.304,.261),2.57,.86,0),
    'crepido':('block',(.856,.768,.621),2.67,.915,0),
    'walk':('paving',(.878,.794,.645),3.2,.884,0),
    'drain':(None,(.082,.062,.048),1,.78,.27)
})

def surface_z(grid,x,y):
    """Match the SW-NE triangle split of the rendered terrain, even on steep lanes."""
    x=max(0,min(511.999,x/16+256))
    y=max(0,min(511.999,y/16+256))
    i,j=int(x),int(y)
    u,v=x-i,y-j
    a=grid[j][i]
    return a+max(0,u-v)*(grid[j][i+1]-a)+max(0,v-u)*(grid[j+1][i]-a)+min(u,v)*(grid[j+1][i+1]-a)

def breaks(x,y,u,v,spacing):
    # Record kinks where the grade changes in the terrain mesh.
    steps=ceil(hypot(x-u,y-v)/spacing)
    t=set(i/steps for i in range(steps+1))
    for a,b in [(x,u),(y,v),(x-y,u-v)]:
        if abs(b-a)<.01:continue
        for k in range(ceil(min(a,b)/16),ceil(max(a,b)/16)):
            t.add((k*16-a)/(b-a))
    prev=-1
    for s in sorted(t):
        if s-prev<.002 or (s>.998 and s<1):continue
        yield s
        prev=s

def strip(g,m,profile,rows):
    points=[row[i] for row in rows for i in profile]
    w=len(profile)
    g.surface(m,points,[(k+i,k+i+w,k+i+w+1,k+i+1) for k in range(0,len(points)-w,w) for i in range(w-1)])

def edge(g,grid,walk,pts):
    # A dark runnel, chamfered kerbstone, raised pavement and a short return at each junction.
    normals=[]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=max(.001,hypot(dx,dy))
        normals.append((-dy/length,dx/length))
    joins=[]
    for i,(px,py) in enumerate(normals):
        qx,qy=normals[i-1]
        dot=max(.81,1+px*qx+py*qy)
        joins.append(((px+qx)/dot,(py+qy)/dot))
    for i,((x,y),(u,v)) in enumerate(zip(pts,pts[1:]+pts[:1])):
        l=hypot(u-x,v-y)
        if l<.3:continue
        nx,ny=normals[i]
        ox,oy=joins[i]
        ex,ey=joins[(i+1)%len(pts)]
        fine=hypot(x,y)<440
        rows=[]
        for t in breaks(x,y,u,v,2.25 if fine else 7.1):
            a,b=x+(u-x)*t,y+(v-y)*t
            dx,dy=ox+(ex-ox)*t,oy+(ey-oy)*t
            def p(w,z):
                s,r=a+w*dx,b+w*dy
                return s,r,surface_z(grid,s,r)+z
            # Bed the outer edge below the carriageway. The previous thin sheet
            # left a daylight gap and cast a hard black stripe on the cobbles.
            rows.append([p(-.31,.035),p(.013,.051),p(.013,-.071),p(.013,.195),p(.055,.239),p(.286,.228),p(.31,.192),p(walk+.713,.21),p(walk+.713,-.093),
                         p(-.384,-.044),p(-.347,.017),p(-.125,.022)])
        strip(g,'gutter',[9,10,0,11,1],rows)
        strip(g,'crepido',[2,3,4,5,6],rows)
        strip(g,'walk',[6,7,8],rows)
        if fine:
            a=atan2(v-y,u-x)
            for k in range(1,round(l/1.37)):
                t=k/round(l/1.37)
                cx,cy=x+(u-x)*t,y+(v-y)*t
                z=surface_z(grid,cx,cy)
                with g.at(cx,cy,z,a):
                    h=.233+surface_z(grid,cx+.29*nx,cy+.29*ny)-z
                    g.surface('basement',[(s,v,h0) for v,h0 in [(.006,.019),(.006,.203),(.055,.245),(.29,h)] for s in [-.012,.012]],
                              [(i,i+1,i+3,i+2) for i in (0,2,4)])
            if l>23:
                cx,cy=x+(u-x)*.61-.16*nx,y+(v-y)*.61-.16*ny
                with g.at(cx,cy,surface_z(grid,cx,cy),a):
                    g.box('drain',0,0,.048,.74,.255,.054)
                    for j in range(-4,5):
                        v=j*.081
                        g.quad('lead',(v-.013,-.13,.105),(v+.013,-.13,.105),(v+.013,.13,.105),(v-.013,.13,.105))

def roads(g,grid,plan):
    """Carriageways share the ground between blocks. Broad radial routes get a distinct paving."""
    for index,path in enumerate(plan['roads']):
        width=3.74 if index in (1,2,4,5,7,10) else 2.89
        for (x,y),(u,v) in zip(path,path[1:]):
            l=hypot(x-u,y-v)
            nx,ny=(y-v)/l,(u-x)/l
            n=ceil(l/2.9)
            rows=[]
            for i in range(n+1):
                t=(i-.03)/n if not i else (i+.03)/n if i==n else i/n
                a,b=x+(u-x)*t,y+(v-y)*t
                if hypot(a,b)<111:
                    if len(rows)>1:strip(g,'via',range(7),rows)
                    rows=[]
                    continue
                row=[]
                for j in range(-3,4):
                    s,r=a+nx*width*j/3,b+ny*width*j/3
                    row.append((s,r,surface_z(grid,s,r)+.072-.009*abs(j)+.00038*index))
                rows.append(row)
            if len(rows)>1:strip(g,'via',range(7),rows)

def walkways(grid,export,out):
    # Separate GLBs keep city-scale kerbs from making every street-level camera load the full map.
    size=576
    buckets=defaultdict(list)
    for width,pts in QUARTERS['blocks']:
        x,y=pts[0]
        buckets[round(x/size),round(y/size)].append((width,pts))
    manifest=[]
    for (i,j),blocks in sorted(buckets.items(),key=lambda kv:hypot(*kv[0])):
        g=Builder()
        for width,pts in blocks:edge(g,grid,width,pts)
        key=f'pavement_{i}_{j}'
        export(g,key)
        manifest.append([key,i*size,j*size,size])
    (out/'pavements.json').write_text(json.dumps(manifest,separators=(',',':')))
