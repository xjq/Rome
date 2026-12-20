"""Sectorized seating, real aisle openings, inclined vaults and lost-seat scars."""
from .kit import *

def baywall(g,material,storeys=2,rough=False):
    for k in range(storeys):
        z=[0,10.6,21.94][k]
        h=[10.6,11.34,10.67][k]
        r=1.96
        spring=4.76 if k==0 else 4.41
        if rough and k==storeys-1:
            h-=g.rng.uniform(.36,3.3)
        for sign in [-1,1]:
            g.box(material,sign*2.58,0,z,1.28,1.68,h)
            g.block('f_lapis' if material=='f_lapis' else 'f_crema',sign*2.58,0,z+spring-.29,1.49,1.87,.314)
            if rough:
                for i in range(6):
                    g.block(g.tint(),sign*2.58,-.829,z+i*.7,1.256,.21,.694,hole=i%2==0)
        g.arch_shell(material,0,0,z+spring,r,1.675,h-spring,14)
        g.radial_arch('f_umbria' if material=='f_bond' else None,0,0,z+spring,r,1.783,.365,14)
        if not (rough and k==storeys-1):
            g.box('f_crema',0,0,z+h-.389,6.53,1.986,.375)
        else:
            for j in range(16):
                g.ellipsoid('f_core',g.rng.uniform(-3,3),g.rng.uniform(-.6,.6),z+h,.501,.351,.435,6,.34)

def vault(g,j):
    # Semi-cylindrical concrete roof between the two main rings.
    for k in range(2):
        z=[0,10.6][k]
        ceiling=[10.6,11.34][k]
        with g.at(0,0,z,pi/2):
            g.arch_shell('f_vault',0,0,ceiling-3.94,3.27,6.98,3.925,24)
            if not j:
                g.radial_arch('f_tufa',0,0,ceiling-3.94,3.18,.53,.31,16)
            # broad floor slabs
            for m in range(4):
                g.block('f_tufa',0,(m-1.5)*1.637,ceiling-.252,6.58,1.64,.258,.017)

def inclined(g,i,r,q,z,v,whole):
    """Inclined barrel over one radial cell. Short broken vaults expose their brick lining."""
    a,b=theta(i-.5),theta(i+.5)
    end=1 if whole else g.rng.uniform(.4,.88)
    n=14
    for k in range(n):
        pts=[]
        h=g.rng.uniform(-.19,.21) if g.ruin and not whole else 0
        for u in (k/n,(k+1)/n):
            t=a+(b-a)*u
            for f in (0,end):
                R=r+f*(q-r)
                rise=z+(v-z)*f
                slope=rise+.018+(h if f else 0)
                thickness=.521+1.34*(1-sqrt(max(0,1-(u*2-1)**2)))
                pts.extend([at_radius(R,t,slope),at_radius(R,t,slope-thickness)])
        g.surface('f_core' if g.ruin else 'f_tufa',pts,[(0,2,6,4),(2,3,7,6),(1,5,7,3),(0,4,5,1),(0,1,3,2),(4,6,7,5)])
        # Individual header bricks on the exposed lip of the vault.
        if g.ruin:
            for j in range(3):
                f=(1-j*.029)*end
                R=r+(q-r)*f
                pos=z+(v-z)*f-thickness+.028
                g.band('f_umbria' if k%4==0 else 'f_bond',0,0,pos,R+.083,.233,.353,1,R-16+.083,
                       a+(b-a)*k/n+.0002,a+(b-a)*(k+1)/n-.0002)

def ribs(g):
    for i in range(80):
        # Third wall behind the two open ambulatories.
        x,y,a,w=bay(76.74,i)
        with g.at(x,y,.6,a):
            count=3
            if g.ruin and not 2<=i<=36:count=2 if i in (42,43,50,51,52,53,55,56,67,68,69,77) else 3
            g.place('Inner%d.%d'%(count,i%3 if g.ruin else 0),
                  lambda u:baywall(u,'f_bond',count,g.ruin and not 2<=i<=36),sx=w/6.38)
            if g.ruin and 2<=i<=36:
                g.box('f_bond',0,0,32.24,w+.18,1.84,1.05)
                for s in [-1,1]:g.box('f_bond',s*(w+1.52)/4,0,33.28,(w-1.49)*.5+.079,1.725,4.21)
                if i%7:g.box('f_bond',0,0,37.49,w+.15,1.72,1.95+.56*sin(i))
        if not g.ruin or 3<=i<=36:
            x,y,a,w=bay(84.62,i)
            g.place('Ambulatory%d'%(i%2),lambda u:baywall(u,'f_lapis',3),x,y,.6,a,w/6.38)
            x,y,a,w=bay(88.36,i)
            g.place('Vault%d'%(i%2),lambda u:vault(u,i%2),x,y,.6,a,w/6.38)
            x,y,a,w=bay(80.7,i)
            g.place('Vault%d'%((i+1)%2),lambda u:vault(u,(i+1)%2),x,y,.6,a,w/6.38)
            # Vault under uppermost gallery.
            with g.at(x,y,22.54,a):
                g.box('f_vault',0,-4.3,9.96,w+.6,16.06,.97)
        if not g.ruin:
            x,y,a,w=bay(82.47,i)
            with g.at(x,y,.6,a):
                g.box('f_lapis',0,-.15,31.6,w+.2,2.13,3.35)
                g.place('Portico',lambda u:u.column(0,0,0,8.7,.482,'f_seat',1,1),-w*.5,0,34.95)
                g.box('f_alba',0,0,43.65,w+.2,1.73,1.19)
                g.box('f_board',0,-5,44.7,w+.77,11.6,.26)
                for s in [-1,1]:
                    g.box('f_oak',s*w*.28,-5,44.34,.214,11.4,.384)
                g.box('tile',0,-5,44.99,w+.78,11.77,.395)
    # Secondary rings and sloping masonry support the seat blocks. They remain visible in ruins.
    for j,(r,h) in enumerate([(51.75,9.62),(64.12,17.55)]):
        for i in range(80):
            x,y,a,w=bay(r,i)
            with g.at(x,y,.59,a):
                ratio=.98
                if g.ruin and (j==0 and i%17<4 or j and 43<=i<=64):
                    ratio=.46 if j==0 else .65
                H=h*ratio
                span=w*.654
                g.box('f_bond',w/2,0,0,w-span+.12,1.36,H)
                spring=H-1.06-span/2
                g.arch_shell('f_bond' if j else 'f_tufa',0,0,spring,span/2,1.365,H-spring,10)
                if g.ruin:
                    g.box('f_core',0,0,H-.166,w+.141,1.38,.25)
                    if ratio>.85:g.radial_arch('f_umbria',0,0,spring,span/2,1.49,.301,10)
    for i in range(80):
        t=theta(i+.5)
        for j,(r,q,z,v) in enumerate([(42,50.99,4.03,8.97),(53.74,63.34,10.18,17.21),(66.41,75.51,18,26.37)]):
            if i%20 in [0,19] and j==0:continue
            if g.ruin and (i+3*j)%23 in [5,6,7,8] and not (j==0 and 3<=i<=21):continue
            if g.ruin:
                z*=g.rng.uniform(.58,1)
                v*=g.rng.uniform(.78,1.06)
                if j==0 and 3<=i<=21:z,v=3.87,8.61
            x1,y1=xy(r,t)
            x2,y2=xy(q,t)
            w=.681 if j==0 else 1.029
            with g.at(x1,y1,0,t):
                L=q-r
                g.surface('f_bond',[(x,y,u) for y in (-w/2,w/2) for x,u in [(0,.46),(L,.46),(L,v),(0,z)]],
                          [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
            g.beam('f_core' if g.ruin else 'f_tufa',(x1,y1,z),(x2,y2,v),w+.11,.36)
            if g.ruin:
                for a in range(0 if j==0 and 3<=i<=21 else 9):
                    d=(a+.51)/9
                    g.ellipsoid('f_core',x1+(x2-x1)*d,y1+(y2-y1)*d,z+(v-z)*d+.27,.59,.39,.32,6,.295)
                if j==0 and 3<=i<=21:
                    inclined(g,i,r,q,4.28,9.05,True)
                elif (i+j*7)%13 not in (1,2,3,7,10):
                    inclined(g,i,r,q,z,v,False)

def podium(g):
    m='f_bond' if g.ruin else 'f_seat'
    for i in range(80):
        x,y,a,w=bay(39.65,i)
        with g.at(x,y,.59,a):
            if i%20==0:
                g.arch_shell(m,0,0,2.55,w*.45,2.58,1.58,12)
                for k in range(9):
                    g.box('f_iron' if g.ruin else 'f_oak',(k-4)*w*.091,0,0,.083,.13,2.56)
                for k in (0,1.31,2.53):g.box('f_iron',0,0,k,w*.893,.157,.086)
                continue
            g.box(m,0,-.047,0,w+.13,2.42,3.965)
            if not g.ruin:
                for j in range(2):
                    g.block('f_alba',(j-.5)*w/2,1.23,.418,w/2-.041,.24,2.998)
                for h in (.289,3.36,3.725):g.box('f_crema',0,1.257,h,w+.187,.327,.169)
                g.box('f_copper',0,1.366,3.406,w+.09,.131,.049)
            else:
                g.box('f_tufa',0,.034,3.94,w+.098,2.5,.146)
                if i%5==0:g.block('f_crema',0,.602,4.05,1.07,.75,.74)
            if (g.ruin and i<56) or not g.ruin:
                for s in [-1,1]:g.cyl('f_iron' if g.ruin else 'f_patina',s*w*.47,.62,4.023,.036,.864,7)
                for z in [4.316,4.844]:g.box('f_iron' if g.ruin else 'f_patina',0,.62,z,w+.109,.057,.062)
    if not g.ruin:
        g.band('f_alba',0,0,3.85,43.76,3.96,.79,160,27.76)
        # Facing tribunals substantially interrupt the ordinary rows on the short axis.
        for side in [-1,1]:
            with g.at(0,side*26.81,4.41,pi if side<0 else 0):
                g.box('f_seat',0,0,.04,11.96,4.92,1.11)
                for x in [-5.47,-3.39,3.39,5.47]:
                    g.column(x,-1.96,1.13,4.69,.224,'f_alba',2,1)
                    g.column(x,1.86,1.13,4.69,.224,'f_alba',2,0)
                g.box('f_copper',0,0,5.756,12.3,5.54,.306)
                g.roof(0,0,6.07,12.41,5.73,1.6,'tile','f_alba')
                for s in (-1,1):
                    for j in range(15):
                        y=(j-7)*.434
                        g.tube('tile',[(s*6.48,y,6.34),(0,y,7.95)],.071)
                    g.beam('f_alba',(s*6.43,-3.16,6.089),(0,-3.16,7.68),.194,.21)
                g.box('f_alba',0,-2.92,5.66,12.49,.512,.298)
                g.box('f_red',0,-3.046,5.716,12.36,.284,.126)
                g.ellipsoid('f_copper',0,-2.879,6.712,.478,.135,.478,18)
                for j in range(31):
                    g.box('f_crema',(j-15)*.395,-3.083,5.968,.256,.246,.127)
                for x in [-2.45,0,2.45]:
                    g.box('f_copper',x,.34,1.14,.8,1.02,.59)
                    g.box('f_red',x,.76,1.69,.83,.158,.841)
    else:
        g.band('f_tufa',0,0,3.86,43.71,3.81,.747,51,27.71,pi*.096,pi*.506)

def seats(g):
    # (start radius, finished height, width, rise, rows, wedge count)
    tiers=[(43.02,4.99,.763,.474,12,20),(53.63,12.39,.712,.536,14,40),
           (65.26,21.51,.678,.588,15,40),(77.29,32.21,.662,.546,7,40)]
    for j,(start,z,width,rise,n,wedges) in enumerate(tiers):
        m='f_board' if j==3 else 'f_seat'
        if j>0:g.band('f_tufa' if g.ruin else 'f_crema',0,0,z-2.91,start+.02,.369,2.386,160,start-16)
        for i in range(wedges):
            # Each wedge stops short of the stair. Alternate entrances form a tunnel in the bank.
            a,b=tau*i/wedges,tau*(i+1)/wedges
            axis=(a+b)*.5
            gap=.568/hypot(start*sin(axis),(start-16)*cos(axis))
            has_opening=(i%2==0 if j in (1,2) else i%3==0 and j==0)
            box=j==0 and not g.ruin and min(abs(axis-pi*.5),abs(axis-pi*1.5))<.178
            if box:has_opening=False
            if g.ruin and not (j==0 and i in (1,2,3,4)):continue
            for row in range(n):
                r=start+row*width
                h=z+row*rise
                if g.ruin and row>=7+(i%3):continue
                if box and row<4:
                    spans=[(a+gap,b-.144)] if i in (4,14) else [(a+.144,b-gap)]
                    if row==0:g.band('f_alba',0,0,4.28,46.14,3.34,1.13,10,30.14,a,b)
                elif has_opening and row<5:
                    dw=1.27/hypot(r*sin(axis),(r-16)*cos(axis))
                    spans=[(a+gap,axis-dw),(axis+dw,b-gap)]
                else:spans=[(a+gap,b-gap)]
                for t,u in spans:
                    parts=max(1,round((u-t)*(r-8)/2.5))
                    for p in range(parts):
                        lo=t+(u-t)*p/parts+.00014
                        hi=t+(u-t)*(p+1)/parts-.00014
                        g.band(m,0,0,h-rise-.072,r+width,width-.007,rise+.032,2,r+width-16,lo,hi)
                        g.band('f_board' if j==3 else 'f_alba',0,0,h-.042,r+width,width+.031,.061,2,r+width-16,lo,hi)
                # Narrow radial staircase with two treads per seat.
                if box and row<4 and i in (5,15):continue
                for k in range(2):
                    q=r+width*.5*(k+1)
                    g.band('f_tufa' if g.ruin else m,0,0,h-rise*1.5+k*rise*.5,q,width*.5+.01,rise,2,q-16,a-gap,a+gap)
            if has_opening:
                throat=5*width
                for s in (-1,1):
                    dt=1.291/hypot(start*sin(axis),(start-16)*cos(axis))
                    t=axis+s*dt
                    g.beam(m,at_radius(start,t,z-.57),at_radius(start+throat,t,z+rise*4),.217,.92)
                    g.beam('f_alba',at_radius(start,t,z+.31),at_radius(start+throat,t,z+rise*4+.92),.293,.111)
                x,y=xy(start+throat+.071,axis)
                with g.at(x,y,z-1.067,axis+pi/2):
                    g.arch_shell('f_crema',0,0,1.69,1.15,.46,1.37,11)
                for k in range(12):
                    q=start+(k+1)*.415
                    g.band('f_tufa',0,0,z-.84-.178*k,q,.427,.482,2,q-16,axis-dt,axis+dt)
        if g.ruin:break
        # Fill the backs and carry each tier down to the main radial ribs.
        for row in range(n):
            r=start+row*width
            if row<5:continue
            g.band('f_tufa',0,0,z+row*rise-rise-1.23,r+width-.035,width+.032,1.19,160,r+width-.035-16)
        r=start+n*width
        h=z+rise*(n-1)
        g.band('f_crema',0,0,h-.37,r+1.631,1.667,.426,160,r+1.431-16)
        if j<3:
            for i in range(wedges):
                t,u=tau*i/wedges,tau*(i+1)/wedges
                g.band('f_alba',0,0,h,r+.23,.218,.646,6,r+.23-16,t+.021,u-.021)
                g.band('f_lapis',0,0,h+.644,r+.268,.32,.09,6,r+.268-16,t+.021,u-.021)
