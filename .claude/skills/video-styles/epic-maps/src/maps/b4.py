from base import *
# K: S — початок бою 11:30; A — атака д'Ерлона; V — вечір 19:30
J=json.load(open(M2+'t_wat.json'));WD,HT=J['wd'],J['ht'];CX=J['x0']+WD/2;CY=J['y1']-HT/2;EX=.075
a=np.load(M2+'geo/watH.npy')*EX;a=np.clip(a,-2.6,2.2);Hf=sampler(a,WD,HT,CX,CY);z=lambda x,y:float(Hf(x,y))
with D.libraries.load(M2+'sol2.blend') as(x_,y_):y_.meshes=list(x_.meshes)
A={m.name.split('.')[0]:m for m in y_.meshes}
terrain('t_wat.png',WD,HT,Hf,620,CX,CY,.95)
MEN=dict(S=40,A=40,V=40)[K]

U=[]
def unit(side,x,y,men,rz,rows=4,pose='march',s=.30,kind='inf',flagn=1,c='',path=None,loss=None,turn=None,gap=.92,rg=1.12,name=''):
    """path/loss/turn: [(час, значення)…]"""
    n=max(4,round(men/MEN));cav=kind in('cav','cui');me=dict(inf='so'+side+'{p}',grd='sogdmarch',cav='ri'+side,cui='rifrc')[kind];gx=(1.35 if cav else gap)*s;gy=(3.0 if cav else rg)*s;nx=max(2,math.ceil(n/rows));O=[];k=0
    for j in range(rows):
        for i in range(nx):
            if k>=n:break
            k+=1;aa=(i-(nx-1)/2)*gx+R.uniform(-.05,.05)*gx;b=j*gy+R.uniform(-.05,.05)*gy-(rows-1)*gy/2;p_=(pose if j<2 or pose=='charge' else 'march');o=inst(A[me.format(p=p_)],(0,0,0),0,s*R.uniform(.96,1.05));O.append([o,aa,b,R.uniform(-.06,.06),R.random()+.09*j*(1 if not cav else -1),R.uniform(0,6.28),R.choice((-1,1)),o.scale[0]])
    fl=[(inst(A['flag'+side],(0,0,0),0,s*(1.2 if K=='A' else 1.7)),((f+.5)/flagn-.5)*nx*gx) for f in range(flagn)]
    O.sort(key=lambda q:q[4])  # хто падає першим
    U.append(dict(side=side,p=(x,y),men=men,rz=rz,O=O,fl=fl,rows=rows,gy=gy,hw=nx*gx/2,s=s,cav=cav,c=c,name=name,path=path,loss=loss or [(0,men)],turn=turn or [(0,rz)],n=n))
def ip(kf,t,ease=True):
    if t<=kf[0][0]:return np.array(kf[0][1],float)
    for (a,u),(b,v) in zip(kf,kf[1:]):
        if t<=b:
            q=(t-a)/(b-a);q=q*q*(3-2*q) if ease else q;return np.array(u,float)*(1-q)+np.array(v,float)*q
    return np.array(kf[-1][1],float)
def lossT(un,frac):
    """коли гине частка frac"""
    L=un['loss'];m=un['men']*(1-frac)
    for (a,u),(b,v) in zip(L,L[1:]):
        if v<u and v<=m<=u:return a+(b-a)*(u-m)/(u-v)
    return 1e9
def pose_at(t):
    out=[]
    for un in U:
        P=lambda q:ip(un['path'],q) if un['path'] else np.array(un['p'],float)
        x,y=P(t);v=float(np.hypot(*(P(t+.05)-P(t-.05))))/.1;rz=float(ip(un['turn'],t));c_,q_=math.cos(rz),math.sin(rz);n=len(un['O']);amp=min(1,v/.5)*un['s']*(.16 if un['cav'] else .09);w=15 if un['cav'] else 11
        for i,(o,aa,b,dr,_,ph,sg,sc) in enumerate(un['O']):
            if un['path'] is None and len(un['loss'])==1 and un.get('done'):continue
            if 'td' not in un:un['td']=[lossT(un,(j+.5)/n) for j in range(n)]
            td=un['td'][i];tt=t
            if t>td:
                q=(t-td)/.35;x_,y_=P(td);r_=float(ip(un['turn'],td))
                if t-td>1.6:o.scale=(0,0,0);continue
                cc,qq=math.cos(r_),math.sin(r_);px,py=x_+cc*aa-qq*b,y_+qq*aa+cc*b;o.location=(px,py,z(px,py)+.02-max(0,t-td-1.0)*.25*un['s']);o.rotation_euler=(sg*1.5*min(1,q)**2,0,r_+dr);k=sc;o.scale=(k,k,k);continue
            px,py=x+c_*aa-q_*b,y+q_*aa+c_*b;o.location=(px,py,z(px,py)+amp*abs(math.sin(w*t/2+ph)));o.rotation_euler=((-.06 if v>.2 else 0),amp*.5*math.sin(w*t/2+ph),rz+dr);o.scale=(sc,sc,sc)
        for o,aa in un['fl']:px,py=x+c_*aa,y+q_*aa;o.location=(px,py,z(px,py)+amp*.5)
        un['done']=True;dz=un['rows']*un['gy']/2;top=y+abs(c_*dz)+abs(q_*un['hw']);men=float(ip(un['loss'],t,False));out.append(dict(side=un['side'],num=un['c'],men=men,was=un['men'],ch=len(un['loss'])>1,p=(float(x),float(top-.05),z(x,top)+un['s']*(2.9 if un['cav'] else 2.3)),v=v))
    return out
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


def allied(late=False):
    u=lambda *a,**k:unit('en',*a,**k)
    u(-10.2,1.2,4400,0,4,'aim',c='I');u(-4.6,3.2,7450,0,5,'aim',flagn=2,c='I');u(2.6,2.7,3300,0,3,'aim',c='I',loss=[(0,3300),(2.5,3300),(5,2900)]);u(4.9,5.2,4800,0,4,'aim',flagn=2,c='Р',loss=[(0,4800),(2.5,4800),(5,4300)]);u(11.6,4.4,5000,0,4,'aim',flagn=2,c='Р',loss=[(0,5000),(2.5,5000),(5,4600)]);u(17.2,3.0,4600,0,4,'aim',c='I')
    u(-10.4,7.0,2850,0,3,kind='cav',c='К');u(-8.2,10.8,5000,0,5,'march',flagn=2,c='Р');u(8.6,12.0,2400,0,4,'march',c='Р');u(17.2,6.8,2800,0,3,kind='cav',c='К');guns('en',-14,-2,1.0,14,0,yf=lambda x:-.6+.10*(x+14)*.9)
f=lambda *a,**k:unit('fr',*a,**k);e=lambda *a,**k:unit('en',*a,**k);p=lambda *a,**k:unit('pr',*a,**k)
if K=='A':
    TT=float(sys.argv[5]);sky(0,0,0,.7,'#cfdcec');sun((.85,.35,.55),4.4,(1,.90,.74),.03)
    for x,y,m,r,l1,l2,fn in((2.9,-.7,4182,8,3900,2500,2),(7.0,.2,5315,9,4950,3400,2),(11.4,-.5,4084,8,3800,2500,2),(15.6,-1.4,4034,8,3850,3500,2)):
        f(x,y,m,N_,r,'charge',flagn=fn,c='I',path=[(-1.2,(x,y-3.9)),(3.6,(x,y)),(5.6,(x,y)),(10.6,(x-.2,y-3.6))],loss=[(0,m),(2.0,m),(5.0,l1),(9.6,l2)],turn=[(0,N_),(5.7,N_),(6.6,2*N_-.02)])
    f(-1.6,-2.9,1300,N_,4,kind='cui',c='IVк',loss=[(0,1300),(5,1300),(9,950)]);f(6.6,-11.6,2600,N_,4,kind='cui',c='IVк');f(-4.6,-10.8,4178,N_,6,c='II');guns('fr',2.6,14.5,-6.4,24,N_);allied()
    e(-3.0,0,1200,0,2,kind='cav',c='К',s=.32,path=[(3.0,(-1.6,8.6)),(5.4,(-1.4,.9)),(10.6,(-1.2,-1.0))],loss=[(0,1200),(5.4,1200),(9.8,850)]);e(6,0,1100,0,2,kind='cav',c='К',s=.32,path=[(3.0,(6.6,9.2)),(5.5,(6.6,2.3)),(7.5,(6.6,.3)),(10.6,(6.4,-1.7))],loss=[(0,1100),(5.6,1100),(9.8,700)])
    CAMK=[(0,(6.6,-27,21,5.6,-1.6)),(3.4,(6.0,-22.5,17.0,5.5,-.6)),(6.2,(5.6,-19.0,14.0,5.4,.4)),(11,(6.2,-17.4,12.2,5.8,-.6))];LENS=38
if K=='V':
    TT=float(sys.argv[5]);sky(0,0,0,.6,'#d6cbd0');sun((.95,-.45,.4),4.6,(1,.72,.46),.03);RET=[(6.6,N_),(7.6,2*N_)]
    for i,(x,y) in enumerate(((-6.9,-3.6),(-5.1,-2.5),(-3.3,-1.4))):f(x,y,1000,N_-.25,5,kind='grd',c='Г',path=[(-1.0,(x+2.6,y-7.8)),(4.4,(x,y)),(6.5,(x,y)),(11.5,(x+2.2,y-6.5))],loss=[(0,1000),(3.6,1000),(7.4,620),(10.5,480)],turn=[(0,N_-.25),(6.5,N_-.25),(7.3,2*N_-.25)])
    f(2.0,-22.0,2300,N_,5,kind='grd',c='Г')
    for x,y,m,m2,c in((2.4,-2.6,3000,2300,'I'),(8.2,-2.4,3300,2500,'I'),(13.4,-3.2,2800,1700,'I'),(-10.4,-7.0,3300,2700,'II'),(-15.4,-9.6,4500,3900,'II')):f(x,y,m,N_,6,'charge',c=c,path=[(0,(x,y)),(7.4,(x,y)),(11.5,(x-.6,y-3.6))],loss=[(0,m),(1,m),(10.5,m2)],turn=[(0,N_),(7.5,N_),(8.3,2*N_)])
    f(-5.2,-14.8,1700,N_,3,kind='cui',c='IIIк');f(4.8,-9.6,1300,N_,3,kind='cui',c='IVк')
    f(9.4,-12.4,5200,N_/2+.2,7,'aim',flagn=2,c='VI',loss=[(0,5200),(2.5,5200),(10.5,3900)]);f(8.6,-19.4,3300,N_/2+.1,6,'aim',c='Г',loss=[(0,3300),(2.5,3300),(10.5,2300)])
    adv=lambda x,y,d=2.6:dict(path=[(0,(x,y)),(7.8,(x,y)),(11.5,(x,y-d))])
    for x,y,m,r,c,fl in((-8.6,.8,3100,4,'I',1),(-2.4,2.6,4700,4,'I',2),(4.0,3.0,3300,4,'Р',2),(9.8,3.2,4200,4,'Р',1)):e(x,y,m,0,r,'aim',c=c,flagn=fl,loss=[(0,m),(1,m),(10.5,m*.93)],**adv(x,y))
    e(-14.6,-1.6,5900,.6,5,'aim',flagn=2,c='II');e(-3.2,6.4,1900,0,3,kind='cav',c='К',**adv(-3.2,6.4,4));e(-9.2,5.0,4300,0,4,c='Р')
    q=lambda x,y,dx,dy:dict(path=[(-1,(x+dx,y+dy)),(6.5,(x,y)),(11.5,(x-dx*.35,y-dy*.35))])
    p(16.4,2.8,4500,-.25,5,'charge',flagn=2,c='I',**q(16.4,2.8,1.8,3.4));p(21.4,6.2,4500,-.4,6,c='I',**q(21.4,6.2,1.5,2.6));p(14.4,7.0,1600,0,3,kind='cav',c='I',**q(14.4,7,0,2.5))
    p(15.6,-11.4,6500,-N_/2,8,'charge',flagn=2,c='IV',loss=[(0,6500),(3,6500),(10.5,5900)],**q(15.6,-11.4,5,0));p(15.8,-18.8,6400,-N_/2-.1,8,'charge',flagn=2,c='IV',loss=[(0,6400),(3,6400),(10.5,5600)],**q(15.8,-18.8,5,0));p(20.6,-14.6,7100,-N_/2,8,c='IV',**q(20.6,-14.6,5,0));p(21.4,-7.4,2200,-N_/2,3,kind='cav',c='IV',**q(21.4,-7.4,5,0))
    guns('en',-12,-2,0,12,0,yf=lambda x:-.9+.17*(x+12))
    CAMK=[(0,(-1.6,-33,23,-2.6,-6.2)),(2.8,(-2.6,-28,19,-3.4,-4.6)),(5.2,(6.6,-46,36,6.2,-7.4)),(6.6,(6.0,-44,34,5.4,-7.0)),(8.4,(0.2,-33,24,-.4,-5.2)),(11.5,(.8,-31,22,.2,-4.6))];LENS=40
F24=int(round(TT*24));cam=camera((0,-20,10),(0,0,0),LENS);S.render.use_persistent_data=True;S.cycles.transparent_max_bounces=8;S.cycles.max_bounces=3;S.cycles.seed=5
def setcam(t):
    c=[float(ip([(a,v[i]) for a,v in CAMK],t)) for i in range(5)];cam.location=c[:3];cam.rotation_euler=(Vector((c[3],c[4],0))-Vector(c[:3])).to_track_quat('-Z','Y').to_euler()
MODE=sys.argv[6]
if MODE=='meta':
    M=[]
    for i in range(F24+1):
        t=i/24;setcam(t);C.view_layer.update();m=np.array(cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1080,y=1920)@cam.matrix_world.inverted());M.append(dict(M=m.tolist(),u=pose_at(t)))
    json.dump(dict(F=M),open(M2+f'../m3/meta{K}.json','w'));print('meta',K,len(M))
else:
    a,b,st=map(int,MODE.split(':'));import os
    for i in range(a,min(b,F24+1),st):
        o=M2+f'../m3/fr{K}/{i:04d}.png'
        if os.path.exists(o) and F>=.8:continue
        t=i/24;q=time.time();pose_at(t);setcam(t);S.render.filepath=o if F>=.8 else M2+f'../m3/pv{K}_{i:04d}.png';bpy.ops.render.render(write_still=True);print('FR',K,i,round(time.time()-q,1),flush=True)
