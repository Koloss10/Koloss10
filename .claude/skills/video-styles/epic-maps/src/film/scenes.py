MP={}
def mp(k):
    if k not in MP:MP[k]=Map(k)
    return MP[k]
wel,blu,nap,ora,hil,uxb,pic,zie,pir,thi,bul,erl,rei,van,ger,lob,dro,gro,napW,welW,uxbW,ora2,rei2,lob2,mil,kel=[getattr(CD,n) for n in 'wel blu nap ora hil uxb pic zie pir thi bul erl rei van ger lob dro gro napW welW uxbW ora2 rei2 lob2 mil kel'.split()]
C=CD.C;bar=C('bar','ru','БАРКЛАЙ','Росія','усього 150 000');sch=C('sch','at','ШВАРЦЕНБЕРГ','Австрія і союзники','усього 210 000');ney=C('ney','fr','НЕЙ','ліве крило',(34500,7300,88));neyA=C('ney','fr','НЕЙ','веде атаки','на полі бою');gro2=C('gro','fr','ГРУШІ','праве крило','33 000 і 110 гармат');gro3=C('gro','fr','ГРУШІ','пішов на Вавр','33 000 і 110 гармат')
bluW=C('blu','pr','БЛЮХЕР','армія Пруссії','підійшло 48 000')
TY=214;BX=(14,944)
def head(F,t,ti,sub):q=eo((t-.05)/.4);blit(F,title_sp(ti,sub),540,140-(1-q)*70,q)
def bot(F,t,rs,yb=1512):rows_draw(F,t,yb-sum(r[1]+8 for r in rs),rs,*BX,True)
def top(F,t,rs):rows_draw(F,t,TY+14,rs,10,1070,False)
def mass(m,P,nx,ny,sz,f,side,up=.45,a=1.):
    c,L=smoothp(P,120);x,y=c[int(min(1,max(0,f))*119)];return [(side,x+(i-(nx-1)/2)*sz*1.12,y+(j-(ny-1)/2)*sz*.76,0,sz,up,a) for i in range(nx) for j in range(ny)],(x,y+ny*sz*.42)
def s_E(t):
    m=mp('E');v=kf([(0,(1.30,430,820)),(2.6,(1.10,560,800)),(7.6,(1.02,560,815))],t);F=m.bg(v);L=m.L;B=[];T=[]
    A=[('en',[L(-.2,51.45),L(1.3,51.65),L(2.9,51.35),L(3.75,50.95)],.95,2.9,(3,3,.44),.55,93000,''),('pr',[L(8.6,51.9),L(7.4,51.6),L(6.2,50.95),L(5.1,50.55)],1.2,3.3,(4,3,.44),.42,122000,''),('ru',[L(16.,50.6),L(13.2,50.45),L(10.2,50.25),L(8.0,49.85),L(6.6,49.35)],1.5,3.8,(5,3,.48),.62,150000,''),('at',[L(15.5,48.1),L(12.4,48.35),L(9.6,48.35),L(7.6,48.55),L(5.6,48.45)],1.8,4.3,(7,3,.48),.62,210000,''),('at',[L(12.2,45.2),L(9.6,45.15),L(7.6,45.2),L(6.2,45.55),L(4.95,45.85)],1.1,4.8,(3,2,.44),.50,50000,'ФРІМОН')]
    for s,P,w,t0,g,ff,men,nm in A[::-1]:
        q=ez((t-t0)/1.7)
        if q>0:m.arrow(F,P,w,s,q,t,up=.24);b,p=mass(m,P,*g,ff*min(1,q*1.05)*.98+.02*min(1,(t-t0)/4),s,a=min(1,q*4));B+=b;T.append((*m.at(*p,.95),s,'',nm,round(men*min(1,q*1.6)/1000)*1000,0,min(1,q*3)))
    q=eo((t-.35)/.5)
    P=[L(2.4,48.85),L(3.0,49.35),L(3.35,49.75)];b,p=mass(m,P,4,3,.52,ez((t-.6)/2.2),'fr',.5+(1-q)*1.5,q);B+=b;T.append((*m.at(*p,1.0),'fr','','НАПОЛЕОН',124000,0,q))
    for (lo,la),nm,t0 in(((7.35,47.85),'РАПП',5.0),((4.35,45.35),'СЮШЕ',5.2)):
        q=eo((t-t0)/.4)
        if q>0:b,p=mass(m,[L(lo,la),L(lo+.01,la)],2,1,.42,0,'fr',.4,q);B+=b;T.append((*m.at(*p,.9),'fr','',nm,20000,0,q))
    m.boxes(F,B);m.labels(F,{'Париж':'l','Брюссель':'r'});vign(F);pills_draw(F,T,1.12,ymin=430,ymax=1380)
    head(F,t,'УСІ ПРОТИ НАПОЛЕОНА','червень 1815');top(F,t,[([wel,blu],96,3.0),([bar,sch],96,3.9)]);bot(F,t,[([nap],108,.7)]);return F
def cols(m,F,t,LL,B,T,flow):
    """LL: (шлях,бік,n,розмір,ширина стрілки,поч.голови,кін.голови,t0,t1,людей,номер,імʼя,wide,fade,де ярлик)"""
    for P,s,n,sz,w,h0,h1,t0,t1,men,num,nm,wd,arr,at_ in LL:
        q=ez((t-t0)/(t1-t0));hd=h0+(h1-h0)*q;aq=ez((t-t0+.25)/((t1-t0)*.8))
        if arr:m.arrow(F,P,w,s,h0*.0+max(hd,(hd+.10)*aq if arr==1 else aq),flow,up=.08,fade=.22,a=min(1,max(0,(t-t0+.3)/.3)))
        c=m.column(P,s,n,sz,hd-.0,wd,a=min(1,max(0,(t-t0+.6)/.3)) if t0>.7 else 1);B+=c
        if men and c:_,x,y,*_r=c[int(at_*(len(c)-1))];T.append((*m.at(x,y,sz*1.6),s,num,nm,men,0,c[0][-1]))
def s_T(t):
    m=mp('T');v=kf([(0,(1.22,545,900)),(3.2,(1.0,545,945)),(4.4,(1.0,545,925)),(7.2,(1.13,560,850))],t);F=m.bg(v);B=[];T=[];D=lambda *p:m.dens(p,lin=False);z=.44;w=.62
    G=[([(4.12,50.60)],4,3,26700,'I','ОРАНСЬКИЙ','en'),([(3.72,50.70)],4,3,25800,'II','ГІЛЛ','en'),([(3.98,50.90)],4,2,16400,'К','АКСБРИДЖ','en'),([(4.40,50.95)],5,2,21500,'Р','РЕЗЕРВ','en'),([(4.66,50.47)],4,3,32500,'I','ЦІТЕН','pr'),([(4.98,50.56)],4,3,33000,'II','ПІРХ','pr'),([(5.12,50.28)],5,2,25000,'III','ТІЛЬМАН','pr'),([(5.42,50.70)],4,3,32000,'IV','БЮЛОВ','pr')]
    for i,([p],nx,ny,men,num,nm,s) in enumerate(G):
        q=eo((t-.5-i*.09)/.35);b,o=mass(m,[m.L(*p),m.L(p[0]+.01,p[1])],nx,ny,z,0,s,.16+(1-q),q);B+=b;T.append((*m.at(*o,.5),s,num,nm,men,0,q))
    cols(m,F,t,[(D((3.40,50.42),(3.72,50.33),(3.98,50.29),(4.16,50.29)),'fr',8,z,w,.35,.88,.2,4.2,19400,'I',"Д'ЕРЛОН",2,1,.3),(D((3.55,50.16),(3.82,50.17),(4.08,50.235),(4.20,50.265)),'fr',8,z,w,.35,.86,.3,4.2,22700,'II','РЕЙЛЬ',2,1,.6),(D((3.58,49.56),(3.80,49.76),(4.02,49.98),(4.17,50.17)),'fr',4,z,w,.16,.84,.5,4.6,9300,'VI','ЛОБО',2,1,.5),(D((3.95,49.45),(4.10,49.70),(4.21,49.93),(4.24,50.11)),'fr',8,z,w,.22,.84,.4,4.6,20800,'Г','ГВАРДІЯ',2,1,.6),(D((4.58,49.86),(4.47,50.0),(4.32,50.13),(4.26,50.21)),'fr',6,z,w,.30,.84,.3,4.2,16800,'III','ВАНДАМ',2,1,.5),(D((5.55,49.50),(5.10,49.72),(4.74,49.98),(4.58,50.17)),'fr',6,z,w,.35,.88,.3,4.4,14900,'IV','ЖЕРАР',2,1,.5)],B,T,t)
    q=ez((t-4.3)/1.7)
    if q>0:m.arrow(F,[m.L(4.36,50.245),m.L(4.42,50.42),m.L(4.46,50.60),m.L(4.43,50.80)],1.5,'fr',q,t,up=.32,fade=.25)
    m.boxes(F,B);m.labels(F,{'Брюссель':'t','Шарлеруа':'r','Намюр':'r','Бомон':'r','Льєж':'t'});vign(F);pills_draw(F,T,.92,ymin=350)
    head(F,t,'НАПОЛЕОН ЗБИРАЄ АРМІЮ','6–14 червня 1815');top(F,t,[([wel,blu],96,.3)]);bot(F,t,[([nap,gro],92,.2),([erl,rei,van],80,.6),([ger,lob,dro],80,.9)]);return F
def loss_tag(F,p,txt,a,s=1.):
    sp=sprite(('loss',txt),lambda:canvas(OS(34).getlength(txt)+40,64,lambda L:(ImageDraw.Draw(L).rounded_rectangle((3*SS,5*SS,L.width-3*SS,L.height-5*SS),10*SS,fill=(150,18,14,235),outline='#ffe0c8',width=2*SS),ImageDraw.Draw(L).text((L.width/2,L.height/2),txt,font=OS(34*SS),fill='#fff',anchor='mm'))));blit(F,sp,*p,a,s)
def s_R(t):
    m=mp('R');v=kf([(0,(1.16,520,960)),(2.8,(1.02,540,870)),(5.6,(1.05,560,850)),(6.8,(1.28,640,800)),(9.6,(1.22,620,775))],t);F=m.bg(v);B=[];T=[];D=lambda *p,dx=(0,0):m.dens(p,dx);z=.58;w=.60;ret=ez((t-7.5)/1.8)
    al=ez((t-7.4)/.4)
    if ret>0:m.arrow(F,D((4.60,50.527),(4.56,50.565),(4.60,50.635),(4.607,50.70)),.62,'pr',ret,t,fade=.25)
    fr=[(D((4.287,50.34),(4.34,50.385),(4.397,50.406),(4.433,50.468),(4.452,50.535),(4.455,50.563)),'fr',9,z,w,.30,.90,.0,3.2,22700,'II','РЕЙЛЬ',1,1,.35),(D((4.02,50.24),(4.10,50.27),(4.20,50.31),(4.287,50.34),(4.34,50.385),(4.39,50.402)),'fr',8,z,w,.35,.92,.1,4.0,19400,'I',"Д'ЕРЛОН",1,1,.9),(D((4.12,50.12),(4.18,50.18),(4.232,50.23)),'fr',4,z,w,.3,.85,.2,4.4,9300,'VI','ЛОБО',1,1,.5),(D((4.18,50.18),(4.238,50.235),(4.32,50.285),(4.39,50.325),(4.436,50.395)),'fr',8,z,w,.30,.90,.1,4.0,20800,'Г','ГВАРДІЯ',1,1,.6),(D((4.39,50.325),(4.444,50.411),(4.55,50.483),(4.572,50.502),dx=(-.15,.15)),'fr',7,z,w,.25,.90,.0,3.3,16800,'III','ВАНДАМ',1,1,.5),(D((4.543,50.196),(4.55,50.28),(4.53,50.34),(4.525,50.403),(4.55,50.475)),'fr',6,z,w,.25,.90,.0,3.5,14900,'IV','ЖЕРАР',1,1,.4)]
    ot=[(D((4.35,50.85),(4.385,50.78),(4.40,50.72),(4.41,50.68),(4.45,50.605),(4.456,50.58)),'en',9,z,w,.12,.90,.6,4.0,21500,'Р','РЕЗЕРВ',1,1,.3),(D((4.02,50.69),(4.19,50.65),(4.31,50.605)),'en',8,z,w,.10,.75,.7,4.6,25800,'II','ГІЛЛ',1,1,.3),(D((4.13,50.61),(4.32,50.60),(4.445,50.573)),'en',9,z,w,.22,.90,.4,3.2,26700,'I','ОРАНСЬКИЙ',1,1,.4),(D((5.08,50.31),(4.98,50.38),(4.87,50.465),(4.80,50.478),dx=(0,-.2)),'pr',8,z,w,.2,.85,.5,4.6,25000,'III','ТІЛЬМАН',1,1,.3),(D((5.08,50.63),(4.87,50.60),(4.72,50.567)),'pr',8,z,w,.15,.70,.8,6.5,32000,'IV','БЮЛОВ',1,1,.4)]
    if ret<=0:ot.append((D((4.99,50.49),(4.87,50.465),(4.75,50.49),(4.62,50.522),dx=(0,.28)),'pr',9,z,w,.25,.90,.3,3.2,33000,'II','ПІРХ',1,1,.4))
    cols(m,F,t,ot+fr,B,T,t)
    if ret>0:
        c=m.column(D((4.62,50.505),(4.60,50.527),(4.56,50.565),(4.60,50.635),(4.607,50.70)),'pr',11,z*.9,.10+.72*ret);B+=c;_,x,y,*_r=c[2];T.append((*m.at(x,y,.9),'pr','I·II','ПРУССАКИ',round((65500-16000*ez((t-7)/1.4))/100)*100,0,1))
    else:b,o=mass(m,[m.L(4.625,50.490),m.L(4.62,50.49)],4,2,.5,0,'pr',.16,1);B+=b;T.append((*m.at(*o,.6),'pr','I','ЦІТЕН',32500,0,1))
    m.boxes(F,B);m.labels(F,{'Шарлеруа':'r','Нівель':'l','Катр-Бра':'l','Ліньї':'r','Сомбреф':'l','Намюр':'t','Вавр':'r','Жамблу':'b'})
    bz=m.view[0]
    for lo,la,t0,s in((4.456,50.572,2.55,46),(4.578,50.508,2.75,54)):boom(F,m.at(*m.L(lo,la),.2),s*bz,t,min(1,max(0,(t-t0)/.15))*(1-.55*al*(lo>4.5)))
    vign(F);pills_draw(F,T,.95,ymin=444)
    q=eo((t-6.4)/.35);p=m.at(*m.L(4.578,50.508));p[1]+=78;loss_tag(F,p,'ЛІНЬЇ: ~16 000 проти ~12 000 втрат',q if q>0 else 0) if False else None
    if q>0:loss_tag(F,(p[0]+205,p[1]-10),'втрати пруссаків ~16 000',q,.8+.2*q)
    head(F,t,'ДОРОГИ ДО ДВОХ БИТВ','15–16 червня 1815');top(F,t,[([wel,blu],96,.2),([zie,pir,thi,bul],92,.5)]);bot(F,t,[([nap,ney,gro],88,.2),([erl,rei,van],80,.5)]);return F
def s_Q(t):
    m=mp('Q');v=kf([(0,(1.10,540,980)),(2.4,(1.0,540,900)),(5.2,(1.03,520,870)),(7.4,(1.05,600,840)),(8.4,(1.12,520,740)),(11.6,(1.24,440,690))],t);F=m.bg(v);B=[];T=[];D=lambda *p,dx=(0,0):m.dens(p,dx);z=.54;w=.58
    LL=[(D((4.455,50.578),(4.45,50.605),(4.41,50.672),dx=(-.75,0)),'en',5,z,w,.2,.86,.0,3.0,0,'','',1,1,.5),(D((4.433,50.468),(4.45,50.52),(4.453,50.560)),'fr',9,z,w,.35,.9,.1,4.5,38000,'I·II','НЕЙ',1,1,.6),(D((4.61,50.522),(4.52,50.551),(4.459,50.572),(4.45,50.605),(4.41,50.668)),'fr',12,z,w,.10,.86,.6,5.4,38100,'','НАПОЛЕОН',1,1,.45),(D((4.575,50.505),(4.60,50.527),(4.69,50.56),(4.67,50.625),(4.612,50.707)),'fr',9,z,w,.10,.84,2.2,8.6,33000,'III·IV','ГРУШІ',1,1,.4)]
    PR=[(D((4.72,50.735),(4.63,50.722),dx=(0,-.45)),'pr',7,z,w,.3,.8,7.6,11,33000,'II','ПІРХ',1,1,.5),(D((4.63,50.722),(4.607,50.717),(4.535,50.705),(4.48,50.68),(4.438,50.664)),'pr',9,z,w,.12,.84,7.0,11.2,32000,'IV','БЮЛОВ',1,1,.4),(D((4.64,50.752),(4.55,50.742),(4.47,50.706),(4.425,50.690)),'pr',9,z,w,.12,.84,7.2,11.3,32500,'I','ЦІТЕН',1,1,.4)]
    r=ez(t/3.2);m.arrow(F,D((4.595,50.53),(4.56,50.565),(4.60,50.635),(4.605,50.695)),.5,'pr',max(.05,r),t,fade=.6,a=1-.45*ez((t-6)/1.5))
    if t<6.8:c=m.column(D((4.595,50.53),(4.56,50.565),(4.60,50.635),(4.607,50.717),(4.60,50.73)),'pr',12,z*.9,.30+.68*ez(t/5));B+=c;_,x,y,*_r=c[2];T.append((*m.at(x,y,.8),'pr','','БЛЮХЕР',100000,0,1))
    cols(m,F,t,LL,B,T,t)
    if t>6.6:cols(m,F,t,PR,B,T,t)
    q=eo((t-1.2)/.4);b,o=mass(m,[m.L(4.40,50.690),m.L(4.401,50.69)],7,2,.5,0,'en',.16,q);B+=b;T.append((*m.at(*o,.6),'en','','ВЕЛЛІНГТОН',68000,0,q))
    q=eo((t-6.9)/.4)
    if q>0:b,o=mass(m,[m.L(4.655,50.695),m.L(4.656,50.695)],4,1,.5,0,'pr',.16,q);B+=b;T.append((*m.at(*o,.5),'pr','III','ТІЛЬМАН',25000,0,q))
    m.boxes(F,B);m.labels(F,{'Ватерлоо':'l','Сомбреф':'r','Ліньї':'l','Вавр':'t','Жамблу':'r','Катр-Бра':'l','Женапп':'l'})
    boom(F,m.at(*m.L(4.610,50.711),.2),34*m.view[0],t,eo((t-8.3)/.3)*.8);boom(F,m.at(*m.L(4.408,50.678),.2),50*m.view[0],t,eo((t-10.0)/.3))
    vign(F);pills_draw(F,T,.98,ymin=444);head(F,t,'ХТО ВСТИГНЕ ДО ВАТЕРЛОО?','17–18 червня 1815');top(F,t,[([welW,blu],96,.2),([zie,pir,thi,bul],92,.5)]);bot(F,t,[([napW,ney,gro2],88,.2),([lob2,van,ger],80,.6)]);return F
def s_Z(t):
    m=mp('Q');v=kf([(0,(1.20,520,700)),(4,(1.34,500,690))],t);F=m.bg(v)*.80;B=[];D=lambda *p,dx=(0,0):m.dens(p,dx)
    b,o=mass(m,[m.L(4.40,50.690),m.L(4.401,50.69)],7,2,.5,0,'en');B+=b
    m.arrow(F,D((4.68,50.66),(4.60,50.700),(4.535,50.695),(4.48,50.675),(4.425,50.665)),.95,'fr',ez((t-.25)/1.7),t,fade=.12,up=.2,dash=True)
    b,p=mass(m,[m.L(4.68,50.655),m.L(4.69,50.65)],4,3,.52,0,'fr');B+=b;m.boxes(F,B);m.labels(F,{'Ватерлоо':'l','Вавр':'t'});boom(F,m.at(*m.L(4.408,50.672),.2),50*m.view[0],t,.8);vign(F);pills_draw(F,[(*m.at(*p,.6),'fr','III·IV','ГРУШІ',33000,0,1),(*m.at(*o,.6),'en','','ВЕЛЛІНГТОН',68000,0,1)],1.1)
    q=eo((t-.1)/.4);blit(F,card_sp(gro3,560,150,False),540,1230+(1-q)*60,q)
    q=eo((t-1.0)/.4);sp=sprite('cta',lambda:canvas(1000,90,lambda L:(ImageDraw.Draw(L).rounded_rectangle((60*SS,8*SS,940*SS,82*SS),14*SS,fill='#b5231f'),ImageDraw.Draw(L).text((500*SS,44*SS),'Пиши свою версію в коментарях',font=OS(46*SS),fill=CR,anchor='mm'))));blit(F,sp,540,1420,q);return F
# ---------- бій
class Bat(World):
    def __init__(s,k):
        J=json.load(open(M2+'t_wat.json'));s.k=k;WD,HT=J['wd'],J['ht'];CX=J['x0']+WD/2;CY=J['y1']-HT/2;a=np.clip(np.load(M2+'geo/watH.npy')*.075,-2.6,2.2);h,w=a.shape
        def Hf(x,y):u=min(max((x-CX)/WD+.5,0),1)*(w-1.001);v=min(max(.5-(y-CY)/HT,0),1)*(h-1.001);i,j=int(u),int(v);p,q=u-i,v-j;return a[j,i]*(1-p)*(1-q)+a[j,i+1]*p*(1-q)+a[j+1,i]*(1-p)*q+a[j+1,i+1]*p*q
        s.Hf=Hf;s.F=json.load(open(M3+f'meta{k}.json'))['F'];s.c={}
    def set(s,i):s.i=min(i,dict(A=218,V=248)[s.k]);s.M=np.array(s.F[s.i]['M']);s.U=s.F[s.i]['u']
    def proj(s,V):V=np.asarray(V,float);q=np.c_[V,np.ones(len(V))]@s.M.T;return np.stack([(q[:,0]/q[:,3]*.5+.5)*W,(.5-q[:,1]/q[:,3]*.5)*H],1)
    def at(s,x,y,up=0):return s.proj([(x,y,s.Hf(x,y)+up)])[0]
    def raw(s,i):
        i=min(i,(len(s.F)-1)//2*2)
        if i not in s.c:
            if len(s.c)>3:s.c.pop(min(s.c))
            p=M3+f'fr{s.k}/{i:04d}.png'
            while not os.path.exists(p) and i>0 and ARGV[0]=='p':i-=2;p=M3+f'fr{s.k}/{i:04d}.png'
            s.c[i]=cv2.imread(p)[...,::-1].copy()
        return s.c[i]
    def img(s,i):
        if i%2==0:a=s.raw(i)
        else:
            u,v=s.raw(i-1),s.raw(i+1);g=lambda q:cv2.cvtColor(q,cv2.COLOR_RGB2GRAY);d=cv2.DISOpticalFlow_create(1);f=d.calc(g(u),g(v),None);b=d.calc(g(v),g(u),None);h,w=f.shape[:2];x,y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'));a=cv2.addWeighted(cv2.remap(u,x-f[...,0]*.5,y-f[...,1]*.5,cv2.INTER_CUBIC,borderMode=1),.5,cv2.remap(v,x-b[...,0]*.5,y-b[...,1]*.5,cv2.INTER_CUBIC,borderMode=1),.5,0)
        a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);return ggrade(cv2.addWeighted(a,1.45,cv2.GaussianBlur(a,(0,0),1.6),-.45,0))
    def smoke(s,F,t,EV,tint=(1,1,1)):
        """EV: (t0,x,y,розмір,тривалість,спалах)"""
        P=puffs()
        for n,(t0,x,y,sz,life,fl) in enumerate(EV):
            q=(t-t0)/life
            if not 0<=q<1:continue
            up=.25+q*.9;p=s.at(x+q*.7,y,up);k=np.hypot(*(s.at(x+1,y,up)-s.at(x,y,up)));w=k*sz*(.45+1.1*q**.6)
            if p[0]<-w or p[0]>W+w:continue
            al=min(1,q*8)*(1-q)**.9*1.0;sp=P[n%4]
            blit(F,sp,p[0],p[1],al,w/200*1.6)
            if fl and t-t0<.13:boom(F,s.at(x,y,.3),k*sz*.42,t,1-(t-t0)/.13)
BT={}
def bt(k):
    if k not in BT:BT[k]=Bat(k)
    return BT[k]
rg=random.Random(11);EVA=[(rg.uniform(-2,4.6),2.6+11.9*rg.random(),-6.0,rg.uniform(1.0,1.5),rg.uniform(1.6,2.8),1) for _ in range(80)]+[(rg.uniform(1.6,5.4),rg.uniform(1.0,15),rg.uniform(1.7,2.4),rg.uniform(.7,1.1),rg.uniform(1.2,2.2),1) for _ in range(120)]+[(rg.uniform(-2,9),rg.uniform(-9,-2),rg.uniform(-.8,.6),rg.uniform(.8,1.2),2,rg.random()<.6) for _ in range(40)]+[(rg.uniform(5.6,8.8),rg.uniform(1,13),rg.uniform(-1.4,.6),rg.uniform(.6,.9),1.5,0) for _ in range(26)]
EVV=[(rg.uniform(-2,10),rg.uniform(-11,-1),rg.uniform(-.8,.4),rg.uniform(.9,1.3),rg.uniform(1.6,2.6),1) for _ in range(95)]+[(rg.uniform(2.8,8),rg.uniform(-8,-2),rg.uniform(-1.4,-.3),rg.uniform(.7,1.),1.6,1) for _ in range(60)]+[(rg.uniform(-2,10),rg.uniform(1,15),rg.uniform(-.6,.8),rg.uniform(.8,1.2),1.9,rg.random()<.7) for _ in range(80)]+[(rg.uniform(-2.5,10),12+rg.gauss(0,1.5),-17.6+rg.gauss(0,1.2),rg.uniform(1.5,2.4),rg.uniform(2,3),0) for _ in range(46)]+[(rg.uniform(1,10),11.8+rg.uniform(-.6,.8),rg.uniform(-14,-9),1.,1.7,1) for _ in range(30)]
EVV.sort();EVA.sort()
def upills(b,t,sc,ymin,ymax,names,hide=()):
    T=[]
    for i,u in enumerate(b.U):
        if i in hide:continue
        x,y=b.proj([u['p']])[0];T.append((x,y,u['side'],u['num'],names.get(i,''),u['men'],u['was'] if u['ch'] else 0,1))
    return T
def tally(F,b,t,t0,y,idx):
    q=eo((t-t0)/.4)
    if q<=0:return
    S=dict(fr=0,al=0)
    for u in b.U:S['fr' if u['side']=='fr' else 'al']+=max(0,u['was']-u['men'])
    f=lambda v:nf(int(round(v/50)*50));a,c=f(S['fr']),f(S['al'])
    def g():
        def d(L):
            e=ImageDraw.Draw(L);e.rounded_rectangle((4*SS,4*SS,896*SS,72*SS),12*SS,fill=(14,10,8,225),outline=GO,width=2*SS);fo=OS(32*SS);e.text((450*SS,38*SS),'ВТРАТИ ≈' if fo.getmask('≈').getbbox() and 0 else 'ВТРАТИ, ПРИБЛ.',font=OS(24*SS),fill='#ffd98a',anchor='mm')
            e.rounded_rectangle((12*SS,12*SS,150*SS,64*SS),8*SS,fill=COL['fr'][0]);e.text((81*SS,37*SS),'ФРАНЦІЯ',font=OS(27*SS),fill='#fff',anchor='mm');e.text((164*SS,37*SS),'-'+a,font=OS(40*SS),fill='#ff7a6b',anchor='lm')
            e.rounded_rectangle((736*SS,12*SS,888*SS,64*SS),8*SS,fill=COL['en'][0]);e.text((812*SS,37*SS),'СОЮЗНИКИ',font=OS(27*SS),fill='#fff',anchor='mm');e.text((722*SS,37*SS),'-'+c,font=OS(40*SS),fill='#ff7a6b',anchor='rm')
        return canvas(900,76,d)
    k=('tal',a,c);sp=g();blit(F,sp,480,y+(1-q)*30,q)
def s_S(t):
    z=1.0+.05*t;im=sprite('fS',lambda:ggrade(np.asarray(Image.open(M2+'fS.png').convert('RGB'))).astype('u1'));cy=905;F=cv2.warpAffine(im,np.float32([[z,0,540-540*z],[0,z,850-cy*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4');T=[]
    for n,(k,(x,y)) in enumerate(json.load(open(M2+'pS.json')).items()):
        if k[0]=='#':_,s,num,nm,men,was=k.split('|');T.append(((x*W-540)*z+540,(y*H-cy)*z+850,s,num,nm,int(men),0,eo((t-.12-n*.012)/.25)))
    vign(F);pills_draw(F,T,.84,ymin=430);head(F,t,'ВАТЕРЛОО','18 червня 1815 · 11:30');top(F,t,[([welW],96,.1),([ora2,CD.hil2,uxbW,pic],92,.2)]);bot(F,t,[([napW,neyA],92,.1),([erl,rei2,lob2],80,.2)]);return F
def s_A(t):
    b=bt('A');i=int(round(t*24));b.set(i);F=b.img(b.i)
    a=eo((t-.2)/.3)*(1-ez((t-2.6)/.6))
    if a>0:
        for x,y in((2.9,-6.2),(7.2,-5.6),(11.6,-6.1)):dy=1.0*t;b.arrow(F,[(x,y-1.5),(x+.1,y-.3),(x,y+1.0)],.95,'fr',ez((t-.2)/1.0),t,up=.3,a=a*.92)
    a=eo((t-3.2)/.3)*(1-ez((t-5.3)/.6))
    if a>0:
        for P in([(-1.4,6.6),(-1.2,4.4),(-1.2,1.6)],[(6.7,7.6),(6.8,5.6),(6.7,3.0)]):b.arrow(F,P,1.0,'en',ez((t-3.2)/1.5),t,up=.75,a=a*.92)
    b.smoke(F,t,EVA);vign(F);T=upills(b,t,1,0,0,{0:'КІО',1:'ДОНЗЕЛО',2:'МАРКОНЬЄ',3:'ДЮРЮТТ'});pills_draw(F,T,.98,ymin=430,ymax=1235);head(F,t,"АТАКА КОРПУСУ Д'ЕРЛОНА" if t<3.1 else 'УДАР БРИТАНСЬКОЇ КІННОТИ','Ватерлоо · 13:30–14:30');top(F,t+9,[([welW],96,.1),([ora2,pic,uxbW],82,.2)]);bot(F,t+9,[([napW,neyA],90,.1),([erl,rei2,mil],80,.2)]);tally(F,b,t,3.6,1290,0);return F
def s_V(t):
    b=bt('V');i=int(round(t*24));b.set(i);F=b.img(b.i)
    a=eo((t-.2)/.3)*(1-ez((t-2.8)/.5))
    if a>0:b.arrow(F,[(-1.6,-14.0),(-2.4,-12.0),(-3.4,-9.6)],1.35,'fr',ez((t-.2)/1.2),t,up=.3,a=a)
    a=eo((t-3.5)/.3)*(1-ez((t-6.6)/.5))
    if a>0:
        for P,w in(([(24.5,-17.2),(20.6,-16.4),(16.4,-15.0)],1.7),([(20.6,3.6),(18.8,1.0),(16.4,-1.4)],1.2),([(22.6,-8.4),(18.6,-7.6),(14.0,-9.6)],1.4)):b.arrow(F,P,w,'pr',ez((t-3.5)/1.2),t,up=.95,a=a)
    a=eo((t-8.0)/.3)
    if t>8:
        for P in([(-4.4,2.6),(-4.0,.4),(-3.4,-2.6)],[(6.0,3.0),(6.0,.8),(5.6,-1.8)]):b.arrow(F,P,1.3,'en',ez((t-8.0)/1.4),t,up=.6,a=a)
    b.smoke(F,t,EVV);p=b.at(12,-17.6,.4);boom(F,p,70,t,.5);vign(F);gd={0:'ГВАРДІЯ'};pills_draw(F,upills(b,t,1,0,0,{},()),.90,ymin=430,ymax=1235);head(F,t,'ОСТАННЯ АТАКА ГВАРДІЇ' if t<6.7 else 'ГВАРДІЯ ВІДСТУПАЄ','Ватерлоо · 19:30');top(F,t,[([welW,bluW],96,.1),([zie,pir,bul],82,.3 if t<3 else -5)]);bot(F,t,[([napW,neyA],90,.1),([dro,erl,rei2],80,.3)]);tally(F,b,t,1.2,1290,0);return F
