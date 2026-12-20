"""A separate OSM-derived layer of ruin traces. Only planar paths are mapped."""
from pathlib import Path
import json,math
from geometry import Builder
from housing import HOUSES
from roman_forum.plan import local
from thermae.plan import local as bath_axes

def traces(out,grid,sample,export,lots):
    data=json.loads((out.parent/'survey.geojson').read_text(encoding='utf8'))
    cells=set()
    for zone in ['rome','ostia','villa']:
        g=Builder(True)
        # Use terrain height under each corner. For the two satellite sites the datum is level.
        for feature in data['features']:
            p=feature['properties']
            if p['region']!=zone:continue
            line=feature['geometry']['coordinates']
            path=[]
            for lon,lat in line:
                x,y=(lon-12.49223)*82990,(lat-41.89021)*111080
                if zone=='rome':z=float(sample(grid,x,y))
                else:z=82 if zone=='villa' else 5
                path.append((x,y,z))
                for a in range(-1,2):
                    for b in range(-1,2):cells.add((int(x//15)+a,int(y//15)+b))
            try:h=float(p.get('height',''))
            except ValueError:h=.38+(p['way']%23)*(.082 if zone=='ostia' else .037)
            h=min(max(.15,h),4.5)
            mat='aged' if p['way']%4==1 else 'brick'
            for (x,y,z),(a,b,c) in zip(path,path[1:]):
                if math.hypot(a-x,b-y)<.055:continue
                if zone=='rome' and math.hypot(x,y)<100:continue
                if zone=='rome':
                    u,v=local((x+a)*.5,(y+b)*.5)
                    # Monument meshes replace the low extrusions along the excavated street.
                    if -121<u<209 and -79<v<76:continue
                    tx,ty=bath_axes((x+a)*.5,(y+b)*.5)
                    if abs(tx)<114 and -88<ty<60:continue
                g.beam(mat,(x,y,z-.36),(a,b,c-.36),.46,h+.36)
        export(g,'survey-'+zone)
    excluded={i for i,(k,x,y,*_) in enumerate(lots) if k in HOUSES and ((int(x//15),int(y//15)) in cells or x< -10000)}
    (out/'excluded.json').write_text(json.dumps(sorted(excluded)))
    return excluded
