exec(open(__import__('os').environ['VIDEO_ROOT']+'/mv.py').read())
HC=lambda k:k+R.choice(('hb','hd','hg','hb'));CO=lambda:f'co{R.randrange(4)}'
if K=='V':
    sky('#ff9b45','#c4573a','#2c2b4d',.75);sun((1.36,0,N_-.45),5.5,(1,.62,.32),.02);area((-3,-11,9),(0,5,1),7,4200,(1,.82,.66));G=lambda x,y:.18*math.sin(x*.31+1)+.22*math.sin(y*.23)+max(0,y-9)*.045
    ground((-45,45,-9,95),120,G,mat('gr','#4d5a26',.95,col2='#6d6a2e',cscale=.5))
    for x in(-4.1,-1.1,2.0,5.0):inst0(A['wag'],(x,.7+J(.2),G(x,.7)),1.57+J(.12),.86)
    state(g='aim')
    for i,(x,y) in enumerate(((-3.1,-.55),(-2.2,-.75),(-.45,-.7),(.45,-.5),(1.6,-.8),(2.5,-.5),(3.5,-.7),(-3.9,-.8))):inst(f'co{i%4}aim',(x,y,G(x,y)),N_+J(.25),.86)
    for x in(-3.6,-.9,1.7,4.4):inst(CO()+'aim',(x,.75,G(x,.7)+.75),N_+J(.2),.8)
    inst('co0charge',(-1.75,-2.3,G(-1.7,-2.3)),N_-2.3,.92);inst0(A['fco'],(2.05,-1.35,G(1.15,-1.15)),.15,1.12)
    for r_ in range(16):
        for i in range(14):
            x=(i-6.5)*1.95+J(.4)+(r_%2)*.8;y=26+r_*3.1+J(.7)+abs(x)*.12;state(v=(0,-7.4),g='gal',fall=(.16,(2.2,4.5)) if r_<4 else 0,jit=.04);inst(HC('hus'),(x,y,G(x,y)),J(.08)-.012*x,.88)
    for x,y in((-4.2,34),(3.6,32),(7,40),(-8,41)):state(v=(0,-7.4),g='gal',jit=0);inst('fpl',(x,y,G(x,y)+.8),0,1.15)
    cams([(0,(-.2,-9.6,4.6),(.2,8,1.6)),(4,(-.8,-7.4,4.0),(.2,6,1.3))],31)
if K=='W':  # оборона табору
    sky('#cfd9e6','#8fb2d8','#4a7ab0',.8);sun((.9,.1,-.8),4.6,(1,.90,.72),.02);G=lambda x,y:.15*math.sin(x*.3)+.2*math.sin(y*.21+1)
    ground((-45,45,-14,95),110,G,mat('gr','#5d7a2c',.95,col2='#86853f',cscale=.4))
    for i in range(13):a_=-.95+1.9*i/12;x,y=11*math.sin(a_),-8.5+11*math.cos(a_);inst0(A['wag'],(x,y,G(x,y)),1.57-a_+J(.06),.92)
    state(g='aim')
    for i in range(15):a_=-.95+1.9*(i+.5)/14.5;x,y=9.6*math.sin(a_),-8.5+9.6*math.cos(a_);inst(CO()+'aim',(x,y,G(x,y)),N_-a_,.9)
    for i in range(9):a_=-.8+1.6*i/8;x,y=11*math.sin(a_),-8.5+11*math.cos(a_);inst(CO()+'aim',(x,y,G(x,y)+.8),N_-a_,.85)
    state(g='walk',v=(0,.0))
    for _ in range(12):x,y=R.uniform(-6,6),R.uniform(-6,-1.5);inst(R.choice((CO()+'charge',CO()+'aim','co1charge')),(x,y,G(x,y)),N_+J(.5),.9)
    inst0(A['fco'],(-2.2,-.8,0),.1,1.2);inst0(A['fco'],(4.6,-1.8,0),.1,1.2)
    for x in(-13,-6.5,0,6.5,13):
        for y,p in((15,'pm'),(23,'pk'),(31,'pk')):
            for a in range(6):
                for b in range(4):px,py=x+(a-2.5)*.95+J(.08),y+b*1.3+J(.1);state(v=(0,-1.35),g='walk',fall=(.22,(.6,6)) if y==15 else 0,jit=.02);inst(p,(px,py,G(px,py)),J(.05),.95)
        state(v=(0,-1.35),jit=0);inst('fpl',(x,20.5,G(x,20)),0,1.3)
    TR=trees()
    for _ in range(260):x,y=R.uniform(-50,50),R.uniform(60,80);inst0(R.choice(TR),(x,y,G(x,y)),J(3),R.uniform(2,3.4))
    cams([(0,(-3.4,-13.5,8.2),(.4,8,.4)),(6,(2.2,-12.2,7.0),(0,8,.6))],30)
if K=='N':
    src=open(SP+'be/sc.py').read();a=src.index("if K=='N':");b=src.index("if K=='U':");s=src[a:b]
    def cut(x,y,z=''):
        global s
        i=s.index(x);j=s.index(y,i);s=s[:i]+z+s[j:]
    cut("    y=-2.6\n","    fm=mat('fm'","""    PA=PX
    y=-1.4
    while y<46:
        for sx in(-.62,.05,.70):
            state(v=(0,-.8),jit=0);inst(R.choice(('co0','co1','co2','co3','co1','pe')),(sx+J(.1),y+J(.25),.2),J(.12),.84*R.uniform(.96,1.04));MV[-1]['cv']=1
        y+=1.12
    state(v=(0,-.8),g='slow',jit=0);inst('cozhg',(-.55,-2.0,.2),.12,.92);MV[-1]['cv']=1
    for q in(1.2,14,26):state(v=(0,-.8),jit=0);inst('fco',(.95,q,.2),0,1.0);MV[-1]['cv']=1
""")
    s=s.replace("inst(A['wag']","inst0(A['wag']").replace("inst(R.choice(RD)","inst0(R.choice(RD)").replace("inst(R.choice(LG)","inst0(R.choice(LG)")
    cut("    M=smoke_mats(4,(.55","    area((-5,-12,7)","    c=(-.3,-11.6,5.6)\n");s=s.replace("camera(c,(.15,6,.9),34)","cams([(0,(-1.0,-12.4,6.4),(.2,7,.9)),(8,(.5,-10.6,4.7),(.1,6,1.1))],34)");exec(s)
    def cv(t):
        for m in MV:
            o=m['o'];y=o.location.y;o.location.x=m['p'][0]+PX(y);o.rotation_euler.z+=math.atan2(PX(y+.1)-PX(y-.1),.2)*-1
            if y<-4.2:o.location.z=max(.0,.2+(y+4.2)*-.02)+.12
    ANI.append(cv)
if K=='B':
    H_=np.load(SP+'be/geo/hb.npy');Hf=sampler(H_,44,64);G=lambda x,y:float(Hf(x,y));z=G;terrain('../be/tb.png',44,64,Hf,600,0,0,.95);sky(0,0,0,.75,'#dbe6ee');sun((.8,.35,.6),4.5,(1,.91,.75),.03);TR=trees(5,('#2f5a22','#3f6e28','#28491d'))
    for cx,cy,rx,ry,n in((-17,-12,4,5,100),(18,-6,4,6,130),(16.5,27,6,4,140),(-6,30,13,3.4,240),(-19,24,4,7,140)):
        for _ in range(n):a_=R.uniform(0,6.28);q=R.random()**.5;x,y=cx+rx*q*math.cos(a_),cy+ry*q*math.sin(a_);inst0(R.choice(TR),(x,y,z(x,y)-.05),0,R.uniform(.7,1.2))
    def sq(x,y,nx,ny,fn,rz,s=.42,cav=False,f=None):
        blk(x,y,nx,ny,fn,rz,s,1.45 if cav else 1.0,3.3 if cav else 1.2)
        if f:g=ST['g'];ST['g']='walk';inst(f,(x,y,z(x,y)),0,s*1.7);ST['g']=g
    state(v=(0,.42),jit=0)
    for x in(-3.6,0,3.6):sq(x,-10.6,8,5,lambda b:'pm' if b==4 else 'pk',N_,f='fpl')
    for x in(-2,2.2):sq(x,-14.2,9,4,lambda b:'pm',N_)
    for x,y,v,st in((-8.6,-9.6,(-.02,.95),7.),(-8.8,-14.0,(0,.8),9),(8.6,-9.4,(.05,1.55),9),(8.8,-13.8,(.02,1.35),9)):state(v=v,g='gal',jit=.02,stop=st);sq(x,y,6,3,lambda b:HC('hus'),N_,.42,True,f='fpl')
    for i in range(9):x=-4.8+i*1.2;inst0(A['can'],(x,-7.2,z(x,-7.2)),N_,.5)
    cx,cy=-6.0,7.4;rx,ry=6.3,5.0
    for i in range(44):a_=2*math.pi*i/44;x,y=cx+rx*math.cos(a_),cy+ry*math.sin(a_);inst0(A['wag'],(x,y,z(x,y)),math.atan2(ry*math.cos(a_),-rx*math.sin(a_))-N_/2,.42)
    state(g='aim')
    for x,y in((-9,5.4),(-5.8,4.6),(-2.8,5.6)):sq(x,y,6,4,lambda b:CO()+'aim',0)
    for x,y in((-8.6,9.2),(-4.6,9.2)):sq(x,y,7,4,lambda b:'pe',0,f='fco')
    state(g='slow',v=(0,-.05));sq(-1.0,-.9,7,2,lambda b:HC('coz'),.1,.42,True,f='fco');state(g='aim',fall=(.25,(3,9)));sq(-7.4,-.6,9,4,lambda b:CO()+'aim',0,f=None)
    for x,y in((9.2,8.6),(12.2,13.6),(7.2,14.2)):
        d=Vector((14.6-x,27-y)).normalized();TF=4.0
        for _ in range(26):
            px,py=x+J(2.1),y+J(2.3);state(v=(0,0),g='slow',jit=0);inst(HC('tat'),(px,py,z(px,py)),J(.3),.42);MV[-1]['fl']=(d.x*2.7*R.uniform(.9,1.15),d.y*2.7*R.uniform(.9,1.15),TF+R.uniform(0,.9))
        state(jit=0);inst('fta',(x,y,z(x,y)),0,.72);MV[-1]['fl']=(d.x*2.7,d.y*2.7,TF+.3)
    def flee(t):
        for m in MV:
            if 'fl' in m:
                a,b,t0=m['fl'];q=max(0,t-t0);q=q*q/(q+.6);x,y=m['p'][0]+a*q,m['p'][1]+b*q;o=m['o'];k=min(1,q*2);o.location=(x,y,G(x,y)+(abs(math.sin(t*9+m['ph']))*.05*k))
                if m['m']!='fta':o.rotation_euler=(0,0,m['rz']+k*(math.atan2(a,-b)-m['rz']));o.data=A[f"{m['m']}_{int(m['ph']+(3+8*k)*t)%6}"]
    ANI.append(flee);W_=mat('hw','#ece2cb',.9);RF=mat('rf','#a5432c',.85)
    for _ in range(22):
        x,y=R.uniform(-12.5,-5.5),R.uniform(-23.2,-19.4);w,d=R.uniform(.8,1.2),.6;zz=z(x,y);box('h',(x,y,zz+.25),(w,d,.6),W_,bev=.01);o=obj('rf',[(-w*.54,-d*.58,0),(w*.54,-d*.58,0),(w*.54,d*.58,0),(-w*.54,d*.58,0),(-w*.5,0,.35),(w*.5,0,.35)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],RF,False);o.location=(x,y,zz+.55)
    for k,p in dict(tab=(-6,11.0),tor=(-9,-21),riv=(-9.5,16.4),sty=(6,-19.4)).items():tag(k,(*p,z(*p)+1))
    cams([(0,(0,-35,36),(0,-1.6,0)),(4.4,(.6,-32,33),(.8,-.6,0)),(10.5,(1.8,-26,30),(1.8,3.4,0))],36)
if K=='U':
    S.render.film_transparent=True;sky('#ff8a3c','#ffe2b0','#fff3dc',.9);area((-4,-6,5),(0,0,0),3,900,(1,.9,.8));area((5,-2,2),(0,0,0),3,700,(1,.45,.2));area((0,5,4),(0,0,0),3,700,(1,.6,.3));o=inst0(A['mace'],(0,0,.2),0,1);camera((0,-13,.3),(0,0,-.2),84);ANI.append(lambda t:setattr(o,'rotation_euler',(Quaternion((0,1,0),.42)@Quaternion((0,0,1),t*.7)).to_euler()))
run()
