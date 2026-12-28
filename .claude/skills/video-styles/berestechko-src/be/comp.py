"""кадри Берестечка: python comp.py N…"""
import sys,json,os,math,numpy as np,cv2;sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']+'/st2')
from pic import *
BE=__import__('os').environ['VIDEO_ROOT']+'/be/'
def nz(h,w,o0,o1,seed,p=.55,sx=1.):
    r=np.random.default_rng(seed);z=sum(cv2.resize(r.random((max(2,int(2**o*h/w))+1,int(2**o*sx)+2)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*p**(o-o0) for o in range(o0,o1));return (z-z.min())/(z.max()-z.min())
def fire(h=H,w=W,seed=1,base=.0,rise=1.2,hot=1.):
    """полумʼя: шум, розтягнутий угору; яскравіше знизу"""
    a=nz(h//2,w//2,2,8,seed,.6,1.9);b=nz(h//2,w//2,2,6,seed+9);y,x=np.mgrid[0:h//2,0:w//2].astype('f4');a=cv2.remap(a,x+(b-.5)*150,np.clip(y+(nz(h//2,w//2,2,6,seed+5)-.5)*190,0,h//2-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);g=(y/(h/2))**rise
    v=np.clip((a-.52+g*.62+base)*1.75,0,1)*hot;v=cv2.GaussianBlur(cv2.resize(v,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),1.5);v=np.clip(v,0,1)
    v=v*.84;st=np.array([0,.25,.5,.72,.9,1]);c=np.array([[10,3,4],[70,8,8],[168,30,10],[240,112,20],[255,196,70],[255,238,170]],float);return Image.fromarray(np.stack([np.interp(v,st,c[:,i]) for i in range(3)],-1).astype('u1')).convert('RGBA')
def smoke_bg(h=H,w=W,seed=2):
    a=nz(h,w,1,8,seed,.6);v=np.clip((a-.32)*1.7,0,1);y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j];v*=1-.45*np.clip(np.hypot(x*.7,y),0,1);return Image.fromarray(np.stack([14+150*v,4+14*v,6+18*v],-1).clip(0,255).astype('u1')).convert('RGBA')
def ribbon_date(im,x,y,rows,s=58):
    f=[SC(s*(1 if i==0 else .78)) for i in range(len(rows))];w=int(max(q.getlength(t) for q,t in zip(f,rows))+80);h=int(s*1.02*len(rows)+34);b=np.asarray(smoke_bg(h,w,3)).copy();b[...,:3]=(b[...,:3]*.75+np.array([52,2,6])).clip(0,255);p=Image.fromarray(b);d=ImageDraw.Draw(p);d.rectangle((4,4,w-5,h-5),outline=(226,178,92),width=2)
    for i,t in enumerate(rows):d.text((w/2,17+s*.46+i*s*.98),t,font=f[i],fill='#fff',anchor='mm')
    L=lay();L.paste(p,(int(x-w/2),int(y-h/2)));shadowed(im,L,4,8,10)
AR=dict(bog=('bog2',(122,8,378,300)),jan=(None,None),isl=('isl',(262,62,552,444)))
def person(im,x,y,k,nm,sub_,w=300,num=False):
    """портрет у тонкій рамці й червона стрічка з імʼям"""
    src,q=AR[k];h=int(w*1.28);a=Image.open(BE+'art/'+src).convert('RGB')
    cx=(q[0]+q[2])/2;ww=q[2]-q[0];hh=ww*h/w;t=q[1];a=a.resize((w,h),Image.LANCZOS,box=(cx-ww/2,t,cx+ww/2,min(a.height,t+hh)))
    if k=='isl':a=ImageEnhance.Contrast(a).enhance(1.05)
    L=lay();d=ImageDraw.Draw(L);rw=int(w*1.0);fs=SC(w*.165);
    while fs.getlength(nm)>rw-22:fs=SC(fs.size-1)
    y0=y+h//2;rb=np.asarray(smoke_bg(int(w*.60),rw,5)).copy();rb[...,:3]=(rb[...,:3]*.8+np.array([70,4,10])).clip(0,255);al=np.clip((1-np.linspace(0,1,rb.shape[0]))*3.2,0,1);rb[...,3]=(al[:,None]*255).astype('u1');L.alpha_composite(Image.fromarray(rb),(int(x-rw/2),int(y0)))
    d=ImageDraw.Draw(L);d.rectangle((x-w/2-12,y-h/2-12,x+w/2+11,y+h/2+11),fill=(92,14,18));d.rectangle((x-w/2-12,y-h/2-12,x+w/2+11,y+h/2+11),outline=(232,190,104),width=4);L.paste(a,(int(x-w/2),int(y-h/2)));d.rectangle((x-w/2,y-h/2,x+w/2,y+h/2),outline=(30,10,8),width=3);d.text((x,y0+15+w*.10),nm,font=fs,fill='#fff',anchor='mm');it=FI(w*.23) if num else IT(w*.112,700)
    while it.getlength(sub_)>rw-14:it=IT(it.size-1,700)
    d.text((x,y0+15+w*(.30 if num else .24)),sub_,font=it,fill=(255,226,178),anchor='mm');shadowed(im,L,6,12,18,.8)
def R3(k):
    f=BE+(f'f{k}.png' if os.path.exists(BE+f'f{k}.png') else f's{k}.png');a=Image.open(f).convert('RGBA').resize((W,H),Image.LANCZOS);P=json.load(open(f[:-4]+'.json'));return a,{q:(v[0]*W,v[1]*H) for q,v in P.items()}
def grad(im,y0,y1,c,a0,a1):
    m=np.zeros((H,W),'f4');y=np.arange(H);v=np.interp(y,[y0,y1],[a0,a1]);v[(y<min(y0,y1))]=v[max(0,min(y0,y1))];m[:]=v[:,None];L=Image.new('RGBA',(W,H),c+(0,));L.putalpha(Image.fromarray((m*255).clip(0,255).astype('u1')));im.alpha_composite(L)
def embers(im,n=90,seed=1,y0=0):
    r=np.random.default_rng(seed);L=lay();d=ImageDraw.Draw(L)
    for _ in range(n):x,y=r.uniform(0,W),r.uniform(y0,H);q=r.uniform(1.2,4.5);d.ellipse((x-q,y-q*1.6,x+q,y+q*1.6),fill=(255,int(r.uniform(140,220)),70,int(r.uniform(120,240))))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(5)));im.alpha_composite(L)
def glow(im,x,y,r,c=(255,150,50),a=.8):
    yy,xx=np.mgrid[0:H,0:W];g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))*a;b=np.asarray(im).astype('f4');b[...,:3]=255-(255-b[...,:3])*(1-g[...,None]*np.array(c)/255);im.paste(Image.fromarray(b.clip(0,255).astype('u1')))
def flame(im,x,y,w,h,seed):
    f=np.asarray(fire(h,w,seed,.22,.9)).copy();yy,xx=np.mgrid[0:1:h*1j,-1:1:w*1j];n=nz(h,w,2,6,seed+2);m=np.clip((yy**.7-abs(xx)*.95+(n-.5)*.9-.12)*3,0,1)*np.clip((1-yy)*7,0,1);f[...,3]=(m*255).astype('u1');im.alpha_composite(Image.fromarray(f),(int(x-w/2),int(y-h))) if x-w/2>=0 and x+w/2<W else im.paste(Image.alpha_composite(im.crop((int(x-w/2),int(y-h),int(x+w/2),int(y))).resize((w,h)),Image.fromarray(f)),(int(x-w/2),int(y-h)))
def lab(im,x,y,t,s=44,c='#fff',bg=None):
    f=FI(s);L=lay();d=ImageDraw.Draw(L);w=f.getlength(t)
    if bg:d.rounded_rectangle((x-w/2-14,y-s*.58,x+w/2+14,y+s*.58),7,fill=bg+(232,),outline=(255,240,205),width=2)
    d.text((x,y),t,font=f,fill=c,anchor='mm',stroke_width=0 if bg else 4,stroke_fill=(20,16,12));shadowed(im,L,3,5,6)
RED,BLU,GLD=(158,20,34),(34,78,168),(190,112,14)
def s1():
    im=fire(seed=4,base=-.10,rise=1.5);grad(im,300,1150,(12,2,4),.72,.10);embers(im,120,3,300);im=vig(im,.5);person(im,290,480,'bog','Хмельницький','гетьман України',392);person(im,790,480,'jan','Ян Казимир','король Польщі',392)
    big(im,[('БЕРЕСТЕЧКО',214)],1150);big(im,[('1651',330)],1405,col='#ffd54a');sub(im,'найбільша битва Хмельниччини','найбільша',1650);return im
def s2():
    im,P=R3('M');grad(im,150,520,(22,5,8),.92,0);grad(im,1500,1800,(22,5,8),0,.9);im=vig(im,.35);big(im,[('ТРИ ВІЙСЬКА',138),('ЙДУТЬ НА ВОЛИНЬ',112)],122)
    for k,t in(('war','Варшава'),('kyi','Київ'),('bah','Бахчисарай'),('lvi','Львів')):town(im,*P[k],t,'l' if k in('bah','lvi') else 'r',40)
    name(im,565,P['war'][1]-60,'РІЧ ПОСПОЛИТА',46,5,-4,(255,232,120),235);name(im,P['n_h'][0]+10,P['n_h'][1]-14,'ГЕТЬМАНЩИНА',40,5,-3,(255,214,190),240);lab(im,722,1312,'КРИМСЬКЕ ХАНСТВО',34,bg=GLD)
    x,y=P['be'];glow(im,x,y,44,(255,190,60),.7);ring(im,x,y,46,8,.72);town(im,x,y,'',s=10);lab(im,x-4,y-74,'БЕРЕСТЕЧКО',50,'#ffd54a')
    person(im,140,458,'jan','Ян Казимир','80 000',178,True);person(im,930,470,'bog','Хмельницький','100 000',184,True);person(im,800,P['bah'][1]+172,'isl','Іслам-Ґерай','30 000',180,True)
    ribbon_date(im,300,1600,['червень 1651'],62);return im
def s3():
    im,P=R3('T');f=fire(seed=12,base=.10,rise=.4);b=np.asarray(im).astype('f4')[...,:3];mk=lambda a:cv2.GaussianBlur(a.astype('f4'),(0,0),1.2)
    y,x=np.mgrid[0:H,0:W];d=np.abs(b-b[40,40]).max(-1);m=mk(np.clip((d-9)/12,0,1));m=np.maximum(m,mk(nd_fill(m>.5)));g=Image.composite(im,f,Image.fromarray((m*255).astype('u1')));im=g.convert('RGBA');bt=smoke_bg(seed=8);k=np.clip((y-1310)/70,0,1);im=Image.composite(bt,im,Image.fromarray((k*255).astype('u1'))) if 0 else im
    grad(im,0,520,(14,3,5),.72,.0);grad(im,1290,1420,(30,4,8),0,.90);im=vig(im,.28);big(im,[('ДВІ АРМІЇ',190)],165);ribbon_date(im,W/2,345,['1 фігурка ≈ 300 людей'],46)
    xa,ya=P['a'];xb,_=P['b'];y0=1430
    lab(im,xa,y0,'КОЗАКИ',62,bg=RED);big(im,[('100 000',118)],y0+100,xa);lab(im,xa,y0+212,'ТАТАРИ',50,bg=GLD);big(im,[('30 000',92)],y0+296,xa,'#ffd98a')
    lab(im,xb,y0,'ПОЛЬСЬКЕ ВІЙСЬКО',50,bg=BLU);big(im,[('80 000',118)],y0+100,xb);L=IT(44,700);q=lay();ImageDraw.Draw(q).text((xb,y0+212),'піхота, шляхта, гусари',font=L,fill=(222,232,255),anchor='mm');shadowed(im,q);return im
def nd_fill(a):
    import scipy.ndimage as nd;return nd.binary_fill_holes(nd.binary_opening(a,iterations=2))
def s4():
    im,P=R3('B');grad(im,180,480,(20,6,8),.90,0);im=vig(im,.3);big(im,[('ТАТАРИ ТІКАЮТЬ',150)],130);ribbon_date(im,W/2,268,['30 червня 1651, третій день бою'],46)
    lab(im,P['pol'][0],P['pol'][1]+92,'КОРОЛЬ',44,bg=BLU);lab(im,max(150,P['vys'][0]),P['vys'][1]+150,'ВИШНЕВЕЦЬКИЙ',36,bg=BLU);lab(im,min(955,P['pot'][0]),P['pot'][1]+140,'ПОТОЦЬКИЙ',36,bg=BLU)
    lab(im,P['tab'][0]+4,P['tab'][1]-46,'КОЗАЦЬКИЙ ТАБІР',42,bg=RED);lab(im,P['tat'][0]-6,P['tat'][1]-92,'ХАН',46,bg=GLD);lab(im,P['tat'][0]-20,P['tat'][1]-42,'30 000',34)
    name(im,500,478,'р. Пляшівка',40,2,17,(232,248,255),255);name(im,800,1618,'р. Стир',44,3,3,(232,248,255),255);town(im,P['tor'][0],P['tor'][1]-30,'Берестечко','r',46)
    x,y=P['tab'];sub(im,'Козаки лишилися самі','самі',1508);return im
def s5():
    im,P=R3('V');glow(im,W*.62,470,190,(255,190,90),.75);grad(im,0,420,(24,4,10),.62,0);im=vig(im,.45);big(im,[('КРИЛАТІ ГУСАРИ',146),('ПРОТИ КОЗАКІВ',146)],150);embers(im,60,7,500);sub(im,'Вози стали фортецею','фортецею',1735);return im
def s6():
    im,P=R3('N')
    for i,(k,(x,y)) in enumerate(sorted((k,v) for k,v in P.items() if k.startswith('fire'))):
        glow(im,x,y-60,120,(255,110,30),.55);w=190+(i*37)%80
        if 0<x<W:flame(im,x,y+6,w,250+(i*53)%110,20+i)
    for k,(x,y) in P.items():
        if k.startswith('t') and 0<x<W:
            s=max(.35,min(1.3,(y-560)/330));glow(im,x,y-8,70*s,(255,150,50),.85);flame(im,x,y+18*s,max(16,int(46*s)),max(24,int(92*s)),40+int(y))
    grad(im,0,430,(6,8,20),.72,0);im=vig(im,.42);embers(im,70,9,420);big(im,[('ПЕРЕПРАВА',176),('ЧЕРЕЗ БОЛОТО',146)],150);ribbon_date(im,W/2,432,['ніч на 10 липня'],50);sub(im,'Гать з возів, колод і списів','Гать',1735);return im
def s7():
    im=fire(seed=31,base=-.02,rise=1.7);grad(im,250,1500,(10,2,4),.80,.62);a=Image.open(BE+('fU.png' if os.path.exists(BE+'fU.png') else 'sU.png')).convert('RGBA');a=a.crop(a.getbbox());k=930/a.height;a=a.resize((int(a.width*k),930),Image.LANCZOS);glow(im,560,520,230,(255,150,40),.55);L=lay();L.paste(a,(int(W/2-a.width/2),110));shadowed(im,L,14,18,26);embers(im,130,5,200);im=vig(im,.45)
    big(im,[('БИТВУ ПРОГРАНО',150)],1150);big(im,[('ВІЙНУ — НІ',206)],1334,col='#ffd54a');q=lay();d=ImageDraw.Draw(q);f=SC(50)
    for i,t in enumerate(('Втрати козаків: від 3 000 до 30 000,','історики сперечаються досі.','Восени козаки знову дали бій —','під Білою Церквою.')):d.text((W/2,1482+i*62),t,font=f,fill='#fff',anchor='mm')
    shadowed(im,q,3,5,8,.95);return im
if __name__=='__main__':
    if os.path.exists(BE+'art/jan'):AR['jan']=('jan',None)
    J=json.load(open(BE+'jan.json')) if os.path.exists(BE+'jan.json') else None
    AR['jan']=tuple(J) if J else AR['bog']
    for k in sys.argv[1:]:globals()['s'+k]().convert('RGB').save(BE+f'o{k}.png')
