"""реалістичні за пропорціями дрібні фігури"""
import sys,os;sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']+'/mix');os.chdir(__import__('os').environ['VIDEO_ROOT']+'/mix')
from kit import *
MT=mats();L=[]
def X(n,c,r=.85,**k):MT[n]=mat(n,c,r,**k)
for n,c in dict(skin='#b98463',red_='#8e2a20',dred='#5e1a18',blu='#2c3f6b',grn='#2f5a3a',brn='#5a4030',tan='#94774f',lin='#b8ab8e',blk='#1a1614',fur='#2a1e17',hbay='#3f2616',hblk='#1b1512',hgry='#8b857b',hche='#6a3a1e',wd='#4a321f',fth='#d8d2c2').items():X(n,c)
X('stl','#a9adb2',.35,metal=.9);X('gld','#a87a2c',.4,metal=.8);X('rw','#a5241f')
def T(o,p,r,m,rd=None):o.append(tube('t',p,r,MT[m],radii=rd))
def B(o,c,r,m,rot=None):o.append(ball('b',c,r,MT[m],rot=rot,seg=12))
def upper(o,z,y,coat,hat,arm,side=0):
    """корпус від пояса; z — рівень таза"""
    T(o,[(0,y,z),(0,y,z+.16),(0,y+.01,z+.36),(0,y,z+.50),(0,y,z+.56)],.155,coat,[1,.92,1.18,1.0,.45]);T(o,[(-.19,y,z+.49),(.19,y,z+.49)],.075,coat);T(o,[(0,y,z+.55),(0,y-.01,z+.66)],.055,'skin');B(o,(0,y-.015,z+.74),(.085,.10,.12),'skin');B(o,(0,y,z+.05),(.165,.13,.035),'dred' if coat!='dred' else 'gld')
    if hat=='pap':B(o,(0,y,z+.85),(.115,.12,.075),'fur');B(o,(.05,y+.03,z+.91),(.09,.09,.05),'red_')
    elif hat=='tat':B(o,(0,y,z+.82),(.12,.13,.05),'fur');o.append(lathe('h',[(.10,0),(.07,.09),(.001,.17)],MT['tan'],seg=10));o[-1].location=(0,y,z+.84)
    elif hat=='helm':B(o,(0,y,z+.80),(.105,.12,.10),'stl');T(o,[(0,y-.1,z+.87),(0,y,z+.93),(0,y+.12,z+.84)],.012,'stl');B(o,(0,y+.09,z+.71),(.09,.04,.07),'stl')
    elif hat=='wide':o.append(lathe('h',[(.21,0),(.11,.02),(.09,.12),(.001,.13)],MT['blk'],seg=14));o[-1].location=(0,y,z+.80)
    elif hat=='str':o.append(lathe('h',[(.21,0),(.11,.03),(.10,.13),(.001,.14)],MT['tan'],seg=14));o[-1].location=(0,y,z+.80)
    for s,(e,h) in zip((1,-1),arm):T(o,[(s*.20,y,z+.49),(s*e[0],y+e[1],z+e[2]),(s*h[0],y+h[1],z+h[2])],.05,coat,[1.15,.95,.75]);B(o,(s*h[0],y+h[1],z+h[2]),.042,'skin')
PHI=0.
def leg_(o,A,h):a=PHI*2*math.pi/6+o;return -A*math.sin(a),h*max(0,math.cos(a))
def man(coat,pant,hat,wp,st=.17):
    o=[]
    for s in(-1,1):f,u=leg_(0 if s<0 else math.pi,.24,.15) if wp!='aim' else (s*st,0);T(o,[(s*.09,0,.92),(s*.10,f*.35-.03-u*.6,.50+u*.3),(s*.10,f+u*.5,.09+u)],.085,pant,[1.15,.95,.6]);T(o,[(s*.10,f*.7+u*.2,.32+u*.7),(s*.10,f+u*.5,.05+u)],.058,'blk');B(o,(s*.10,f-.06+u*.5,.045+u),(.045,.12,.045),'blk')
    o.append(lathe('sk',[(.15,.98),(.19,.80),(.23,.60)],MT[coat],seg=12));A1=((.27,-.02,.24),(.20,-.18,.20));A2=((.27,.02,.24),(.24,-.05,.02))
    if wp in('musk','pike','scy'):upper(o,.92,0,coat,hat,(A1,A2));a=Vector((.21,-.19,1.10));d=Vector((.02,.18 if wp=='musk' else .03,1)).normalized();n=(-.30,1.15) if wp=='musk' else (-.95,2.9);T(o,[tuple(a+d*n[0]),tuple(a+d*n[1])],.017 if wp!='musk' else .022,'wd')
    if wp=='musk':T(o,[tuple(a+d*.1),tuple(a+d*1.2)],.012,'stl')
    if wp=='pike':T(o,[tuple(a+d*2.9),tuple(a+d*3.15)],.028,'stl',[1,.1])
    if wp=='scy':T(o,[tuple(a+d*1.0),tuple(a+d*1.1+Vector((0,-.2,.5)))],.02,'stl',[1,.3])
    if wp=='aim':upper(o,.92,0,coat,hat,(((.25,-.12,.34),(.10,-.26,.50)),((.20,-.26,.34),(-.04,-.52,.52))));T(o,[(.10,.08,1.42),(.07,-1.15,1.47)],.022,'wd')
    if wp=='sab':upper(o,.92,0,coat,hat,(((.30,-.10,.62),(.28,-.22,.88)),((.26,-.1,.26),(.12,-.26,.25))));T(o,[(.28,-.22,1.80),(.31,-.32,2.15),(.28,-.20,2.50)],.014,'stl',[1,1,.3])
    return o
def horse(o,c,ph=0):
    T(o,[(0,.98,1.28),(0,.72,1.33),(0,.25,1.24),(0,-.25,1.24),(0,-.62,1.32),(0,-.80,1.42)],.265,c,[.55,1.0,1.02,1.03,.95,.62]);T(o,[(0,-.62,1.38),(0,-.92,1.72),(0,-1.12,2.02)],.17,c,[1.25,.85,.62]);T(o,[(0,-1.06,2.06),(0,-1.27,1.92),(0,-1.52,1.70)],.105,c,[1.05,.95,.55])
    T(o,[(0,-.62,1.62),(0,-.88,1.92),(0,-1.06,2.13)],.035,'blk')
    for s in(-1,1):T(o,[(s*.05,-1.04,2.08),(s*.06,-1.05,2.20)],.025,c,[1,.2])
    GA=[]
    for y,o_ in((-.68,0),(-.68,.6),(.80,2.4),(.80,3.0)):f,u=leg_(o_,.62,.44);GA.append(((0,y),(y+f*.45-(.16*u if y<0 else -.10*u),.62+.35*u),(y+f+.25*u,.12+u)))
    for i,(a,b,e) in enumerate(GA):s=-1 if i%2 else 1;T(o,[(s*.14,a[1],1.16),(s*.14,b[0],b[1]),(s*.14,(b[0]*.45+e[0]*.55),(b[1]*.4+e[1]*.6)),(s*.14,e[0],e[1]-.02)],.10,c,[1.25,.62,.45,.42]);B(o,(s*.14,e[0]-.03,e[1]-.05),(.05,.07,.05),'blk')
    T(o,[(0,.98,1.36),(0,1.28,1.38),(0,1.62,1.05)],.06,'blk',[.7,1.2,.4])
def rider(k,c,ph=0):
    o=[];horse(o,c,ph);coat,pant,hat=dict(hus=('stl','rw','helm'),coz=('dred','blu','pap'),tat=('tan','grn','tat'),pan=('blu','rw','pap'))[k];o.append(box('sd',(0,.05,1.50),(.50,.66,.05),MT['rw' if k!='tat' else 'brn'],bev=.02))
    for s in(-1,1):T(o,[(s*.12,.05,1.58),(s*.33,-.20,1.36),(s*.33,-.02,.88)],.085,pant,[1.2,1,.7]);T(o,[(s*.33,-.12,1.12),(s*.33,-.02,.86),(s*.33,-.14,.82)],.055,'blk')
    if k=='hus':
        upper(o,1.56,.05,'stl',hat,(((.30,.02,.24),(.27,-.20,.18)),((.26,-.12,.22),(.06,-.32,.12))))
        for s in(-1,1):
            P=[(s*.13,.20,1.75),(s*.14,.26,2.3),(s*.14,.20,2.75),(s*.13,-.02,2.98)];T(o,P,.018,'wd')
            for i in range(12):u=i/11*2.98;j=int(u);q=u-j;a=Vector(P[j])*(1-q)+Vector(P[j+1])*q;an=1.2*i/11;d=Vector((0,math.cos(an),math.sin(an)));T(o,[tuple(a),tuple(a+d*.20)],.035,'fth',[1,.3])
        T(o,[(.27,.60,1.62),(.27,-3.2,2.15)],.02,'rw',[1.2,.5]);v=[];n=7
        for i in range(n):u=i/(n-1);y=-3.05+1.15*u;v+=[(.27+.04*math.sin(6*u),y,2.12-.13*(y+3.05)-.02),(.27+.05*math.sin(6*u+1),y,2.12-.13*(y+3.05)-.30+.16*u)]
        o.append(obj('pn',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)],MT['rw']))
    elif k=='tat' and ph==1:upper(o,1.56,.05,coat,hat,(((.29,-.05,.24),(.12,-.30,.14)),((.27,-.08,.22),(.04,-.34,.12))));o.append(box('q',(.24,.18,1.55),(.08,.16,.42),MT['brn'],bev=.02));T(o,[(-.27,.10,1.75),(-.27,.30,1.35)],.02,'stl')
    elif k=='tat':upper(o,1.56,.05,coat,hat,(((.30,.02,.44),(.10,-.12,.52)),((.20,-.24,.46),(.05,-.52,.55))));T(o,[(-.05,-.30,2.52),(-.05,-.46,2.38),(-.05,-.50,2.10),(-.05,-.46,1.82),(-.05,-.30,1.70)],.015,'wd');o.append(box('q',(.24,.18,1.55),(.08,.16,.42),MT['brn'],bev=.02))
    else:upper(o,1.56,.05,coat,hat,(((.32,-.10,.58),(.32,-.24,.82)),((.26,-.12,.22),(.06,-.32,.12))));T(o,[(.32,-.19,2.38),(.35,-.32,2.72),(.32,-.22,3.05)],.014,'stl',[1,1,.3])
    return o
def flag(c1,c2=None):
    o=[tube('p',[(0,0,0),(0,0,3.9)],.022,MT['wd'])]
    for k,c in enumerate((c1,c2 or c1)):
        v=[(u/12*1.35,.09*math.sin(u*.75)*(u/12)**.5,3.85-.45*(k+j)-.10*u/12) for u in range(13) for j in(0,1)];o.append(obj('f',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(12)],MT[c]))
    return o
def wagon():
    o=[]
    for s in(-1,1):
        for y in(-.8,.8):
            T(o,[(s*.6,y+.42*math.cos(a),.44+.42*math.sin(a)) for a in np.linspace(0,2*math.pi,15)],.03,'wd')
            for a in range(4):T(o,[(s*.6,y-.4*math.cos(a*.785),.44-.4*math.sin(a*.785)),(s*.6,y+.4*math.cos(a*.785),.44+.4*math.sin(a*.785))],.016,'wd')
        for k in range(3):T(o,[(s*(.42+.07*k),-1.3,.70+.2*k),(s*(.42+.07*k),1.3,.70+.2*k)],.03,'tan')
        for y in(-1.2,-.4,.4,1.2):T(o,[(s*.42,y,.62),(s*.60,y,1.2)],.022,'wd')
    o.append(box('f',(0,0,.62),(.85,2.6,.05),MT['tan'],bev=.01));B(o,(0,.2,.85),(.36,.85,.24),'lin');return o
def add(n,o):m=join(o,n);m.name=n;L.append(m)
CC=(('dred','blu'),('red_','brn'),('brn','red_'),('blu','dred'))
for PHI in range(6):
    for i,(c,p) in enumerate(CC):
        for w in('musk','pike'):add(f'co{i}{w}_{PHI}',man(c,p,'pap',w))
    for w in('scy','musk'):add(f'pe{w}_{PHI}',man('lin','lin','str',w))
    for w in('pike','musk'):add(f'pl{w}_{PHI}',man('blu','brn','wide' if w!='pike' else 'helm',w))
    for h in('hbay','hblk','hgry','hche'):
        for k in('hus','coz','tat'):add(f'{k}{h}_{PHI}',rider(k,h,1))
PHI=0
for i,(c,p) in enumerate(CC):add(f'co{i}aim',man(c,p,'pap','aim'))
add('fco',flag('red_'));add('fpl',flag('fth','rw'));add('fta',flag('grn','tan'));add('wag',wagon())
# булава: гранована голова з візерунком
g=mat('mg','#c79a4a',.24,metal=1,bump=.5,bscale=16);s=mat('ms','#b98d44',.30,metal=1,bump=.25,bscale=30);o=[lathe('sh',[(.001,-3.6),(.12,-3.5),(.13,-3.3),(.10,-3.2),(.105,-1.9),(.14,-1.86),(.14,-1.78),(.10,-1.74),(.10,-.75),(.15,-.70),(.15,-.60),(.12,-.55),(.13,-.1),(.20,0),(.24,.12),(.17,.22)],s,seg=40),ball('hd',(0,0,.80),(.66,.66,.64),g,seg=48),lathe('tp',[(.20,1.40),(.16,1.47),(.06,1.50),(.001,1.56)],s,seg=24)]
P=(1+5**.5)/2;V=[Vector(q).normalized() for q in [(0,a,b*P) for a in(-1,1) for b in(-1,1)]+[(a,b*P,0) for a in(-1,1) for b in(-1,1)]+[(b*P,0,a) for a in(-1,1) for b in(-1,1)]]
def ring(c,r,w,n=33,k=None):
    t=c.orthogonal().normalized();u=c.cross(t);C_=Vector((0,0,.80));o.append(tube('r',[tuple(C_+((c*math.cos(r)+(t*math.cos(a)+u*math.sin(a))*math.sin(r))*(.665+.012*((k and math.cos(k*a)) or 0)))) for a in np.linspace(0,2*math.pi,n)],w,s))
for v in V:ring(v,.50,.026);ring(v,.40,.012);o.append(ball('c',tuple(Vector((0,0,.80))+v*.655),(.10,.10,.10),s,seg=16));[ring((v+w).normalized(),.10,.016,17) for w in V if .9<v.angle(w)<1.2 and v.x+v.y*.1+v.z*.01<w.x+w.y*.1+w.z*.01]
for z in(-2.9,-2.5,-1.4,-1.05):o.append(lathe('rg',[(.10,z-.03),(.125,z),(.10,z+.03)],s,seg=28))
add('mace',o)
D.libraries.write(__import__('os').environ['VIDEO_ROOT']+'/f2/mod.blend',set(L),fake_user=True);print(len(L),[(m.name,len(m.polygons)) for m in L][::9])
