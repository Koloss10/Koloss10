"""музика й шуми: snd.py f1|f2 (власна мелодія, усе синтез)"""
import sys,os,json,numpy as np
SP=__import__('os').environ['VIDEO_ROOT']+'/';K=sys.argv[1];os.chdir(SP+K);s=open(SP+'w2/snd2.py').read();TL=json.load(open('tl.json'));json.dump(TL['D'],open('dur.json','w'))
exec(s[:s.index("O2=json.load")].replace("json.load(open('tl.json'))['w']['lines']","json.load(open('tl.json'))['L']"));exec(s[s.index("def wr(n,a)"):s.index("if __name__")])
s3=open(SP+'m3/snd3.py').read();exec(s3[s3.index("def brs("):s3.index("# акорди")]);Z={k:v[0] for k,v in TL['S'].items()}
def ban(t0,n,g,p=0,d=2.0):  # бандура: щипок із мʼяким затуханням
    t=ta(d);q=f(n);y=sum(np.sin(2*np.pi*q*k*(1+.0002*k*k)*t+k)/k**1.15*np.exp(-t*(1.6+1.5*k)) for k in range(1,11));put(m,t0,g*y*np.minimum(1,t*500),p)
def march(a,z,g,b=.33):
    q=a
    while q<z:n=ta(.12);w=min(1,(q-a)/.6)*min(1,(z-q)/.5);put(x,q,g*w*nz(.12,180,1400)*np.exp(-n*42),.3*(-1)**int(q/b));q+=b
def sal(a,z,rate,g,sd):
    q=np.random.default_rng(sd)
    for i in range(int((z-a)*rate)):can(a+(i+q.random())/rate,g*q.uniform(.5,1.1),q.uniform(-.7,.7))
def mus(a,z,rate,g,sd):
    q=np.random.default_rng(sd)
    for i in range(int((z-a)*rate)):n=ta(.35);put(x,a+q.random()*(z-a),g*q.uniform(.3,1)*nz(.35,500,5200)*np.exp(-n*q.uniform(18,34)),q.uniform(-.8,.8))
def gal(a,z,g,up=1.2,dn=.5):
    q=a;r=np.random.default_rng(9)
    while q<z:
        for v in range(3):
            for o in(0,.09,.20):n=ta(.14);put(x,q+v*.11+o+r.uniform(-.02,.02),g*min(1,(q-a+.1)/up)*min(1,max(0,z-q)/dn)*(np.sin(2*np.pi*85*n)*np.exp(-n*32)+.5*nz(.14,150,900)*np.exp(-n*40))*.6,r.uniform(-.7,.7))
        q+=.40
def roar(a,z,g):n=z-a;t=ta(n);y=sum(nz(n,c,c*1.35)*(1+.5*np.sin(2*np.pi*(.7+.3*k)*t+k)) for k,c in enumerate((320,520,760,1150)))/4;put(x,a,g*y*np.minimum(1,t/.8)*np.minimum(1,(n-t)/.8))
def fire(a,z,g):n=z-a;t=ta(n);c=(np.random.default_rng(8).random(len(t))>.9994)*1.;c=lfilter([1],[1,-.93],c)*rng.standard_normal(len(t));put(x,a,g*np.minimum(1,t/.4)*np.minimum(1,(n-t)/.4)*(nz(n,120,900)*.6+.5*c))
def wind(a,z,g):n=z-a;t=ta(n);put(x,a,g*nz(n,150,620)*(.6+.4*np.sin(2*np.pi*.17*t))*np.minimum(1,t/1)*np.minimum(1,(n-t)/1))
def water(a,z,g):n=z-a;t=ta(n);put(x,a,g*nz(n,600,2600)*(.4+.6*np.abs(np.sin(2*np.pi*.9*t)))*np.minimum(1,t/.6)*np.minimum(1,(n-t)/.6))
def hit(t0,g):tim(t0,33,g);can(t0,g*.7)
def riser(t0,d,g):t=ta(d);put(x,t0-d,g*nz(d,300,5000)*(t/d)**3)
PR=[(38,45,50,53),(43,46,50,55),(36,43,48,52),(41,45,48,53),(34,41,46,50),(43,46,50,55),(45,49,52,57),(38,45,50,53)]
if K=='f1':
    b=60/104/2;t=.05;i=0;bat=lambda q:Z['B']<=q<Z['N'] or q<Z['T']
    ML=[(62,2),(65,1),(69,1),(69,2),(67,1),(65,1),(67,2),(70,1),(69,1),(67,4),(64,2),(67,1),(72,1),(70,2),(69,1),(67,1),(65,2),(69,2),(65,4),(65,2),(70,1),(74,1),(74,2),(72,1),(70,1),(70,2),(67,2),(74,4),(73,2),(76,1),(73,1),(69,2),(73,2),(74,6),(69,2)]
    seq=[];q=0
    for n,d in ML:seq.append((q,n,d));q+=d
    while t<D-.9:
        c=PR[(i//8)%8];B=bat(t);end=t>=Z['U'];nt=Z['N']<=t<Z['U']
        if i%8==0:put(m,t,strg(c,.15 if B else .11,8*b+.35))
        if not end:
            if i%8==0:tim(t,c[0]-0,.42 if B else .26)
            if i%8 in(5,6) and B:tim(t,c[0],.22)
            if i%2==0:put(m,t,piz(c[0],.30),-.1)
            if not nt:
                for o,v_ in((0,1.),(1,.3),(2,.7),(3,.3),(4,1.),(5,.45),(6,.7),(7,.6)):
                    if i%8==o:snr(t,(.13 if B else .07)*v_)
            ban(t,c[1+i%3]+12,.045,.4)
        for q0,n,d in seq:
            if q0==i%q:
                if B:put(m,t,brs(n,.055,d*b*.95),-.15);put(m,t,brs(n-12,.045,d*b*.95),.2)
                else:ban(t,n+12,.13 if not end else .15,-.25);put(m,t,strg((n,),.035,d*b+.2))
        t+=b;i+=1
    for k in 'TMABWNU':who(Z[k]+.12,.20)
    for k in 'TBU':riser(Z[k]+.05,.9,.13);hit(Z[k]+.05,.45)
    hit(.1,.4);gal(.05,3.7,.34,.8,.2);roar(1.4,4.3,.13);mus(.7,3.5,9,.18,4);who(3.52,.2);gal(3.5,Z['T'],.20,.2);hit(3.55,.35)
    hit(Z['T']+1.45,.40);fire(Z['T'],Z['M'],.05);who(Z['T']+.45);who(Z['T']+.7)
    for q in(2.35,4.1,5.9):who(Z['M']+q+.25,.20);tim(Z['M']+q+.4,38,.3)
    march(Z['M']+.3,Z['A'],.10);march(Z['A'],Z['B'],.06)
    for q in(.25,2.1,4.4):
        for j in range(9):tick(Z['A']+q+j*.09,.05)
        hit(Z['A']+q+1.0,.22)
    sal(Z['B'],Z['B']+9,2.6,.24,1);mus(Z['B']+.4,Z['W'],13,.12,5);gal(Z['B']+3.6,Z['B']+9.6,.26,.5);roar(Z['B']+3.6,Z['B']+7,.14);hit(Z['B']+3.75,.45)
    mus(Z['W'],Z['N'],22,.15,6);sal(Z['W'],Z['N'],1.6,.18,7);roar(Z['W'],Z['N'],.10);hit(Z['W']+2.35,.3)
    for j in range(10):tick(Z['W']+4.8+j*.2,.10)
    fire(Z['N'],Z['U'],.10);water(Z['N'],Z['U'],.035);march(Z['N'],Z['U'],.13,.42);sal(Z['N']+1,Z['U'],.5,.08,8);roar(Z['N']+6.4,Z['U'],.09);hit(Z['U']+TL['L']['v8'][1]*.52,.55);fire(Z['U'],D-.2,.05)
else:
    b=60/72/2;t=.1;i=0;PR=[(38,45,53,57),(34,46,50,58),(41,45,53,60),(36,43,52,55),(38,45,53,57),(43,50,55,58),(45,49,52,57),(38,45,50,53)]
    ML=[(69,3),(72,1),(74,2),(72,2),(70,3),(69,1),(67,4),(65,3),(67,1),(69,2),(72,2),(67,6),(64,2),(65,3),(69,1),(74,2),(77,2),(76,3),(74,1),(70,4),(69,2),(73,2),(76,2),(73,2),(74,8)];seq=[];q=0
    for n,d in ML:seq.append((q,n,d));q+=d
    while t<D-1.2:
        c=PR[(i//8)%8];B=Z['B']<=t<Z['S'];
        if i%8==0:put(m,t,strg(c,.20 if B else .16,8*b+.6));tim(t,c[0],.36 if B else .16)
        if B and i%8 in(3,6):tim(t,c[0],.24)
        if i%2==0:ban(t,c[(1,2,3,2)[i//2%4]]+12,.055,.35)
        for q0,n,d in seq:
            if q0==i%q:put(m,t,strg((n,),.075,d*b+.5),-.2);put(m,t,pno(n,.09),.2)
        t+=b;i+=1
    for k in 'HKABVSNU':who(Z[k]+.2,.10)
    hit(.5,.35);fire(0,4.4,.09);fire(4.6,Z['H'],.04);march(4.6,Z['H'],.08,.42);march(Z['H'],Z['K'],.22,.42);roar(Z['H']+.3,Z['K'],.05);fire(Z['K'],Z['A'],.045);gal(Z['K']+.4,Z['K']+4.2,.12);hit(Z['K']+5,.2)
    for q in(1.45,3.95,7.1):tim(Z['A']+q+.9,38,.34)
    sal(Z['B'],Z['S'],2.0,.24,1);mus(Z['B']+.3,Z['S'],12,.11,2);gal(Z['V']-.4,Z['S']+.2,.32,.6);roar(Z['V'],Z['S'],.12);gal(Z['S']+.2,Z['S']+6.6,.13,.8,1.5);wind(Z['S'],Z['N'],.06);hit(Z['S']+7.0,.25)
    sal(Z['N'],Z['N']+3.8,2.2,.2,3);mus(Z['N'],Z['N']+3.7,10,.10,4)
    for j in range(10):tick(Z['N']+.2+j*.16,.07)
    wind(Z['N']+3.5,Z['U']+1,.05);water(Z['N']+3.6,Z['U']+.3,.05);march(Z['N']+3.7,Z['U'],.12,.45);fire(Z['U'],D-.3,.06);hit(Z['U']+.1,.3);hit(Z['U']+1.9,.28)
e=np.ones(N);n=int(1.0*SR);e[-n:]=np.linspace(1,0,n);m*=e[:,None];x*=e[:,None]*.85
_s=subprocess.run;subprocess.run=lambda c,**k:_s([q.replace('threshold=0.08:ratio=2.2','threshold=0.05:ratio=4').replace('threshold=0.04:ratio=4','threshold=0.035:ratio=4') for q in c],**k)
mixdown(v,m,x,'w.wav')
for a,q in(('голос','_vw.wav'),('музика','_mw.wav'),('шуми','_xw.wav'),('разом','w.wav')):
    r=_s(['ffmpeg','-hide_banner','-i',q,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;print(a,[l.strip() for l in r[r.rindex('Summary'):].splitlines() if 'I:' in l or 'Peak:' in l])
