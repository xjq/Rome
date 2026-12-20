"""Download unmodified, public-domain maps from Poly Haven. No build-time dependency."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
import json, hashlib, time

out = Path("public/maps")
out.mkdir(parents=True,exist_ok=True)
materials = dict(stone='white_sandstone_blocks_02', brick='medieval_red_brick', tile='clay_roof_tiles_02',
    marble='marble_01', ground='grass_ground', sand='aerial_sand', road='cobblestone_large_01',
    ruin='stone_brick_wall_001', plaster='plastered_wall_02', paving='stone_pavers', dirt='gravel_ground_01',
    block='large_sandstone_blocks_01', bark='bark_willow_02', leaf='leafy_grass',
    sky='kloofendal_48d_partly_cloudy_puresky')
def fetch(url):
    for i in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent':'Roma320-educational-3D/1.0'}),timeout=35) as req:
                return req.read()
        except Exception:
            if i==2: raise
            time.sleep(1)
def download(item):
    name,asset=item
    try:
        meta=json.loads(fetch('https://api.polyhaven.com/files/'+asset))
        files={'sky.hdr':meta['hdri']['4k']['hdr']} if name=='sky' else {
            name+'.jpg':meta['Diffuse']['1k']['jpg'],name+'_n.jpg':meta['nor_gl']['1k']['jpg']}
        for filename,info in files.items():
            f = out / filename
            if f.exists() and f.stat().st_size==info['size']:continue
            content=fetch(info['url'])
            assert hashlib.md5(content).hexdigest()==info['md5']
            f.write_bytes(content)
            print(filename,len(content),flush=True)
    except Exception as e: print(asset,repr(e),flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(5) as pool: list(pool.map(download,materials.items()))
    (out/'sources.json').write_text(json.dumps({k:'https://polyhaven.com/a/'+v for k,v in materials.items()},indent=2))
