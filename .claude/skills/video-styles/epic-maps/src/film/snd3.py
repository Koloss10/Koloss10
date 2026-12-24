"""музика й шуми для пробного відео"""
import json,re
s=open('../w2/snd2.py').read();a=s.index("SR=48000");b=s.index("O2=json.load")
TL=json.load(open('tl.json'));json.dump(TL['D'],open('dur.json','w'))
hd=s[:a]+s[a:b].replace("json.load(open('tl.json'))['w']['lines']","json.load(open('tl.json'))['L']");exec(hd)
exec(s[s.index("def wr(n,a)"):s.index("if __name__")])
Z={k:v[0] for k,v in TL['S'].items()};Z['end']=D;b=60/92/2
def brs(n,g,d,p=0):  # мідь
    t=ta(d);q=f(n);e=np.minimum(1,t/.07)*np.minimum(1,(d-t)/.18)*(.75+.25*np.exp(-t*3));br=np.minimum(1,t/.16);y=sum(np.sin(2*np.pi*q*k*t+.02*k*np.sin(2*np.pi*5*t))/k**1.05*np.where(k>3,br,1)*np.exp(-k*.13) for k in range(1,12));return g*e*y/2.2
def snr(t0,g):t=ta(.22);put(m,t0,g*(nz(.22,900,7500)*np.exp(-t*24)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*30)),.12)
def tim(t0,n,g):t=ta(1.5);put(m,t0,g*np.sin(2*np.pi*f(n)*(1+.02*np.exp(-t*25))*t)*np.exp(-t*3)+g*.25*nz(1.5,60,420)*np.exp(-t*16),-.1)
# акорди по 4 долі (8 восьмих)
PR=[(38,45,50,53),(34,41,46,50),(41,45,48,53),(36,43,48,52),(38,45,50,53),(34,41,46,50),(43,46,50,55),(45,49,52,57)]
ML=[(69,3),(74,3),(72,2),(70,3),(69,3),(65,2),(69,3),(72,3),(77,2),(76,4),(72,4),(74,3),(77,3),(81,2),(79,3),(77,3),(74,2),(74,2),(75,2),(74,2),(70,2),(73,4),(76,4)]
t=.1;i=0;stop=Z['V']+9.0
while t<D-.9:
    c=PR[(i//8)%8];sec='E' if t<Z['T'] else 'M' if t<Z['S'] else 'B' if t<stop else 'Z'
    if i%8==0:put(m,t,strg(c if sec!='Z' else (38,45,50,53),dict(E=.13,M=.12,B=.16,Z=.10)[sec],8*b+.35))
    if sec in'EMB' and i%2==0 and (sec!='E' or i>=8):put(m,t,piz(c[0],.26 if sec=='E' else .32),-.1)
    if sec in'MB':
        put(m,t,piz(c[1+i%3]+12,.07,.35),.35);g=.10 if sec=='M' else .14
        for o,v_ in((0,1.),(1,.35),(2,.75),(3,.35),(4,1.),(5,.45),(6,.7),(7,.6)):
            if i%8==o:snr(t,g*v_)
        if i%8==7:snr(t+b/2,g*.5)
    if i%8==0 and sec!='Z':tim(t,c[0],.30 if sec!='B' else .42)
    if i%8==6 and sec=='B':tim(t,c[0],.24)
    t+=b;i+=1
def mel(t0,t1,g,oct=0):
    t=t0
    for n,d in ML*2:
        if t+d*b>t1:break
        put(m,t,brs(n-12+oct,g,d*b*.96),-.15);put(m,t,brs(n-24+oct,g*.7,d*b*.96),.2);t+=d*b
bar=8*b;al=lambda x:.1+np.ceil((x-.1)/bar-1e-6)*bar
mel(al(3.0),Z['T']+.4,.045);mel(al(Z['R']),Z['Q'],.040);mel(al(Z['A']-1),stop,.060)
for n in(38,45,50,57):put(m,stop,strg((n,),.05,D-stop-.2))
for j,n in enumerate((74,72,69,65)):put(m,stop+.6+j*b*2,pno(n,.12))
# переходи й стрілки
for k in 'TRQSAVZ':who(Z[k]+.15,.20)
for q in(2.9,3.3,3.8,4.3,4.8):who(q+.4,.08)
for q in(4.3,):who(Z['T']+q+.4,.16)
for q in(2.2,7.1,7.6):who(Z['Q']+q+.3,.10)
for q in(.5,3.6):who(Z['A']+q,.14);who(Z['V']+q,.14)
for q,g in((.45,.30),(Z['T']+4.4,.25),(Z['R']+2.6,.42),(Z['R']+2.85,.40),(Z['Q']+8.4,.28),(Z['Q']+10.05,.42),(Z['S']+.1,.45),(stop,.45)):can(q,g)
stp(Z['R']+6.5)
def march(a,z,g):  # кроки колони
    q=a
    while q<z:
        n=ta(.12);w=np.minimum(1,(q-a)/.6)*np.minimum(1,(z-q)/.5);put(x,q,g*w*nz(.12,180,1400)*np.exp(-n*42),.3*(-1)**int(q/b));q+=b
march(Z['T']+.3,Z['T']+4.6,.16);march(Z['R']+.1,Z['R']+4.2,.17);march(Z['Q']+.2,Z['Q']+10.8,.14);march(Z['A'],Z['A']+3.6,.24);march(Z['V'],Z['V']+4.4,.20)
def sal(a,z,rate,g,sd):
    q=np.random.default_rng(sd)
    for i in range(int((z-a)*rate)):can(a+(i+q.random())/rate,g*q.uniform(.5,1.1),q.uniform(-.7,.7))
def mus(a,z,rate,g,sd):  # рушниці
    q=np.random.default_rng(sd)
    for i in range(int((z-a)*rate)):n=ta(.35);put(x,a+q.random()*(z-a),g*q.uniform(.3,1)*nz(.35,500,5200)*np.exp(-n*q.uniform(18,34)),q.uniform(-.8,.8))
sal(Z['S'],Z['A']+4.6,3,.26,1);sal(Z['A']+4.6,Z['V'],1.3,.17,2);sal(Z['V'],stop-.4,2.6,.26,3)
mus(Z['A']+1.6,Z['A']+5.6,26,.15,4);mus(Z['A']+5.6,Z['V'],9,.10,5);mus(Z['V']+2.6,stop-.6,24,.15,6)
q=Z['A']+3.0;rn=np.random.default_rng(9)  # галоп
while q<Z['A']+7.6:
    for o in(0,.09,.20):n=ta(.14);put(x,q+o+rn.uniform(-.01,.01),.30*min(1,(q-Z['A']-2.9)/1.2)*(np.sin(2*np.pi*85*n)*np.exp(-n*32)+.5*nz(.14,150,900)*np.exp(-n*40)),rn.uniform(-.5,.5))
    q+=.40
def roar(a,z,g):n=z-a;tt=ta(n);y=sum(nz(n,c,c*1.35)*(1+.5*np.sin(2*np.pi*(.7+.3*k)*tt+k)) for k,c in enumerate((320,520,760,1150)))/4;put(x,a,g*y*np.minimum(1,tt/.8)*np.minimum(1,(n-tt)/.8))
roar(Z['A']+3.2,Z['A']+8.6,.16);roar(Z['V']+7.4,Z['V']+10.2,.15)
n=nz(D-Z['Q'],60,300)[:N];put(x,0*0+Z['Q'],.02*n)
e=np.ones(N);n=int(.8*SR);e[-n:]=np.linspace(1,0,n);m*=e[:,None];x*=e[:,None]
x*=.85
_s=subprocess.run
subprocess.run=lambda c,**k:_s([q.replace('threshold=0.08:ratio=2.2','threshold=0.05:ratio=4').replace('threshold=0.04:ratio=4','threshold=0.035:ratio=4.5') for q in c],**k)
m=m[:,:]*1.0;mixdown(v,m,x,'w.wav')
