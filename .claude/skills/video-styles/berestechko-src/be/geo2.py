"""текстури й висоти для карти та поля бою"""
import sys,json,math,subprocess,os,numpy as np,cv2,scipy.ndimage as nd
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image,ImageDraw
def tile(z,x,y):
    f=f'dl/{z}_{x}_{y}.png'
    if not os.path.exists(f):subprocess.run(['curl','-sf','-m','25','-o',f,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'])
    return f
X=lambda lo,z:(lo+180)/360*2**z
Y=lambda la,z:(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*2**z
LO0,LO1,LA0,LA1,Z=16,40,36.5,61.5,7
x0,x1,y0,y1=X(LO0,Z),X(LO1,Z),Y(LA1,Z),Y(LA0,Z);xs=range(int(x0),int(x1)+1);ys=range(int(y0),int(y1)+1)
with T(8) as P:list(P.map(lambda q:tile(Z,*q),[(x,y) for x in xs for y in ys]))
a=np.zeros((256*len(ys),256*len(xs)),'f4')
for i,x in enumerate(xs):
    for j,y in enumerate(ys):q=np.asarray(Image.open(tile(Z,x,y)).convert('RGB')).astype('f4');a[j*256:j*256+256,i*256:i*256+256]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
c=lambda v,o:int(round((v-o)*256));a=a[c(y0,ys[0]):c(y1,ys[0]),c(x0,xs[0]):c(x1,xs[0])]
h,w=a.shape;wd=56.;ht=wd*h/w;print(a.shape,wd,ht);sc=3;W,H=w*sc//2,h*sc//2
def px(lo,la,k=1.):return (X(lo,Z)-x0)/(x1-x0)*W*k,(Y(la,Z)-y0)/(y1-y0)*H*k
def noise(H,W,o0,o1,seed,p=.58):
    r=np.random.default_rng(seed);z=sum(cv2.resize(r.random((2**o+2,2**o+2)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*p**(o-o0) for o in range(o0,o1));return (z-z.min())/(z.max()-z.min())
A=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);sea=cv2.GaussianBlur((nd.binary_opening(a<=0,iterations=2)).astype('f4'),(0,0),1);sea=np.clip((cv2.resize(sea,(W,H),interpolation=cv2.INTER_CUBIC)-.35)/.3,0,1)
n=noise(H,W,3,10,1);lo_,hi_=np.array([74,120,34.]),np.array([140,168,58.]);t=np.clip(A/420+.42*(n-.5)+.12,0,1)[...,None];col=lo_*(1-t)+hi_*t;m=np.clip((A-450)/900,0,1)[...,None];col=col*(1-m)+np.array([128,112,72.])*m
gy,gx=np.gradient(cv2.GaussianBlur(A,(0,0),1.6));col*=np.clip(1-(gx*.020+gy*.020)*1.3,.62,1.4)[...,None]
G=json.load(open('geo/w1650.geojson'));K=2
def mask(names):
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    for f in G['features']:
        if f['properties'].get('NAME') in names:
            g=f['geometry'];PP=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
            for q in PP:
                p=[px(*v[:2]) if abs(v[1])<80 else (0,0) for v in q[0]]
                if len(p)>2:d.polygon(p,fill=255)
    return np.asarray(im)/255.
land=1-sea
def tint(c,m,s):
    global col
    m=cv2.GaussianBlur(m.astype('f4'),(0,0),3)*land;e=np.clip(m-cv2.GaussianBlur(m,(0,0),26),0,1)*1.6;k=(m*s+e*.55)[...,None].clip(0,.8);col=col*(1-k)+np.array(c)*k
def edge(m,c=(255,226,90),w=2.6):
    global col
    b=cv2.Canny((cv2.GaussianBlur(m.astype('f4'),(0,0),3)*255).astype('u1'),60,120).astype('f4')/255;g=cv2.GaussianBlur(b,(0,0),w)*w*2.2;gl=cv2.GaussianBlur(b,(0,0),w*4)*w*3;k=np.clip(g+gl*.6,0,.95)[...,None]*land[...,None];col=col*(1-k)+np.array(c)*k
pl=mask(['Polish–Lithuanian Commonwealth'])
im=Image.new('L',(W,H),0);HM=[(29.2,51.5),(30.4,51.6),(31.0,52.1),(32.6,52.3),(33.8,51.6),(34.4,50.6),(34.9,49.7),(34.5,49.0),(33.0,48.7),(31.6,48.5),(30.2,48.1),(28.9,48.1),(27.7,48.5),(27.8,49.1),(28.3,49.6),(28.6,50.2),(28.9,50.9)];ImageDraw.Draw(im).polygon([px(*q) for q in HM],fill=255);hm=np.asarray(im)/255.;hm=(cv2.GaussianBlur(hm,(0,0),14)>.5).astype(float)
im=Image.new('L',(W,H),0);KM=[(31.0,46.4),(32.0,47.2),(33.6,47.6),(35.5,47.6),(37.6,47.4),(39.0,47.0),(38,45.8),(36.8,45),(35,44),(33,44),(32,45.2)];ImageDraw.Draw(im).polygon([px(*q) for q in KM],fill=255);km=(cv2.GaussianBlur(np.asarray(im)/255.,(0,0),12)>.5).astype(float)
tint((52,92,190),np.clip(pl-hm,0,1),.10);tint((176,28,40),hm,.30);tint((226,146,28),km,.26);edge(np.clip(pl,0,1));edge(hm,(255,120,90));edge(km,(255,214,110))
S=Image.new('L',(W,H),0);d=ImageDraw.Draw(S)
for fn in('riv','rive'):
    for f in json.load(open(f'geo/{fn}.geojson'))['features']:
        g=f['geometry'];r=f['properties'].get('scalerank',9)
        if not g or (r or 9)>(8 if fn=='riv' else 9):continue
        for l in (g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
            p=[px(*v[:2]) for v in l]
            if any(0<q[0]<W and 0<q[1]<H for q in p):d.line(p,fill=255,width=max(2,7-int((r or 8)*.7)),joint='curve')
rv=cv2.GaussianBlur(np.asarray(S).astype('f4')/255,(0,0),1.0)[...,None]*.9;col=col*(1-rv)+np.array([48,128,190.])*rv
s=sea[...,None];sh=np.clip(cv2.GaussianBlur(sea,(0,0),18)-.4,0,.6)[...,None]/.6;col=col*(1-s)+(np.array([58,140,186.])*(1-sh)+np.array([20,74,128.])*sh)*s
Image.fromarray(np.clip(col,0,255).astype('u1')).save('../be/tm.png')
hh=np.where(a>0,a,0);hh=cv2.GaussianBlur(hh,(0,0),1.5);hh=np.sign(hh)*np.minimum(hh,260)*.0030+np.clip(hh-260,0,None)*.0013;np.save('geo/h.npy',hh)
PT=dict(war=(21.0,52.23),lub=(22.57,51.25),sok=(24.28,50.48),be=(25.11,50.36),be1=(24.80,50.44),be2=(25.42,50.18),be3=(25.38,49.98),chy=(32.66,49.08),bic=(30.11,49.80),zby=(26.6,49.72),bah=(33.86,44.75),per=(33.6,46.3),um=(30.2,48.55),ter=(26.9,49.2),lvi=(24.03,49.84),kyi=(30.52,50.45),n_rp=(23.2,53.4),n_h=(31.7,50.9),n_k=(35.2,46.6),n_os=(27.6,46.4),n_mo=(35.4,53.0),kra=(19.94,50.06))
json.dump(dict(wd=wd,ht=ht,pt={k:((X(q[0],Z)-x0)/(x1-x0)*wd-wd/2,ht/2-(Y(q[1],Z)-y0)/(y1-y0)*ht) for k,q in PT.items()}),open('geo/m.json','w'))
# --- поле бою 44x64, вид із заходу
W,H=1760,2560;y,x=np.mgrid[32:-32:H*1j,-22:22:W*1j];n1=noise(H,W,2,6,5);n2=noise(H,W,4,11,6)
def line(p,wd_):
    im=Image.new('L',(W,H),0);from scipy.interpolate import CubicSpline;p=np.array(p,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];q=CubicSpline(t,p)(np.linspace(0,t[-1],400));ImageDraw.Draw(im).line([((a_+22)/44*W,(32-b_)/64*H) for a_,b_ in q],fill=255,width=int(wd_/44*W),joint='curve');return np.asarray(im).astype('f4')/255
PL=[(-24,-8),(-17,-3),(-15.4,4),(-14.4,11),(-10,15.8),(-3,16.6),(2,19),(4,25),(3,34)];ST=[(-24,-17.6),(-12,-18),(-2,-19.6),(8,-19),(24,-20.6)]
riv=np.maximum(line(PL,.85),line(ST,1.5));riv=(cv2.GaussianBlur(riv,(0,0),9)>.5).astype('f4');sw=np.clip(cv2.GaussianBlur(line(PL,4.6),(0,0),34)*1.5,0,1)*np.clip(.5+n2,0,1);hill=1.9*np.exp(-(((x-10)/5.5)**2+((y-9)/5.5)**2))+1.0*np.exp(-(((x+6)/9)**2+((y-6)/6)**2));hb=(n1-.5)*1.3+hill+.25*(n2-.5);low=cv2.GaussianBlur(riv,(0,0),60)*2.2;hb=hb*(1-np.clip(low,0,1))-.35*np.clip(low,0,1)
t=np.clip(n2*1.15-.05,0,1)[...,None];c_=np.array([82,132,38.])*(1-t)+np.array([140,172,62.])*t;f=(noise(H,W,3,5,9)>.60)[...,None]*.35;c_=c_*(1-f)+np.array([186,170,84.])*f;k=(sw*.8)[...,None];c_=c_*(1-k)+(np.array([52,98,64.])*(1-t)+np.array([70,132,110.])*t)*k
g=np.clip(cv2.GaussianBlur(((n2>.52)*sw).astype('f4'),(0,0),2),0,1)[...,None]*.6;c_=c_*(1-g)+np.array([62,136,176.])*g;q=cv2.GaussianBlur(riv,(0,0),2)[...,None];c_=c_*(1-q)+np.array([46,128,196.])*q
rd=cv2.GaussianBlur(line([(-8,-24),(-6,-15),(-1.5,-8),(2,0),(6,8),(9,17),(12,33)],.34),(0,0),1.5)[...,None]*.7;c_=c_*(1-rd)+np.array([196,170,118.])*rd
gy,gx=np.gradient(cv2.GaussianBlur(hb,(0,0),4));c_*=np.clip(1-(gx-gy)*14,.7,1.3)[...,None];Image.fromarray(np.clip(c_,0,255).astype('u1')).save('../be/tb.png');np.save('geo/hb.npy',cv2.resize(cv2.GaussianBlur(hb,(0,0),5),(W//4,H//4),interpolation=cv2.INTER_AREA));print('ok')
