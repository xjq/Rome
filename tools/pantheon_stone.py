"""Synthesize periodic stone pigment and tangent-normal fields for the Pantheon.
Run once with NumPy and Pillow. No source photographs are embedded in the maps.
"""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.cache/urban-py'))
import numpy as np
from PIL import Image
out=root/'public/maps/pantheon'
out.mkdir(exist_ok=True)
size=1536
Y,X=np.mgrid[:size,:size].astype('f')/size
rng=np.random.default_rng(126)
def noise(n,u=X,v=Y):
    a=rng.normal(size=(n,n)).astype('f')
    x,y=u*n,v*n
    i,j=np.floor(x).astype('i'),np.floor(y).astype('i')
    s,t=x-i,y-j
    s*=s*(3-2*s)
    t*=t*(3-2*t)
    i,j=i%n,j%n
    l,h=(i+1)%n,(j+1)%n
    return ((a[j,i]*(1-s)+a[j,l]*s)*(1-t)+(a[h,i]*(1-s)+a[h,l]*s)*t).astype('f')
def layers(n,persistence=.5,steps=6):
    return sum(noise(n*2**j)*persistence**j for j in range(steps))
def mix(a,b,t):
    w=np.clip(t,0,1)[:,:,None]
    return (1-w)*a+w*b
def save(name,rgb,h):
    p,q=[(np.roll(h,1,j)-np.roll(h,-1,j))*.5 for j in [1,0]]
    n=np.stack([p,-q,np.ones_like(h)],2)
    n=127.5+127.5*n/np.linalg.norm(n,axis=2)[:,:,None]
    for suffix,data in [('',rgb),('_n',n)]:
        Image.fromarray(np.clip(data,0,255).astype('uint8')).save(out/(name+suffix+'.jpg'),quality=91)
    print(name,flush=True)
def breccia(key,base,cracks,calcite):
    u=X+layers(4,.49,8)*.039
    v=Y+layers(5,.53,8)*.043
    raw=noise(4,u,v)+.4*noise(11,u,v)+.14*noise(23,u,v)
    grain=layers(83,.78,5)
    edge=abs(raw+.019*grain)
    clouds=layers(4,.65,8)
    rgb=mix(base,cracks,.257-.184*raw+.188*clouds)
    rgb=mix(rgb,base,.52+.34*noise(6,u,v))
    rgb=mix(rgb,cracks,.674*np.exp(-edge*22)+.225*np.exp(-abs(raw-.39)*31))
    rgb=mix(rgb,calcite,.72*np.exp(-abs(raw+.23)*44)+.69*np.exp(-abs(noise(7,u,v))*93))
    save(key,rgb+(grain*3.5+clouds*6)[:,:,None],grain*.022-.12*np.exp(-edge*34))
def speckle(key,base,feldspar,mica,n):
    grain=layers(n,.674,3)
    rgb=mix(base,feldspar,(grain-.36)*1.36)
    rgb=mix(rgb,mica,(noise(n+29)-.39)*1.7)
    flecks=layers(96,.57,4)
    save(key,rgb+(grain*7+flecks*5+layers(7,.56)*10)[:,:,None],grain*.078+flecks*.059)
if __name__=='__main__':
    breccia('phrygia',[226,215,197],[106,79,91],[255,249,236])
    breccia('numidia',[235,183,124],[144,77,38],[255,241,197])
    breccia('verde',[68,87,73],[20,26,29],[192,202,160])
    speckle('porphyry',[114,43,41],[237,189,152],[87,30,40],440)
    speckle('granite',[148,139,128],[211,199,189],[66,61,59],401)
