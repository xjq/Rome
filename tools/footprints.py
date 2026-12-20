"""Extract attributed archaeological outlines from local OSM XML, without contributor metadata."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json
from math import hypot

regions=('forum','west','circus','baths','ostia','villa')
def extract(paths):
    ways={}
    for name in paths:
        root=ET.parse('.cache/'+name+'.xml')
        pts={e.get('id'):[float(e.get('lon')),float(e.get('lat'))] for e in root.iter('node')}
        for e in root.iter('way'):
            tags={t.get('k'):t.get('v') for t in e.findall('tag')}
            if not (tags.get('building')=='ruins' or tags.get('historic')=='ruins' or tags.get('ruins') in ('yes','column','building','crepidoma')):continue
            if tags.get('barrier') in ('fence','hedge') or tags.get('tourism')=='hotel':continue
            path=[pts[n.get('ref')] for n in e.findall('nd')]
            x,y=zip(*path)
            dx=(max(x)-min(x))*82990
            dy=(max(y)-min(y))*111080
            if not .42<hypot(dx,dy)<155:continue
            props={'region':name if name in ('villa','ostia') else 'rome','way':int(e.get('id'))}
            for key in ('height','name','ruins','building','historic'):
                if key in tags:props[key]=tags[key]
            ways[props['way']]={'type':'Feature','properties':props,'geometry':{'type':'LineString','coordinates':path}}
    return {'type':'FeatureCollection','attribution':'© OpenStreetMap contributors (ODbL 1.0) https://www.openstreetmap.org/copyright',
        'features':list(ways.values())}

if __name__=='__main__':
    data=extract(regions)
    for region in ['rome','ostia','villa']:
        print(region,sum(f['properties']['region']==region for f in data['features']))
    Path('public/survey.geojson').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
