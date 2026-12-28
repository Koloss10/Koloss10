import sys;sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']);from an import *
import importlib.util
sys.path.insert(0,SP+'be');sp_=importlib.util.spec_from_file_location('krc',SP+'kr/comp.py');KC=importlib.util.module_from_spec(sp_);sp_.loader.exec_module(KC);PH=KC.PH
timeline('f2',.36,[('F',['v1']),('H',['v2']),('K',['v3']),('A',['v4']),('B',['v5']),('V',['v6']),('S',['v7']),('N',['v8']),('U',['v9'])],tail=2.0,lead=.5);S_=TL['S'];L_=TL['L']
SUB.update(v1="Літо 1651|тисяча_шістсот_п'ятдесят_першого року. / Польський король Ян Казимир / веде велике військо / проти козацької України.",
v2="Назустріч йому рушає / гетьман Богдан Хмельницький.",
v3="З Криму йому на допомогу / йде хан Іслам-Ґерай. / Війська сходяться на Волині, / біля містечка Берестечко.",
v4="З одного боку — / близько 100~000|ста_тисяч козаків / і 30~000|тридцять_тисяч татар. / З іншого — / близько 80~000|вісімдесяти_тисяч / королівського війська.",
v5="Два дні триває запеклий бій. / На третій король / переходить у наступ.",
v6="Кіннота Вишневецького / проривається / до козацького табору.",
v7="І тут орда / залишає поле бою. / Разом із ханом / зникає і гетьман. / Чому саме — / історики сперечаються досі.",
v8="Десять днів / козаки боронять табір. / А потім Іван Богун / виводить військо / через болото.",
v9="Битву програно. / Але вже восени / козаки знову стають до бою, / під Білою Церквою.")
SB=subs('f2')
def sub_draw(F,t,y=1615):
    for a,b,ws in SB:
        if a<=t<b:
            def f():
                tx=' '.join(z for _,z in ws);s=74;fo=PH(s)
                while fo.getlength(tx)>980:s-=2;fo=PH(s)
                I=Image.new('RGBA',(1080,170));sh=I.copy();ImageDraw.Draw(sh).text((543,89),tx,font=fo,fill=(0,0,0,255),anchor='mm',stroke_width=9,stroke_fill=(0,0,0,255));sh=sh.filter(ImageFilter.GaussianBlur(9));I=Image.alpha_composite(sh,I);ImageDraw.Draw(I).text((540,85),tx,font=fo,fill='#fff',anchor='mm',stroke_width=2,stroke_fill=(20,8,6));return np.asarray(I)
            blit(F,sprite(('sub',a),f),540,y,min(ez((t-a)/.16),1));return
def soft(F,b=.3,sd=0):
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(F.clip(0,255).astype('f4'),(270,480),interpolation=cv2.INTER_AREA),(0,0),4),(W,H));F=255-(255-F.clip(0,255))*(1-g/255*b*.6);n=sprite(('gr',),lambda:np.random.default_rng(1).normal(0,3.0,(H+64,W+64,1)).astype('f4'));k=int(sd*24)*37;return F+n[k%64:k%64+H,(k*3)%64:(k*3)%64+W]
def rows(F,sp,x,y,t,t0,m='up',s=1.):
    q=(t-t0)/.7
    if q>0:e=eo(q);blit(F,sp,x+(-1 if m=='l' else 1 if m=='r' else 0)*(1-e)*300,y+(1-e)*(50 if m=='up' else 0),min(1,q*1.6),s)
def date(F,t,rw,y=1400,t0=.6,s=62):rows(F,sprite(('date',str(rw),s),lambda:draw(lambda L:KC.date(L,rw,960,s=s))[0]),540,y,t,t0)
def card(F,t,x,y,k,rw,w,t0,m):rows(F,sprite(('card',k,w),lambda:draw(lambda L:KC.card(L,540,800,k,rw,w))[0]),x,y,t,t0,m)
def text(F,t,tx,s,x,y,t0,col='#fff',m='up'):rows(F,sprite(('tx',tx,s,col),lambda:draw(lambda L:KC.txt(L,540,900,[tx],s,col))[0]),x,y,t,t0,m)
KZ=['Ян Казимир','(1648–1668)','король Польщі'];KB=['Хмельницький','(1595?–1657)','гетьман'];KI=['Іслам-Ґерай','(1644–1654)','кримський хан']
_ST={}
def st(k,layers,drop=()):
    if k not in _ST:_ST[k]=Still(KC,k,layers,drop)
    return _ST[k]
def plate(k,drop=('date','card','fin','soft','haze','vig')):
    """тло кадру без 3D-шару"""
    def f():
        o=KC.R3;KC.R3=lambda q:(lambda a:a)((Image.new('RGBA',(W,H),(0,0,0,0)),{}))
        try:return Still(KC,k,(),drop).bg
        finally:KC.R3=o
    return sprite(('plate',k),f)
CL={}
def clip(k):
    if k not in CL:CL[k]=Clip('f2',k)
    return CL[k]
def haze(F,y,wd,c,a):m=(np.exp(-((np.arange(H)-y)/wd)**2)*a)[:,None,None];F[:]=F*(1-m)+np.array(c,'f4')*m
def dark(F,xs,ys):F*=np.interp(np.arange(H),xs,ys)[:,None,None]
# ---------- карта походу
class Trail:
    def __init__(s,P,w,seed):
        c=np.array(P);d=np.hypot(*np.diff(c,axis=0).T);t=np.r_[0,np.cumsum(d)];u=np.arange(0,t[-1],3);px=np.stack([np.interp(u,t,c[:,i]) for i in(0,1)],1);r=np.random.default_rng(seed);a=np.zeros((H,W),'f4');nz=KC.nz;Y,X=KC.Y,KC.X
        for i,(x,y) in enumerate(px):
            q=i/len(px);z=max(2,w*(.30+.75*q)*(1.0 if q<.97 else 1-(q-.97)*20))
            for _ in range(7):e=r.normal(0,z*.42,2);cv2.circle(a,(int(x+e[0]),int(y+e[1])),int(max(1,z*r.uniform(.05,.22))),float((.25+.75*q)*r.uniform(.5,1)),-1,cv2.LINE_AA)
        n1=nz(H,W,4,9,seed+7)-.5;n2=nz(H,W,4,9,seed+8)-.5;a=cv2.remap(a,X+n1*46,Y+n2*46,cv2.INTER_LINEAR);s.a=np.clip(cv2.GaussianBlur(a,(0,0),2.6)*1.05,0,1);s.g=np.clip(cv2.GaussianBlur(s.a,(0,0),22)*1.1,0,.7);k=px[::6];y,x=np.mgrid[0:H:8,0:W:8];s.D=cv2.resize((((x[...,None]-k[:,0])**2+(y[...,None]-k[:,1])**2).argmin(-1)/(len(k)-1)).astype('f4'),(W,H));s.px=px;s.n=nz(H,W,4,9,seed+5)
    def draw(s,F,p,t):
        if p<=0:return
        R=np.clip((p*1.06-s.D)/.05,0,1);m=(s.g*R)[...,None];F[:]=F*(1-m)+np.array((120,10,4),'f4')*m;n=sprite(('tn',int(t*24)%96),lambda:cv2.resize(roll(sprite('tnn',lambda:_tile(480,270,8,3,8)),(int(t*24)%96)*5),(W,H))) if 0 else cv2.resize(roll(sprite('tnn',lambda:an_tile(480,270,8,3,8)),t*34),(W,H));v=np.clip(s.a*(.50+.45*s.n+.55*n),0,1);c=np.stack([np.interp(v,[0,.35,.7,1],q) for q in((130,220,255,255),(8,60,160,236),(4,8,30,140))],-1);m=(np.clip(s.a*1.7,0,1)*R)[...,None];F[:]=F*(1-m)+c*m
        if p<1:x,y=s.px[int(p*(len(s.px)-1))];glow(F,x,y,46+6*math.sin(t*17),(255,190,80),.95)
import an;an_tile=an._tile
def kmap(t,ev,view):
    s=st('f2',('slant','name','txt','date'),('trail','fin','glow','shadowed'))
    TR=sprite('trs',lambda:{k:Trail([P[q] for q in sorted(P) if q.startswith('_'+k)][3:],w,sd) for P in [KC.R3('M')[1]] for k,w,sd in(('t',34,3),('c',38,2),('p',34,1))});P=sprite('mp',lambda:KC.R3('M')[1]);F=s.bg.astype('f4')
    for k,(t0,d) in ev.items():TR[k].draw(F,ez((t-t0)/d) if d else 1,t)
    x,y=P['be'];glow(F,x,y,56+8*math.sin(t*4),(255,150,30),.8)
    e=np.zeros((H,W),'u1');q=(t*.6)%1;cv2.ellipse(e,(int(x),int(y)),(int(40+60*q),int(26+40*q)),0,0,360,255,7,cv2.LINE_AA);m=(e/255.*(1-q))[...,None];F=F*(1-m)+np.array((255,214,60))*m
    for k in('war','kyi','lvi','bah'):cv2.circle(F,(int(P[k][0]),int(P[k][1])),8,(255,255,255),-1,cv2.LINE_AA)
    F=cam(F.clip(0,255).astype('u1'),*view)
    for k,sp,c,a in s.sp:
        if k!='date':z,cx,cy=view;blit(F,sp,(c[0]-cx)*z+540,(c[1]-cy)*z+850)
    F=soft(F,.22,t);vig(F,.45);return F
def s_F(t):
    X=4.05;F=None
    if t<X+.5:
        F=flamebg(t,4,1.,-.02,sm=5,sp=46);F=soft(F,.1,t);vig(F,.4);text(F,t,'Битва під',112,540,235,.1);text(F,t,'Берестечком',122,540,355,.35);card(F,t,290,880,'jan',KZ,350,.6,'l');card(F,t,790,880,'bog',KB,350,.8,'r');date(F,t,['28–30 червня','1651 р.'],1410,1.0,62)
    if t>=X:
        u=t-X;v=kf([(0,(1.42,430,760)),(6.4,(1.18,500,820))],u);G=kmap(t,dict(p=(X+.5,3.6)),tuple(v));card(G,u,205,1130,'jan',KZ,230,.7,'l');q=ez((t-X)/.5);F=G if F is None or q>=1 else F*(1-q)+G*q
    return F
def s_H(t):
    c=clip('H');o=c.at(t);bg=cam(plate('f3'),1.10+.01*t,540-6*t,700);F=over(bg,o);hy=int(np.argmax((o[::4,:,3]>128).mean(1)>.5))*4;haze(F,hy+10,95,(232,240,248),.7);F=F*1.10;F=soft(F,.3,t);dark(F,[0,1350,1920],[1,1,.45]);vig(F,.35);card(F,t,250,420,'bog',KB,280,.5,'l');return F
def s_K(t):v=kf([(0,(1.30,700,1000)),(3.4,(1.12,600,900)),(8.4,(1.45,440,800))],t);F=kmap(t,dict(p=(-9,0),c=(.1,2.6),t=(.5,3.2)),tuple(v));card(F,t,205,1130,'isl',KI,230,1.1,'l');date(F,t,['червень 1651 р.'],170,5.0);return F
def num(F,n,q,x,y,s):
    if q>0:v=int(round(n*eo(q)/1000))*1000;tx=f'{v:,}'.replace(',',' ');blit(F,sprite(('n',tx,s),lambda:draw(lambda L:KC.txt(L,540,900,[tx],s))[0]),x,y,min(1,q*2.5))
def s_A(t):
    s=st('f4',('txt',),('fin','soft'));dy=-170;z=1.0+.008*t;F=cam(s.bg,z,540,850-dy);fl=flamebg(t,12,1.1,.02,5,46);m=np.interp(np.arange(H),[0,60,140],[1,.9,0])[:,None,None];F=F*(1-m)+fl*m;F=soft(F,.12,t);vig(F,.3);T=[z_ for z_ in s.sp if z_[0]=='txt'];xy=lambda i:(T[i][2][0],T[i][2][1]+dy)
    text(F,t,'Битва під Берестечком',84,540,100,.1);tt=(1.45,1.45,3.95,3.95,7.1,7.1);N=(100000,0,30000,0,80000,0)
    for i in range(6):
        x,y=xy(i+2)
        if N[i]:num(F,N[i],(t-tt[i])/1.2,x,y,96 if i!=2 else 84)
        else:rows(F,T[i+2][1],x,y,t,tt[i])
    return F
def arr(F,P,p,q,w,c,g,a=1.):
    if g<=.03 or a<=0:return
    k=int(g*14)/14
    def f():
        p_,q_=np.array(P[p]),np.array(P[q]);d=q_-p_;n=np.array([-d[1],d[0]])/np.hypot(*d);pts=KC.C0.spl([p_,(p_+q_)/2+n*np.hypot(*d)*.10,q_])[:max(12,int(80*k))];return draw(lambda L:KC.C0.arrow(L,[pts[0],pts[len(pts)//2],pts[-1]],w,c,235))
    sp,c_=sprite(('ar',p,k),f);z,cx,cy=VW;blit(F,sp,(c_[0]-cx)*z+540,(c_[1]-cy)*z+850,a,z)
VW=(1,540,850);rg=random.Random(8)
EB=[(rg.uniform(0,8),rg.uniform(.28,.72),rg.uniform(.50,.66),rg.uniform(26,50),rg.uniform(1,1.8)) for _ in range(90)]
def smoke2(F,t,P,n=90):
    for i,(t0,_,_,s,l) in enumerate(EB[:n]):
        q=(t-t0)/l
        if 0<=q<1:
            a,b=(P['a1'],P['b0']) if i%2 else (P['pol'],P['a0']);u=(i*.618)%1;x=a[0]+(b[0]-a[0])*u;y=min(P['a1'][1],P['pol'][1])-30+(i*37%90);z,cx,cy=VW;x=(x-cx)*z+540;y=(y-cy)*z+850-q*26;blit(F,puffs()[i%4],x,y,min(1,q*7)*(1-q)*.85,s*z*(.7+q)/100)
            if t-t0<.12:boom(F,(x,y),s*.32*z,t,1-(t-t0)/.12)
def bmap(t,view,names=True,drop=()):
    global VW
    VW=view;s=st('f5',('slant','date'),('arrow_','fin','soft'));F=cam(s.bg,*view);return s,F
def s_B(t):
    P=sprite('bp',lambda:KC.R3('B')[1]);v=tuple(kf([(0,(1.155,530,990)),(3.6,(1.17,530,990)),(7.8,(1.28,530,960))],t));s,F=bmap(t,v)
    g=ez((t-3.0)/1.6);arr(F,P,'a0','a1',42,(30,120,60),g);arr(F,P,'b0','b1',48,(30,120,60),g);smoke2(F,t,P);F=soft(F,.32,t);vig(F,.4)
    for i,(k,sp,c,a) in enumerate(s.sp):
        if k=='slant':z,cx,cy=v;h=sp.shape[1]/2+6;blit(F,sp,min(max((c[0]-cx)*z+540,h),W-h),(c[1]-cy)*z+850,ez((t-.3-.08*i)/.5))
    date(F,t,['28–30 червня 1651 р.'],130,.6,58);return F
EVV=sorted([(rg.uniform(0,5),rg.uniform(-13.5,13.5),rg.uniform(-6.6,-5.2),1.6,rg.uniform(.7,1.2),rg.uniform(1.1,2),.9) for _ in range(80)])
def s_V(t):
    c=clip('V');o=c.at(t);F=over(cam(plate('f6'),1.05),o)*1.22;smokes(F,c,t,EVV,(1,.88,.72));glow(F,590,880,330,(255,150,50),.20+.05*math.sin(t*7));F*=np.array([1.04,.98,.86],'f4');hy=int(np.argmax((o[::4,:,3]>128).mean(1)>.5))*4;haze(F,hy,110,(150,120,84),.6);F=soft(F,.3,t);dark(F,[0,1300,1920],[.95,1,.5]);vig(F,.42);date(F,t,['30 червня 1651 р.'],200,.4,58);return F
def s_S(t):
    X=6.35;F=None
    if t<X+.5:
        c=clip('S');o=c.at(t);F=over(cam(plate('f7'),1.12+.012*t,540+7*t,1000,540,1000-130),o);hy=int(np.argmax((o[::4,:,3]>128).mean(1)>.6))*4;haze(F,hy+20,70,(255,190,90),.26);F*=np.interp(np.arange(H),[0,hy,hy+200,H],[1,1,1.35,1.2])[:,None,None];F=soft(F,.45,t);vig(F,.5);date(F,t,['хан веде орду','з поля бою'],1370,.6,56)
    if t>=X:
        u=t-X;G=flamebg(t,22,.8,-.08,5,40);G=soft(G,.1,t);vig(G,.45);card(G,u,290,760,'isl',KI,340,.15,'l');card(G,u,790,760,'bog',KB,340,.3,'r');text(G,u,'?',430,540,1290,.7,'#ffd98a');q=ez((t-X)/.5);F=G if q>=1 or F is None else F*(1-q)+G*q
    return F
def s_N(t):
    X=3.62;F=None
    if t<X+.5:
        P=sprite('bp',lambda:KC.R3('B')[1]);x,y=P['tab'];v=(1.9+.12*t,x+60,y+150);s,F=bmap(t,v);glow(F,540,850,420,(255,120,30),.22+.06*math.sin(t*6));smoke2(F,t+2,P,60);F=soft(F,.3,t);vig(F,.6);d=min(10,1+int(max(0,t-.2)/.16));text(F,9,f'{d} '+('день' if d==1 else 'дні' if d<5 else 'днів'),190,540,330,0,'#ffe0a0');text(F,t,'табір в облозі',80,540,480,.3)
    if t>=X:
        u=t-X;c=clip('N');o=c.at(u);G=over(np.full((H,W,3),(238,243,247),'f4'),o);fog(G,t,[0,300,620,900,1300,1920],[1,.92,.55,.28,.12,.30]);G=soft(G,.3,t);dark(G,[0,1450,1920],[1,1,.72]);vig(G,.14);date(G,u,['10 липня 1651 р.'],1400,.5,60);date(G,u,['Іван Богун, полковник'],250,.5,64);q=ez((t-X)/.5);F=G if q>=1 or F is None else F*(1-q)+G*q
    return F
def s_U(t):
    c=clip('U');o=c.at(t);F=flamebg(t,31,1.02,-.02,5,44);glow(F,540,560,280,(255,140,40),.5);z=.78+.004*t;o=cv2.warpAffine(o,np.float32([[z,0,540-540*z],[0,z,720-960*z]]),(W,H));F=over(F,o);F=soft(F,.25,t);vig(F,.4);grad(F,1180,1450,(16,2,4),0,.72);text(F,t,'Битву програно.',84,540,1350,.2);text(F,t,'Боротьба триває.',84,540,1450,1.9,'#ffe0a0');return F
NM=list(S_)
def scene(k,t):return globals()['s_'+k](t)
def frame(i):
    t=i/FPS;X=.5;k=next((q for q in NM if S_[q][0]<=t<S_[q][1]),NM[-1]);a=S_[k][0];F=scene(k,t-a);n=NM.index(k)
    if n and t-a<X:q=ez((t-a)/X);F=scene(NM[n-1],t-S_[NM[n-1]][0])*(1-q)+F*q
    sub_draw(F,t,1730 if k=='A' else 1615);D=TL['D']
    if t<.4:F=F*(t/.4)
    if t>D-.8:F=F*max(0,(D-t)/.8)
    return np.clip(F,0,255).astype('u1')
if __name__=='__main__':main('f2',frame)
