"""сцени: python sc.py K F samples threads"""
import sys;K,F,SM,TH=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']+'/be');sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']+'/m2')
if K in 'MB':
    import base;from base import *
from bk import *
setup(int(1080*F),int(1920*F),SM,TH);N_=math.pi;MT=mats()
def J(v):return R.uniform(-v,v)
def foot_block(x,y,nx,ny,fn,rz=0,s=.3,gx=.9,gy=1.1,z=lambda x,y:0,j=.05):
    c,q=math.cos(rz),math.sin(rz)
    for a in range(nx):
        for b in range(ny):
            u,v=((a-(nx-1)/2)*gx+J(j))*s,((b-(ny-1)/2)*gy+J(j))*s;px,py=x+c*u-q*v,y+q*u+c*v;inst(fn(b),(px,py,z(px,py)),rz+J(.05),s*R.uniform(.96,1.05))
HC=lambda k:A[k+R.choice(('hb','hd','hg','hb'))]
if K=='T':  # столи з арміями
    sky(0,0,0,.5,'#8d6f5c');sun((.75,.25,-.4),3.2,(1,.9,.76),.05);area((0,-6,14),(0,2,0),8,500,(1,.93,.85))
    box('tb',(0,.6,-.3),(13.4,17.8,.6),mat('tb','#e9e4d8',.35),bev=.12);s=.30
    foot_block(-3.2,3.6,16,20,lambda b:A['pemarch'] if b>=11 else CO('march'),0,s,1.12,1.18)
    foot_block(-3.2,-3.75,12,8,lambda b:HC('tat'),0,s,1.5,3.1)
    foot_block(3.2,4.9,16,13,lambda b:A['pmmarch'] if b<6 else A['pkmarch'],0,s,1.12,1.18);foot_block(3.2,-1.3,12,4,lambda b:HC('hus'),0,s,1.5,3.9)
    for x,f in((-5.6,'fco'),(-1.2,'fco'),(.85,'fpl'),(5.1,'fpl')):inst(A[f],(x,7.55 if x<0 else 7.4,0),0,.42)
    tag('a',(-3.2,-8.2,0));tag('b',(3.2,-8.2,0));tag('c',(-3.2,7.6,1));tag('d',(3.2,7.6,1));camera((0,-18.2,23.0),(0,.2,-.6),36)
if K=='V':  # атака гусарів, захід сонця
    sky('#ff9b45','#c4573a','#2c2b4d',.75);sun((1.36,0,N_-.45),5.5,(1,.62,.32),.02);area((-3,-11,9),(0,5,1),7,4200,(1,.82,.66))
    G=lambda x,y:.18*math.sin(x*.31+1)+.22*math.sin(y*.23)+max(0,y-9)*.045
    ground((-45,45,-9,95),120,G,mat('gr','#4d5a26',.95,col2='#6d6a2e',cscale=.5))
    for i,x in enumerate((-4.1,-1.1,2.0,5.0)):o=inst(A['wag'],(x,.7+J(.2),G(x,.7)),1.57+J(.12),.86)
    P=[(-3.1,-.55,'aim'),(-2.2,-.75,'aim'),(-1.35,-.5,'charge'),(-.45,-.7,'aim'),(.75,-.55,'aim'),(1.6,-.8,'aim'),(2.5,-.5,'aim'),(3.5,-.7,'aim'),(-3.9,-.8,'aim')]
    for i,(x,y,p) in enumerate(P):inst(A[f'co{(2,1,0,3,0,2,1,0,1)[i]}{p}'],(x,y,G(x,y)),N_+J(.25),.86)
    for x in(-3.6,-.9,1.7,4.4):inst(CO('aim'),(x,.75,G(x,.7)+.75),N_+J(.2),.8)
    inst(A['co0charge'],(-1.75,-2.3,G(-1.7,-2.3)),N_-2.3,.92);inst(A['fco'],(1.15,-1.15,G(1.15,-1.15)),.15,1.12)
    for r_ in range(13):
        for i in range(14):
            x=(i-6.5)*1.95+J(.4)+(r_%2)*.8;y=4.9+r_*3.1+J(.7)+abs(x)*.12
            if y>4.4:inst(HC('hus'),(x,y,G(x,y)+abs(J(.12))),J(.1)-.02*x,.88)
    for x,y in((-4.2,12),(3.6,10),(7,17),(-8,19)):inst(A['fpl'],(x,y,G(x,y)+.8),0,1.15)
    M=smoke_mats(4,(1,.84,.68),.75);c=(-.4,-8.8,5.0)
    for _ in range(24):x=R.uniform(-5,6);puff(M,c,(x,R.uniform(1.4,2.4),G(x,2)+R.uniform(.5,1.0)),R.uniform(.3,.6),R)
    for _ in range(46):x=R.uniform(-15,15);y=R.uniform(9,40);puff(M,c,(x,y,G(x,y)+R.uniform(0,.3)),R.uniform(.5,1.1),R)
    camera(c,(.1,6,1.35),31)
if K=='N':  # переправа
    sky('#5b4a55','#25304c','#0a1024',.62);sun((.9,0,-.7),3.0,(.58,.70,1),.03);S.view_settings.exposure=.55
    w=mat('wa','#0d1a24',.09,bump=.25,bscale=1.6);w2=[x for x in w.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0];w2.inputs['Specular IOR Level'].default_value=.6;obj('w',[(-90,-12,0),(90,-12,0),(90,110,0),(-90,110,0)],[(0,1,2,3)],w)
    mud=mat('mud','#2f3320',.95,col2='#3d3b22',cscale=.7);PX=lambda y:.9*math.sin(y*.13)+.2
    def bump(cx,cy,rx,ry,h):o=ball('is',(cx,cy,-.02),(rx,ry,h),mud,seg=28)
    bump(0,-8.6,7.5,5.4,.5)
    for _ in range(26):
        x,y=R.uniform(-16,16),R.uniform(3,46)
        if abs(x-PX(y))>2.4:bump(x,y,R.uniform(.8,2.6),R.uniform(.5,1.4),R.uniform(.08,.2))
    reed=[mat('re%d'%i,c,.9) for i,c in enumerate(('#59612f','#6e6a38','#434d28'))]
    RD=[join([tube('r',[(J(.3),J(.3),0),(J(.35),J(.35),R.uniform(.5,.8)),(J(.6),J(.5),R.uniform(1,1.6))],.022,reed[k],radii=[1,1,.3]) for _ in range(16)]+[ball('ct',(J(.3),J(.3),R.uniform(1.1,1.5)),(.035,.035,.14),MT['brown'],seg=8) for _ in range(3)],f'rd{k}') for k in range(3)]
    for _ in range(420):
        x,y=R.uniform(-17,17),R.uniform(-5.5,40)
        if abs(x-PX(y))>1.75+max(0,-y)*.25:inst(R.choice(RD),(x,y,-.05),J(3),R.uniform(.6,1.1))
    wd=[MT['wood'],mat('w3','#6d4a2a',.85),mat('w4','#4c3420',.9)];LG=[join([tube('l',[(-1.25,0,0),(1.25,0,0)],.10,wd[k])],f'lg{k}') for k in range(3)]
    for i in range(210):y=-4.4+i*.205;o=inst(R.choice(LG),(PX(y)+J(.12),y,.10+J(.03)),J(.07),R.uniform(.9,1.08))
    for y,sx,rz in((3.5,-1.75,.25),(9,1.8,2.9),(15,-1.8,.1),(22,1.8,3.3),(30,-1.8,.2)):inst(A['wag'],(PX(y)+sx,y,-.28),rz,.86)
    y=-2.6
    inst(A['cozhg'],(PX(-3.3)-1.0,-3.6,.28),.62,.92)
    while y<37:
        for sx in(-.62,.05,.70):
            if y>-1.5 or sx>9:
                p=R.random();m=CO('march') if p<.72 else A['pemarch'];inst(m,(PX(y)+sx+J(.1),y+J(.25),.2),J(.12),.84*R.uniform(.96,1.04))
        y+=1.12
    inst(A['fco'],(PX(-.6)+.95,-1.4,.15),-.2,1.0);inst(A['fco'],(PX(12),12,.2),0,1.0);inst(A['fco'],(PX(24),24,.2),0,1.0)
    fm=mat('fm','#ff9a2e',.5,emit=26)
    for y,sx in((-1.7,-.95),(2.6,1.05),(7.2,-1.05),(12.5,1.05),(18.5,-1.0),(25,1.0),(33,-1)):
        x=PX(y)+sx;T_=tube('t',[(x,y,.6),(x,y,2.35)],.035,MT['wood']);q=ball('f',(x,y,2.55),(.10,.10,.20),fm,seg=12);l=D.lights.new('p','POINT');l.energy=95;l.color=(1,.55,.2);l.shadow_soft_size=.15;o=link(D.objects.new('p',l));o.location=(x,y-.15,2.6);tag(f't{y}',(x,y,2.6))
    g=mat('gb','#1c2118',1);ground((-90,90,47,100),50,lambda x,y:min(2.6,(y-46)*.12)+.5*math.sin(x*.2),g)
    for x in(-15,-9.5,-4,3,8.5,14):
        l=D.lights.new('p','POINT');l.energy=1500;l.color=(1,.42,.12);l.shadow_soft_size=1;o=link(D.objects.new('p',l));o.location=(x,49,3);tag(f'fire{x}',(x,50,.8));inst(A['wag'],(x+1,48.5,.4),J(1),1.5)
    M=smoke_mats(4,(.55,.36,.30),.42);c=(-.3,-11.6,5.6)
    for _ in range(46):puff(M,c,(R.uniform(-24,24),R.uniform(48,60),R.uniform(3,13)),R.uniform(2,4.5),R)
    M2_=smoke_mats(4,(.36,.44,.58),.30)
    for _ in range(26):x=R.uniform(-13,13);puff(M2_,c,(x,R.uniform(16,42),R.uniform(.2,.9)),R.uniform(1.2,2.6),R)
    area((-5,-12,7),(0,-2,1),5,1300,(.75,.82,1));camera(c,(.15,6,.9),34)
if K=='U':  # булава
    S.render.film_transparent=True;sky('#ff8a3c','#ffe2b0','#fff3dc',.9);area((-4,-6,5),(0,0,0),3,900,(1,.9,.8));area((5,-2,2),(0,0,0),3,700,(1,.45,.2));area((0,5,4),(0,0,0),3,700,(1,.6,.3));o=inst(A['mace'],(0,0,.2),0,1);o.rotation_euler=(0,.42,0);camera((0,-13,.3),(0,0,-.2),84)
if K=='M':
    J_=json.load(open(BE+'geo/m.json'));a=np.load(BE+'geo/h.npy');wd,ht=J_['wd'],J_['ht'];Hf=sampler(a,wd,ht);z=lambda x,y:float(Hf(x,y));terrain('../be/tm.png',wd,ht,Hf,1000)
    sky(0,0,0,.75,'#dfe6e2');sun((.95,-.2,-.75),4.4,(1,.92,.74),.02);P=lambda q:(J_['pt'][q][0],J_['pt'][q][1])
    AC['ta']=('#e08a12','#ffe08a');AC['en']=('#d3122a','#ffb08a')
    for k,(x,y) in J_['pt'].items():tag(k,(x,y,z(x,y)+.1))
    dy=P('be')[1]-(-0.854);camera((-1.0,-33.5+dy,62),(-1.0,-3.8+dy,0),35)
if K=='B':
    H_=np.load(BE+'geo/hb.npy');Hf=sampler(H_,44,64);z=lambda x,y:float(Hf(x,y));terrain('../be/tb.png',44,64,Hf,700,0,0,.95);AC['ta']=('#e08a12','#ffe08a');AC['en']=('#b01220','#ff9a5c')
    sky(0,0,0,.75,'#dbe6ee');sun((.8,.35,.6),4.5,(1,.91,.75),.03);z0=lambda x,y:z(x,y)
    LF=[mat('lf'+str(i),c,.9) for i,c in enumerate(('#2f5a22','#3f6e28','#28491d'))];TR=[join([tube('t',[(0,0,0),(0,0,.5)],.06,MT['wood'])]+[ball('l',(J(.18),J(.18),.55+R.uniform(0,.45)),R.uniform(.24,.34),LF[k%3],seg=10) for _ in range(5)],f'tr{k}') for k in range(5)]
    def wood(cx,cy,rx,ry,n):
        for _ in range(n):a_=R.uniform(0,6.28);q=R.random()**.5;x,y=cx+rx*q*math.cos(a_),cy+ry*q*math.sin(a_);inst(R.choice(TR),(x,y,z(x,y)-.05),0,R.uniform(.8,1.4))
    wood(-17,-12,4,5,130);wood(18,-6,4,6,170);wood(16.5,27,6,4,170);wood(-6,30,13,3.4,300);wood(-19,24,4,7,170)
    def sq(x,y,nx,ny,fn,rz,s=.42,cav=False,f=None,**k):
        foot_block(x,y,nx,ny,fn,rz,s,1.45 if cav else 1.0,3.3 if cav else 1.2,z)
        if f:inst(A[f],(x,y,z(x,y)),0,s*1.7)
    # поляки знизу, дивляться вгору
    for x in(-3.6,0,3.6):sq(x,-10.6,8,5,lambda b:A['pmaim'] if b==0 else A['pkmarch'],N_,f='fpl')
    for x in(-2,2.2):sq(x,-14.2,9,4,lambda b:A['pmmarch'],N_)
    for x,y in((-8.6,-9.6),(-8.8,-14.0),(8.6,-9.4),(8.8,-13.8)):sq(x,y,6,3,lambda b:HC('hus'),N_,.42,True,f='fpl')
    for i in range(9):x=-4.8+i*1.2;inst(A['can'],(x,-7.6,z(x,-7.6)),N_,.5)
    # козацький табір
    cx,cy=-6.0,7.4;rx,ry=6.3,5.0
    for i in range(44):
        a_=2*math.pi*i/44;x,y=cx+rx*math.cos(a_),cy+ry*math.sin(a_);inst(A['wag'],(x,y,z(x,y)),math.atan2(ry*math.cos(a_),-rx*math.sin(a_))-N_/2,.42)
    for x,y in((-9,5.4),(-5.8,4.6),(-2.8,5.6)):sq(x,y,6,4,lambda b:CO('aim' if b==0 else 'march'),0,f='fco')
    for x,y in((-8.6,9.2),(-4.6,9.2)):sq(x,y,7,4,lambda b:A['pemarch'],0)
    sq(-1.0,-.9,7,2,lambda b:HC('coz'),.1,.42,True,f='fco');sq(-7.4,-.6,9,4,lambda b:CO('aim' if b==0 else 'march'),0,f='fco')
    # татари тікають
    for x,y,rz in((9.2,8.6,N_-.5),(12.2,13.6,N_-.55),(7.2,14.2,N_-.35)):
        for _ in range(26):px,py=x+J(2.1),y+J(2.3);inst(HC('tat'),(px,py,z(px,py)),rz+J(.25),.42)
        inst(A['fta'],(x,y,z(x,y)),0,.72)
    sweep([(-9.2,-7.0),(-10.4,-4),(-8.8,-1.6)],1.3,'fr',Hf,up=.25,fade=.45);sweep([(8.8,-6.6),(9.6,-1),(9.0,5.0)],1.4,'fr',Hf,up=.25,fade=.45);sweep([(11.0,15.6),(13.6,19.4),(14.4,25.4)],1.6,'ta',Hf,up=.3,fade=.5)
    WALL=mat('hw','#ece2cb',.9);RF=mat('rf','#a5432c',.85)
    for _ in range(22):
        x,y=R.uniform(-12.5,-5.5),R.uniform(-23.2,-19.4);w,d=R.uniform(.8,1.2),.6;zz=z(x,y);box('h',(x,y,zz+.25),(w,d,.6),WALL,bev=.01);o=obj('rf',[(-w*.54,-d*.58,0),(w*.54,-d*.58,0),(w*.54,d*.58,0),(-w*.54,d*.58,0),(-w*.5,0,.35),(w*.5,0,.35)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],RF,False);o.location=(x,y,zz+.55)
    M=smoke_mats(4,(1,.97,.92),.8);c=(0,-35,36)
    for _ in range(30):x=R.uniform(-5.4,5.4);puff(M,c,(x,-6.4+J(.7),z(x,-6)+.6),R.uniform(.4,.9),R)
    for _ in range(22):x=R.uniform(-9.6,-5);puff(M,c,(x,-2.2+J(.5),z(x,-2)+.5),R.uniform(.35,.7),R)
    for k,p in dict(pol=(0,-12.4),vys=(-10.4,-11.6),pot=(10.6,-11.2),tab=(-6,11.0),coz=(-7.4,.8),kin=(-1,1.2),tat=(9.6,12.2),tor=(-9,-21),riv=(-14,13),sty=(6,-22.6),bri=(-6.5,17)).items():tag(k,(*p,z(*p)+1))
    camera(c,(0,-1.2,0),36)
C.view_layer.update();M_=S.camera.calc_matrix_camera(C.evaluated_depsgraph_get(),x=S.render.resolution_x,y=S.render.resolution_y)@S.camera.matrix_world.inverted();json.dump(dict(M=[list(r) for r in M_],wd=wd,ht=ht,pt={k:list(v) for k,v in J_['pt'].items()}),open(__import__('os').environ['VIDEO_ROOT']+'/f1/pM.json','w'));BE=__import__('os').environ['VIDEO_ROOT']+'/f1/';rend('pM')
