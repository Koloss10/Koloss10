"""сцени у вигляді телесеріалу: python sc.py K F samples threads"""
import sys;K,F,SM,TH=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);SP=__import__('os').environ['VIDEO_ROOT']+'/';sys.path.insert(0,SP+'kr');sys.path.insert(0,SP+'m2')
if K in 'MB':
    import base;from base import *
from bk import *
setup(int(1080*F),int(1920*F),SM,TH);N_=math.pi;MT=mats();S.render.film_transparent=True
def J(v):return R.uniform(-v,v)
HR=('hbay','hbay','hche','hblk','hgry');HC=lambda k:A[k+R.choice(HR)+R.choice('01')];CO=lambda w:A[f'co{R.randrange(4)}{w}'];flat=lambda x,y:0
def blk(x,y,nx,ny,fn,rz=0,s=1.,gx=.9,gy=1.2,z=flat,j=.06):
    c,q=math.cos(rz),math.sin(rz)
    for a in range(nx):
        for b in range(ny):u,v=((a-(nx-1)/2)*gx+J(j))*s,((b-(ny-1)/2)*gy+J(j))*s;px,py=x+c*u-q*v,y+q*u+c*v;inst(fn(b),(px,py,z(px,py)),rz+J(.05),s*R.uniform(.95,1.05))
def trees(n=5,c=('#2c4420','#38532a','#243a1c')):
    LF=[mat('lf%d'%i,q,.95) for i,q in enumerate(c)];return [join([tube('t',[(0,0,0),(0,0,.6)],.06,MT['wood'])]+[ball('l',(J(.2),J(.2),.6+R.uniform(0,.7)),R.uniform(.22,.36),LF[(k+i)%3],seg=8) for i in range(6)],f'tr{k}') for k in range(n)]
if K=='T':
    sky(0,0,0,.42,'#c9c4c0');sun((.6,.2,-.4),2.6,(1,.96,.9),.05);area((0,-4,15),(0,1,0),7,700,(1,.97,.93));s=.18
    box('tb',(0,-10,-.3),(60,40.6,.6),mat('tb','#e9e7e2',.45),bev=.1)
    blk(-3.1,5.0,25,40,lambda b:CO('musk') if b<26 else A['pescy'],0,s,1.12,1.18);blk(-3.1,-4.5,20,15,lambda b:HC('tat'),0,s,1.4,3.0)
    blk(3.1,6.6,25,24,lambda b:A['plmusk'] if b<14 else A['plpike'],0,s,1.12,1.18);blk(3.1,-.8,20,10,lambda b:HC('hus'),0,s,1.4,4.2)
    tag('a',(-3.1,-9,0));tag('b',(3.1,-9,0));tag('e',(0,10.3,0));camera((0,-19.6,21.0),(0,-2.0,-.6),39)
if K=='H':
    sky(0,0,0,.8,'#c4d6ee');sun((.9,.1,.9),4.2,(1,.93,.8),.02);G=lambda x,y:.35*math.sin(x*.12+1)+.3*math.sin(y*.10)+4.4*math.exp(-((y-88)/22)**2)*(1+.45*math.sin(x*.045+.8))
    ground((-70,70,-14,120),150,G,mat('gr','#5a5a2c',.97,col2='#7f6f3a',cscale=.25))
    for x in(-21,-10.5,0,10.5,21):
        for y in(2,15,28,41):
            blk(x,y,9,7,lambda b:CO('musk' if b%3 else 'pike'),N_,1.,.98,1.35,G)
            for q in(-1.6,1.6):inst(A['fco'],(x+q,y+5.6,G(x,y+5)),.1,1.1)
    for x in(-36,36):
        for y in(14,32,50):blk(x,y,8,5,lambda b:HC('coz'),N_,1.,1.7,3.6,G,.2);inst(A['fco'],(x,y+9,G(x,y+9)),0,1.4)
    TR=trees()
    for _ in range(900):x=R.uniform(-75,75);y=R.uniform(80,96);inst(R.choice(TR),(x,y,G(x,y)-.1),J(3),R.uniform(1.1,1.9))
    camera((4.5,-22,11.5),(-1,16,2.6),32)
if K=='V':
    sky(0,0,0,.7,'#c8b496');sun((.75,.1,2.2),5.6,(1,.82,.58),.03);G=lambda x,y:.4*math.sin(x*.2)+.35*math.sin(y*.17+1);ground((-45,45,-34,80),130,G,mat('gr','#4c5320',.97,col2='#73652c',cscale=.35))
    for x,y in((-8.5,-7),(0,-8.5),(8.5,-7)):blk(x,y,11,2,lambda b:CO('aim'),N_,1.,.68,1.3,G);blk(x,y-4.6,9,5,lambda b:CO('musk' if b%2 else 'pike'),N_,1.,.85,1.2,G);inst(A['fco'],(x,y-1.9,G(x,y)),0,1.3)
    for i in range(8):x=-12.6+i*3.6;inst(A['wag'],(x,-4.6+J(.2),G(x,-4.6)),1.57+J(.1),1.)
    for cx,a in((-8,-.16),(1,.02),(10,.2)):
        for r_ in range(15):
            for i in range(5):y=2.4+r_*3.7+J(.9)+abs(i-2)*1.2;x=cx+(i-2)*1.75+J(.4)-a*0+math.sin(a)*(y)*1.0;inst(HC('hus'),(x,y,G(x,y)),J(.12)-a,1.)
        inst(A['fpl'],(cx,9,G(cx,9)+.8),0,1.5)
    M=smoke_mats(4,(1,.80,.56),.6);c=(1.5,-25,19)
    for _ in range(46):x=R.uniform(-13,13);puff(M,c,(x,R.uniform(-5,-1.2),G(x,-3)+R.uniform(.6,1.6)),R.uniform(.5,1.2),R)
    camera(c,(0,3.5,0),31)
if K=='S':
    sky(0,0,0,.62,'#b98a4c');sun((1.28,0,N_-.5),6.0,(1,.66,.28),.02);G=lambda x,y:2.6*math.exp(-((x/7)**2+((y-9)/6)**2))+.3*math.sin(x*.2)+.25*math.sin(y*.2)
    ground((-70,70,-14,120),160,G,mat('gr','#36491a',.97,col2='#55601f',cscale=.9))
    for x,y,rz,k in((-3.0,9.2,.3,'tat'),(-1.0,8.4,-.5,'tat'),(1.0,8.6,.6,'tat'),(2.9,9.4,-.2,'tat')):inst(A[k+('hgry1' if x==-1 else 'hblk1')],(x,y,G(x,y)),N_/2+rz,1.)
    inst(A['fta'],(-2.0,9.8,G(-2,9.8)),0,1.4);inst(A['fta'],(2.0,9.9,G(2,9.9)),0,1.3)
    for sd in(-1,1):
        for r_ in range(9):
            for i in range(15):x=sd*(6.4+i*1.9)+J(.5);y=13+r_*3.6+J(1.0)-i*.3;inst(A['tat'+R.choice(HR)+'1'],(x,y,G(x,y)),N_+J(.2),1.)
        for q in(12,20):inst(A['fta'],(sd*q,18,G(sd*q,18)+.6),0,1.5)
    camera((.6,-15,5.0),(0,9,3.6),36)
if K=='N':
    sky(0,0,0,1.1,'#dfe8f0');sun((1.0,.0,-.6),2.4,(1,.96,.9),.2);w=mat('wa','#8fb0c8',.10,bump=.18,bscale=1.2);obj('w',[(-90,-20,0),(90,-20,0),(90,130,0),(-90,130,0)],[(0,1,2,3)],w)
    reed=[mat('re%d'%i,c,.95) for i,c in enumerate(('#6d7a3e','#837d4a','#566436'))];RD=[join([tube('r',[(J(.4),J(.4),0),(J(.5),J(.5),R.uniform(.5,.8)),(J(.8),J(.7),R.uniform(1,1.7))],.02,reed[k],radii=[1,1,.3]) for _ in range(22)],f'rd{k}') for k in range(3)];mud=mat('mud','#5f6238',.97,col2='#7d774c',cscale=.6)
    PX=lambda y:6.5-.62*y+.012*y*y+.9*math.sin(y*.2)
    for cx,cy,rx,ry in((-9,6,5,1.6),(-11,17,7,1.8),(13,20,8,2.2),(9,33,9,2),(-14,34,9,2.2),(9.5,3,3.5,1.2),(-4.5,-4.5,3.2,1.0)):
        ball('is',(cx,cy,-.03),(rx,ry,.16),mud,seg=28)
        for _ in range(int(rx*ry*9)):a_=R.uniform(0,6.28);q=R.random()**.5;x,y=cx+rx*1.1*q*math.cos(a_),cy+ry*1.2*q*math.sin(a_);abs(x-PX(y))>1.6 and inst(R.choice(RD),(x,y,.02),J(3),R.uniform(.7,1.15))
    wd=[MT['wood'],mat('w3','#7d6040',.9),mat('w4','#5a4430',.9)];LG=[join([tube('l',[(-1.3,0,0),(1.3,0,0)],.09,wd[k])],f'lg{k}') for k in range(3)];y=-9.
    def ang(y):return math.atan2(1,(PX(y+.1)-PX(y))/.1)-N_/2
    while y<52:inst(R.choice(LG),(PX(y)+J(.1),y,.09+J(.03)),ang(y)+J(.08),R.uniform(.9,1.1));y+=.15
    y=-8.
    while y<51:
        for sx in(-.62,.08,.72):
            if R.random()<.88:inst(CO(R.choice(('musk','musk','pike'))) if R.random()<.62 else A[R.choice(('pescy','pemusk'))],(PX(y)+sx+J(.12),y+J(.3)+sx*.3,.18),ang(y)+J(.15),R.uniform(.94,1.05))
        y+=1.05
    for y in(-3.,11.,26.):inst(A['fco'],(PX(y)+.9,y,.2),0,1.15)
    for y,sx in((2,2.2),(16,-2.2),(29,2.3)):inst(A['wag'],(PX(y)+sx,y,-.35),J(1),1.)
    TR=trees(5,('#6f7f62','#7b8a6c','#647458'))
    for _ in range(260):inst(R.choice(TR),(R.uniform(-60,60),R.uniform(62,74),0),J(3),R.uniform(2.4,4))
    camera((-1.0,-14.5,7.6),(.8,9.5,.9),36)
if K=='U':
    sky('#7a4a2a','#e8d6b4','#fff8ea',.8);area((-4,-6,5),(0,0,0),3,800,(1,.96,.88));area((5,-2,2),(0,0,0),3,420,(1,.55,.28));area((0,5,4),(0,0,0),3,500,(1,.8,.55));inst(A['mace'],(0,0,1.0),.35,1);camera((0,-13,.3),(0,0,0),78)
if K=='M':
    J_=json.load(open(SP+'be/geo/m.json'));a=np.load(SP+'be/geo/h.npy');wd,ht=J_['wd'],J_['ht'];Hf=sampler(a,wd,ht);z=lambda x,y:float(Hf(x,y));terrain('../be/tm.png',wd,ht,Hf,1000);sky(0,0,0,.7,'#dfe6e2');sun((1.05,-.2,-.75),4.4,(1,.93,.72),.02);P=lambda q:np.array(J_['pt'][q][:2])
    from scipy.interpolate import CubicSpline
    for k,L in dict(p=('war','lub','sok','be1'),c=('chy','bic','zby','be2'),t=('bah','per','um','ter','be3')).items():
        p=np.array([P(q) for q in L]);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        for i,(x,y) in enumerate(CubicSpline(t,p)(np.linspace(0,t[-1],60))):tag(f'_{k}{i:02d}',(x,y,z(x,y)+.12))
    for k,(x,y) in J_['pt'].items():tag(k,(x,y,z(x,y)+.1))
    camera((2.6,-41,50),(.6,-7.4,0),37.5)
if K=='B':
    Hf=sampler(np.load(SP+'be/geo/hb.npy'),44,64);z=lambda x,y:float(Hf(x,y));terrain('../kr/tb.png',44,64,Hf,700,0,0,.95);sky(0,0,0,.75,'#dbe6ee');sun((.85,.35,.6),4.2,(1,.95,.78),.03);TR=trees(5,('#1f5a24','#2c6e2c','#184a20'))
    for cx,cy,rx,ry,n in((-17,-12,4,5,110),(18,-6,4,6,130),(16.5,27,6,4,150),(-6,30,13,3.4,240),(-19,24,4,7,140)):
        for _ in range(n):a_=R.uniform(0,6.28);q=R.random()**.5;x,y=cx+rx*q*math.cos(a_),cy+ry*q*math.sin(a_);inst(R.choice(TR),(x,y,z(x,y)-.05),0,R.uniform(.6,1.0))
    BR={k:join([box('q',(i*.115-.46,0,.16),(.10,.24,.32),mat('b'+k,c,.6),bev=.01) for i in range(9)],'bar'+k) for k,c in dict(g='#1d7a3a',d='#14502a',r='#8e2f1c',o='#cf6a1a',t='#d8932a').items()}
    def bars(x,y,nx,ny,k,rz=0,s=1.,gx=1.22,gy=.62):blk(x,y,nx,ny,lambda b:BR[k],rz,s,gx,gy,z,.02)
    for x in(-3.9,0,3.9):bars(x,-10.4,3,5,'g');bars(x,-14.4,3,4,'d')
    for sd in(-1,1):bars(sd*9.0,-9.8,3,7,'g',sd*.12);bars(sd*9.4,-15.6,3,5,'d',sd*.12)
    cx,cy,rx,ry=-6.0,7.4,6.3,5.0
    for i in range(64):a_=2*N_*i/64;x,y=cx+rx*math.cos(a_),cy+ry*math.sin(a_);inst(A['wag'],(x,y,z(x,y)),math.atan2(ry*math.cos(a_),-rx*math.sin(a_))-N_/2,.30)
    for x,y in((-9,5.6),(-5.8,4.6),(-2.7,5.6),(-8,9.4),(-4.2,9.4)):bars(x,y,2,4,'r')
    bars(-7.6,-1.0,3,3,'r',.08);bars(-2.6,-.6,3,3,'r',-.06)
    for r_,q in((3.0,'t'),(4.0,'o'),(5.0,'t')):
        for i in range(int(r_*3.4)):a_=-.3+2.9*i/(r_*3.4-1);x,y=9.6-r_*math.cos(a_-.6),10.6+r_*.8*math.sin(a_-.6);inst(BR[q],(x,y,z(x,y)),a_*-1+.6+N_/2,1.)
    W_=mat('hw','#ece2cb',.9);RF=mat('rf','#a5432c',.85)
    for _ in range(30):x,y=R.uniform(-12.8,-5.2),R.uniform(-24.4,-20.6);w=R.uniform(.7,1.1);zz=z(x,y);box('h',(x,y,zz+.2),(w,.55,.5),W_,bev=.01);o=obj('rf',[(-w*.54,-.32,0),(w*.54,-.32,0),(w*.54,.32,0),(-w*.54,.32,0),(-w*.5,0,.32),(w*.5,0,.32)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],RF,False);o.location=(x,y,zz+.45)
    for k,p in dict(pol=(0,-12.4),vys=(-9.2,-12.6),pot=(9.2,-12.6),tab=(-6,13.0),tat=(9.6,14.8),tor=(-9,-22),riv=(-14.6,9),riv2=(-7,16.6),sty=(1,-19.4),sty2=(12,-19.4),a0=(-10.4,-6.9),a1=(-9.6,-2.2),b0=(9.0,-6.6),b1=(9.4,5.0),c0=(10.8,15.8),c1=(14.4,25.4)).items():tag(k,(*p,z(*p)+.6))
    camera((0,-29,39),(0,.6,0),35)
rend('s'+K if F<.8 else 'f'+K)
