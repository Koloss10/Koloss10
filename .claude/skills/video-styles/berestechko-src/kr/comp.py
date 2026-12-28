"""9 кадрів у вигляді серіалу «Країна»: python comp.py N…"""
import sys,os,json,glob;sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']+'/be')
from comp import *
import comp as C0
KR=__import__('os').environ['VIDEO_ROOT']+'/kr/';C0.AR['jan']=tuple(json.load(open(BE+'jan.json')))
PH=lambda s:ImageFont.truetype(Q+'fo/Philosopher-Bold.ttf',int(s))
Y,X=np.mgrid[0:H,0:W].astype('f4');A_=lambda im:np.asarray(im.convert('RGB')).astype('f4');I_=lambda a:Image.fromarray(a.clip(0,255).astype('u1')).convert('RGBA')
def R3(k):
    f=KR+(f'f{k}.png' if os.path.exists(KR+f'f{k}.png') else f's{k}.png');a=Image.open(f).convert('RGBA').resize((W,H),Image.LANCZOS);return a,{q:(v[0]*W,v[1]*H) for q,v in json.load(open(f[:-4]+'.json')).items()}
def mix(a,c,m):m=m[...,None];return a*(1-m)+np.array(c,'f4')*m
def soft(im,b=.35,s=1.0):
    """ледь мʼяка телевізійна картинка: світіння і зерно"""
    a=A_(im);g=cv2.GaussianBlur(a,(0,0),16);a=255-(255-a)*(1-g/255*b*.6);a=cv2.GaussianBlur(a,(0,0),.6);a+=np.random.default_rng(1).normal(0,3.2,(H,W,1));return I_(a*s)
def txt(im,x,y,rows,s=54,c='#fff',an='mm',lh=1.08,b=9):
    L=lay();d=ImageDraw.Draw(L)
    for i,t in enumerate(rows):d.text((x,y+i*s*lh),t,font=PH(s),fill=c,anchor=an)
    shadowed(im,L,3,5,b,.95);shadowed(im,L,0,0,3,.5)
def date(im,rows,y=1745,w=430,s=66):
    """темно-червона табличка внизу по центру"""
    h=int(len(rows)*s*1.05+44);w=int(max(w,max(PH(s).getlength(t) for t in rows)+70));n=nz(h,w,1,7,5,.62);v=np.clip((n-.42)*2.6,0,1);yy=np.linspace(0,1,h)[:,None];v=v*(.25+.9*yy);a=np.stack([16+168*v,3+8*v,5+10*v],-1);im.paste(I_(a),(int(W/2-w/2),int(y-h/2)));txt(im,W/2,y-(len(rows)-1)*s*.52,rows,s,lh=1.04)
def card(im,x,y,k,rows,w=270):
    """портрет і під ним червона стрічка"""
    src,q=C0.AR[k];h=int(w*1.22);a=Image.open(BE+'art/'+src).convert('RGB');cx=(q[0]+q[2])/2;ww=q[2]-q[0];t=q[1];a=a.resize((w,h),Image.LANCZOS,box=(cx-ww/2,t,cx+ww/2,min(a.height,t+ww*h/w)));L=lay();L.paste((30,4,6,255),(int(x-w/2-9),int(y-h/2-9),int(x+w/2+9),int(y+h/2+9)));L.paste(a,(int(x-w/2),int(y-h/2)));shadowed(im,L,5,9,14,.8)
    rh=int(w*1.25);y0=int(y+h/2+34);n=nz(rh,w,1,6,8,.62);yy=np.linspace(0,1,rh)[:,None];v=np.clip((n-.38)*2.4,0,1)*(.08+1.15*yy);p=np.stack([22+215*v,3+12*v,5+12*v],-1);r=Image.fromarray(p.clip(0,255).astype('u1')).convert('RGBA');al=np.clip((1-yy)*6,0,1)*np.ones((1,w));r.putalpha(Image.fromarray((al*245).astype('u1')));L=lay();L.paste(r,(int(x-w/2),y0));im.alpha_composite(L);s=w*.175
    q=s
    while PH(q).getlength(rows[0])>w+34:q-=1
    txt(im,x,y0+s*.8,rows[:1],q);txt(im,x,y0+s*1.9,rows[1:],s*.80)
def skyblue(top=(92,142,206),hor=(236,244,250),y0=1000,seed=4,cl=.35):
    t=np.clip(Y/y0,0,1)[...,None]**1.3;a=np.array(top,'f4')*(1-t)+np.array(hor,'f4')*t;n=nz(H,W,3,9,seed,.6,.35);return mix(a,(250,252,255),np.clip((n-.5)*2.2,0,1)*cl)
def haze(im,y,wd,c,a):return I_(mix(A_(im),c,np.exp(-((Y-y)/wd)**2)*a))
def flames(seed=4,sm=7,b=1.):
    """розмите полумʼя: темно-червоне зверху, жовте знизу"""
    n=nz(H//4,W//4,2,8,seed,.56);m=nz(H//4,W//4,2,5,seed+3,.6);yy=np.linspace(0,1,H//4)[:,None];v=np.clip((n-.40)*2.1+(yy-.42)*.62,0,1);d=np.clip((m-.30)*1.7,0,1);st=[0,.28,.55,.8,1];cc=np.array([[14,2,3],[96,8,8],[178,44,8],[236,130,20],[255,206,96]],float);a=np.stack([np.interp(v*(.45+.6*d),st,cc[:,i]) for i in range(3)],-1).astype('f4');return cv2.GaussianBlur(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),sm)*b
def trail(im,P,w,seed=1):
    """вогняний слід походу"""
    c=np.array(P);d=np.hypot(*np.diff(c,axis=0).T);t=np.r_[0,np.cumsum(d)];u=np.arange(0,t[-1],3);px=np.stack([np.interp(u,t,c[:,i]) for i in(0,1)],1);r=np.random.default_rng(seed);a=np.zeros((H,W),'f4')
    for i,(x,y) in enumerate(px):
        q=i/len(px);z=w*(.30+.75*q)*(1.0 if q<.97 else 1-(q-.97)*20);z=max(z,2)
        for _ in range(7):e=r.normal(0,z*.42,2);cv2.circle(a,(int(x+e[0]),int(y+e[1])),int(max(1,z*r.uniform(.05,.22))),float((.25+.75*q)*r.uniform(.5,1)),-1,cv2.LINE_AA)
    n1=nz(H,W,4,9,seed+7)-.5;n2=nz(H,W,4,9,seed+8)-.5;a=cv2.remap(a,X+n1*46,Y+n2*46,cv2.INTER_LINEAR);a=np.clip(cv2.GaussianBlur(a,(0,0),2.6)*1.05,0,1);g=cv2.GaussianBlur(a,(0,0),22);n=nz(H,W,4,9,seed+5);v=np.clip(a*(.55+.8*n),0,1);col=np.stack([np.interp(v,[0,.35,.7,1],q) for q in((130,220,255,255),(8,60,160,236),(4,8,30,140))],-1);b=A_(im);b=mix(b,(120,10,4),np.clip(g*1.1,0,.7));m=np.clip(a*1.7,0,1)[...,None];return I_(b*(1-m)+col*m)
def slant(im,x,y,t,s=52,ang=0,c=(255,255,255)):
    """біла назва, що лежить на карті"""
    f=PH(s);w=int(f.getlength(t))+60;p=Image.new('RGBA',(w,int(s*2)),(0,0,0,0));d=ImageDraw.Draw(p)
    for k in(5,4,3,2,1):d.text((30+k*.6,s+k),t,font=f,fill=(70,74,70),anchor='lm')
    d.text((30,s),t,font=f,fill=c,anchor='lm');p=p.transform(p.size,Image.AFFINE,(1,.22,-.22*s,0,1,0),Image.BICUBIC).rotate(ang,expand=True,resample=Image.BICUBIC);L=lay();L.paste(p,(int(min(max(x-p.width/2,-10),W+10-p.width)),int(y-p.height/2)));shadowed(im,L,3,6,7,.65)
def fin(im,v=.45):return vig(im,v)
def f1():
    im=I_(flames(4));im=fin(soft(im,.1),.4);txt(im,W/2,250,['Битва під','Берестечком'],116,lh=1.02);card(im,290,790,'jan',['Ян Казимир','(1648–1668)','король Польщі'],350);card(im,790,790,'bog',['Хмельницький','(1595?–1657)','гетьман'],350);date(im,['червень','1651 р.'],s=78);return im
def f2():
    im,P=R3('M');bg=I_(skyblue((40,70,60),(150,180,140),500));bg.alpha_composite(im);im=soft(bg,.25);im=I_(A_(im)*np.interp(Y,[0,420,1450,1900],[.55,1,1,.45])[...,None])
    for k,w,s in(('t',34,3),('c',38,2),('p',34,1)):im=trail(im,[P[q] for q in sorted(P) if q.startswith('_'+k)][3:],w,s)
    im=fin(im,.45);G=(255,232,96);name(im,470,P['war'][1]-190,'РІЧ ПОСПОЛИТА',66,12,-4,G,235);name(im,P['n_h'][0]-40,P['n_h'][1]-16,'УКРАЇНА',56,8,-4,(255,222,170),240);slant(im,820,P['bah'][1]-190,'Кримське ханство',42,-8,(255,236,150))
    x,y=P['be'];glow(im,x,y,60,(255,150,30),.8);L=lay();ImageDraw.Draw(L).ellipse((x-62,y-40,x+62,y+40),outline=(255,214,40),width=9);shadowed(im,L,0,3,8)
    for k,t,dx,dy in(('war','Варшава',120,-6),('kyi','Київ',70,-8),('lvi','Львів',-86,14),('bah','Бахчисарай',-150,12)):
        q=P[k];L=lay();ImageDraw.Draw(L).ellipse((q[0]-8,q[1]-7,q[0]+8,q[1]+7),fill=(255,255,255));shadowed(im,L,1,2,3);txt(im,q[0]+dx,q[1]+dy,[t],42)
    txt(im,x+120,y-86,['Берестечко'],58,'#ffe45c');date(im,['червень','1651 р.']);return im
def f3():
    a,_=R3('H');im=I_(skyblue());im.alpha_composite(a);m=np.asarray(a.getchannel('A'));hy=int(np.argmax((m>128).mean(1)>.5));im=haze(im,hy+10,95,(232,240,248),.75);im=soft(im,.3);im=I_(A_(im)*np.interp(Y,[0,1500,1920],[1,1,.55])[...,None]);im=fin(im,.35);card(im,300,300,'bog',['Хмельницький','гетьман'],270);date(im,['козацьке військо','йде на Волинь'],s=56);return im
def f4():
    a,P=R3('T');im=I_(flames(12,6,1.2)*np.interp(Y,[0,300],[.75,1])[...,None]);ye=int(P['e'][1]);t=A_(a)*(1-.80*np.clip(np.hypot((X-W/2)/(W*.86),(Y-ye-560)/860),0,1)[...,None]**3);al=np.asarray(a.getchannel('A'))/255.;im=I_(A_(im)*(1-al[...,None])+t*al[...,None])
    y1=int(P['a'][1]+55);k=np.clip((Y-y1)/14,0,1);n=nz(H,W,1,7,3,.6);im=I_(A_(im)*(1-k[...,None])+np.stack([22+66*np.clip(n-.4,0,1)*2,3+6*n,6+7*n],-1)*k[...,None]);im=soft(im,.12);im=fin(im,.3);txt(im,W/2,170,['Битва під Берестечком'],88);txt(im,W/2,268,['(28–30 червня 1651 року)'],62)
    xa,xb=P['a'][0],P['b'][0];txt(im,xa,y1+66,['100 000'],96);txt(im,xa,y1+130,['козаки'],44,'#ffd9a8');txt(im,xa,y1+210,['30 000'],84);txt(im,xa,y1+268,['татари'],44,'#ffd9a8');txt(im,xb,y1+66,['80 000'],96);txt(im,xb,y1+130,['польське військо'],44,'#ffd9a8');return im
def f5():
    a,P=R3('B');im=I_(skyblue((30,60,40),(110,150,90),420));im.alpha_composite(a);im=haze(im,P['c1'][1]-60,120,(150,190,120),.55);im=soft(im,.35);im=I_(A_(im)*np.interp(Y,[0,300,1500,1920],[.45,1,1,.5])[...,None])
    def mv(p,q,w,c):
        nonlocal im
        im=arrow_(im,P[p],P[q],w,c)
    mv('a0','a1',40,(30,120,60));mv('b0','b1',46,(30,120,60));mv('c0','c1',42,(214,118,30));im=fin(im,.4)
    slant(im,P['pol'][0],P['pol'][1]+4,'Ян Казимир',58);slant(im,P['vys'][0]+30,P['vys'][1]+4,'Вишневецький',42);slant(im,P['pot'][0]-10,P['pot'][1]+4,'Потоцький',44);slant(im,P['tab'][0]+30,P['tab'][1]-10,'Козацький табір',50,0,(255,236,190));slant(im,P['tat'][0]-30,P['tat'][1]-26,'Татари',56,0,(255,226,140));slant(im,P['riv2'][0]+10,P['riv2'][1]-46,'р. Пляшівка',44,9,(224,246,255));slant(im,P['sty2'][0]-60,P['sty2'][1]+20,'р. Стир',46,2,(224,246,255));slant(im,P['tor'][0]+20,P['tor'][1]-78,'Берестечко',46)
    date(im,['30 червня','1651 р.']);return im
def arrow_(im,p,q,w,c):
    p,q=np.array(p),np.array(q);d=q-p;n=np.array([-d[1],d[0]])/np.hypot(*d);m=(p+q)/2+n*np.hypot(*d)*.10;L=im.copy();C0.arrow(L,[p,m,q],w,c,225);return L
def f6():
    a,_=R3('V');im=I_(skyblue((60,50,40),(190,150,100),260));im.alpha_composite(a);b=A_(im);g=np.exp(-(((X-W*.55)/620)**2+((Y-1040)/230)**2));n=nz(H,W,2,8,7,.58);b=255-(255-b)*(1-(g*(.35+.75*n))[...,None]*np.array([1.,.46,.08]));b*=np.array([1.04,.98,.84]);im=soft(I_(b),.3);im=haze(im,150,170,(120,96,66),.6);im=I_(A_(im)*np.interp(Y,[0,1350,1920],[.9,1,.45])[...,None]);im=fin(im,.45);date(im,['гусари атакують','козаків'],s=60);return im
def f7():
    a,_=R3('S');hy=1130;t=np.clip(Y/hy,0,1);sk=np.stack([np.interp(t,[0,.3,.62,.85,1],q) for q in((38,92,236,255,255),(30,66,164,214,232),(26,36,44,84,150))],-1).astype('f4');xx=(X-W/2)/(.35+1.5*(1-t)+.02);n0=nz(H,W,1,8,21,.6);n=cv2.remap(n0,(xx*.55+W/2).clip(0,W-1).astype('f4'),(Y*1.9%H).astype('f4'),cv2.INTER_LINEAR);n=cv2.GaussianBlur(cv2.resize(nz(H//2,W//4,2,8,33,.6),(W,H)),(0,0),2)*.6+n0*.4;cl=np.clip((n-.50+.30*(1-t)-.10*t)*4.2,0,1);sk=mix(sk,(34,24,20),cl*.88);ed=np.clip(cl-cv2.GaussianBlur(cl,(0,0),9),-1,0)*-1;sk+=ed[...,None]*np.array([150,110,40]);s=np.exp(-(((X-W*.60)/300)**2+((Y-hy+120)/170)**2));sk=255-(255-sk)*(1-s[...,None]*np.array([.95,.8,.35]));im=I_(sk);im.alpha_composite(a);im=haze(im,hy+40,70,(255,190,90),.28);im=soft(im,.45);im=fin(im,.5);date(im,['хан веде орду','з поля бою'],s=60);return im
def f8():
    a,_=R3('N');im=I_(np.full((H,W,3),(238,243,247),'f4'));im.alpha_composite(a);b=A_(im);n=nz(H,W,1,7,9,.55);f=np.interp(Y,[0,560,760,1100,1500,1920],[1,.92,.62,.30,.16,.34])+(n-.5)*.42*np.interp(Y,[500,900,1920],[0,1,.8]);im=soft(I_(mix(b,(240,245,249),np.clip(f,0,1))),.3);im=vig(im,.14);date(im,['10 липня','1651 р.']);return im
def f9():
    a=Image.open(KR+('fU.png' if os.path.exists(KR+'fU.png') else 'sU.png')).convert('RGBA');a=a.crop(a.getbbox());h=1250;a=a.resize((int(a.width*h/a.height),h),Image.LANCZOS);im=I_(flames(31,8,1.05));glow(im,W/2,560,260,(255,140,40),.55);L=lay();L.paste(a,(int(W/2-a.width/2),130));shadowed(im,L,8,10,26);im=soft(im,.25);im=fin(im,.4);grad(im,1180,1500,(16,2,4),0,.72);txt(im,W/2,1470,['Військо вийшло з оточення.','Восени козаки знову стали','до бою під Білою Церквою.'],64,lh=1.2);return im
if __name__=='__main__':
    for k in sys.argv[1:]:globals()['f'+k]().convert('RGB').save(KR+f'o{k}.png')
