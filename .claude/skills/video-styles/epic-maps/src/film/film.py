"""збірка пробного відео: карти (2D поверх 3D-рельєфу) + кадри бою"""
import sys,os,json,math,random
M2=os.environ['VIDEO_ROOT']+'/m2/';M3=os.environ['VIDEO_ROOT']+'/m3/';os.chdir(M2);sys.path.insert(0,M2);ARGV=sys.argv[1:];sys.argv=['x','f']
import numpy as np,cv2;cv2.setNumThreads(1)
from PIL import Image,ImageDraw,ImageFilter
import comp2 as K2;from comp2 import *
import cards2 as CD
TL=json.load(open(M3+'tl.json'));FPS=24;W,H=1080,1920
hexc=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
def ez(q):q=min(1,max(0,q));return q*q*(3-2*q)
def eo(q):q=min(1,max(0,q));return 1-(1-q)**3
def kf(L,t):
    if t<=L[0][0]:return np.array(L[0][1],float)
    for (a,u),(b,v) in zip(L,L[1:]):
        if t<=b:q=ez((t-a)/(b-a));return np.array(u,float)*(1-q)+np.array(v,float)*q
    return np.array(L[-1][1],float)
# ---------- накладання
def blit(F,sp,x,y,a=1.,s=1.):
    """sp: RGBA uint8, (x,y) — центр, субпіксельно"""
    if a<=.01:return
    h,w=sp.shape[:2];hw,hh=w*s/2,h*s/2;x0,y0=int(math.floor(x-hw))-1,int(math.floor(y-hh))-1;x1,y1=int(x+hw)+3,int(y+hh)+3;X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if X1<=X0 or Y1<=Y0:return
    pm=sp.astype('f4');pm[...,:3]*=pm[...,3:]/255;q=cv2.warpAffine(pm,np.float32([[s,0,x-hw-X0],[0,s,y-hh-Y0]]),(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR if s>=.75 else cv2.INTER_AREA);al=q[...,3:]*a/255;R=F[Y0:Y1,X0:X1];R[:]=np.clip(R*(1-al)+q[...,:3]*a,0,255)
def spr(im):return np.asarray(im.convert('RGBA'))
_S={}
def sprite(key,fn):
    if key not in _S:_S[key]=fn()
    return _S[key]
def canvas(w,h,draw):
    L=Image.new('RGBA',(int(w*SS),int(h*SS)),(0,0,0,0));draw(L);return spr(L.resize((int(w),int(h)),Image.LANCZOS))
def pill_sp(side,num,name,txt,loss='',sc=1.):
    def f():
        fo=OS(int(25*sc*SS));fs=OS(int(19*sc*SS));nw=(fo.getlength(num)+12*SS) if num else 0;mw=(fo.getlength(name)+8*SS) if name else 0;w=nw+mw+fo.getlength(txt)+14*SS+((fs.getlength(loss)+8*SS) if loss else 0);h=36*sc*SS;p=8*SS;L=Image.new('RGBA',(int(w+2*p),int(h+2*p)),(0,0,0,0));sh=Image.new('RGBA',L.size,(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle((p,p+3*SS,p+w,p+h+3*SS),7*SS,fill=(0,0,0,170));L=Image.alpha_composite(L,sh.filter(ImageFilter.GaussianBlur(3*SS)));e=ImageDraw.Draw(L)
        e.rounded_rectangle((p,p,p+w,p+h),7*SS,fill=(14,11,9,236),outline=(255,240,205,255),width=int(1.6*SS));c=p
        if nw:e.rounded_rectangle((p+2*SS,p+2*SS,p+nw,p+h-2*SS),5*SS,fill=COL[side][0]);e.text((p+nw/2+SS,p+h/2),num,font=fo,fill='#fff',anchor='mm')
        else:e.rectangle((p+2*SS,p+3*SS,p+6*SS,p+h-3*SS),fill=COL[side][0])
        c=p+nw+7*SS
        if mw:e.text((c,p+h/2),name,font=fo,fill='#ffd98a',anchor='lm');c+=mw
        e.text((c,p+h/2),txt,font=fo,fill='#fff6e0',anchor='lm');c+=fo.getlength(txt)+8*SS
        if loss:e.text((c,p+h/2),loss,font=fs,fill='#ff6b5e',anchor='lm')
        return spr(L.resize((L.width//SS,L.height//SS),Image.LANCZOS))
    return sprite(('pill',side,num,name,txt,loss,sc),f)
def card_sp(c,w,h,slm):
    P=14
    return sprite(('card',c[2],c[3],str(c[4]),w,h),lambda:canvas(w+2*P,h+2*P,lambda L:(slim if slm else card3)(L,P,P,w,h,c)))
def lab_sp(t,s):return sprite(('lab',t,s),lambda:canvas(PB(s).getlength(t)+40,s*2.0,lambda L:lab(L,(PB(s).getlength(t)+40)/2,s,t,s,'c')))
def title_sp(t,sub):
    def f():
        def d(L):
            e=ImageDraw.Draw(L);s=70;fo=OS(s*SS)
            while fo.getlength(t)>960*SS:s-=2;fo=OS(s*SS)
            e.text((540*SS+3,48*SS+6),t,font=fo,fill=(0,0,0,150),anchor='mm',stroke_width=6*SS,stroke_fill=(0,0,0,120));e.text((540*SS,48*SS),t,font=fo,fill=CR,anchor='mm',stroke_width=4*SS,stroke_fill='#1a1410');fo=OS(29*SS);w=fo.getlength(sub)/2+18*SS;e.rectangle((540*SS-w,94*SS,540*SS+w,134*SS),fill='#b5231f');e.text((540*SS,113*SS),sub,font=fo,fill=CR,anchor='mm')
        return canvas(1080,146,d)
    return sprite(('title',t),f)
def rows_draw(F,t,y,rs,x0,x1,up):
    """rs: [(картки, висота, час появи)]; крок появи .10 с"""
    for r,h,t0 in rs:
        n=len(r);g=8;w=min((x1-x0-g*(n-1))/n,420 if n>1 else 440);tot=w*n+g*(n-1);x=(x0+x1)/2-tot/2
        for i,c in enumerate(r):
            q=eo((t-t0-(i*.10))/.38)
            if q>0:blit(F,card_sp(c,int(w),h,n>3),x+w/2,y+h/2+(1-q)*(60 if up else -60),q)
            x+=w+g
        y+=h+g
# ---------- субтитри
SUB=dict(
v1="Червень 1815-го.|тисяча_вісімсот_п'ятнадцятого / Проти Наполеона / піднімається вся Європа.",
v2="У нього 124~000.|сто_двадцять_чотири_тисячі / Тому він б'є першим: / у стик двох армій.",
v3="Корпуси сходяться / дорогами. / 16|шістнадцятого червня — / одразу дві битви. / Під Ліньї / пруссаків розбито. / Але не добито.",
v4="Далі дороги / розходяться. / Наполеон іде / на Веллінгтона. / Груші шукає пруссаків. / А ті вже повертають / до Ватерлоо.",
v5="18|вісімнадцяте червня. / Корпус д'Ерлона / йде в атаку!",
v6="Але британська кіннота / зминає колони. / Тисячі людей — / за лічені хвилини.",
v7="Увечері Наполеон / кидає в бій гвардію. / Та збоку / вже б'ють пруссаки. / Гвардія відступає. / Це кінець.",
v8="А якби Груші встиг?")
def subs():
    import wave;out=[]
    for k,(st,du) in TL['L'].items():
        w=wave.open(M3+f'v/{k}_f.wav');a=np.frombuffer(w.readframes(w.getnframes()),'i2')/32768;e=np.array([np.sqrt((a[i:i+480]**2).mean()) for i in range(0,len(a)-480,480)]);q=e<.014;gp=[];i=0
        while i<len(q):
            if q[i]:
                j=i
                while j<len(q) and q[j]:j+=1
                if j-i>=8 and i>5 and j<len(q)-3:gp.append((i/100,j/100))
                i=j
            else:i+=1
        B=[]
        for bl in SUB[k].split(' / '):
            ws=[]
            for z in bl.split(' '):x,_,b=z.partition('|');ws.append([x.replace('~','\u00a0'),len(b or x)+1])
            if ws[-1][0][-1] in '.?!:—':ws[-1][1]+=4
            B.append(ws)
        tot=sum(x[1] for b in B for x in b);c=0;o=[0.]
        for b in B[:-1]:
            c+=sum(x[1] for x in b)/tot*du;nr=[g for g in gp if abs((g[0]+g[1])/2-c)<.7 and g[1]>o[-1]+.3];o.append(max(nr,key=lambda g:(g[1]-g[0])-.4*abs(g[1]-c))[1]-.04 if nr else max(c,o[-1]+.3))
        o.append(du+.15)
        for b,t0,t1 in zip(B,o,o[1:]):
            s=sum(x[1] for x in b);u=t0;ts=[]
            for x,n in b:ts.append((st+u,x));u+=(t1-t0)*n/s
            out.append((st+t0,st+t1,ts))
    return out
SB=subs()
def sub_draw(F,t,y=1592):
    for a,b,ws in SB:
        if a<=t<b:
            i=max(j for j,(q,_) in enumerate(ws) if t>=q)
            def f():
                s=84;fo=OS(s*SS);full=lambda:sum(fo.getlength(x) for _,x in ws)+fo.getlength(' ')*1.2*(len(ws)-1)
                while full()>900*SS:s-=2;fo=OS(s*SS)
                def d(L):
                    e=ImageDraw.Draw(L);x=540*SS-full()/2
                    for p in(0,1):
                        x=540*SS-full()/2
                        for j,(_,z) in enumerate(ws):
                            if p==0:e.text((x+2*SS,74*SS),z,font=fo,fill=(0,0,0,190),anchor='lm',stroke_width=8*SS,stroke_fill=(0,0,0,190))
                            else:e.text((x,70*SS),z,font=fo,fill='#ffd23c' if j==i else '#fffaf0',anchor='lm',stroke_width=5*SS,stroke_fill='#120d09')
                            x+=fo.getlength(z)+fo.getlength(' ')*1.2
                return canvas(1080,140,d)
            q=eo((t-a)/.12);blit(F,sprite(('sub',a,i),f),540,y,1,.9+.1*q);return
# ---------- карта
VG=None
def vign(F):
    global VG
    if VG is None:
        y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];v=1-.30*np.clip(np.hypot(x*.9,y)-.62,0,1)**1.3;t=np.linspace(0,1,H);top=1-.55*np.clip(1-t/.17,0,1)**.8;bot=1-.72*np.clip((t-.72)/.16,0,1);VG=(v*(top*bot)[:,None]).astype('f4')[...,None]
    F*=VG
def ggrade(a,sat=1.22,con=1.18):
    a=a.astype('f4')/255;g=a.mean(-1,keepdims=True);a=g+(a-g)*sat;return np.clip((a-.5)*con+.47,0,1)*255
def smoothp(P,n):
    P=[np.array(p,float) for p in P];P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,24,endpoint=False):o.append(.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(-P[i-1]+3*P[i]-3*P[i+1]+P[i+2])*t**3))
    o.append(P[-2]);o=np.array(o);s=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))];u=np.linspace(0,s[-1],n);return np.stack([np.interp(u,s,o[:,k]) for k in(0,1)],1),s[-1]
AC=dict(fr=('#2f6cf0','#8db8ff'),en=('#d62a22','#ff8f80'),pr=('#46526b','#b4c0d8'),at=('#d8cfb6','#ffffff'),ru=('#1f7a36','#7fdc93'))
BC=dict(fr=('#dfe8ff','#2a5ccc','#1b3f96'),en=('#ffe3da','#c62d24','#8d1b15'),pr=('#e6e6ea','#39415a','#20263a'),at=('#c0392b','#ece5d3','#b9b09a'),ru=('#f2ecd2','#2f8a45','#1d5c2d'))
SH=8
def poly(img,pts,col):cv2.fillPoly(img,[np.round(np.asarray(pts)*(1<<SH)).astype('i4')],col,cv2.LINE_AA,SH)
class World:
    """проєкція + малювання стрілок і блоків"""
    def __init__(s,proj,Hf):s.proj=proj;s.Hf=Hf
    def arrow(s,F,P,wd,side,prog,flow=0,fade=.30,up=.12,head=2.3,taper=.42,hl=1.75,a=1.,dash=False,tail=0.):
        if prog<=.02 or a<=0:return
        key=(id(s.Hf),str(P));c,L=sprite(('path',key),lambda:smoothp(P,260));L1=L*prog;m=max(12,int(260*prog));u=np.linspace(0,prog,m)*259;c=np.stack([np.interp(u,np.arange(260),c[:,k]) for k in(0,1)],1)
        hlen=min(wd*hl,L1*.6);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;nn=np.stack([-d[:,1],d[:,0]],1);arc=np.linspace(0,L1,m);h=max(2,int(np.searchsorted(arc,L1-hlen)));z=np.array([max(float(s.Hf(p[0]+i*wd*.6,p[1]+j*wd*.6)) for i in(-1,0,1) for j in(-1,0,1)) for p in c[::6]]);z=np.interp(np.arange(m),np.arange(0,m,6),z);z=cv2.GaussianBlur(z.astype('f4')[None],(0,0),max(1,m*.03))[0]+up
        def outline(ex):
            l=[];r=[]
            for i in range(h):w=wd*(taper+(1-taper)*i/h)/2+ex;l.append((*(c[i]+nn[i]*w),z[i]));r.append((*(c[i]-nn[i]*w),z[i]))
            hd=lambda e:wd*head/2+e*1.6
            b=c[h];n_=nn[min(m-1,(h+m)//2)];l.append((*(b+n_*hd(ex)-d[h]*ex*.8),z[h]));r.append((*(b-n_*hd(ex)-d[h]*ex*.8),z[h]));tip=(*(c[-1]+d[-1]*ex*1.9),z[-1]);return np.array(l+[tip]+r[::-1]),len(l)
        O,_=outline(wd*.11);I,nl=outline(0);pO=s.proj(O);pI=s.proj(I);x0,y0=np.floor(pO.min(0)).astype(int)-14;x1,y1=np.ceil(pO.max(0)).astype(int)+26;x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
        if x1-x0<3 or y1-y0<3:return
        off=np.array((x0,y0));sz=(y1-y0,x1-x0);A=np.zeros(sz,'u1');poly(A,pO-off,255);sh=np.zeros(sz,'u1');poly(sh,pO-off+(6,11),150);sh=cv2.blur(sh,(9,9));B=np.zeros(sz,'u1');poly(B,pI-off,255);lift=np.zeros(sz,'u1');poly(lift,pI-off+(0,4),255)
        C=np.zeros(sz+(3,),'f4');C[:]=hexc('#fff3d6');a0,b0=[np.array(hexc(q),'f4') for q in AC[side]];lf=(lift/255.)[...,None];C=C*(1-lf)+a0*.55*lf;col=np.zeros(sz,'u1')
        # шеврони, що біжать уперед
        stp=wd*1.6;k=-1;ph=(flow*wd*1.5)%stp
        while True:
            s0=ph+k*stp;k+=1
            if s0>L1:break
            pts=[]
            for e_,sg in((0,1),(.5*wd,1)):
                for lat in((-1.25,0,1.25) if e_==0 else (1.25,0,-1.25)):
                    q=s0+e_-abs(lat)*wd*.55;q=min(max(q,0),L1);i=min(m-1,int(q/L1*(m-1)));pts.append((*(c[i]+nn[i]*lat*wd),z[i]))
            poly(col,s.proj(np.array(pts))-off,255)
        cc=(col/255.*.55)[...,None];ins=a0*(1-cc)+b0*cc;bf=(B/255.)[...,None];C=C*(1-bf)+ins*bf;al=A.astype('f4')/255
        if fade or tail or dash:
            fm=np.zeros(sz,'u1');fm[:]=0;pl=s.proj(np.stack([c[:,0]+nn[:,0]*wd*1.9,c[:,1]+nn[:,1]*wd*1.9,z],1))-off;pr=s.proj(np.stack([c[:,0]-nn[:,0]*wd*1.9,c[:,1]-nn[:,1]*wd*1.9,z],1))-off;n=m
            for i in range(0,n-1):
                v=min(1,max(0,(i/n*prog-tail)/max(.01,fade)))
                if dash and i<h and (int(arc[i]/(wd*1.1))%2):v*=.12
                cv2.fillConvexPoly(fm,np.round([pl[i],pr[i],pr[i+1],pl[i+1]]).astype('i4'),int(255*v))
            e_=np.array([pl[-1],pr[-1],pr[-1]+(pr[-1]-pr[-3])*4,pl[-1]+(pl[-1]-pl[-3])*4]);cv2.fillConvexPoly(fm,np.round(e_).astype('i4'),255);fm=cv2.blur(cv2.dilate(fm,np.ones((3,3),'u1')),(5,5)).astype('f4')/255;al=al*fm;sh=sh*fm
        R=F[y0:y1,x0:x1];R*=(1-(sh/255.*.55*a)[...,None]);al=(al*a)[...,None];R[:]=R*(1-al)+C*al
    def boxes(s,F,L):
        """L: (side,x,y,кут,розмір,висота_підйому,alpha)"""
        for side,x,y,rz,sz,up,a in sorted(L,key=lambda q:-q[2]):
            if a<=.02:continue
            z=float(s.Hf(x,y))+up;h=sz*.36;c,q=math.cos(rz),math.sin(rz);R=[(x+c*u-q*v,y+q*u+c*v) for u,v in((-sz/2,-sz*.31),(sz/2,-sz*.31),(sz/2,sz*.31),(-sz/2,sz*.31))];lb=[(x+c*u-q*v,y+q*u+c*v) for u,v in((-sz*.39,-sz*.21),(sz*.39,-sz*.21),(sz*.39,sz*.21),(-sz*.39,sz*.21))]
            V=np.array([(*p,z) for p in R]+[(*p,z+h) for p in R]+[(*p,z+h) for p in lb]+[(p[0]+.10,p[1]-.02,z-up*.6) for p in R]);p=s.proj(V);x0,y0=np.floor(p.min(0)).astype(int)-3;x1,y1=np.ceil(p.max(0)).astype(int)+4;x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
            if x1<=x0 or y1<=y0:continue
            sub=F[y0:y1,x0:x1];T=sub.copy();p=p-(x0,y0);m=np.zeros(T.shape[:2],'u1');poly(m,p[12:16],255);T*=(1-m/255.*.45)[...,None];top,mid,dk=[hexc(k) for k in BC[side]]
            fs=[(0,1),(1,2),(2,3),(3,0)]
            for i,j in fs:
                e=np.array(R[j])-np.array(R[i]);nrm=(e[1],-e[0])
                if nrm[1]<0.0:poly(T,p[[i,j,j+4,i+4]],dk if abs(nrm[0])>abs(nrm[1]) else tuple(int(k*.82) for k in mid))
            poly(T,p[4:8],mid);poly(T,p[8:12],top);sub[:]=sub*(1-a)+T*a
class Map(World):
    def __init__(s,k):
        import scipy.ndimage as nd
        z=np.load(M3+f'cam{k}.npz');s.M=z['M'];s.WD,s.HT=float(z['WD']),float(z['HT']);a=z['H'];h,w=a.shape;lo0,lo1,la0,la1=z['b'];mer=lambda la:math.log(math.tan(math.pi/4+math.radians(la)/2));s.L=lambda lo,la:((lo-lo0)/(lo1-lo0)*s.WD-s.WD/2,(mer(la)-mer(la0))/(mer(la1)-mer(la0))*s.HT-s.HT/2)
        def Hf(x,y):
            u=min(max(x/s.WD+.5,0),1)*(w-1.001);v=min(max(.5-y/s.HT,0),1)*(h-1.001);i,j=int(u),int(v);p,q=u-i,v-j;return a[j,i]*(1-p)*(1-q)+a[j,i+1]*p*(1-q)+a[j+1,i]*(1-p)*q+a[j+1,i+1]*p*q
        s.Hf=Hf;s.plate=ggrade(np.asarray(Image.open(M3+f'plate{k}.png').convert('RGB'))).astype('u1');nm=dict(E='eur',T='bel',R='road',Q='road',Z='road')[k];s.tw=[(t,q,an,(u*s.WD-s.WD/2,s.HT/2-v*s.HT)) for t,q,an,u,v in json.load(open(M2+f'tw_{nm}.json'))];s.view=(1.,540,960)
    def base(s,V):
        V=np.asarray(V,float);q=np.c_[V,np.ones(len(V))]@s.M.T;return np.stack([(q[:,0]/q[:,3]*.5+.5)*1404-162,(.5-q[:,1]/q[:,3]*.5)*2496-288],1)
    def proj(s,V):z,cx,cy=s.view;return (s.base(V)-(cx,cy))*z+(540,850)
    def bg(s,view):
        z,cx,cy=view;s.view=view;return cv2.warpAffine(s.plate,np.float32([[z,0,540-(cx+162)*z],[0,z,850-(cy+288)*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')
    def at(s,x,y,up=0):return s.proj([(x,y,s.Hf(x,y)+up)])[0]
    def labels(s,F,show,a=1.):
        for t,q,an,(x,y) in s.tw:
            if t in show:
                an=show[t] or an;p=s.at(x,y,.05)
                if p[1]>1195:continue
                sz=int(34*float(q)**.4);sp=lab_sp(t,sz);d=dict(l=(sp.shape[1]/2+2,0),r=(-sp.shape[1]/2-2,0),t=(0,-sz*.85),b=(0,sz*.85))[an];cv2.circle(F,(int(p[0]*16),int(p[1]*16)),int(8*16),(28,20,12),-1,cv2.LINE_AA,4);cv2.circle(F,(int(p[0]*16),int(p[1]*16)),int(5.5*16),(248,238,212),-1,cv2.LINE_AA,4);blit(F,sp,p[0]+d[0],p[1]+d[1],a)
    def dens(s,path,dx=(0,0),lin=True):
        P=[np.array(s.L(*p))+dx for p in path]
        if not lin:return [tuple(p) for p in P]
        o=[P[0]]
        for a,b in zip(P,P[1:]):k=max(2,int(np.hypot(*(b-a))/1.1));o+=[a+(b-a)*t for t in np.linspace(0,1,k+1)[1:]]
        return [tuple(p) for p in o]
    def column(s,P,side,n,sz,head,wide=1,gap=1.12,a=1.):
        """колона, голова на частці head шляху; хвіст виходить з початку"""
        c,L=sprite(('path',(id(s.Hf),str(P))),lambda:smoothp(P,260));out=[]
        for i in range(n):
            q=head-(i//wide)*sz*gap/L
            if q<0:continue
            f=min(.999,q)*259;j=int(f);k=min(259,j+1);p=c[j]+(c[k]-c[j])*(f-j);e=c[min(259,j+5)]-c[max(0,j-5)];r=math.atan2(e[1],e[0]);o=((i%wide)-(wide-1)/2)*sz*.72;out.append((side,p[0]-math.sin(r)*o,p[1]+math.cos(r)*o,r,sz,.16,a*min(1,q*L/sz+.0)))
        return out
def pills_draw(F,T,sc=1.,ymin=0,ymax=1190):
    """T: (x,y,side,num,name,men,was,alpha) — розсуває ярлики"""
    D=[]
    for x,y,side,num,name,men,was,a in sorted(T,key=lambda q:-q[1]):
        ap=was and men<was-20;m=int(round(men/(10 if was else 1))*(10 if was else 1));sp=pill_sp(side,num,name,('~' if ap else '')+nf(m),f'-{nf(int(round((was-men)/10)*10))}' if ap else '',sc);h,w=sp.shape[0]-14,sp.shape[1]-14
        if not(-10<x<W+10) or y>ymax:continue
        a*=min(1,(ymax-y)/40)
        x=min(max(x,w/2+4),W-w/2-4);y=max(y-15*sc,ymin+h/2)
        for _ in range(40):
            if not any(abs(z[0]-x)<(z[2]+w)/2+2 and abs(z[1]-y)<(z[3]+h)/2+1 for z in D):break
            y-=3
        D.append((x,y,w,h,sp,a))
    for x,y,w,h,sp,a in D:blit(F,sp,x,y,a)
R0=np.random.default_rng(4)
def boom(F,p,s,t,a=1.):
    if a<=0:return
    x,y=p;w=int(s*3);x0,y0,x1,y1=max(0,int(x)-w),max(0,int(y)-w),min(W,int(x)+w),min(H,int(y)+w)
    if x1<=x0 or y1<=y0:return
    yy,xx=np.mgrid[y0:y1,x0:x1];d=np.hypot(xx-x,yy-y)/s;an=np.arctan2(yy-y,xx-x);fl=1+.18*math.sin(t*23)+.12*math.sin(t*37+1);g=np.exp(-(d/.75)**2)*1.1+np.exp(-d*1.3)*.5+np.clip(1-d/(1.25+.35*np.cos(an*5+math.sin(t*9)*.5)**8*fl),0,1)*.9;R=F[y0:y1,x0:x1];R[:]=np.clip(R+(g*a*fl)[...,None]*np.array((255,176,72)),0,255)
PF=[]
def puffs():
    if PF:return PF
    for k in range(4):
        r=np.random.default_rng(k+7);z=sum(cv2.resize(r.random((2**o+1,2**o+1)).astype('f4'),(200,200),interpolation=cv2.INTER_CUBIC)*.55**(o-2) for o in range(2,7));z=(z-z.min())/(z.max()-z.min());y,x=np.mgrid[-1:1:200j,-1:1:200j];d=np.hypot(x,y);al=np.clip((1-d)*1.6-(1-z)*.8,0,1);sh=np.clip(.70-.22*y+.35*(z-.5),0,1);PF.append(np.dstack([sh*255,sh*250,sh*240,al*235]).astype('u1'))
    return PF
exec(open(M3+'scenes.py').read())
def scene(k,t):
    F=globals()['s_'+k](t);return F
NM=list(TL['S'])
def frame(i):
    t=i/FPS;X=.34;k=next((q for q in NM if TL['S'][q][0]<=t<TL['S'][q][1]),NM[-1]);a,b=TL['S'][k];F=scene(k,t-a);n=NM.index(k)
    if n and t-a<X:
        pk=NM[n-1];q=ez((t-a)/X);G=scene(pk,t-TL['S'][pk][0]);z=1+.22*q;G=cv2.warpAffine(G,np.float32([[z,0,540*(1-z)],[0,z,850*(1-z)]]),(W,H));F=G*(1-q)+F*q
    sub_draw(F,t)
    if t>TL['D']-.35:F*=max(0,(TL['D']-t)/.35)
    if t<.25:F*=.35+.65*t/.25
    return np.clip(F,0,255).astype('u1')
if __name__=='__main__':
    if ARGV[0]=='p':
        for x in ARGV[1:]:Image.fromarray(frame(int(float(x)*FPS))).save(M3+f'p_{float(x):05.2f}.png')
    else:
        import subprocess;a,b=int(ARGV[1]),int(ARGV[2]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','15','-threads','1','-pix_fmt','yuv420p',M3+f'seg_{a:04d}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();p.wait();print('seg',a,b)
