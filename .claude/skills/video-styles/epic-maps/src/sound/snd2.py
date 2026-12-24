"""детективна музика + шуми для «Справи №1815»"""
import numpy as np,wave,json,subprocess
from scipy.signal import lfilter,butter
SR=48000;D=json.load(open('dur.json'));N=int(SR*D);rng=np.random.default_rng(3);T=json.load(open('tl.json'))['w']['lines'];v=np.zeros(N)
for k,(st,_) in T.items():
    w=wave.open(f'v/{k}_f.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;i=int(st*SR);a=a[:N-i];v[i:i+len(a)]+=a
m=np.zeros((N,2));x=np.zeros((N,2));f=lambda n:440*2**((n-69)/12)
def put(b,t,s,p=0):
    i=int(t*SR)
    if i<0:s=s[-i:];i=0
    s=s[:max(0,N-i)];b[i:i+len(s),0]+=s*(1-max(0,p));b[i:i+len(s),1]+=s*(1+min(0,p))
ta=lambda d:np.arange(int(SR*d))/SR
def piz(n,g,d=.9):t=ta(d);q=f(n);return g*sum(np.sin(2*np.pi*q*k*t)/k**1.4*np.exp(-t*(3.5+2.5*k)) for k in range(1,8))*np.minimum(1,t*300)
def strg(ns,g,d):  # низькі струнні
    t=ta(d);e=np.minimum(1,t/.9)*np.minimum(1,(d-t)/.8);y=0
    for n in ns:
        for c in(-.003,.0012,.0035):y=y+sum(np.sin(2*np.pi*f(n)*(1+c)*k*t+k+c*900+.12*np.sin(2*np.pi*5.1*t))/k**1.3 for k in range(1,7))
    return g*e*y/len(ns)/3
def pno(n,g,d=2.2):t=ta(d);q=f(n);return g*sum(np.sin(2*np.pi*q*k*(1+.0004*k*k)*t)/k**1.6*np.exp(-t*(1.2+.8*k)) for k in range(1,8))*np.minimum(1,t*400)
def nz(d,lo,hi):b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band');y=lfilter(b,a,rng.standard_normal(int(SR*d)));return y/np.abs(y).max()
def drm(t0,g):t=ta(1.0);put(x,t0,g*np.sin(2*np.pi*(46*t+5*(1-np.exp(-t*20))))*np.exp(-t*6)+g*.3*nz(1.0,60,300)*np.exp(-t*9))
def can(t0,g,p=0):t=ta(2.2);put(x,t0,g*(np.sin(2*np.pi*(36*t+6*(1-np.exp(-t*16))))*np.exp(-t*3.2)+.7*nz(2.2,40,420)*np.exp(-t*3.6)),p)
def pap(t0,g=.16):t=ta(.32);put(x,t0,g*nz(.32,900,6500)*np.exp(-((t-.10)/.07)**2));t=ta(.16);put(x,t0+.24,g*1.5*(nz(.16,120,900)*np.exp(-t*38)))
def stp(t0):t=ta(.5);put(x,t0,.55*np.sin(2*np.pi*(62*t+4*(1-np.exp(-t*40))))*np.exp(-t*13)+.25*nz(.5,300,2600)*np.exp(-t*45))
def who(t0,g=.13):t=ta(.5);put(x,t0-.25,g*nz(.5,400,3500)*np.sin(np.pi*t/.5)**2)
def tick(t0,g=.10,hi=True):t=ta(.05);put(x,t0,g*np.sin(2*np.pi*(2600 if hi else 1900)*t)*np.exp(-t*140)+g*.6*nz(.05,2000,8000)*np.exp(-t*160),.2)

O2=json.load(open('old.json'));NW=json.load(open('tl.json'))['w']['lines'];KE=list(NW);CUT=[0]+[NW[k][0]-.12 for k in KE[1:]]
def M(k,t):return NW[k][0]+(t-O2[k][0])*NW[k][1]/O2[k][1]
CH=[(38,45,50,53),(34,46,50,53),(38,45,50,53),(38,45,50,53),(34,46,50,53),(43,46,50,55),(45,49,52,55),(38,45,50,53),(34,41,50,58)]
b=60/88/2;t=.2;i=0;Q0,Q1=M('w6',34.3),CUT[7]
while t<D-1.4:
    k=max(q for q in range(9) if t>=CUT[q]-.02);c=CH[k]
    if not(Q0<t<Q1):
        if i%8 in(0,3,6):put(m,t,piz(c[0],.30),-.1)
        if i%2==1:put(m,t,piz(c[1+(i//2)%3]+12,.075,.5),.35)
        if i%16 in(4,12) and k in(1,2,5,6,8):put(m,t,.05*nz(.12,3000,9000)*np.exp(-ta(.12)*40),.2)
        if k in(1,5,6) and i%4==0:drm(t,.13)
    t+=b;i+=1
for k in range(9):
    e=(CUT+[D])[k+1]
    if k==7-1:e=Q0+.2
    put(m,CUT[k],strg(CH[k],.12,e-CUT[k]+.3));who(CUT[k]) if k else None
for t0,ns in((.3,(74,77,81)),(CUT[1]+.1,(74,79,77)),(CUT[2]+.1,(74,)),(CUT[3]+.1,(74,79)),(CUT[5]+.1,(73,76)),(CUT[6]+.1,(74,77)),(CUT[7]+.1,(77,74,70)),(CUT[8]+.1,(74,77,81)),(D-2.2,(74,69,62))):
    for j,n in enumerate(ns):put(m,t0+j*b*2,pno(n,.11),(-1)**j*.3)
for k,qs in dict(w1=(.1,1.0,2.7,4.15),w2=(6.5,7.15,7.77),w3=(9.1,12.95),w4=(16.75,18.25,18.75),w5=(23.95,24.1,25.35,26.0,27.85),w6=(29.1,30.5),w7=(37.9,),w8=(42.45,42.8,43.9,45.5)).items():
    for q in qs:pap(M(k,q))
for q in(7.0,7.5,9.9,10.6,12.9):pap(q)
for k,q in(('w1',5.13),('w4',22.7),('w6',33.62),('w7',39.12),('w8',45.75)):stp(M(k,q))
stp(18.0)
for k,q in(('w1',2.95),('w3',10.32),('w3',11.4),('w3',12.95),('w4',18),('w5',24.95),('w5',27.5),('w6',30),('w6',33)):who(M(k,q),.10)
# пікірування на мапу
z=M('w1',2.95);tt=ta(1.5);put(x,z-1.5,.20*nz(1.5,200,2600)*(tt/1.5)**2.5);can(M('w1',.9),.22)
a,z=int((CUT[3]+.05)*SR),int((CUT[4]-.1)*SR);ln=(z-a)/SR;r=nz(ln,500,7000)*.5+nz(ln,150,900)*.3;tt=np.arange(len(r))/SR;q0=M('w3',12.95)-CUT[3];R=np.zeros(N);R[a:a+len(r)]=r*np.minimum(1,tt/.6)*np.where(tt<q0,1,np.maximum(.10,1-(tt-q0)*.7))*np.minimum(1,(ln-tt)/.4);x[:,0]+=R*.20;x[:,1]+=np.roll(R,700)*.20
for q,g in((9.1,.30),(10.42,.42),(11.0,.40),(12.3,.36)):
    tt=ta(2.6);put(x,M('w3',q)+.12,g*nz(2.6,35,260)*np.exp(-tt*1.5)*(1+.5*np.sin(tt*19))*np.minimum(1,tt*25));tt=ta(.35);put(x,M('w3',q)+.02,g*.4*nz(.35,900,6000)*np.exp(-tt*14))
def sal(a,b,rate,g,seed):
    q=np.random.default_rng(seed)
    for i in range(int((b-a)*rate)):can(a+(i+q.random())/rate,g*q.uniform(.6,1.1),q.uniform(-.6,.6))
sal(14.95,17.2,2.6,.34,1);sal(M('w4',20.2),M('w4',23.1),2.2,.24,2);sal(M('w5',24.95),M('w5',27.5),1.5,.16,3);sal(M('w5',28.1),CUT[6]+.1,4,.42,4);sal(M('w6',30),M('w6',33),3.4,.34,5);sal(M('w6',32.2),M('w6',32.9),6,.40,6)
def fr(a,b,g):n=b-a;tt=ta(n);cr=(np.random.default_rng(8).random(len(tt))>.9992)*1.;cr=lfilter([1],[1,-.93],cr)*rng.standard_normal(len(tt));put(x,a,g*np.minimum(1,tt/.4)*np.minimum(1,(n-tt)/.3)*(nz(n,120,900)*.6+.5*cr))
fr(M('w5',28.1),M('w6',33),.07);fr(Q0-.05,Q1+.1,.30)
q=M('w3',13.1)
while q<M('w3',15.3):tick(q,.12,int(q*8)%2==0);q+=.13
q=M('w5',24.1)
while q<M('w5',24.95):tick(q,.12);q+=.15
q=CUT[8]+.2
while q<M('w8',45.3):tick(q,.05);q+=.5
for q in np.arange(M('w6',30.3),M('w6',32.2),.21):drm(q,.16)
q=7.2
while q<14.6:drm(q,.10);q+=.34
tt=ta(4.8);put(x,M('w7',36.2),.16*nz(4.8,30,140)*np.sin(np.pi*tt/4.8));tt=ta(1.8);put(x,M('w6',33.85),.22*np.sin(2*np.pi*31*tt)*np.sin(np.pi*tt/1.8))
e=np.ones(N);n=int(.7*SR);e[-n:]=np.linspace(1,0,n);m*=e[:,None];x*=e[:,None]
def wr(n,a):
    a=np.clip(a if a.ndim==2 else np.stack([a,a],1),-1,1);w=wave.open(n,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype(np.int16).tobytes());w.close()
def mixdown(v,m,x,o):
    wr('_v'+o,v*1.0);wr('_m'+o,m*.75/max(.75,np.abs(m).max()));wr('_x'+o,x*.8/max(.8,np.abs(x).max()))
    subprocess.run(['ffmpeg','-v','error','-y','-i','_v'+o,'-i','_m'+o,'-i','_x'+o,'-filter_complex','[0]asplit=3[v][k][k2];[1][k]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=280[mm];[2][k2]sidechaincompress=threshold=0.08:ratio=2.2:attack=10:release=200[xx];[v][mm][xx]amix=3:normalize=0,acompressor=threshold=-15dB:ratio=2.2:attack=8:release=120,loudnorm=I=-14:TP=-2:LRA=9,aresample=192000,alimiter=limit=0.80:level=false:attack=2:release=60,aresample=48000[o]','-map','[o]',o],check=True)
if __name__=='__main__':mixdown(v,m,x,'w.wav')
