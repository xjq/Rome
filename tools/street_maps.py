"""Retrieve the CC0 map set used for new streets. All assets referenced locally."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json
from textures import fetch,out
sources={'basalt':'cobblestone_floor_08','vicus':'cobblestone_floor_07','clay':'clay_roof_tiles_03','sienna':'rough_plaster_brick_02','calcite':'worn_plaster_wall'}
sources.update({
    'linen_weave':'rough_linen','milk':'white_plaster_02',
    'tufa':'clay_plaster','oxide':'red_plaster_weathered',
    'umber_tile':'clay_roof_tiles','wash':'worn_cracked_plaster',
    'old_oak':'brown_planks_08'
})
def get(pair):
    key,asset=pair
    files=json.loads(fetch('https://api.polyhaven.com/files/'+asset))
    for channel,suffix in [('Diffuse',''),('nor_gl','_n')]:
        info=files[channel]['2k']['jpg']
        dest=out/(key+suffix+'.jpg')
        if dest.exists() and hashlib.md5(dest.read_bytes()).hexdigest()==info['md5']:continue
        data=fetch(info['url'])
        assert hashlib.md5(data).hexdigest()==info['md5']
        dest.write_bytes(data)
        print(dest,flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(5) as pool:list(pool.map(get,sources.items()))
    (out/'street-sources.json').write_text(json.dumps({k:'https://polyhaven.com/a/'+v for k,v in sources.items()},indent=2))
