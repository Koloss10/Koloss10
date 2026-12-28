import sys;sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']);from an import *
import an;_a=sys.argv;sys.path.insert(0,SP+'be');import comp as BC_
BC_.AR['jan']=tuple(json.load(open(BC_.BE+'jan.json')));FI=BC_.FI
timeline('f1',.34,[('V',['v1']),('T',['v2']),('M',['v3']),('A',['v4']),('B',['v5']),('W',['v6']),('N',['v7']),('U',['v8'])],tail=1.6);S_=TL['S'];L_=TL['L']
SUB.update(v1="Крилаті гусари / мчать на козацький табір. / А союзник козаків / ось-ось утече.",
v2="Берестечко. / 1651-й.|тисяча_шістсот_п'ятдесят_перший / Найбільша битва / Хмельниччини.",
v3="На Волинь ідуть / три війська. / Король Ян Казимир. / Гетьман Хмельницький. / І його союзник, / кримський хан.",
v4="100~000|сто_тисяч козаків / і 30~000|тридцять_тисяч татар. / Проти них — / 80~000|вісімдесят_тисяч / королівського війська.",
v5="Третій день бою. / Король наступає. / І раптом / татари тікають! / Гетьман їде за ханом. / І до битви / вже не повертається.",
v6="Козаки лишаються самі. / Вози стають фортецею. / Вони тримаються / десять днів.",
v7="А тоді полковник Богун / веде людей / через болото. / По гаті / з возів і колод. / Багато хто гине. / Але військо / виривається.",
v8="Битву програно. / Війну — ні.")
SB=subs('f1')
def sub_draw(F,t,y=1600):
    for a,b,ws in SB:
        if a<=t<b:
            i=max(j for j,(q,_) in enumerate(ws) if t>=q)
            def f():
                s=92;tw=lambda f:sum(f.getlength(x) for _,x in ws)+s*.26*(len(ws)-1);fo=FI(s)
                while tw(fo)>930:s-=2;fo=FI(s)
                I=Image.new('RGBA',(1080,170));d=ImageDraw.Draw(I);sh=Image.new('RGBA',I.size);e=ImageDraw.Draw(sh);x=540-tw(fo)/2
                for j,(_,z) in enumerate(ws):e.text((x+3,91),z,font=fo,fill=(0,0,0,220),anchor='lm',stroke_width=12,stroke_fill=(0,0,0,220));d.text((x,85),z,font=fo,fill='#ffd23c' if j==i else '#fffaf0',anchor='lm',stroke_width=8,stroke_fill='#120d09');x+=fo.getlength(z)+s*.26
                return np.asarray(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)),I))
            blit(F,sprite(('sub',a,i),f),540,y,1,.88+.12*back((t-a)/.18));return
def show(F,s,t,PL,dy=0,cm=None):
    """PL: {номер шару: (час, вид)}; cm=(z,cx,cy) — шар їде разом із картою"""
    for i,(k,sp,c,a) in enumerate(s.sp):
        if i not in PL:continue
        t0,m=PL[i][:2];q=(t-t0)/.42
        if q<=0:continue
        x,y=c;sc=1.
        if len(PL[i])>2:x+=PL[i][2];y+=PL[i][3]
        if cm:z,cx,cy=cm;x=(x-cx)*z+540;y=(y-cy)*z+850
        if m=='pop':sc=.55+.45*back(q)
        if m=='slam':sc=1+.9*(1-eo(q))
        if m=='up':y+=(1-eo(q))*90
        if m=='down':y-=(1-eo(q))*90
        if m=='l':x-=(1-eo(q))*500
        if m=='r':x+=(1-eo(q))*500
        blit(F,sp,x,y+dy,min(1,q*2.2),sc)
def title(F,t,rows,ys,t0=.05,cols=('#fff','#ffd54a'),out=99):
    for i,(tx,s) in enumerate(rows):
        sp,c=sprite(('ti',tx,s),lambda:draw(lambda L:BC_.big(L,[(tx,s)],400,col=cols[i%2] if len(rows)>1 else cols[0])));q=(t-t0-i*.14)/.32
        if q>0:blit(F,sp,540,ys+i*rows[0][1]*.96,min(1,q*2)*min(1,max(0,(out-t)/.25)),1+.6*(1-eo(q)))
CL={}
def clip(k):
    if k not in CL:CL[k]=Clip('f1',k)
    return CL[k]
rg=random.Random(5);G0=lambda x,y:0
EV_V=sorted([(rg.uniform(.7,3.6),*rg.choice([(x+.12,2.0,2.05) for x in(-3.6,-.9,1.7,4.4)]*2+[(x+.12,.75,1.36) for x in(-3.1,-2.2,-.45,.45,1.6,2.5,3.5)]),rg.uniform(.45,.8),rg.uniform(.9,1.6),.9) for _ in range(34)])
def shake(F,t,a):return cv2.warpAffine(F,np.float32([[1.02,0,-11+a*math.sin(t*41)],[0,1.02,-19+a*math.sin(t*53+1)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
def s_V(t):
    if t<3.52:
        c=clip('V');F=ggrade(c.at(t)[...,:3],1.12,1.10);smokes(F,c,t,EV_V,(1,.86,.70));F=shake(F,t,3+5*ez((t-1.5)/2));glow(F,670,500,200,(255,190,90),.55);embers(F,t,60,500);grad(F,0,430,(24,4,10),.62,0);vig(F,.42);title(F,t,[('КРИЛАТІ ГУСАРИ',146),('ПРОТИ КОЗАКІВ',146)],210);return F
    u=t-3.52;c=clip('B');F=ggrade(c.at(4.3+u*1.1)[...,:3],1.1,1.08);p=kf([(0,(1.5,690,760)),(3.2,(2.15,770,640))],u);F=cam(F.astype('u1'),*p);embers(F,t,30,700);grad(F,0,430,(24,4,10),.7,0);vig(F,.45);title(F,u,[('А ТАТАРИ…',150),('ТІКАЮТЬ?',190)],210);return F
_ST={}
def st(k,layers,drop=()):
    if k not in _ST:_ST[k]=Still(BC_,k,layers,drop)
    return _ST[k]
def s_T(t):
    s=st('s1',('person','big','sub'),('fire','embers','grad','vig','im') if 0 else ('embers',));F=flamebg(t,4,1.05,-.05);grad(F,250,1150,(12,2,4),.72,.10);embers(F,t,110,200);vig(F,.5);k=1+.02*t/6
    show(F,s,t,{0:(.45,'l'),1:(.70,'r'),2:(.05,'slam'),3:(1.45,'slam')});return F
PM=json.load(open(SP+'f1/pM.json'))
class MW(World):
    def __init__(s):
        h=np.load(SP+'be/geo/h.npy');n,m=h.shape
        def Hf(x,y):u=min(max(x/PM['wd']+.5,0),1)*(m-1.001);v=min(max(.5-y/PM['ht'],0),1)*(n-1.001);return float(h[int(v),int(u)])
        s.Hf=Hf;s.M=np.array(PM['M']);s.view=(1,540,850)
    def proj(s,V):V=np.asarray(V,float);q=np.c_[V,np.ones(len(V))]@s.M.T;z,cx,cy=s.view;return np.stack([((q[:,0]/q[:,3]*.5+.5)*W-cx)*z+540,((.5-q[:,1]/q[:,3]*.5)*H-cy)*z+850],1)
    def at(s,k):x,y=PM['pt'][k][:2];return s.proj([(x,y,s.Hf(x,y)+.1)])[0]
_mw=[]
def s_M(t):
    s=st('s2',('person','lab','name','town','ribbon_date','big'),('glow','ring','grad','vig'))
    if not _mw:_mw.extend([MW(),ggrade(np.asarray(Image.open(SP+'f1/pM.png').convert('RGB')),1.1,1.08).astype('u1')])
    w,bg=_mw;v=kf([(0,(1.32,520,900)),(1.9,(1.02,540,850)),(3.9,(1.10,520,760)),(5.9,(1.08,560,830)),(8.4,(1.16,560,800))],t);w.view=tuple(v);F=cam(bg,*v);P=lambda q:tuple(PM['pt'][q][:2])
    for sd,L,t0,wd in(('pl',('war','lub','sok','be1'),2.35,2.1),('co',('chy','bic','zby','be2'),4.1,2.3),('ta',('bah','per','um','ter','be3'),5.9,2.1)):w.arrow(F,[P(q) for q in L],wd,sd,ez((t-t0)/1.7),t*1.0,fade=.3,up=.5)
    x,y=w.at('be');glow(F,x,y,50+8*math.sin(t*5),(255,200,60),.75)
    for k in(0,1):
        q=(t*.8+k*.5)%1;e=np.zeros((H,W),'u1');cv2.ellipse(e,(int(x),int(y)),(int(30+80*q),int(20+56*q)),0,0,360,255,7,cv2.LINE_AA);m=(e/255.*(1-q))[...,None];F=F*(1-m)+np.array((255,240,190))*m
    grad(F,150,520,(22,5,8),.92,0);grad(F,1420,1800,(22,5,8),0,.85);vig(F,.35);ix={}
    for i,(k,sp,c,a) in enumerate(s.sp):
        if k in('town','name'):ix[i]=(.3+.05*i,'pop')
        if k=='lab' and 'БЕРЕСТЕЧКО' in a:ix[i]=(.7,'pop')
    show(F,s,t,ix,cm=tuple(v));pr=[i for i,z in enumerate(s.sp) if z[0]=='person'];show(F,s,t,{pr[0]:(2.35,'l',0,20),pr[1]:(4.1,'r',0,40),pr[2]:(5.9,'r',640-s.sp[pr[2]][2][0],1300-s.sp[pr[2]][2][1])});title(F,t,[('ТРИ ВІЙСЬКА',138),('ЙДУТЬ НА ВОЛИНЬ',112)],140);return F
def count(F,n,q,x,y,s,col='#fff'):
    if q<=0:return
    v=int(round(n*eo(q)/1000))*1000;tx=f'{v:,}'.replace(',',' ');sp=sprite(('n',tx,s,col),lambda:draw(lambda L:BC_.big(L,[(tx,s)],400,col=col))[0]);blit(F,sp,x,y,min(1,q*3),1+.10*math.sin(min(1,q)*math.pi))
def s_A(t):
    s=st('s3',('lab','ribbon_date','big'),('shadowed','vig'));dy=-150;z=1.0+.012*t;F=cam(s.bg,z*1.0,540,850-dy);fl=flamebg(t,12,1.,.0);m=np.interp(np.arange(H),[0,170,330],[.85,.75,0])[:,None,None];F=F*(1-m)+fl*m;embers(F,t,60,300);vig(F,.3);B=[(i,a) for i,(k,sp,c,a) in enumerate(s.sp)];lb=[i for i,z in enumerate(s.sp) if z[0]=='lab']
    show(F,s,t,{lb[0]:(.15,'up'),lb[1]:(2.0,'up'),lb[2]:(4.0,'up')},dy);rb=[i for i,z in enumerate(s.sp) if z[0]=='ribbon_date'];xa=s.sp[lb[0]][2][0];xb=s.sp[lb[2]][2][0];y0=1430+dy;count(F,100000,(t-.25)/1.0,xa,y0+100,118);count(F,30000,(t-2.1)/.9,xa,y0+290,92,'#ffd98a');count(F,80000,(t-4.4)/1.1,xb,y0+100,118);title(F,t,[('ДВІ АРМІЇ',170)],150)
    sp=s.sp[rb[0]][1];blit(F,sp,540,290,eo((t-.5)/.4));return F
EV_B=sorted([(rg.uniform(0,10.5),-4.8+1.2*rg.randrange(9),-6.7,.9,rg.uniform(.9,1.5),rg.uniform(1.2,2.2),1.3) for _ in range(44)]+[(rg.uniform(.5,10.5),rg.uniform(-10,-4.6),rg.uniform(-1.5,-.8),.7,rg.uniform(.6,1.0),rg.uniform(1,1.8),.8) for _ in range(60)]+[(rg.uniform(1,10.5),rg.uniform(-10.5,-1.5),2.7+rg.uniform(-.2,.5),.8,rg.uniform(.6,1.),1.5,.8) for _ in range(40)])
class CW(World):
    def __init__(s,c):
        h=np.load(SP+'be/geo/hb.npy');n,m=h.shape;s.c=c
        def Hf(x,y):return float(h[int(min(max(.5-y/64,0),1)*(n-1.001)),int(min(max(x/44+.5,0),1)*(m-1.001))])
        s.Hf=Hf
    def proj(s,V):return s.c.proj(V)
_cw=[]
def blab(F,p,t,t0,tx,s,bg,dy=0,out=99):
    sp=sprite(('bl',tx,s),lambda:draw(lambda L:BC_.lab(L,540,900,tx,s,bg=bg))[0]);q=(t-t0)/.35
    if q>0:hw=sp.shape[1]/2;blit(F,sp,min(max(p[0],hw+4),W-hw-4),p[1]+dy,min(1,q*2)*min(1,max(0,(out-t)/.4)),.5+.5*back(q))
def s_B(t):
    c=clip('B');F=ggrade(c.at(t)[...,:3],1.1,1.08)
    if not _cw:_cw.append(CW(c))
    w=_cw[0];g=w.Hf;y=.42*t
    a=eo((t-1.2)/.3)*(1-ez((t-4.6)/.6))
    if a>0:
        for P,wd in(([(-10.8,-6.4+y*.6),(-11.2,-3.6+y*.6),(-10.4,-.6+y*.6)],1.3),([(0,-7.4+y),(.2,-5.4+y),(0,-3.2+y)],1.5),([(9.0,-5.2+y),(9.8,-2.0+y),(9.6,1.6+y)],1.4)):w.arrow(F,P,wd,'pl',ez((t-1.2)/1.1),t,up=.4,a=a*.9)
    a=eo((t-3.7)/.3)*(1-ez((t-7.6)/.6))
    if a>0:w.arrow(F,[(10.4,15.6),(12.8,19.4),(13.6,25.0)],1.7,'ta',ez((t-3.7)/1.0),t*1.6,up=.6,a=a)
    a=eo((t-6.0)/.3)
    if t>6:w.arrow(F,[(-1.4,8.4),(4.6,12.4),(9.4,19.6)],1.1,'co',ez((t-6.0)/1.4),t,up=.6,a=a,dash=False)
    smokes(F,c,t,EV_B);T=c.tag;pp=lambda x,y,h=1.2:c.proj([(x,y,g(x,y)+h)])[0]
    blab(F,pp(0,-12.6+y),t,.4,'КОРОЛЬ',46,BC_.BLU,96);blab(F,pp(9.0,-13+1.4*t),t,.7,'ПОТОЦЬКИЙ',38,BC_.BLU,120);blab(F,pp(-9.0,-13+.9*t),t,.7,'ВИШНЕВЕЦЬКИЙ',38,BC_.BLU,120);blab(F,T['tab'],t,.5,'КОЗАЦЬКИЙ ТАБІР',44,BC_.RED,-46);f=max(0,t-4);f=f*f/(f+.6)
    blab(F,pp(9.8+1.2*f,14.6+2.3*f,2.4),t,.6,'ХАН' if t<3.75 else 'ТАТАРИ ТІКАЮТЬ!',50,BC_.GLD,-30,9.6)
    if t>6:blab(F,pp(4.6,12.4,2),t,6.6,'ХМЕЛЬНИЦЬКИЙ ЇДЕ ЗА ХАНОМ',40,BC_.RED,-26)
    grad(F,130,460,(20,6,8),.92,0);grad(F,1450,1800,(20,6,8),0,.8);vig(F,.3)
    if t<3.75:title(F,t,[('КОРОЛЬ НАСТУПАЄ',132)],150,out=3.75)
    else:title(F,t,[('ТАТАРИ ТІКАЮТЬ',150)],150,3.75,cols=('#ffd54a','#fff'))
    sp=sprite('rbB',lambda:draw(lambda L:BC_.ribbon_date(L,540,900,['30 червня 1651'],50))[0]);blit(F,sp,540,280,eo((t-.4)/.4));return F
EV_W=[]
for _ in range(120):
    a_=rg.uniform(-.8,.8);r=rg.choice((9.9,11.2));EV_W.append((rg.uniform(0,8.4),(r+.7)*math.sin(a_),-8.5+(r+.7)*math.cos(a_),1.5 if r<10 else 2.2,rg.uniform(.6,1.1),rg.uniform(1,1.9),.8))
for _ in range(70):t0=rg.uniform(0,8.2);EV_W.append((t0,rg.uniform(-14,14),14.2-1.35*t0,1.4,rg.uniform(.6,1.0),rg.uniform(1,1.7),.8))
EV_W.sort()
def s_W(t):
    c=clip('W');F=ggrade(c.at(t)[...,:3],1.12,1.10);F*=1+np.interp(np.arange(H),[380,600],[1,0])[:,None,None]*np.array([-.06,.06,.34]);smokes(F,c,t,EV_W);F=shake(F,t,1.6);grad(F,0,430,(20,6,10),.72,0);vig(F,.36);title(F,t,[('САМІ ПРОТИ КОРОЛЯ',122)],160,out=2.3)
    if t>2.3:title(F,t,[('ФОРТЕЦЯ З ВОЗІВ',142)],160,2.35,cols=('#ffd54a','#fff'),out=4.7)
    if t>4.7:
        d=min(10,1+int((t-4.8)/.2)) if t>4.8 else 1;sp=sprite(('d',d),lambda:draw(lambda L:BC_.big(L,[(f'ДЕНЬ {d}',190)],400,col='#ffd54a'))[0]);blit(F,sp,540,175,eo((t-4.7)/.2),1.0+.08*(1-((t-4.8)/.2%1)) if d<10 else 1.05)
    return F
def s_N(t):
    c=clip('N');F=ggrade(c.at(t)[...,:3],1.08,1.06)*1.06
    for i,(k,(x,y)) in enumerate(sorted(c.tag.items())):
        if k.startswith('fire'):glow(F,x,y-60,125+10*math.sin(t*9+i),(255,110,30),.55);flame(F,x,y+8,200+(i*37)%80,250+(i*53)%110,t,i)
        elif k.startswith('t') and -60<x<W+60:s=max(.35,min(1.5,(y-560)/330));glow(F,x,y-8,(66+6*math.sin(t*11+i))*s,(255,150,50),.85);flame(F,x,y+20*s,max(16,50*s),max(26,104*s),t,i+11)
    fog(F,t,[0,500,760,1100,1920],[0,.0,.22,.05,0],9,(70,84,120),.25);grad(F,0,460,(6,8,20),.75,0);vig(F,.40);embers(F,t,60,420);title(F,t,[('ПЕРЕПРАВА',176),('ЧЕРЕЗ БОЛОТО',140)],200);sp=sprite('rbN',lambda:draw(lambda L:BC_.ribbon_date(L,540,900,['ніч на 10 липня'],50))[0]);blit(F,sp,540,470,eo((t-.6)/.4))
    sp=sprite('boh',lambda:draw(lambda L:BC_.lab(L,540,900,'ІВАН БОГУН, полковник',46,bg=BC_.RED))[0]);blit(F,sp,540,565,eo((t-.9)/.4)*(1-ez((t-6)/.5)));return F
def s_U(t):
    c=clip('U');o=c.at(min(t,4.2));F=flamebg(t,31,1.0,-.02);grad(F,250,1500,(10,2,4),.72,.60);glow(F,540,520,240,(255,150,40),.5+.08*math.sin(t*3));z=.80+.012*t;o=cv2.warpAffine(o,np.float32([[z,0,540-540*z],[0,z,560-960*z+90]]),(W,H));F=over(F,o);embers(F,t,130,100);grad(F,960,1200,(10,2,4),0,.55);vig(F,.45)
    title(F,t,[('БИТВУ ПРОГРАНО',150)],1150,.05);title(F,t,[('ВІЙНУ — НІ',215)],1335,L_['v8'][1]*.52,cols=('#ffd54a','#fff'))
    sp=sprite('fin',lambda:draw(lambda L:[BC_.shadowed(L,(lambda q:(ImageDraw.Draw(q).multiline_text((540,1560),'Уже восени козаки знову дали бій —\nпід Білою Церквою.',font=BC_.SC(56),fill='#fff',anchor='mm',align='center',spacing=10),q)[1])(BC_.lay()),3,5,8,.95),None][1])[0]);blit(F,sp,540,1560,eo((t-3.3)/.5));return F
NM=list(S_)
def scene(k,t):return globals()['s_'+k](t)
def frame(i):
    t=i/FPS;X=.30;k=next((q for q in NM if S_[q][0]<=t<S_[q][1]),NM[-1]);a=S_[k][0];F=scene(k,t-a);n=NM.index(k)
    if n and t-a<X:
        q=ez((t-a)/X);G=scene(NM[n-1],t-S_[NM[n-1]][0]);z=1+.25*q;G=cv2.warpAffine(G,np.float32([[z,0,540*(1-z)],[0,z,850*(1-z)]]),(W,H));F=G*(1-q)+F*q;F+=60*math.sin(math.pi*q)*np.array((1,.75,.4))
    if k!='U':sub_draw(F,t,1690 if k=='A' else 1610)
    if t>TL['D']-.4:F=F*max(0,(TL['D']-t)/.4)
    return np.clip(F,0,255).astype('u1')
if __name__=='__main__':main('f1',frame)
