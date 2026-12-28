"""моделі: козаки, гусари, татари, вози, булава"""
import sys,os;sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']+'/mix');os.chdir(__import__('os').environ['VIDEO_ROOT']+'/mix')
from kit import *
MT=mats();import kit;L=[];R=random.Random(4)
X=lambda n,c,r=.75,**k:MT.setdefault(n,mat(n,c,r,**k))
X('crim','#9c1f2c');X('navy','#23407c');X('teal','#2f5d57');X('ochre','#c08a2c');X('linen','#e6dcc4');X('fur','#241a15',.95);X('fur2','#6b4a30',.95);X('leop','#c98f45',.9,col2='#4a2c14',cscale=9);X('hb','#4a2d1a',.55);X('hd','#241712',.55);X('hg','#9a948a',.6);X('hc','#7a4522',.55);X('bz','#b98a3e',.3,metal=.9);X('feath','#ece7da',.9);X('wd2','#7a5632',.8);X('cloth','#b9ab8a',.9);X('pblue','#2b56a8');X('straw','#c9a75a',.95)
def B(o,c,r,m,rot=None,seg=12):o.append(ball('b',c,r,MT[m],rot=rot,seg=seg))
def T(o,p,r,m,radii=None):o.append(tube('t',p,r,MT[m],radii=radii))
def head(o,z,y=0,hat='pap',top='crim',stash=True):
    B(o,(0,y-.01,z),(.205,.205,.225),'skin',seg=16);B(o,(0,y-.215,z-.03),(.036,.05,.045),'skin')
    for s in(-1,1):
        B(o,(s*.075,y-.185,z+.03),(.026,.02,.032),'pup');T(o,[(s*.03,y-.208,z+.085),(s*.12,y-.18,z+.10)],.014,'hair')
        if stash:T(o,[(0,y-.225,z-.075),(s*.09,y-.21,z-.10),(s*.14,y-.18,z-.22)],.028,'hair',[1,1,.3])
    if hat=='pap':o.append(lathe('h',[(.225,.06),(.25,.10),(.245,.30),(.20,.34),(.001,.34)],MT['fur'],seg=14));o[-1].location=(0,y,z);B(o,(.10,y+.02,z+.36),(.16,.15,.10),top)
    elif hat=='osel':T(o,[(0,y-.05,z+.21),(.12,y-.10,z+.20),(.21,y-.10,z+.02)],.03,'hair',[1,1,.4])
    elif hat=='straw':o.append(lathe('h',[(.40,.10),(.23,.14),(.20,.34),(.001,.36)],MT['straw'],seg=14));o[-1].location=(0,y,z)
    elif hat=='tat':o.append(lathe('h',[(.25,.05),(.27,.10),(.25,.17),(.20,.19)],MT['fur2'],seg=14));o[-1].location=(0,y,z);o.append(lathe('h2',[(.21,.16),(.13,.34),(.001,.50)],MT[top],seg=12));o[-1].location=(0,y,z)
    elif hat=='helm':
        o.append(lathe('h',[(.235,.04),(.24,.12),(.19,.26),(.08,.33),(.001,.36)],MT['steel'],seg=16));o[-1].location=(0,y,z);T(o,[(0,y-.22,z+.10),(0,y-.25,z-.02)],.02,'steel');B(o,(0,y+.20,z-.05),(.17,.06,.14),'steel');T(o,[(0,y-.20,z+.28),(0,y,z+.40),(0,y+.20,z+.26)],.022,'gold')
    elif hat=='wide':o.append(lathe('h',[(.38,.08),(.22,.12),(.20,.30),(.001,.32)],MT['felt'],seg=14));o[-1].location=(0,y,z);B(o,(.2,y+.05,z+.22),(.05,.14,.08),'ribbon')
PHI=0.
def leg_(o,A,h):a=PHI*2*math.pi/6+o;return -A*math.sin(a),h*max(0,math.cos(a))
def foot(coat,pant,hat,wp='musk',pose='march',belt='gold',boot='boot',shirt=False):
    o=[];st=.24 if pose in('march','charge') else .10
    for s in(-1,1):
        fy,u=leg_(0 if s<0 else math.pi,.30,.17) if pose=='march' else (-s*st,0);B(o,(s*.15,fy*.45,.62+u*.3),(.17,.18,.30),pant);B(o,(s*.15,fy*.8,.40+u*.7),(.14,.15,.16),pant);T(o,[(s*.15,fy*.9+u*.4,.34+u*.9),(s*.15,fy+u*.6,.10+u)],.10,boot);B(o,(s*.15,fy-.09+u*.6,.06+u),(.10,.18,.065),boot)
    B(o,(0,0,1.12),(.27,.20,.36),coat,seg=16);B(o,(0,.02,1.36),(.30,.19,.16),coat);o.append(lathe('sk',[(.25,1.0),(.33,.66)],MT[coat],seg=16));B(o,(0,0,1.0),(.275,.215,.07),belt)
    if not shirt:
        for i in range(4):B(o,(0,-.215+.01*i,1.12+.09*i),(.05,.02,.014),'gold',seg=8)
    head(o,1.70,0,hat,'crim' if coat!='crim' else 'navy')
    if wp!='pike' and pose!='charge':T(o,[(-.26,.05,.95),(-.36,.28,.62),(-.33,.52,.42)],.022,'black')
    def arms(r,l):
        for s,(e,h) in((1,r),(-1,l)):T(o,[(s*.29,0,1.40),e,h],.085,coat,[1.1,1,.9]);B(o,h,.07,'skin')
    def gun(a,d):a=Vector(a);d=Vector(d).normalized();P=lambda t:tuple(a+d*t);T(o,[P(0),P(.35),P(1.15)],.036,'wood',[1.8,1.1,.8]);T(o,[P(.35),P(1.55)],.02,'steel')
    if pose=='aim':gun((.16,-.02,1.50),(0,-1,.02));arms(((.42,-.18,1.22),(.18,-.38,1.44)),((-.22,-.42,1.26),(.12,-.72,1.44)))
    elif wp=='musk' and pose=='march':gun((.30,-.16,.82),(.02,.20,1));arms(((.42,.02,1.12),(.32,-.20,.96)),((-.38,.02,1.10),(-.36,-.10,.86)))
    elif pose=='charge' and wp!='pike':
        arms(((.50,-.10,1.62),(.46,-.30,1.95)),((-.42,-.12,1.12),(-.22,-.42,1.12)));T(o,[(.46,-.30,1.92),(.50,-.38,2.35),(.46,-.20,2.80)],.028,'steel',[1,1,.3])
    else:
        t=(0,-.55,.85) if pose=='charge' else (0,.06,1);d=Vector(t).normalized();a=Vector((.33,-.18,1.10));T(o,[tuple(a-d*1.0),tuple(a+d*2.0)],.024,'wood');T(o,[tuple(a+d*2.0),tuple(a+d*2.32)],.045,'steel',[1,.1]);arms(((.44,0,1.12),tuple(a)),((-.38,-.1,1.12),(-.10,-.36,1.15) if pose=='charge' else (-.36,-.10,.86)))
        if wp=='scy':T(o,[tuple(a+d*1.9),tuple(a+d*2.1+Vector((0,-.35,.25))),tuple(a+d*2.0+Vector((0,-.75,.12)))],.035,'steel',[1,1,.2])
    return o
def horse(o,col,blan='crim',gal=0):
    b=lambda c,r,rot=None:B(o,c,r,col,rot,14)
    b((0,.05,1.35),(.36,.85,.40));b((0,-.55,1.42),(.32,.40,.42));b((0,.70,1.42),(.35,.40,.40));T(o,[(0,-.75,1.55),(0,-1.15,2.0),(0,-1.30,2.28)],.24,col,[1.3,.9,.75]);b((0,-1.52,2.18),(.15,.36,.18),(.6,0,0));T(o,[(0,-.62,1.95),(0,-1.0,2.30),(0,-1.18,2.50)],.07,'black')
    for s in(-1,1):b((s*.08,-1.24,2.50),(.04,.04,.12))
    LG=[(q,y,*leg_(o_,.72,.46)) for q,y,o_ in((-1,-.65,0),(1,-.65,.6),(-1,.75,2.4),(1,.75,3.0))]
    for s,y,f,up in LG:T(o,[(s*.20,y,1.15),(s*.20,y+f*.55,.66+up*.4),(s*.20,y+f,.10+up)],.12,col,[1.3,.7,.6]);B(o,(s*.20,y+f-.03,.08+up),(.10,.12,.08),'black')
    T(o,[(0,1.05,1.60),(0,1.42,1.45 if gal else 1.35),(0,1.75 if gal else 1.45,1.1 if gal else .8)],.10,'black',[.7,1.2,.4]);o.append(box('sd',(0,.08,1.72),(.66,.85,.10),MT[blan],bev=.04))
def rider(kind,hc='hb'):
    o=[];coat=dict(hus='steel',coz='crim',tat='ochre',peta='navy')[kind];horse(o,hc,dict(hus='ribbon',coz='navy',tat='teal',peta='crim')[kind],1);pant=dict(hus='ribbon',coz='navy',tat='teal',peta='white')[kind]
    B(o,(0,.10,2.10),(.27,.21,.36),coat);B(o,(0,.10,2.36),(.33,.20,.16),coat)
    for s in(-1,1):T(o,[(s*.18,.10,1.85),(s*.44,-.12,1.62),(s*.44,.05,1.15)],.13,pant);B(o,(s*.44,-.03,1.08),(.10,.19,.09),'boot')
    head(o,2.72,.08,dict(hus='helm',coz='pap',tat='tat',peta='pap')[kind],dict(hus='gold',coz='navy',tat='crim',peta='crim')[kind])
    if kind=='hus':
        B(o,(0,.24,2.30),(.36,.14,.26),'leop')
        for s in(-1,1):
            P=[(s*.17,.38,1.75),(s*.20,.48,2.6),(s*.22,.42,3.25),(s*.24,.10,3.68),(s*.24,-.22,3.72)];T(o,P,.035,'ribbon')
            for i in range(17):
                u=i/16*3.98;j=int(u);q=u-j;a=Vector(P[j])*(1-q)+Vector(P[min(4,j+1)])*q;a_=1.15*i/16;d=Vector((s*.10,math.cos(a_),math.sin(a_)*1.1)).normalized();T(o,[tuple(a),tuple(a+d*.17),tuple(a+d*.34)],.052,'feath',[.6,1.1,.2])
        T(o,[(.34,.10,2.36),(.56,-.05,2.12),(.50,-.38,2.02)],.085,'steel');B(o,(.50,-.42,2.02),.08,'skin');d=Vector((-.02,-1,.10));a=Vector((.50,-.42,2.02));T(o,[tuple(a-d*1.0),tuple(a),tuple(a+d*3.3)],.035,'ribbon',[1.1,1.2,.6]);T(o,[tuple(a+d*3.3),tuple(a+d*3.6)],.05,'steel',[1,.1])
        for k,m in((0,'white'),(1,'ribbon')):
            v=[];f=[]
            for i in range(9):
                u=i/8;y0=a+d*(3.15-1.25*u);w=.06*math.sin(u*7)
                for j in range(2):v.append((y0.x+w,y0.y,y0.z-.02-.18*(k+j)*(1-.35*u)))
            for i in range(8):f.append((2*i,2*i+2,2*i+3,2*i+1))
            o.append(obj('pn',v,f,MT[m]))
    elif kind=='tat':
        T(o,[(-.34,.10,2.36),(-.42,-.25,2.40),(-.30,-.62,2.48)],.085,coat);B(o,(-.30,-.66,2.48),.07,'skin');T(o,[(.34,.10,2.36),(.58,.10,2.42),(.16,-.14,2.48)],.085,coat);T(o,[(-.30,-.35,3.05),(-.30,-.62,2.92),(-.30,-.70,2.48),(-.30,-.62,2.04),(-.30,-.35,1.92)],.026,'wood');T(o,[(-.30,-.35,3.05),(.02,-.12,2.48),(-.30,-.35,1.92)],.008,'white');o.append(box('q',(.38,.32,1.95),(.14,.26,.55),MT['brown'],bev=.03))
    else:
        T(o,[(.32,.10,2.36),(.56,-.10,2.40),(.58,-.34,2.72)],.085,coat);B(o,(.58,-.38,2.76),.08,'skin');T(o,[(.58,-.38,2.78),(.62,-.52,3.25),(.56,-.40,3.72)],.03,'steel',[1,1,.3])
    if kind!='tat':T(o,[(-.32,.10,2.36),(-.42,-.20,2.12),(-.12,-.45,2.08)],.085,coat)
    return o
def flagm(cs,h=3.6,w=1.7,ht=1.15,mode='h',em=None,cross=None):
    o=[tube('p',[(0,0,0),(0,0,h)],.035,MT['wood']),ball('k',(0,0,h+.06),(.05,.05,.13),MT['gold'],seg=12)];N=len(cs);P=lambda u,v,e=0:(u*w,.15*math.sin(u*6)*u**.5+e,h-.06-ht*v-.12*u)
    for k,c in enumerate(cs):
        v=[];f=[]
        for i in range(15):
            for j in range(4):v.append(P(i/14,(k+j/3)/N))
        for i in range(14):
            for j in range(3):a=i*4+j;f.append((a,a+4,a+5,a+1))
        o.append(obj('f',v,f,MT[c]))
    if cross:
        for (u0,u1,v0,v1) in((.46,.54,.18,.82),(.33,.67,.38,.50)):
            for e in(-.02,.02):
                v=[P(u0+(u1-u0)*i/6,v0+(v1-v0)*j/3,e) for i in range(7) for j in range(4)];o.append(obj('c',v,[(i*4+j,i*4+j+4,i*4+j+5,i*4+j+1) for i in range(6) for j in range(3)],MT[cross]))
    return o
def wagon():
    o=[]
    for s in(-1,1):
        for y in(-.85,.85):
            T(o,[(s*.62,y+.46*math.cos(a),.48+.46*math.sin(a)) for a in np.linspace(0,2*math.pi,17)],.05,'wood')
            for a in range(4):T(o,[(s*.62,y-.44*math.cos(a*.785),.48-.44*math.sin(a*.785)),(s*.62,y+.44*math.cos(a*.785),.48+.44*math.sin(a*.785))],.028,'wd2')
        for k in range(3):T(o,[(s*(.48+.07*k),-1.35,.75+.24*k),(s*(.48+.07*k),1.35,.75+.24*k)],.075,'wd2')
        for y in(-1.2,-.4,.4,1.2):T(o,[(s*.46,y,.62),(s*.68,y,1.42)],.045,'wood')
    for y in(-.85,.85):T(o,[(-.62,y,.48),(.62,y,.48)],.06,'wood')
    o.append(box('fl',(0,0,.68),(.95,2.7,.07),MT['wd2'],bev=.01));B(o,(0,.25,.98),(.42,.95,.30),'cloth');T(o,[(0,-1.35,.62),(0,-2.7,.40)],.055,'wood');return o
def cannon():
    o=[]
    for s in(-1,1):
        T(o,[(s*.5,.55*math.cos(a),.55+.55*math.sin(a)) for a in np.linspace(0,2*math.pi,19)],.06,'wood')
        for a in range(4):T(o,[(s*.5,-.5*math.cos(a*.785),.55-.5*math.sin(a*.785)),(s*.5,.5*math.cos(a*.785),.55+.5*math.sin(a*.785))],.035,'wd2')
    T(o,[(-.5,0,.55),(.5,0,.55)],.07,'wood');T(o,[(0,0,.68),(0,1.7,.08)],.13,'wd2');T(o,[(0,.55,.84),(0,-.2,.92),(0,-1.3,1.04)],.17,'bz',[1.15,1,.75]);return o
def mace():
    g=mat('mg','#d99a2b',.22,metal=1);s=mat('ms_','#d9dce2',.25,metal=1);o=[lathe('sh',[(.001,-2.35),(.10,-2.3),(.12,-2.2),(.075,-2.1),(.085,-1.1),(.075,0),(.13,.05),(.16,.16),(.10,.25)],s,seg=32),ball('hd',(0,0,.80),(.60,.60,.62),g,seg=48)]
    for z in(-2.05,-1.65,-1.2,-.75,-.3):o.append(lathe('rg',[(.085,z-.03),(.115,z),(.085,z+.03)],g,seg=28))
    o.append(lathe('tp',[(.18,1.36),(.20,1.44),(.10,1.52),(.09,1.60),(.001,1.72)],g,seg=24));rb=mat('rb','#b0101c',.08,coat=1);tq=mat('tq','#1f9c9a',.15,coat=1)
    for k,(z,n,m,r) in enumerate(((.80,8,rb,.095),(1.12,6,tq,.07),(.48,6,tq,.07))):
        for i in range(n):
            a=2*math.pi*(i+.5*(k%2))/n;q=.60*math.sqrt(max(0,1-((z-.8)/.62)**2));p=(q*math.cos(a),q*math.sin(a),z);o.append(ball('st',p,r,m,seg=16));t=Vector((-math.sin(a),math.cos(a),0));u=Vector((math.cos(a),math.sin(a),0)).cross(t);o.append(tube('rm',[tuple(Vector(p)+t*math.cos(b)*r*1.35+u*math.sin(b)*r*1.35) for b in np.linspace(0,2*math.pi,17)],.018,s))
    return o
def add(n,o):m=join(o,n);m.name=n;L.append(m);print(n,len(m.polygons),flush=True)
for PHI in range(6):
    for i,(c,p,h) in enumerate((('crim','navy','pap'),('navy','crim','pap'),('crim','crim','osel'),('teal','crim','pap'))):add(f'co{i}_{PHI}',foot(c,p,h,'musk','march'))
    add(f'pe_{PHI}',foot('linen','cloth','straw','scy','march',belt='crim',shirt=True));add(f'pk_{PHI}',foot('pblue','trg','helm','pike','march',belt='white'));add(f'pm_{PHI}',foot('pblue','white','wide','musk','march',belt='white'))
    for h in('hb','hd','hg'):add(f'hus{h}_{PHI}',rider('hus',h));add(f'tat{h}_{PHI}',rider('tat',h));add(f'coz{h}_{PHI}',rider('coz',h))
PHI=0
for i,(c,p,h) in enumerate((('crim','navy','pap'),('navy','crim','pap'),('crim','crim','osel'),('teal','crim','pap'))):
    for q in('aim','charge'):add(f'co{i}{q}',foot(c,p,h,'musk',q))
add('fco',flagm(['crim'],cross='gold'));add('fpl',flagm(['ribbon','white','ribbon']));add('fta',flagm(['teal','ochre','teal']));add('wag',wagon());add('can',cannon());add('mace',mace())
D.libraries.write(__import__('os').environ['VIDEO_ROOT']+'/f1/mod.blend',set(L),fake_user=True)
