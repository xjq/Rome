"""Print axes and centres from cached OSM map XML extracts for checking monument positions."""
import sys,xml.etree.ElementTree as ET
from math import atan2,degrees,hypot
for place in sys.argv[1:]:
    root=ET.parse('.cache/'+place+'.xml')
    pts={e.get('id'):(float(e.get('lon')),float(e.get('lat'))) for e in root.iter('node')}
    ways={e.get('id'):[pts[n.get('ref')] for n in e.findall('nd')] for e in root.iter('way')}
    for e in list(root.iter('relation'))+list(root.iter('way')):
        t={x.get('k'):x.get('v') for x in e.findall('tag')}
        name=t.get('name',t.get('name:en',''))
        if not name or not ('historic' in t or 'building' in t or 'ruins' in t or 'man_made' in t or 'tourism' in t): continue
        p=ways.get(e.get('id'),[]) if e.tag=='way' else [a for m in e.findall('member') if m.get('role')=='outer' for a in ways.get(m.get('ref'),[])]
        if len(p)<2: continue
        x,y=zip(*p)
        seg=max([((b[0]-a[0])*83000,(b[1]-a[1])*111090) for a,b in zip(p,p[1:])], key=lambda v:hypot(*v))
        print('%-40s %10.6f %10.6f %4.0fx%4.0f %4.0f'%(name[:39],(max(y)+min(y))/2,(max(x)+min(x))/2,(max(x)-min(x))*83000,(max(y)-min(y))*111090,degrees(atan2(seg[1],seg[0]))%180))
