"""Low arched cover tiles. Pitch coordinates follow the actual fall of each roof plane."""
from geometry import *
STYLE.update({
    'cap_fired':('oxide',(1.015,.772,.612),2.14,.874,0),
    'cap_sun':('oxide',(1.238,1.039,.839),2.41,.92,0),
    'cap_smoke':('oxide',(.691,.554,.413),2.283,.89,0),
    'cap_dust':('oxide',(.951,.931,.799),1.839,.93,0)
})
def run(g,a,b,across,rise,m,w,n=4):
    row=[]
    for k,c in enumerate((a,b)):
        for j in range(n+1):
            t=j*pi/n
            r=w*(1-.055*k)
            row.append((c[0]+r*across[0]*cos(t),c[1]+r*across[1]*cos(t),c[2]+rise*sin(t)))
    g.surface(m,row,[(i,i+1,i+n+2,i+n+1) for i in range(n)])

def pantiles(g,x0,x1,y0,y1,z,h,hip,seed):
    rng=random.Random(seed)
    mid=(y0+y1)/2
    count=round((x1-x0)/.292)
    for y in (y0,y1):
        for j in range(count):
            x=x0+(j+.5)*(x1-x0)/count
            end=min(1,(x-x0)/hip,(x1-x)/hip) if hip else 1
            slope=mid-y
            runs=ceil(abs(slope)*end/1.44)
            for k in range(runs):
                t=(k/runs-.008)*end
                t2=(k+1)/runs*end
                mat=rng.choice(['cap_fired','cap_fired','cap_dust','cap_smoke','cap_sun'])
                run(g,(x,y+slope*t,z+h*t-.012),(x,y+slope*t2,z+h*t2-.009),(1,0),.066,mat,.061,3)
            g.box('chestnut',x,y+.25*(1 if y==y0 else -1),z-.217,.118,.456,.142)
    L=x1-x0-hip*2
    n=max(1,round(L/.426))
    for j in range(n):
        x=x0+hip+L*j/n
        run(g,(x,mid,z+h+.049),(x+L/n+.011,mid,z+h+.044),(0,1),.132,rng.choice(['cap_fired','cap_smoke','cap_sun']),.164,7)
