"""CC0 sources for the amphitheatre. Uses exact upstream map bytes."""
from pathlib import Path
from zipfile import ZipFile
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import json,hashlib,time

dest=Path('public/maps/flavian')
cache=Path('.cache/refs')
cache.mkdir(exist_ok=True,parents=True)
dest.mkdir(exist_ok=True,parents=True)

def fetch(url,path=None):
    if path and path.exists():return path.read_bytes()
    for i in range(3):
        try:
            data=urlopen(Request(url,headers={'User-Agent':'Roma320 educational 3D viewer'}),timeout=50).read()
            if path:path.write_bytes(data)
            return data
        except OSError:
            if i==2:raise
            time.sleep(1)
def download(item):
    name,asset=item
    if asset.startswith('Travertine'):
        suffix='_4K-JPG'
        file=cache/(asset+'.zip')
        if not file.exists():fetch('https://ambientcg.com/get?file='+asset+suffix+'.zip',file)
        with ZipFile(file) as z:
            for key,tag in [('Color',''),('NormalGL','_n'),('Roughness','_r'),('Displacement','_h'),('AmbientOcclusion','_ao')]:
                (dest/(name+tag+'.jpg')).write_bytes(z.read(asset+suffix+'_'+key+'.jpg'))
    else:
        meta=json.loads(fetch('https://api.polyhaven.com/files/'+asset,cache/(asset+'.json')))
        for k,tag in [('Diffuse',''),('nor_gl','_n'),('Rough','_r')]:
            entry=meta[k]['2k']['jpg']
            contents=fetch(entry['url'])
            assert hashlib.md5(contents).hexdigest()==entry['md5']
            (dest/(name+tag+'.jpg')).write_bytes(contents)
    print('verified',asset,flush=True)
assets={'tivoli':'Travertine014','ivory':'Travertine001','aggregate':'rubble','timber':'oak_wood_planks','fired':'medieval_red_brick','porous':'chipped_concrete'}
with ThreadPoolExecutor(5) as pool:list(pool.map(download,assets.items()))
(dest/'sources.json').write_text(json.dumps({k:('https://ambientcg.com/view?id=' if v.startswith('Travertine') else 'https://polyhaven.com/a/')+v for k,v in assets.items()},indent=2))
