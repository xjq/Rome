"""XY coordinates in metres about the centre of the frigidarium."""
import json, math, random
from pathlib import Path
DATA=Path(__file__).resolve().parents[2]/'data'
plan=json.loads((DATA/'thermae.json').read_text())
site=next(s for s in json.loads((DATA/'sites.json').read_text(encoding='utf8')) if s['id']=='baths')
c,s=math.cos(math.radians(site['yaw'])),math.sin(math.radians(site['yaw']))
ox,oy=round((site['lon']-12.49223)*82990,2),round((site['lat']-41.89021)*111080,2)
cx,cy,cz=plan['center']
CALDARIUM_OIL=(-6.96,-52.42)
def local(x,y):
    return ((x-ox)*c+(y-oy)*s-cx,(y-oy)*c-(x-ox)*s-cy)

def cut(x,y,z):
    u,v=local(x,y)
    z[(abs(u)<68)&(abs(v+14)<93)]=site['z']-9
    return z

def visitors(out):
    # The existing clothed citizens stand on the walks, away from the basins.
    rng=random.Random(216)
    receiving=(-5.52,-52.89,2)
    for x,y,n in [(-21,6,2),(-13,-5,2),(-8,5,3),(10,-5,3),(22,4,3),(26,-4,2),
        (3,12,2),(-4,26,3),(20,26,2),(-26.8,37,2),(27.4,47,2),(-34,42,2),(47,36,2),
        (41,43,2),(-44,39,3),(55,9,2),(-71,19,3),(68,2,3),(77,-7,2),(82,14,3),
        (-82,-17,2),(-62,-8,3),(61,-18,2),(1.176,-22.365,2),(-2.7,-30,2),receiving,(10,-59,2),
        (-12,-66,2),(34,-38,2),(-52,-32,2),(48,-16,2),(92,-180,3),(101,-185,2),
        (86,-159,2),(102,-159,3),(-64,-103,2),(64,-102,2),(-75,32,2),(68,33,2)]:
        theta=rng.random()*6.283
        for i in range(n):
            a=theta+math.tau*i/n
            u,v=cx+x+.833*math.cos(a),cy+y+.833*math.sin(a)
            k=rng.uniform(.912,1.059)
            lift=0 if y>-80 or y<-165 else -.279
            facing=a-math.pi/2
            if (x,y,n)==receiving and i==0:
                # The guest faces the proffered tray in the caldarium.
                tx,ty=CALDARIUM_OIL
                facing=math.atan2(tx-(u-cx),v-cy-ty)
            out.append([rng.randrange(6,10),ox+u*c-v*s,oy+u*s+v*c,site['z']+cz+lift,
                        math.radians(site['yaw'])+facing,k,k,k])
