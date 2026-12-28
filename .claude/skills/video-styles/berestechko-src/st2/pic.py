"""7 фото: стиль каналу + наш 3D-бій"""
import pickle,math,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1080,1920;Q=__import__('os').environ['VIDEO_ROOT']+'/st2/'
FI=lambda s:ImageFont.truetype(Q+'fo/FiraSansExtraCondensed-Black.ttf',int(s));SC=lambda s:ImageFont.truetype(Q+'fo/CormorantSC-Bold.ttf',int(s))
def IT(s,w=650):f=ImageFont.truetype(Q+'fo/CormorantGaramond-Italic%5Bwght%5D.ttf',int(s));f.set_variation_by_axes([w]);return f
mer=lambda la:math.log(math.tan(math.pi/4+math.radians(la)/2))
def lay():return Image.new('RGBA',(W,H),(0,0,0,0))
def shadowed(im,L,dx=5,dy=8,b=10,a=.75):
    s=Image.new('RGBA',(W,H),(0,0,0,255));al=L.getchannel('A').transform((W,H),Image.AFFINE,(1,0,-dx,0,1,-dy)).filter(ImageFilter.GaussianBlur(b)).point(lambda v:int(v*a));s.putalpha(al);im.alpha_composite(s);im.alpha_composite(L)
def cover(p,cx=.5,cy=.5,z=1.):
    a=Image.open(p).convert('RGB') if isinstance(p,str) else p;k=max(W/a.width,H/a.height)*z;w,h=W/k,H/k;x=min(max(cx*a.width-w/2,0),a.width-w);y=min(max(cy*a.height-h/2,0),a.height-h);r=a.resize((W,H),Image.LANCZOS,box=(x,y,x+w,y+h)).convert('RGBA');return r.filter(ImageFilter.UnsharpMask(2.2,70,2)) if k>1.1 else r
def vig(im,s=.62,p=2.2):
    y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];v=1-s*np.clip((np.hypot(x*.82,y*.9))**p/1.6,0,1);a=np.asarray(im.convert('RGB')).astype('f4')*v[...,None];return Image.fromarray(np.clip(a,0,255).astype('u1')).convert('RGBA')
def big(im,rows,y,x=W/2,col='#fff',an='mm',lh=.93):
    L=lay();d=ImageDraw.Draw(L)
    for t,s in rows:d.text((x,y),t,font=FI(s),fill=col,anchor=an);y+=s*lh
    shadowed(im,L)
def sub(im,t,hl=None,y=1600):
    f=FI(74*min(1,1000/(FI(74).getlength(t)+18*t.count(' '))));w=[(u,f.getlength(u)) for u in t.split(' ')];sp=18;tw=sum(q[1] for q in w)+sp*(len(w)-1);x=(W-tw)/2;L=lay();d=ImageDraw.Draw(L)
    for u,l in w:d.text((x,y),u,font=f,fill='#ffd54a' if u==hl else '#fff',anchor='lm',stroke_width=6,stroke_fill=(12,12,14));x+=l+sp
    shadowed(im,L,2,5,8)
def cutout(im,k,x,y,h,flip=False,crop=1.,fade=0,glow=True):
    a=Image.open(Q+k+'_c.png');b=a.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox();a=a.crop((b[0],b[1],b[2],int(b[1]+(b[3]-b[1])*crop)));a=a.resize((int(a.width*h/a.height),int(h)),Image.LANCZOS)
    if flip:a=a.transpose(Image.FLIP_LEFT_RIGHT)
    L=lay();L.paste(a,(int(x-a.width/2),int(y-h)));shadowed(im,L,-12 if x>W/2 else 12,10,26,.7)
def paper(w,h,c=(226,214,186),seed=1):
    r=np.random.default_rng(seed);z=sum(cv2.resize(r.random((2**o+2,2**o+2)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)*.6**(o-1) for o in range(1,8));z=(z-z.min())/(z.max()-z.min());y,x=np.mgrid[0:h,0:w];e=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y));a=np.array(c)*(.86+.2*z)[...,None]*(1-.28*np.exp(-e/(.05*min(w,h)+6)))[...,None];return Image.fromarray(np.clip(a,0,255).astype('u1')).convert('RGBA')
def plate(im,x,y,t,s=None,w=None):
    f=SC(46);g=IT(32);w=w or int(max(f.getlength(t),g.getlength(s or ''))+64);h=104 if s else 70;p=paper(w,h,seed=len(t));d=ImageDraw.Draw(p);d.rectangle((5,5,w-6,h-6),outline=(110,86,52),width=2);d.text((w/2,36 if s else h/2-3),t,font=f,fill=(38,28,18),anchor='mm')
    if s:d.text((w/2,76),s,font=g,fill=(90,62,34),anchor='mm')
    L=lay();L.paste(p,(int(x-w/2),int(y-h/2)));shadowed(im,L,3,6,8)
SIDE=dict(fr=(52,84,150),en=(158,38,40),pr=(58,62,72),ru=(56,104,66),at=(118,112,98))
def banner(im,x,y,k,nm,n,side,s=1.,face=None):
    """підвісний прапорець: імʼя, портрет, число"""
    w,h=int(150*s),int(196*s);p=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(p);c=SIDE[side];t=int(38*s);d.polygon([(6*s,t),(w-6*s,t),(w-6*s,h-34*s),(w/2,h-4),(6*s,h-34*s)],fill=c+(255,));a=face_im(k,int(w-24*s),int(104*s));p.paste(a,(int(12*s),t+4))
    d.rectangle((12*s,t+4,w-12*s,t+4+104*s),outline=(240,228,196),width=2);f=FI(31*s);d.rounded_rectangle((0,0,w-1,t),4,fill=(24,24,28));d.text((w/2,t/2),nm,font=f if f.getlength(nm)<w-8 else FI(31*s*(w-10)/f.getlength(nm)),fill='#fff',anchor='mm');d.text((w/2,h-32*s),n,font=FI(28*s),fill='#fff',anchor='mm');L=lay();L.paste(p,(int(x-w/2),int(y-h)));shadowed(im,L,4,8,7)
FB=dict(nap=(.40,.115,.17),blu=(.5,.24,.55),gro=(.5,.12,.2),wel=(.5,.2,.4))
def face_im(k,w,h):
    if k in('nap',):a=Image.open(Q+'art/nap');q=(480,215,860,215+380*h/w)
    elif k=='blu':a=Image.open(Q+'art/blu');q=(235,115,725,115+490*h/w)
    elif k=='wel':a=Image.open(Q+'../w2/wa/c_wel.png');q=(a.width*.14,a.width*.13,a.width*.86,a.width*.13+a.width*.72*h/w)
    else:
        a=Image.open(Q+f'../m2/por/{k}_s.png');r=json.load(open(Q+'../m2/cut2.json')).get(k);q=None
        if r and len(r)>=3:cx,cy,rr=r[:3];q=(cx-rr,cy-rr*h/w,cx+rr,cy+rr*h/w)
        else:q=(a.width*.15,a.height*.05,a.width*.85,a.height*.05+a.width*.7*h/w)
    return a.convert('RGB').resize((w,h),Image.LANCZOS,box=tuple(max(0,v) for v in q))
import json
def WF(a,r):return(a.width*.25,a.height*.08,a.width*.75,a.height*.08+a.width*.5*r)
class M:
    def __init__(s,k,z=1,cx=.5,cy=.5):b,w,h=pickle.load(open(Q+f'L_{k}.p','rb'));s.b=b;a=Image.open(Q+f'L_{k}.png');cw,ch=w/z,h/z;s.x=min(max(cx*w-cw/2,0),w-cw);s.y=min(max(cy*h-ch/2,0),h-ch);s.k=W/cw;s.w=w;s.h=h;s.im=a.resize((W,H),Image.LANCZOS,box=(s.x,s.y,min(w,s.x+cw),min(h,s.y+H/s.k))).convert('RGBA')
    def P(s,lo,la):b=s.b;return((lo-b[0])/(b[1]-b[0])*s.w-s.x)*s.k,((mer(b[3])-mer(la))/(mer(b[3])-mer(b[2]))*s.h-s.y)*s.k
def spl(P,n=80):
    P=np.array(P,float)
    if len(P)==2:return P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]
    from scipy.interpolate import CubicSpline;t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];return CubicSpline(t,P)(np.linspace(0,t[-1],n))
def arrow(im,P,w,col=(246,240,222),a=235,dash=False):
    """біла «мальована» стрілка з хвостом, що тане"""
    c=spl(P);t=np.gradient(c,axis=0);t/=np.hypot(*t.T)[:,None]+1e-9;n=np.stack([-t[:,1],t[:,0]],1);ln=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];hd=w*1.7;j=int(np.searchsorted(ln,ln[-1]-hd));r=np.linspace(.55,1,j+1)[:,None]*w/2;A=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(A);pt=lambda q:[(x*2,y*2) for x,y in q];d.polygon(pt(np.r_[c[:j+1]+n[:j+1]*r,(c[:j+1]-n[:j+1]*r)[::-1]]),fill=255);d.polygon(pt([c[j]+n[j]*w*1.15,c[-1],c[j]-n[j]*w*1.15]),fill=255);A=A.resize((W,H),Image.LANCZOS)
    y,x=np.mgrid[0:H:4,0:W:4];D=((x[...,None]-c[::4,0])**2+(y[...,None]-c[::4,1])**2).argmin(-1)/(len(c[::4])-1);D=cv2.resize(np.clip(D*2.6+.05,0,1).astype('f4'),(W,H));al=(np.asarray(A)*D*a/255).astype('u1');L=Image.new('RGBA',(W,H),col+(0,));L.putalpha(Image.fromarray(al));shadowed(im,L,4,7,7,.7)
def ring(im,x,y,r,w=9,sq=1.):
    L=Image.new('RGBA',(W*2,H*2),(0,0,0,0));ImageDraw.Draw(L).ellipse((2*(x-r),2*(y-r*sq),2*(x+r),2*(y+r*sq)),outline=(250,246,232,240),width=w*2);shadowed(im,L.resize((W,H),Image.LANCZOS),2,4,6,.7)
def name(im,x,y,t,s=60,sp=10,ang=0,col=(44,40,38),a=200):
    f=SC(s);w=int(sum(f.getlength(c)+sp for c in t))+20;p=Image.new('RGBA',(w,int(s*1.5)),(0,0,0,0));d=ImageDraw.Draw(p);q=10
    for c in t:d.text((q,s*.75),c,font=f,fill=col+(a,),anchor='lm',stroke_width=1,stroke_fill=(240,234,220,60));q+=f.getlength(c)+sp
    p=p.rotate(ang,expand=True,resample=Image.BICUBIC);im.alpha_composite(p,(max(0,int(x-p.width/2)),int(y-p.height/2)))
def town(im,x,y,t,side='r',s=44):
    L=lay();d=ImageDraw.Draw(L);d.ellipse((x-9,y-9,x+9,y+9),fill=(20,20,20),outline=(250,246,234),width=3);d.text((x+(20 if side=='r' else -20),y-3),t,font=SC(s),fill=(255,252,240),anchor='lm' if side=='r' else 'rm',stroke_width=3,stroke_fill=(30,26,20,210));im.alpha_composite(L)
def clouds(im,a=.55,seed=3):
    r=np.random.default_rng(seed);z=sum(cv2.resize(r.random((2**o+2,2**o+1)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*.58**(o-1) for o in range(1,8));z=(z-z.min())/(z.max()-z.min());y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];e=np.clip(np.hypot(x*.9,y)-.62,0,1)*1.7;al=np.clip((z-.42)*2.4,0,1)*np.clip(e,0,1)*a;L=Image.new('RGBA',(W,H),(236,236,232,0));L.putalpha(Image.fromarray((al*255).astype('u1')));im.alpha_composite(L)
