"""Resample Mapzen Terrarium at ~32 m around the city, heights in metres."""
from PIL import Image
from math import pi,log,tan,cos,radians,asinh
import json,io,urllib.request as u
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
Path('.cache').mkdir(exist_ok=True)

def tile(pair):
    x,y=pair
    f=Path('.cache')/f'{x}-{y}.png'
    if not f.exists():
        url=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/{x}/{y}.png'
        f.write_bytes(u.urlopen(url,timeout=25).read())
    return pair,Image.open(f).convert('RGB')
with ThreadPoolExecutor(5) as pool:
    tiles=dict(pool.map(tile,[(x,y) for x in range(4379,4382) for y in range(3043,3046)]))
def height(x,y):
    lat,lon=41.89021+y/111080,12.49223+x/82990
    tx=(lon+180)*8192/360
    ty=4096*(1-asinh(tan(radians(lat)))/pi)
    r,g,b=tiles[int(tx),int(ty)].getpixel((int(tx*256)%256,int(ty*256)%256))
    return round(r*256+g-32768+b/256)
grid=[[height(x*32,y*32) for x in range(-128,129)] for y in range(-128,129)]
print(grid[128][128],min(map(min,grid)),max(map(max,grid)))
Path('data/terrain.json').write_text(json.dumps(grid,separators=(',',':')))
