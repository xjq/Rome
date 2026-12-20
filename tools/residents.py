"""Build the visible, UV-mapped portions of eight clothed residents from MakeHuman CC0."""
from pathlib import Path
import json,sys,zipfile,subprocess,re
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.cache/urban-py'))
import numpy as np
from textures import fetch
cache=root/'.cache/mh'
dest=root/'data/residents'
baths='--baths' in sys.argv
maps=root/'public/maps/citizens'
for d in (cache,dest,maps):d.mkdir(parents=True,exist_ok=True)
upstream='https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/'
pack='https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip'
def obtain(name,url):
    p=cache/name
    if not p.exists():p.write_bytes(fetch(url))
    return p
assets=zipfile.ZipFile(obtain('cc0.zip',pack))
def obj(text,body=False):
    points=[];uv=[];faces=[];groups={}
    part=''
    for line in text.splitlines():
        if line.startswith('v '):points.append([float(x) for x in line.split()[1:4]])
        if line.startswith('vt '):uv.append([float(x) for x in line.split()[1:3]])
        if line.startswith('g '):part=line.split()[1]
        if line.startswith('f '):
            f=[[int(i)-1 for i in x.split('/')[:2]] for x in line.split()[1:]]
            if part=='body' or not body:faces.append(f)
            elif part.startswith('joint-'):groups.setdefault(part[6:],[]).extend(i[0] for i in f)
    f=np.asarray(faces)
    return np.array(points),f[:,:,0],np.array(uv)[f[:,:,1]],groups
base,faces,uv,groups=obj(obtain('base.obj',upstream+'3dobjs/base.obj').read_text(),True)
def morph(name):
    path=obtain('male.target' if name=='caucasian-male-young' else name+'.target',upstream+'targets/macrodetails/'+name+'.target')
    a=np.loadtxt(path);dv=np.zeros_like(base);dv[a[:,0].astype(int)]=a[:,1:]
    return dv

def accessory(key,human):
    path=key+'/'+key.split('/')[-1]
    raw=assets.read(path+'.mhclo').decode()
    _,f,t,_=obj(assets.read(path+'.obj').decode())
    rows=np.array([list(map(float,line.split())) for line in raw.split('verts 0')[-1].splitlines()
                   if len(line.split())==9 and line.split()[0].isdigit()])
    scale=np.ones(3)
    for axis,start,end,length in re.findall(r'([xyz])_scale (\d+) (\d+) ([\d.]+)',raw):
        j='xyz'.index(axis)
        scale[j]=abs(human[int(start),j]-human[int(end),j])/float(length)
    v=(human[rows[:,:3].astype(int)]*rows[:,3:6,None]).sum(1)+rows[:,6:9]*scale
    return v,f,t

def unit(v):return v/np.linalg.norm(v)
def turn(frm,to):
    a,b=unit(frm),unit(to)
    x,y,z=np.cross(a,b)
    skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+skew+skew@skew/(1+np.dot(a,b))
def ease(a):return np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
def store(name,v,f,t,mask):
    unique,order=np.unique(f[mask].ravel(),return_inverse=True)
    result[name+'_v']=v[unique].astype('f')
    result[name+'_q']=order.reshape((-1,4)).astype('i')
    result[name+'_uv']=t[mask].astype('f')

# Only skin outside the tunic is included. Joint helpers provide actual pivots.
people=[('caucasian','male',.36,'short02'),('caucasian','female',.09,'braid01'),
        ('african','male',.03,'afro01'),('caucasian','male',.82,'short03'),
        ('caucasian','male',.08,'short04'),('caucasian','female',.54,'bob02'),
        ('african','female',.04,'braid01'),('caucasian','male',.48,'short02')]
# Yaw, stride, elbow and forearm vectors, local right then left.
poses=[
 (.17,.09, ((.05,.061,-.25),(.032,-.17,-.215)),((.042,-.04,-.257),(-.073,-.249,-.051))),
 (-.27,-.04, ((.055,0,-.25),(-.045,-.228,-.131)),((.039,.016,-.25),(.038,-.108,-.26))),
 (.22,-.115, ((.075,-.105,-.255),(-.019,-.235,.093)),((.08,.062,-.25),(.04,-.125,-.242))),
 (-.38,.038, ((.062,.006,-.24),(.016,-.097,-.257)),((.047,-.04,-.25),(-.154,-.176,-.14))),
 (-.06,.127, ((.05,.088,-.25),(.034,-.08,-.255)),((.072,-.075,-.25),(.026,-.21,-.185))),
 (.21,.03, ((.057,-.051,-.25),(-.07,-.209,-.086)),((.069,-.035,-.25),(-.045,-.19,-.151))),
 (-.2,-.07, ((.064,.027,-.25),(.015,-.153,-.22)),((.043,-.06,-.25),(-.122,-.211,.054))),
 (.07,.04, ((.06,-.044,-.25),(.02,-.24,-.117)),((.05,-.064,-.25),(-.012,-.267,-.02)))]
textures={'eyes':'eyes/materials/brown_eye.png','brows':'eyebrows/eyebrow001/eyebrow001.png'}
for i,(region,gender,age,hair) in enumerate(people):
    result={}
    female=gender=='female'
    if baths and not female:continue
    young=morph(region+'-'+gender+'-young')
    adult=base+young
    if region=='caucasian':adult+=age*(morph(region+'-'+gender+'-old')-young)
    # Normalize to one base height. Instance scale is applied later.
    bottom=adult[faces,1].min()
    factor=1.74/(adult[faces,1].max()-bottom)
    def space(v):return (v[:,[0,2,1]]-[0,0,bottom])*[factor,-factor,factor]
    body=space(adult)
    yaw,stride,*arms=poses[i]
    def joint(id):return body[groups[id]].mean(0)
    pivot=joint('neck')
    def head(v):
        delta=v-pivot
        c,s=np.cos(yaw),np.sin(yaw)
        turned=delta@np.array([[c,s,0],[-s,c,0],[0,0,1]])+pivot
        return v+(turned-v)*ease((v[:,2:]-1.438)/.078)
    v=head(body)
    # Taper the hidden edges at the neckline, under the sleeves and inside the skirt.
    collar=(body[:,2]>1.33)&(body[:,2]<1.498)&(abs(body[:,0])<.19)
    v[collar,:2]*=1-.35*ease((1.491-v[collar,2:])/.06)
    pos=body[faces].mean(1)
    x,y,h=pos.T
    headmask=(h>1.397)&(abs(x)<.134)
    armmask=(abs(x)>.247)&(h>.878)&(h<1.357)
    legs=h<(.385 if female else .682)
    if baths:
        # Short, sleeveless tunics need continuous shoulders and knees. Keep the
        # arm in its source pose so each station can reach its own props later.
        v=head(body)
        headmask=h>1.263
        legs=h<.78
        ax,_,az=body.T
        arm_weight=ease((abs(ax)-.138-.22*np.maximum(0,1.36-az))/.065)
        arm_weight*=ease((az-.8)/.066)
        # Keep the hidden edge tucked under the gathered neckline.
        tuck=ease((1.348-az)/.08)*(1-arm_weight)*(az>1.16)
        v[:,:2]*=1-.315*tuck[:,None]
    for side,limb,(upper,lower) in zip((-1,1),('r-','l-'),arms):
        shoulder,elbow,hand=map(lambda k:joint(limb+k),['shoulder','elbow','hand'])
        top=np.array([side*(.155 if female else .169),-.02,1.399])
        up=np.array(upper)*[side,1,1]
        fore=np.array(lower)*[side,1,1]
        if baths:
            top,up,fore=shoulder,elbow-shoulder,hand-elbow
        down=top+unit(up)*np.linalg.norm(shoulder-elbow)
        wrist=down+unit(fore)*np.linalg.norm(hand-elbow)
        r1=turn(elbow-shoulder,up)
        r2=turn(hand-elbow,fore)
        limbpts=np.unique(faces[armmask&(x*side>0)])
        t=body[limbpts]-elbow
        weight=ease((t@unit(unit(elbow-shoulder)+unit(hand-elbow))+.055)/.106)[:,None]
        v[limbpts]=down+(t@r1.T)*(1-weight)+(t@r2.T)*weight
        palm=ease(((body[limbpts]-hand)@unit(hand-elbow)+.018)/.048)[:,None]
        v[limbpts]-=(v[limbpts]-wrist)*palm*.15
        # Relax the extended fingers into the palm, with the bend concentrated at the knuckles.
        hand_vec=unit(fore)
        bend=unit(np.cross(np.cross(hand_vec,[-side,.14,-.4]),hand_vec))
        along=(v[limbpts]-wrist)@hand_vec
        curl=np.clip((along-.062)/.073,0,1)[:,None]**2
        v[limbpts]+=curl*(bend*.041-hand_vec*.015)
        result[limb+'arm']=np.array([top,down,wrist])
        ankle=joint(limb+'ankle')
        foot=np.unique(faces[legs&(x*side>0)])
        offset=np.array([side*(.114 if female else .132)-ankle[0],side*stride,.015])
        v[foot]=body[foot]+offset
        if baths:
            v[foot,:2]-=offset[:2]*ease((body[foot,2:]-.103)/.68)*.62
            v[foot,:2]*=1-.18*ease((body[foot,2:]-.597)/.172)
        else:
            v[foot,:2]*=1-.31*ease((v[foot,2:]-(.135 if female else .49))/.149)
        result[limb+'foot']=ankle+offset
    store('body',v,faces,uv,headmask|armmask|legs)
    if baths:
        ids=np.unique(faces[headmask|armmask|legs])
        result['shoulder_weight']=(np.sign(ax)*arm_weight)[ids].astype('f')
        np.savez_compressed(dest/f'baths-{i}.npz',**result)
        continue
    for name,key in [('eyes','eyes/high-poly'),('brows','eyebrows/eyebrow001'),('hair','hair/'+hair)]:
        av,f,t=accessory(key,adult)
        # Exclude the transparent corneal shell, which shares an opaque glTF material with the iris.
        mask=~((t[:,:,0].mean(1)>.8)&(t[:,:,1].mean(1)<.2)) if name=='eyes' else np.ones(len(f),dtype=bool)
        store(name,head(space(av)),f,t,mask)
    skin=('old' if age>.68 else 'middleage' if age>.33 else 'young')+'_'+region+'_'+gender
    textures[skin]=next(n for n in assets.namelist() if n.startswith('skins/'+skin+'/') and n.endswith('.png'))
    textures[hair]=next(n for n in assets.namelist() if n.startswith('hair/'+hair+'/') and n.endswith('.png') and 'normal' not in n)
    np.savez_compressed(dest/(str(i)+'.npz'),**result)
    people[i]=dict(skin=skin,hair=hair,female=female)
    print(i,skin,hair,len(result['body_q']),flush=True)
if baths:sys.exit(0)
(dest/'index.json').write_text(json.dumps(people,indent=2))
for key,path in textures.items():
    alpha=key=='brows' or path.startswith('hair/')
    ext='png' if alpha else 'jpg'
    width='1024' if alpha else '2048'
    if key in ('brows','eyes'):width='512'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','pipe:0','-vf','scale='+width+':-1:flags=lanczos',
                    '-frames:v','1','-q:v','2',str(maps/(key+'.'+ext))],input=assets.read(path),check=True)
(maps/'sources.json').write_text(json.dumps(dict(license='CC0-1.0',pack=pack,mesh=upstream+'3dobjs/base.obj',files=textures),indent=2))
