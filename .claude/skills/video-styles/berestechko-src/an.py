"""спільне для двох фільмів: спрайти, камера, інтерполяція кадрів, стрілки, вогонь, дим, субтитри"""
import sys,os,json,math,random,wave,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1);SP=__import__('os').environ['VIDEO_ROOT']+'/';FPS=24;W,H=1080,1920;ARGV=sys.argv[1:]
def ez(q):q=min(1,max(0,q));return q*q*(3-2*q)
def eo(q):q=min(1,max(0,q));return 1-(1-q)**3
def back(q):q=min(1,max(0,q))-1;return 1+q*q*(2.4*q+1.4)
def kf(L,t):
    if t<=L[0][0]:return np.array(L[0][1],float)
    for (a,u),(b,v) in zip(L,L[1:]):
        if t<=b:q=ez((t-a)/(b-a));return np.array(u,float)*(1-q)+np.array(v,float)*q
    return np.array(L[-1][1],float)
_s=open(SP+'m3/film.py').read()
def _cut(a,b):i=_s.index(a);return _s[i:_s.index(b,i)]
_S={};hexc=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
AC=dict(pl=('#2f6cf0','#8db8ff'),co=('#c4142c','#ffa48c'),ta=('#e08a12','#ffe08a'));BC={}
exec(_cut('def blit','def spr('));exec(_cut('def sprite','def canvas'));exec(_cut('def smoothp','AC=dict'));exec(_cut('SH=','class World') if '\nSH=' in _s else 'SH=4\n'+_cut('def poly','class World'));exec(_cut('class World','class Map'));exec(_cut('def boom','PF=[]'));exec('PF=[]\n'+_cut('def puffs','exec(open'))
def ggrade(a,sat=1.22,con=1.18):a=a.astype('f4')/255;g=a.mean(-1,keepdims=True);a=g+(a-g)*sat;return np.clip((a-.5)*con+.47,0,1)*255
def crop(L):
    """RGBA-шар → спрайт і його центр"""
    b=L.getchannel('A').getbbox();return np.asarray(L.crop(b)),((b[0]+b[2])/2,(b[1]+b[3])/2)
def draw(fn):
    """намалювати фото-функцією на прозорому й вирізати"""
    L=Image.new('RGBA',(W,H),(0,0,0,0));r=fn(L);return crop(r if r is not None else L)
class Still:
    """кадр із фото-набору, розкладений на фон і рухомі шари"""
    def __init__(s,mod,fn,layers,drop=()):
        rec=[];old={k:getattr(mod,k) for k in(*layers,*drop) if hasattr(mod,k)}
        for k in old:setattr(mod,k,(lambda *a,_k=k,**w:(rec.append((_k,a,w)),a[0])[1]))
        im=getattr(mod,fn)();[setattr(mod,k,v) for k,v in old.items()];s.bg=np.asarray(im.convert('RGB')).copy();s.sp=[]
        for k,a,w in rec:
            if k in layers:L=Image.new('RGBA',(W,H),(0,0,0,0));r=old[k](L,*a[1:],**w);sp,c=crop(r if isinstance(r,Image.Image) else L);s.sp.append((k,sp,c,a[1:]))
def cam(bg,z,cx=540,cy=850,ox=540,oy=850):
    return cv2.warpAffine(bg,np.float32([[z,0,ox-cx*z],[0,z,oy-cy*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')
class Clip:
    """3D-кадри 12/с → 24/с потоком, збільшення до 1080×1920"""
    def __init__(s,film,k,st=1):s.d=SP+f'{film}/fr{k}/';s.c={};s.n=len([f for f in os.listdir(s.d) if f.endswith('.png')])
    def rd(s,i):
        i=min(max(i,0),s.n-1)
        if i not in s.c:
            if len(s.c)>5:s.c.pop(next(iter(s.c)))
            a=np.asarray(Image.open(s.d+f'{i:04d}.png').convert('RGBA')).astype('f4');a=a.copy();a[...,:3]*=a[...,3:]/255;s.c[i]=(a,json.load(open(s.d+f'{i:04d}.json')))
        return s.c[i]
    def at(s,t):
        f=min(max(t*12,0),s.n-1.001);i=int(f);q=f-i;a,ja=s.rd(i);b,jb=s.rd(i+1);s.M=np.array(ja['M'])*(1-q)+np.array(jb['M'])*q;s.tag={k:((v[0]*(1-q)+jb['tag'][k][0]*q)*W,(v[1]*(1-q)+jb['tag'][k][1]*q)*H) for k,v in ja['tag'].items()}
        if q<.02:o=a
        else:
            g=lambda z:cv2.cvtColor((z[...,:3]+110*(1-z[...,3:]/255)).clip(0,255).astype('u1'),cv2.COLOR_RGB2GRAY);ga,gb=g(a),g(b);p=dict(flow=None,pyr_scale=.5,levels=4,winsize=17,iterations=2,poly_n=5,poly_sigma=1.1,flags=0);fw=cv2.calcOpticalFlowFarneback(ga,gb,**p);bw=cv2.calcOpticalFlowFarneback(gb,ga,**p);y,x=np.mgrid[0:a.shape[0],0:a.shape[1]].astype('f4');m=lambda z,fl,k:cv2.remap(z,x-fl[...,0]*k,y-fl[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);o=m(a,fw,q)*(1-q)+m(b,bw,1-q)*q
        o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC);o=cv2.addWeighted(o,1.5,cv2.GaussianBlur(o,(0,0),1.7),-.5,0);return o.clip(0,255)
    def proj(s,V):V=np.asarray(V,float).reshape(-1,3);q=np.c_[V,np.ones(len(V))]@s.M.T;return np.stack([(q[:,0]/q[:,3]*.5+.5)*W,(.5-q[:,1]/q[:,3]*.5)*H],1)
    def px(s,p):a=s.proj([p,(p[0]+1,p[1],p[2])]);return a[0],abs(a[1][0]-a[0][0])  # точка й пікселів на метр
def over(bg,o):return bg*(1-o[...,3:]/255)+o[...,:3]
def smokes(F,c,t,EV,tint=(1,1,1),al_=1.):
    """EV: (t0,x,y,z,розмір,тривалість,спалах)"""
    P=puffs()
    for n,(t0,x,y,z,sz,life,fl) in enumerate(EV):
        q=(t-t0)/life
        if not 0<=q<1:continue
        p,k=c.px((x+q*.5,y,z+q*.9));w=k*sz*(.5+1.2*q**.6)
        if p[0]<-w or p[0]>W+w or p[1]<-w or p[1]>H+w or w<3:continue
        sp=P[n%4]
        if tint!=(1,1,1):sp=sprite(('pf',n%4,tint),lambda:np.dstack([(P[n%4][...,:3]*np.array(tint)).clip(0,255),P[n%4][...,3]]).astype('u1'))
        blit(F,sp,p[0],p[1],min(1,q*8)*(1-q)**.9*al_,w/200*1.6)
        if fl and t-t0<.12:boom(F,c.px((x,y,z))[0],max(6,k*sz*.30*fl),t,1-(t-t0)/.12)
def _tile(h,w,seed,o0=2,o1=7,p=.58):
    r=np.random.default_rng(seed);z=np.zeros((h,w),'f4')
    for o in range(o0,o1):
        n=2**o;g=r.random((n,n)).astype('f4');g=np.pad(g,((0,1),(0,1)),'wrap');u=np.linspace(0,n,h,endpoint=False);v=np.linspace(0,n,w,endpoint=False);i,j=u.astype(int),v.astype(int);a=(u-i)[:,None];b=(v-j)[None];a=a*a*(3-2*a);b=b*b*(3-2*b);z+=((g[i][:,j]*(1-b)+g[i][:,j+1]*b)*(1-a)+(g[i+1][:,j]*(1-b)+g[i+1][:,j+1]*b)*a)*p**(o-o0)
    return (z-z.min())/(z.max()-z.min())
def roll(a,dy,dx=0):
    h,w=a.shape;dy%=h;i=int(dy);q=dy-i;return np.roll(a,-i,0)*(1-q)+np.roll(a,-i-1,0)*q if not dx else np.roll(roll(a,dy),int(dx),1)
def flamebg(t,seed=4,hot=1.,base=0.,sm=3,sp=70):
    """рухоме полумʼя на весь кадр"""
    T1,T2=sprite(('ft',seed),lambda:(_tile(480,270,seed),_tile(480,270,seed+5,1,5)));y=np.linspace(0,1,480)[:,None];w=roll(T2,t*sp*.5);yy,xx=np.mgrid[0:480,0:270].astype('f4');a=cv2.remap(roll(T1,t*sp).astype('f4'),(xx+(w-.5)*46)%269,yy,cv2.INTER_LINEAR);v=np.clip((a-.42)*1.5+(y-.45)*.75+base,0,1)*(.55+.65*w);v=np.clip(v*hot,0,1);v=cv2.resize(v.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC);v=cv2.GaussianBlur(v,(0,0),sm*2);st=[0,.25,.52,.78,1];cc=[[12,2,3],[92,8,8],[172,40,8],[238,128,20],[255,214,110]];return np.stack([np.interp(v,st,[c[i] for c in cc]) for i in range(3)],-1).astype('f4')
def flame(F,x,y,w,h,t,seed=0,a=1.):
    """один язик полумʼя, (x,y) — основа"""
    if x<-w or x>W+w:return
    T=sprite('fl1',lambda:_tile(256,128,77,2,6));n=roll(np.roll(T,seed*37,1),t*190+seed*61);yy,xx=np.mgrid[0:1:256j,-1:1:128j];wob=.18*math.sin(t*7+seed)*(1-yy);v=np.clip((yy**.75-abs(xx+wob)*1.05+(n-.5)*.95-.10)*2.4,0,1)*np.clip((1-yy)*9,0,1);c=np.stack([np.interp(v,[0,.4,.75,1],q) for q in((150,245,255,255),(20,110,200,244),(6,20,70,190))],-1);sp=np.dstack([c,np.clip(v*1.5,0,1)*255]).astype('u1');blit(F,cv2.resize(sp,(max(4,int(w)),max(6,int(h)))),x,y-h/2,a)
def glow(F,x,y,r,c,a):
    w=int(r*3);x0,y0,x1,y1=max(0,int(x)-w),max(0,int(y)-w),min(W,int(x)+w),min(H,int(y)+w)
    if x1<=x0 or y1<=y0:return
    yy,xx=np.mgrid[y0:y1,x0:x1];g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))*a;R=F[y0:y1,x0:x1];R[:]=255-(255-R)*(1-g[...,None]*np.array(c)/255)
_em=np.random.default_rng(3).random((160,6))
def embers(F,t,n=80,y0=0,a=1.):
    for u in _em[:n]:
        sp=60+190*u[2];y=H-((u[1]*H+t*sp)%(H-y0));x=(u[0]*W+40*math.sin(t*(.6+u[3])+u[4]*6))%W;r=1.4+3.4*u[5];g=a*(.45+.55*math.sin(t*5+u[4]*9)**2);glow(F,x,y,r*1.8,(255,150+60*u[3],50),g*.9)
def grad(F,y0,y1,c,a0,a1):
    v=np.interp(np.arange(H),[y0,y1],[a0,a1])[:,None,None];F[:]=F*(1-v)+np.array(c,'f4')*v
_vg={}
def vig(F,s=.4):
    if s not in _vg:y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];_vg[s]=(1-s*np.clip(np.hypot(x*.82,y*.9)**2.2/1.6,0,1)).astype('f4')[...,None]
    F*=_vg[s]
def fog(F,t,ys,al,seed=9,c=(240,245,249),amp=.42):
    T=sprite(('fog',seed),lambda:_tile(256,512,seed,1,7,.55));n=cv2.resize(np.roll(T,int(t*16),1)[:,:256]*(1-(t*16)%1)+np.roll(T,int(t*16)+1,1)[:,:256]*((t*16)%1),(W,H),interpolation=cv2.INTER_CUBIC);yy=np.arange(H)[:,None];f=np.clip(np.interp(yy,ys,al)+(n-.5)*amp*np.interp(yy,[500,900,H],[0,1,.8]),0,1)[...,None];F[:]=F*(1-f)+np.array(c,'f4')*f
# ---------- субтитри: поділ фраз за паузами в голосі
TL={};SUB={}
def subs(film):
    M3=SP+film+'/';g=dict(globals());g.update(M3=M3,TL=TL,SUB=SUB);exec(_cut('def subs()','SB=subs()'),g);return g['subs']()
def timeline(film,gap,parts,tail=.9,lead=.25):
    """parts: [(сцена,[репліки])] → TL"""
    D=json.load(open(SP+film+'/vd.json'));t=lead;TL['L']={};TL['S']={}
    for s,ks in parts:
        a=t-gap/2 if TL['S'] else 0
        for k in ks:TL['L'][k]=(round(t,3),D[k]);t+=D[k]+gap
        TL['S'][s]=[a,t-gap/2]
    TL['D']=round(t-gap+tail,3);TL['S'][s][1]=TL['D'];json.dump(TL,open(SP+film+'/tl.json','w'));return TL
def main(film,frame):
    N=int(TL['D']*FPS)
    if ARGV[0]=='p':
        L=ARGV[1:];S=Image.new('RGB',(400*len(L),711))
        for n,x in enumerate(L):F=frame(int(float(x)*FPS));S.paste(Image.fromarray(F).resize((398,708),1),(n*400,0)) if len(L)>1 else Image.fromarray(F).save(SP+film+'/one.png')
        if len(L)>1:S.save(SP+film+'/p.png')
        return
    k,n=int(ARGV[1]),int(ARGV[2]);a,b=N*k//n,N*(k+1)//n;p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','16','-threads','1','-pix_fmt','yuv420p',SP+f'{film}/seg_{k:02d}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i).tobytes())
    p.stdin.close();p.wait();print('seg',k,a,b,flush=True)
