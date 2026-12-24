from base import *
# K: S — початок бою 11:30; A — атака д'Ерлона; V — вечір 19:30
J=json.load(open(M2+'t_wat.json'));WD,HT=J['wd'],J['ht'];CX=J['x0']+WD/2;CY=J['y1']-HT/2;EX=.075
a=np.load(M2+'geo/watH.npy')*EX;a=np.clip(a,-2.6,2.2);Hf=sampler(a,WD,HT,CX,CY);z=lambda x,y:float(Hf(x,y))
with D.libraries.load(M2+'sol2.blend') as(x_,y_):y_.meshes=list(x_.meshes)
A={m.name.split('.')[0]:m for m in y_.meshes}
terrain('t_wat.png',WD,HT,Hf,620,CX,CY,.95)
MEN=dict(S=40,A=40,V=40)[K]
def unit(side,x,y,men,rz,rows=4,pose='march',s=.30,kind='inf',flagn=1,key=None,c='',was=0,sq=False,gap=.92,rg=1.12):
    """прямокутник фігурок: 1 фігурка = MEN людей; rz=0 — обличчям на південь"""
    n=max(4,round(men/MEN));cav=kind in('cav','cui');me=dict(inf='so'+side+'{p}',grd='sogdmarch',cav='ri'+side,cui='rifrc')[kind];gx=(1.35 if cav else gap)*s;gy=(3.0 if cav else rg)*s;nx=max(2,math.ceil(n/rows));c_,q_=math.cos(rz),math.sin(rz);k=0
    for j in range(rows):
        for i in range(nx):
            if k>=n:break
            k+=1;aa=(i-(nx-1)/2)*gx+R.uniform(-.05,.05)*gx;b=j*gy+R.uniform(-.05,.05)*gy-(rows-1)*gy/2;px,py=x+c_*aa-q_*b,y+q_*aa+c_*b;p=(pose if j<2 or pose=='charge' else 'march');inst(A[me.format(p=p)],(px,py,z(px,py)),rz+R.uniform(-.06,.06),s*R.uniform(.96,1.05))
    for f in range(flagn):
        aa=((f+.5)/flagn-.5)*nx*gx;px,py=x+c_*aa,y+q_*aa;inst(A['flag'+side],(px,py,z(px,py)),0,s*(1.2 if K=='A' else 1.7))
    dz=rows*gy/2;hw=nx*gx/2;top=y+abs(c_*dz)+abs(q_*hw);pill((x,top-.05,z(x,top)+s*(2.9 if cav else 2.3)),side,int(men),c,'',was)
    if key:tag(key,(x,y,z(x,y)+s*2.4))
def square(side,x,y,men,s=.30):
    n=max(3,round((men/MEN)**.5*1.1))
    for i in range(n):
        for e,(ax,ay,r) in enumerate((((i-(n-1)/2),-(n)/2,0),((i-(n-1)/2),n/2,math.pi),(-n/2,(i-(n-1)/2),-math.pi/2),(n/2,(i-(n-1)/2),math.pi/2))):px,py=x+ax*s*.9,y+ay*s*.9;inst(A['so'+side+'aim'],(px,py,z(px,py)),r,s)
    inst(A['flag'+side],(x,y,z(x,y)),0,s*1.05)
def guns(side,x0,x1,y,n,rz,s=.34,yf=None):
    for i in range(n):x=x0+(x1-x0)*i/max(1,n-1);yy=y if yf is None else yf(x);inst(A['ca'+side],(x,yy,z(x,yy)),rz,s);p=x+.35;inst(A['so'+side+'march'],(p,yy+(.3 if rz==0 else -.3),z(p,yy)),rz,s*.85)
LF=[mat('lf'+str(i),c,.9) for i,c in enumerate(('#3c5a26','#4b6a2c','#35502a'))]
TR=[join([tube('t',[(0,0,0),(0,0,.5)],.06,MT['wood'])]+[ball('l',(R.uniform(-.18,.18),R.uniform(-.18,.18),.55+R.uniform(0,.45)),R.uniform(.24,.34),LF[k%3],seg=10) for _ in range(5)],f'tr{k}') for k in range(5)]
def wood(pts,n,s=.8):
    P=np.array(pts,float);lo,hi=P.min(0),P.max(0);c=0
    def ins(x,y):
        r=False;j=len(P)-1
        for i in range(len(P)):
            if (P[i][1]>y)!=(P[j][1]>y) and x<(P[j][0]-P[i][0])*(y-P[i][1])/(P[j][1]-P[i][1])+P[i][0]:r=not r
            j=i
        return r
    while c<n:
        x,y=R.uniform(lo[0],hi[0]),R.uniform(lo[1],hi[1])
        if ins(x,y):inst(R.choice(TR),(x,y,z(x,y)-.05),R.uniform(0,6.3),s*R.uniform(.7,1.25));c+=1
WALL=mat('hw','#ece2cb',.9);ROOF=[mat('rf1','#a5432c',.85),mat('rf2','#8c4a34',.85),mat('rf3','#5a5f68',.8)]
def house(x,y,w,d,rz=0,h=.42,r=None):
    zz=z(x,y);box('hs',(x,y,zz+h/2-.05),(w,d,h+.1),WALL,bev=.01,rot=(0,0,rz));o=obj('rf',[(-w*.54,-d*.58,0),(w*.54,-d*.58,0),(w*.54,d*.58,0),(-w*.54,d*.58,0),(-w*.5,0,d*.55),(w*.5,0,d*.55)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],r or R.choice(ROOF),False);o.location=(x,y,zz+h);o.rotation_euler=(0,0,rz)
def village(cx,cy,n,rad,church=False):
    P=[]
    while len(P)<n:
        a_=R.uniform(0,6.28);r=rad*R.uniform(.15,1)**.7;p=(cx+r*math.cos(a_),cy+r*math.sin(a_)*.8)
        if all(math.hypot(p[0]-q[0],p[1]-q[1])>.85 for q in P) or R.random()<.02:P.append(p);house(*p,R.uniform(.6,.95),R.uniform(.38,.5),R.choice((0,1.57,.4,-.5)))
    if church:house(cx,cy,1.2,.6,.2,.7,ROOF[2]);box('tw',(cx-.75,cy-.15,z(cx,cy)+.75),(.42,.42,1.6),WALL,bev=.01);cone=lathe('sp',[(.32,0),(.001,1.1)],ROOF[2],seg=4);cone.location=(cx-.75,cy-.15,z(cx,cy)+1.55)
    for _ in range(n*2):a_=R.uniform(0,6.28);r=rad*R.uniform(.3,1.25);x,y=cx+r*math.cos(a_),cy+r*math.sin(a_)*.8;inst(R.choice(TR),(x,y,z(x,y)),0,R.uniform(.4,.7))
def farm(cx,cy,w,h,rz=0):
    c,q=math.cos(rz),math.sin(rz)
    for ax,ay,ww,r in((0,h/2,w,0),(0,-h/2,w,0),(-w/2,0,h,1.57),(w/2,0,h,1.57)):x,y=cx+c*ax-q*ay,cy+q*ax+c*ay;house(x,y,ww*.92,.42,rz+r)
def smokes(P,cam,sc=(.5,1.1)):
    for (x,y,n,rx,ry) in P:
        for _ in range(n):px,py=x+R.gauss(0,rx),y+R.gauss(0,ry);puff(SMK,cam,(px,py,z(px,py)+.45+R.uniform(0,.6)),R.uniform(*sc),R)
# місцевість
wood([(-14.2,-11.6),(-10.8,-11.4),(-10.6,-9.6),(-13.8,-9.4)],70,.85);wood([(23.5,-12),(31,-14),(36,-6),(33,2),(25,-1),(22.5,-6)],700,1.0);wood([(-34,-26),(-26,-28),(-25,-19),(-33,-17)],240,1.0);wood([(20,-30),(30,-30),(31,-22),(23,-21)],260,1.0);wood([(-40,28),(-12,24),(12,22),(36,26),(40,42),(-40,42)],2600,1.15);wood([(20,14),(30,12),(33,24),(22,26)],320,1.0)
farm(-12.2,-8.1,2.0,1.7,.2);house(-12.4,-8.0,.9,.5,.2,.55);farm(-.75,-.3,1.3,1.1,.05);farm(15.0,.7,1.3,1.1,.1);farm(18.0,.9,1.1,1.0,-.2);village(20.6,1.6,7,1.2);village(12.0,-17.8,26,2.7,True);house(.6,-11,.8,.45);house(1.6,-11.3,.6,.4,1.57);farm(-.2,10.4,1.7,1.3);village(-.8,13.2,12,1.6);village(-20.4,8.6,14,2.0);house(1.9,-20,.8,.45);house(6.5,-33,1,.5)
N_=math.pi  # французи дивляться на північ

def allied(g=True):
    u=lambda *a,**k:unit('en',*a,**k)
    u(-10.2,1.2,4400,0,4,'aim',c='I');u(-4.6,3.2,7450,0,5,'aim',flagn=2,c='I');u(2.6,2.7,3300,0,3,'aim',c='I');u(4.9,5.2,4800,0,4,'aim',flagn=2,c='Р');u(11.6,4.4,5000,0,4,'aim',flagn=2,c='Р');u(17.2,3.0,4600,0,4,'aim',c='I')
    u(-16.4,4.0,7500,0,6,'march',flagn=2,c='II');u(-4.2,7.4,1200,0,2,kind='cav',c='К');u(4.4,8.6,1100,0,2,kind='cav',c='К');u(17.2,6.6,2800,0,3,kind='cav',c='К');u(-10.4,7.0,2850,0,3,kind='cav',c='К')
    u(-8.2,10.8,5000,0,5,'march',flagn=2,c='Р');u(5.6,12.0,2400,0,4,'march',c='Р');u(-1.6,11.0,3600,0,3,kind='cav',c='К')
    guns('en',-14,-2,1.0,14,0,yf=lambda x:-.6+.10*(x+14)*.9);g and guns('en',2.2,16,1.6,14,0)
f=lambda *a,**k:unit('fr',*a,**k);e=lambda *a,**k:unit('en',*a,**k);p=lambda *a,**k:unit('pr',*a,**k)
if K=='S':
    sky(0,0,0,.7,'#cfdcec');sun((.80,.35,.5),4.3,(1,.93,.80),.03)
    f(-3.6,-11.6,4178,N_,6,c='II');f(-8.7,-12.6,4845,N_,6,flagn=2,c='II');f(-15.0,-13.4,7878,N_,7,flagn=2,c='II');f(-20.6,-10.6,1840,N_,3,kind='cav',c='II')
    f(3.9,-9.6,4182,N_,6,c='I');f(8.8,-9.4,5315,N_,6,flagn=2,c='I');f(13.9,-9.0,4084,N_,6,c='I');f(18.6,-8.4,4034,N_,6,c='I');f(21.0,-11.4,1738,N_,3,kind='cav',c='I')
    f(-10.6,-18.2,3702,N_,4,kind='cui',c='IIIк');f(10.6,-13.9,2982,N_,4,kind='cui',c='IVк');f(-11.6,-22.6,1718,N_,3,kind='cav',c='Г');f(11.0,-22.2,2557,N_,3,kind='cav',c='Г')
    f(-3.2,-16.0,4247,N_,6,c='VI');f(-3.0,-19.6,2500,N_,5,c='VI');f(4.2,-16.8,2418,N_,3,kind='cav',c='VI')
    f(-5.0,-24.4,4283,N_,6,c='Г');f(.6,-24.8,4603,N_,6,kind='grd',flagn=2,c='Г');f(6.2,-24.4,4055,N_,6,kind='grd',c='Г')
    guns('fr',2.6,13.5,-5.6,20,N_);guns('fr',-15,-3,-9.2,10,N_,yf=lambda x:-10.6+.10*(x+15));allied()
    sweep([(-15.6,-11.3),(-16.2,-9.6),(-14.4,-7.6)],1.0,'fr',Hf,.16);sweep([(5.6,-7.6),(6.0,-4),(4.6,1.2)],1.45,'fr',Hf,.16);sweep([(13.4,-7.2),(14.0,-3.5),(12.2,2.2)],1.45,'fr',Hf,.16);sweep([(-5.6,-9.6),(-5.2,-6.2),(-6.6,-1.4)],1.45,'fr',Hf,.16)
    cam=(.6,-58,46);SMK=smoke_mats(st=.95);smokes([(8,-5.0,34,3.2,.25),(-12.2,-7.6,22,1.2,.7),(-8,-.8,10,3,.2),(8,1.2,12,4,.2)],cam);camera(cam,(.6,-7.6,0),43)
if K=='A':
    sky(0,0,0,.7,'#cfdcec');sun((.85,.35,.55),4.4,(1,.90,.74),.03)
    f(2.9,-.9,4182,N_,8,'charge',flagn=2,c='I');f(7.0,.0,5315,N_,9,'charge',flagn=2,c='I');f(11.4,-.7,4084,N_,8,'charge',flagn=2,c='I');f(15.4,-1.6,4034,N_,8,'charge',flagn=2,c='I')
    f(-.6,-2.9,1300,N_,4,kind='cui',c='IVк');f(6.6,-10.2,2600,N_,4,kind='cui',c='IVк');f(-3.6,-10.8,4178,N_,6,c='II')
    guns('fr',2.6,14.5,-5.8,24,N_);allied(False)
    sweep([(-3.4,6.4),(-2.9,3.0),(-1.6,-.9)],.95,'en',Hf,.6);sweep([(4.6,7.6),(5.6,5.0),(5.7,2.0)],1.1,'en',Hf,.6)
    for x in(3.0,7.2,11.8):sweep([(x+.2,-5.2),(x+.35,-3.8),(x,-1.7)],.8,'fr',Hf,.16)
    cam=(6.2,-22,17);SMK=smoke_mats(st=.95);smokes([(8.5,-5.2,60,3.6,.3),(6,2.2,40,5,.25),(-.7,.4,14,.8,.4),(-6,1.5,14,3,.3)],cam,(.35,.8));camera(cam,(5.4,-.3,.2),41,24,8)
if K=='V':
    sky(0,0,0,.6,'#d6cbd0');sun((.95,-.45,.4),4.6,(1,.72,.46),.03)
    for i,(x,y) in enumerate(((-6.9,-4.6),(-5.1,-3.5),(-3.3,-2.4))):f(x,y,1000,N_-.25,5,kind='grd',c='Г')
    f(2.0,-22.0,2300,N_,5,kind='grd',c='Г');f(2.4,-2.6,3000,N_,6,'charge',c='I',was=4182);f(8.2,-2.4,3300,N_,6,'charge',flagn=2,c='I',was=5315);f(13.4,-3.2,2800,N_,6,'charge',c='I',was=4084);f(-10.4,-7.0,3300,N_,6,'charge',flagn=2,c='II',was=4845);f(-15.4,-9.6,4500,N_,6,'charge',c='II',was=7878)
    f(-5.2,-10.8,1700,N_,3,kind='cui',c='IIIк',was=3702);f(4.8,-9.6,1300,N_,3,kind='cui',c='IVк',was=2982)
    f(9.4,-12.4,5200,N_/2+.2,7,'aim',flagn=2,c='VI',was=6747);f(8.6,-19.4,3300,N_/2+.1,6,'aim',c='Г',was=4283)
    e(-8.6,.8,3100,0,4,'aim',c='I',was=4400);e(-2.4,2.6,4700,0,4,'aim',flagn=2,c='I',was=7450);e(4.0,3.0,3300,0,4,'aim',flagn=2,c='Р',was=4800);e(9.8,3.2,4200,0,4,'aim',c='Р',was=5000);e(-14.6,-1.6,5900,.6,5,'aim',flagn=2,c='II',was=7500);e(-3.2,6.4,1900,0,3,kind='cav',c='К');e(-9.2,5.0,4300,0,4,c='Р',was=5000)
    p(16.4,3.4,4500,-.25,5,'charge',flagn=2,c='I');p(21.4,6.2,4500,-.4,6,c='I');p(14.4,7.0,1600,0,3,kind='cav',c='I')
    p(16.2,-11.4,6500,-N_/2,8,'charge',flagn=2,c='IV');p(16.4,-18.8,6400,-N_/2-.1,8,'charge',flagn=2,c='IV');p(20.6,-14.6,7100,-N_/2,8,c='IV');p(21.2,-22.4,6500,-N_/2,8,flagn=2,c='II');p(21.4,-7.4,2200,-N_/2,3,kind='cav',c='IV')
    guns('en',-12,-2,0,12,0,yf=lambda x:-1.5+.17*(x+12))
    sweep([(-1.4,-14),(-2.8,-10.0),(-4.4,-5.6)],1.5,'fr',Hf,.16);sweep([(22.6,-17.6),(18.6,-17.0),(13.4,-15.4)],1.5,'pr',Hf,.9);sweep([(18.6,2.2),(17.0,-.6),(14.6,-2.2)],1.1,'pr',Hf,.7);sweep([(20.6,-9.6),(17.4,-8.0),(12.6,-10.2)],1.3,'pr',Hf,.9)
    cam=(5.8,-56,45);SMK=smoke_mats(st=.95,col=(1,.86,.72));smokes([(-5.5,-1.4,34,2.6,.4),(12.4,-16.5,44,1.4,2.2),(5,.6,26,4,.3),(-12.2,-8,26,1.2,.8),(14,.4,14,1,.4)],cam,(.5,1.2))
    fire=emat('fire','#ff7a1e',9)
    for _ in range(46):x,y=12+R.gauss(0,1.5),-17.8+R.gauss(0,1.2);o=ball('fi',(x,y,z(x,y)+.5+R.uniform(0,.3)),(R.uniform(.06,.14),R.uniform(.06,.14),R.uniform(.16,.36)),fire,seg=8)
    camera(cam,(5.8,-7.8,0),41)
for n,p in dict(hou=(-12.2,-8.1),lhs=(-.75,-.3),pap=(15.0,.7),pla=(12,-17.8),bel=(1,-11),msj=(-.2,10.4),wat=(-.6,20),par=(28,-6)).items():tag('_'+n,(*p,z(*p)+.8))
finish(K)
