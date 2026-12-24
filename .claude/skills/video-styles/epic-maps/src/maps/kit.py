import sys;sys.path.insert(0,'../b3')
from lib import *
import numpy as np,os
HERE=__import__('os').environ['VIDEO_ROOT']+'/mix/'
reset();S=C.scene
def setup(w,h,smp,threads=2):
    S.render.engine='CYCLES';S.cycles.samples=smp;S.cycles.use_denoising=True;S.render.resolution_x=w;S.render.resolution_y=h;S.render.threads_mode='FIXED';S.render.threads=threads
    S.cycles.transparent_max_bounces=40;S.cycles.max_bounces=5;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
MT=None
def mats():
    global MT
    M=lambda n,c,r=.6,**k:mat(n,c,r,**k)
    MT=dict(skin=M('skin','#e0a585',.5,sss=.12),white=M('white','#efe9dc',.7),blue=M('blue','#20376e',.75),red=M('red','#a8201c',.75),dkred=M('dkred','#8f1b1b',.7),gold=M('gold','#e0a53a',.28,metal=.85),black=M('black','#15141a',.5),felt=M('felt','#17161b',.8),boot=M('boot','#1c1713',.35),hair=M('hair','#2e1c13',.55),grey=M('grey','#8d8a88',.55),eye=M('eye','#f6f3ee',.12,coat=1),iris=M('iris','#3d6c93',.2,coat=1),pup=M('pup','#050505',.1,coat=1),lip=M('lip','#b86a58',.5),wood=M('wood','#5a3218',.5),steel=M('steel','#b8bcc2',.25,metal=.9),trg=M('trg','#7d7f86',.8),green=M('green','#24523a',.7),brown=M('brown','#6b4a2e',.8),ribbon=M('ribbon','#b52a26',.5),dark=M('dark','#3a1f18',.6))
    return MT
def join(objs,name='J',loc=(0,0,0)):
    """усе в одну сітку"""
    C.view_layer.update();dg=C.evaluated_depsgraph_get();v=[];f=[];mi=[];ms=[];sm=[]
    for o in objs:
        e=o.evaluated_get(dg);me=e.to_mesh();n=len(v);mw=o.matrix_world;v+=[tuple(mw@x.co) for x in me.vertices];loc_m=[]
        for m in (list(me.materials) or [None]):
            m=D.materials[m.name] if m else None
            if m not in ms:ms.append(m)
            loc_m.append(ms.index(m))
        for p in me.polygons:f.append(tuple(i+n for i in p.vertices));mi.append(loc_m[min(p.material_index,len(loc_m)-1)] if loc_m else 0);sm.append(p.use_smooth)
        e.to_mesh_clear()
    me=D.meshes.new(name);me.from_pydata(v,[],f)
    for m in ms:me.materials.append(m)
    me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',sm);me.update()
    for o in objs:D.objects.remove(o)
    return me
def inst(me,loc,rz=0,s=1,rx=0,ry=0):
    o=link(D.objects.new('i',me));o.location=loc;o.rotation_euler=(rx,ry,rz);o.scale=(s,s,s);return o
def strip(body,pts,w,m,off=.02,th=.03,n=40,dirv=(0,1,0)):
    """стрічка, що лягає на тіло: точки (x,z), ширина"""
    C.view_layer.update();dv=Vector(dirv);P=np.array(pts,float);t=np.linspace(0,len(P)-1,n);xs=np.interp(t,range(len(P)),P[:,0]);zs=np.interp(t,range(len(P)),P[:,1]);W=np.interp(t,range(len(P)),w if hasattr(w,'__len__') else [w]*len(P))
    dx=np.gradient(xs);dz=np.gradient(zs);L=np.hypot(dx,dz)+1e-9;nx=-dz/L;nz=dx/L;K=9;v=[];f=[];last=-1
    for i in range(n):
        for j in range(K):
            a=(j/(K-1)-.5)*W[i];x=xs[i]+nx[i]*a;z=zs[i]+nz[i]*a;ok,h,_,_=body.ray_cast(Vector((x,-6,z)),dv);y=h.y if ok else last;last=y;v.append((x,y-off,z))
    for i in range(n-1):
        for j in range(K-1):a=i*K+j;f.append((a,a+K,a+K+1,a+1))
    o=obj('st',v,f,m);q=o.modifiers.new('s','SOLIDIFY');q.thickness=th;q.offset=0;b=o.modifiers.new('sm','SMOOTH');b.iterations=6;return o
def surf(body,x,z,off=0):
    ok,h,_,_=body.ray_cast(Vector((x,-6,z)),Vector((0,1,0)));return h.y-off if ok else -1
def hero(who='nap',hand=True,look=(0,0),smirk=1):
    """погруддя-мультгерой: голова ~2 од., обличчям до -Y; низ на z≈-3.4"""
    T=MT;o=[];nap=who=='nap';A=o.append
    longf=0 if nap else -.10;nz=1.0 if nap else 1.25
    H=[((0,.08,.18),(.80,.86,.84)),((0,-.10,-.42+longf),(.60 if nap else .50,.60,.52)),((0,-.50,-.80+longf*1.5),(.20,.15,.13)),((-.36,-.42,-.28),(.30 if nap else .24,.27,.25)),((.36,-.42,-.28),(.30 if nap else .24,.27,.25)),((-.29,-.62,.27),(.27,.13,.09)),((.29,-.62,.27),(.27,.13,.09)),((0,-.76,.05),(.085,.13*nz,.26)),((0,-.88-.05*(nz-1),-.17),(.115,.17*nz,.115)),((-.10,-.80,-.20),(.075,.10,.07)),((.10,-.80,-.20),(.075,.10,.07)),((0,-.66,-.50+longf),(.24,.14,.14)),((0,.1,-1.0),(.40,.40,.55)),((-.80,.10,-.05),(.09,.17,.23)),((.80,.10,-.05),(.09,.17,.23))]
    hd=fuse('hd',H,.035,9,None,(T['skin'],));A(hd)
    ey=-.60
    for s in(-1,1):
        cx=s*.285;A(ball('e',(cx,ey,.06),(.19,.18,.18),T['eye']));lx,lz=look;ix=cx+lx*.09;iz=.055+lz*.06
        A(ball('i',(ix,ey-.128,iz),(.105,.065,.105),T['iris']));A(ball('p',(ix,ey-.162,iz),(.056,.04,.056),T['pup']));A(ball('g',(ix-.035,ey-.200,iz+.04),.019,T['white']))
        # повіки: частина кулі
        for lo,hi,dz in((.0,.27,1),(.86,1,0)):
            v=[];f=[];n=28;R=(.212,.202,.200)
            for i in range(9):
                th=math.pi*(lo+(hi-lo)*i/8)
                for j in range(n):b=2*math.pi*j/n;v.append((R[0]*math.sin(th)*math.cos(b),R[1]*math.sin(th)*math.sin(b),R[2]*math.cos(th)))
            for i in range(8):
                for j in range(n):f.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
            l=obj('lid',v,f,T['skin']);l.location=(cx,ey,.06);l.rotation_euler=(.12 if dz else -.05,s*(-.10 if dz else 0),0);l.modifiers.new('s','SOLIDIFY').thickness=.02;A(l)
        A(tube('br',[(s*.10,-.83,.285),(s*.28,-.83,.385),(s*.52,-.68,.33)],.045,T['hair' if nap else 'grey'],radii=[1.0,1.15,.4]))
    zz=-.50+longf;q=.035*smirk
    A(tube('mo',[(-.21,-.72,zz-.005),(-.1,-.795,zz-.02),(0,-.812,zz-.012),(.1,-.795,zz-.015),(.22,-.71,zz+.02+q)],.013,T['dark'],radii=[.4,1,1,1,.4]))
    A(ball('ll',(0,-.775,zz-.055),(.115,.045,.036),T['lip']));A(tube('ul',[(-.15,-.755,zz+.012),(-.05,-.805,zz+.028),(0,-.81,zz+.018),(.05,-.805,zz+.028),(.16,-.75,zz+.022+q*.4)],.024,T['lip'],radii=[.3,1,.9,1,.3]))
    hm=T['hair' if nap else 'grey'];R=random.Random(4);hb=[((0,.22,.28),(.83,.80,.78))]
    for s in(-1,1):hb+=[((s*.74,-.10,.12),(.12,.26,.30)),((s*.74,-.24,-.10),(.07,.12,.24 if nap else .32))]
    A(fuse('hr',hb,.035,4,None,(hm,)))
    if nap:
        for a in range(5):A(tube('fl',[(.05+.05*a,-.66,.62),(.0+.045*a,-.86,.50),(-.08+.06*a,-.84,.37-.02*a)],.05,hm,radii=[1.1,1,.15]))
    else:
        for a in range(7):A(tube('fl',[(-.36+.12*a,-.60,.66),(-.33+.11*a,-.84,.55),(-.40+.13*a,-.86,.44)],.06,hm,radii=[1.1,1,.2]))
    # капелюх
    side=nap;n=64;v=[];f=[]
    for sg in(-1,1):
        b0=len(v)
        for i in range(n+1):
            x=-1+2*i/n;ax=abs(x);top=.98*max(0,1-ax**2.3)**.62+.06;bot=-.02-.20*ax**2.2
            for j in range(13):
                y=j/12;z=bot+(top-bot)*y;bul=(.74*math.cos(y*math.pi/2)**.75*(1-ax**2.6)**.55 if ax<1 else 0)+(.045 if side else .012);bul+=.05*math.sin(y*math.pi)
                p=(x*1.42,sg*bul,z);v.append(p if side else(p[1],p[0]*.98,p[2]))
        for i in range(n):
            for j in range(12):a=b0+i*13+j;f.append((a,a+1,a+14,a+13))
    h=obj('hat',v,f,T['felt']);h.location=(0,.03 if side else .10,.50 if side else .60);h.rotation_euler=(.10 if side else -.10,0,0);h.modifiers.new('s','SOLIDIFY').thickness=.05;A(h)
    if nap:
        C.view_layer.update();
        for r,m,dy in((.145,'blue',0),(.10,'white',.022),(.055,'ribbon',.044)):A(ball('ck',(.52,-.63-dy,.98),(r,.035,r),T[m]))
        A(tube('lp',[(.52,-.66,.98),(.50,-.80,.72),(.48,-.80,.56)],.024,T['gold']))
    else:
        for r,m,dy in((.14,'black',0),(.06,'gold',.02)):A(ball('ck',(-.66-dy,-.20,1.0),(.04,r,r),T[m]))
    # тіло
    cm=T['blue' if nap else 'red'];bd=fuse('bd',[((0,.10,-2.15),(.98,.66,1.05)),((-.72,.10,-1.62),(.46,.44,.36)),((.72,.10,-1.62),(.46,.44,.36)),((0,.12,-1.30),(.58,.48,.30)),((0,-.08,-2.85),(1.02,.80,.95))],.05,12,None,(cm,));A(bd)
    A(lathe('co',[(.50,-1.48),(.545,-1.12),(.53,-.90),(.50,-.88),(.46,-.92),(.44,-1.4)],T['blue' if nap else 'dkred']));[A(tube('cb',[(.53*math.cos(a),.53*math.sin(a),-.895) for a in np.linspace(-math.pi/2-1.35,-math.pi/2+1.35,14)],.022,T['gold']))]
    A(fuse('cr',[((0,-.44,-1.02),(.25,.16,.16)),((0,-.52,-1.22),(.14,.10,.14))],.03,4,None,(T['white'],)))
    if nap:
        A(strip(bd,[(0,-1.34),(0,-3.6)],[.44,1.25],T['white'],.03,.05,60))
        for s in(-1,1):
            A(strip(bd,[(s*.30,-1.33),(s*.52,-1.75),(s*.60,-2.25),(s*.66,-3.5)],[.30,.44,.36,.10],T['white'],.07,.05,50))
            for k in range(5):
                x=s*(.60+.02*k);z=-1.66-.22*k;A(ball('bt',(x,surf(bd,x,z,.12),z),.045,T['gold']))
        for k in range(6):z=-1.62-.27*k;A(ball('bt',(0,surf(bd,0,z,.07),z),.036,T['gold']))
        x,z=-.50,-1.98
        A(strip(bd,[(x+1.02,-1.70),(x+1.02,-1.94)],.13,T['ribbon'],.12,.03,8));y=surf(bd,.52,-2.05,.16)
        for a in range(5):A(ball('md',(.52+.07*math.cos(a*1.2566+1.57),y,-2.05+.07*math.sin(a*1.2566+1.57)),(.045,.02,.045),T['white']))
        A(ball('mc',(.52,y-.012,-2.05),(.04,.02,.04),T['gold']))
    else:
        A(strip(bd,[(.62,-1.42),(.15,-2.0),(-.55,-2.75),(-.9,-3.2)],[.34]*4,T['ribbon'] if 0 else T['blue'],.05,.05,60))
        for k in range(6):
            for s in(-1,1):z=-1.55-.27*k;x=s*(.26+.02*k);A(ball('bt',(x,surf(bd,x,z,.05),z),.042,T['gold']))
        y=surf(bd,.50,-2.15,.08)
        for a in range(8):A(ball('sr',(.50+.09*math.cos(a*.785),y,-2.15+.09*math.sin(a*.785)),(.085,.025,.028),T['steel'],rot=(0,-a*.785,0)))
        A(ball('sc',(.50,y-.03,-2.15),(.05,.025,.05),T['ribbon']))
    for s in(-1,1):
        e=lathe('ep',[(.001,.10),(.26,.085),(.36,.02),(.36,-.04),(.30,-.06)],T['gold']);e.location=(s*.88,.08,-1.36);e.rotation_euler=(0,s*.22,0);A(e)
        A(tube('es',[(s*.42,.02,-1.12),(s*.72,.06,-1.24)],.085,T['gold']))
        for i in range(30):
            a=i/30*2*math.pi;x=s*.90+.34*math.cos(a);y=.08+.34*math.sin(a);A(tube('fr',[(x,y,-1.42),(x+.02*math.cos(a),y+.02*math.sin(a),-1.74)],.028,T['gold']))
        if hand and s==-1:path=[(-.98,.12,-1.7),(-1.18,.05,-2.2),(-1.10,-.25,-2.72),(-.62,-.82,-2.62),(-.30,-.95,-2.52)]
        else:path=[(s*.98,.12,-1.7),(s*1.20,.14,-2.3),(s*1.22,-.02,-3.0),(s*1.12,-.25,-3.6)]
        P=np.array(path);t=np.linspace(0,len(P)-1,26);bl=[]
        for u in t:p=[float(np.interp(u,range(len(P)),P[:,k])) for k in range(3)];r=.30-.018*u;bl.append((tuple(p),(r,r,r)))
        A(fuse('ar',bl,.05,8,None,(cm,)))
        if hand and s==-1:
            cu=tube('cu',[(-.56,-.86,-2.60),(-.32,-.97,-2.53)],.295,T['ribbon' if nap else 'white']);A(cu);A(fuse('hn',[((-.18,-1.00,-2.50),(.20,.15,.17)),((-.02,-.98,-2.46),(.16,.10,.13))],.03,5,None,(T['skin'],)))
    return join(o,who)
def soldier(side='fr',pose='march',R=None):
    """іграшковий піхотинець, зріст ~2.1"""
    T=MT;o=[];A=o.append;cm=T['blue' if side=='fr' else 'red'];tr=T['white' if side=='fr' else 'trg'];b=lambda c,r,m,rot=None:A(ball('b',c,r,m,rot=rot,seg=18))
    def limb(p,r0,r1,m,k=6):
        for i in range(len(p)-1):
            a=Vector(p[i]);c=Vector(p[i+1]);d=c-a;v=[];f=[];q=d.to_track_quat('Z','Y');n=10
            for j,(t,r) in enumerate(((0,r0),(1,r1))):
                for g in range(n):v.append(tuple(a+d*t+q@Vector((r*math.cos(2*math.pi*g/n),r*math.sin(2*math.pi*g/n),0))))
            f=[(g,(g+1)%n,n+(g+1)%n,n+g) for g in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))];A(obj('l',v,f,m));b(tuple(c),r1,m)
    st=.24 if pose=='march' else .08
    for s in(-1,1):
        fy=-s*st;limb([(s*.13,0,.86),(s*.14,fy*.55-.03,.46),(s*.14,fy,.14)],.135,.10,tr);limb([(s*.14,fy*.9,.30),(s*.14,fy,.08)],.115,.105,T['boot']);b((s*.14,fy-.09,.06),(.10,.18,.065),T['boot'])
    b((0,0,1.12),(.27,.20,.36),cm);b((0,.02,1.36),(.30,.19,.16),cm);b((0,.10,.88),(.25,.17,.20),cm)
    if side=='fr':b((0,-.045,1.20),(.16,.17,.27),T['white'])
    for s in(-1,1):A(tube('x',[(s*.23,-.10,1.44),(0,-.225,1.18),(-s*.22,-.12,.92)],.028,T['white']))
    A(box('pk',(0,.30,1.24),(.40,.20,.38),T['brown'],bev=.03));A(tube('rl',[(-.24,.30,1.48),(.24,.30,1.48)],.075,T['trg' if side=='fr' else 'white']))
    for s in(-1,1):b((s*.30,0,1.45),(.13,.13,.055),T['ribbon' if side=='fr' else 'white'])
    b((0,-.01,1.70),(.205,.205,.225),T['skin']);b((0,-.215,1.67),(.036,.05,.045),T['skin']);A(lathe('ck',[(.13,1.44),(.14,1.56)],T['blue' if side=='fr' else 'dkred'],seg=14))
    for s in(-1,1):b((s*.075,-.185,1.73),(.026,.02,.032),T['pup']);A(tube('bw',[(s*.03,-.208,1.785),(s*.12,-.18,1.80)],.013,T['hair']));A(tube('ms',[(0,-.225,1.625),(s*.07,-.205,1.61),(s*.13,-.165,1.64)],.022,T['hair'],radii=[1,1,.3]))
    b((0,.05,1.74),(.212,.19,.20),T['hair'])
    A(lathe('sh',[(.215,1.82),(.225,1.86),(.21,1.95),(.235,2.16),(.24,2.20),(.001,2.19)],T['felt'],seg=20));A(lathe('sb',[(.228,1.83),(.234,1.87),(.222,1.89)],T['white' if side=='fr' else 'black'],seg=20));A(lathe('st',[(.238,2.13),(.246,2.20),(.236,2.205)],T['white'],seg=20))
    b((0,-.20,1.83),(.17,.10,.018),T['black']);b((0,-.222,2.02),(.065,.02,.075),T['gold']);b((0,-.20,2.27),(.045,.045,.11),T['ribbon'if side=='fr' else 'white'])
    def gun(a,d):
        a=Vector(a);d=Vector(d).normalized();L=lambda t:tuple(a+d*t);A(tube('gw',[L(0),L(.35),L(1.15)],.036,T['wood'],radii=[1.7,1.1,.8]));A(tube('gb',[L(.35),L(1.42)],.017,T['steel']));A(tube('by',[L(1.42),L(1.86)],.012,T['steel'],radii=[1.2,.2]))
    if pose=='aim':
        gun((.16,-.02,1.50),(0,-1,.02));limb([(.31,0,1.40),(.42,-.18,1.22),(.18,-.38,1.44)],.095,.07,cm);limb([(-.31,0,1.40),(-.22,-.42,1.26),(.12,-.72,1.44)],.095,.07,cm);b((.17,-.40,1.46),.07,T['skin']);b((.14,-.76,1.46),.07,T['skin'])
    elif pose=='charge':
        gun((.30,.22,.98),(-.12,-1,.16));limb([(.31,0,1.40),(.44,.14,1.14),(.30,.02,.98)],.095,.07,cm);limb([(-.31,0,1.40),(-.30,-.30,1.16),(.18,-.55,1.10)],.095,.07,cm);b((.29,0,.98),.07,T['skin']);b((.2,-.6,1.10),.07,T['skin'])
    else:
        gun((.30,-.16,.82),(.02,.16,1));limb([(.31,0,1.40),(.42,.02,1.12),(.32,-.20,.96)],.095,.07,cm);limb([(-.31,0,1.40),(-.38,.02,1.10),(-.36,-.10,.86)],.095,.07,cm);b((.31,-.22,.94),.07,T['skin']);b((-.36,-.12,.80),.07,T['skin'])
    return join(o,'so'+side+pose)
def flag(side,h=3.4):
    T=MT;o=[tube('po',[(0,0,0),(0,0,h)],.035,T['wood']),ball('kn',(0,0,h+.05),.08,T['gold'],seg=14)];n=24;cols=[D.materials.get(x) or mat(x,c,.8) for x,c in((('fb','#21479c'),('fw','#f0ead8'),('fr','#bb2320')) if side=='fr' else(('gb','#8f1b1b'),('gy','#e3b54a'),('gb','#8f1b1b')))]
    for k in range(3):
        v=[];f=[]
        for i in range(9):
            u=(k+i/8)/3 
            for j in range(7):v.append((u*1.7,.14*math.sin(u*6)*u**.5,h-.08-1.1*j/6-.10*u))
        for i in range(8):
            for j in range(6):a=i*7+j;f.append((a,a+7,a+8,a+1))
        o.append(obj('fl',v,f,cols[k]))
    me=join(o,'flag'+side)
    if side=='en':
        uv=me.uv_layers.new();m=mat('jack','#ffffff',.8);t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=D.images.load(HERE+'jack.png');b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0];t.links.new(i.outputs[0],b.inputs['Base Color'])
        for l in me.loops:c=me.vertices[l.vertex_index].co;u=c.x/1.7;uv.data[l.index].uv=(min(.999,max(.001,u)),min(.999,max(.001,1-(h-.08-c.z-.10*u)/1.1)))
        for k,q in enumerate(me.materials):
            if q.name.startswith(('gb','gy')):me.materials[k]=m
    return me
def smoke_mats(n=4,col=(1,.96,.9),st=1.0):
    out=[]
    for k in range(n):
        r=np.random.default_rng(k+7);s=256;z=np.zeros((s,s));import itertools
        for o in range(2,7):
            g=r.random((2**o+2,2**o+2));t=np.linspace(0,2**o,s);i=t.astype(int);u=t-i;u=u*u*(3-2*u);a=g[i][:,i]*(1-u)+g[i][:,i+1]*u;b=g[i+1][:,i]*(1-u)+g[i+1][:,i+1]*u;z+=(a*(1-u[:,None])+b*u[:,None])*.55**(o-2)
        z=(z-z.min())/(z.max()-z.min());y,x=np.mgrid[-1:1:s*1j,-1:1:s*1j];d=np.hypot(x,y);al=np.clip((1-d)*1.5-(1-z)*.75,0,1)**1.1;sh=np.clip(.62+.30*y+.35*(z-.5),0,1)
        im=D.images.new(f'sm{k}',s,s,alpha=True,float_buffer=True);px=np.stack([sh*col[0],sh*col[1],sh*col[2],al],-1).astype('f');im.pixels.foreach_set(px.ravel())
        m=D.materials.new(f'smk{k}');m.use_nodes=True;t=m.node_tree;t.nodes.clear();i=t.nodes.new('ShaderNodeTexImage');i.image=im;e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=st;tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');ou=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(i.outputs[1],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ou.inputs[0]);me=D.meshes.new('q');me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);uv=me.uv_layers.new();[setattr(uv.data[q],'uv',c) for q,c in enumerate(((0,0),(1,0),(1,1),(0,1)))];me.materials.append(m);out.append(me)
    return out
def puff(ms,cam,p,s,R):
    o=link(D.objects.new('pf',R.choice(ms)));o.location=p;q=(Vector(cam)-Vector(p)).to_track_quat('Z','Y');o.rotation_euler=(q@Euler((0,0,R.uniform(-.5,.5))).to_quaternion()).to_euler();o.scale=(s*R.uniform(1,1.5),s,s);o.visible_shadow=False;o.visible_diffuse=False;return o
def camera(l,t,lens,dof=None,f=2.8):
    c=link(D.objects.new('c',D.cameras.new('c')));S.camera=c;c.location=l;c.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.sensor_fit='VERTICAL';c.data.sensor_height=36;c.data.clip_end=2000
    if dof:c.data.dof.use_dof=True;c.data.dof.focus_distance=dof;c.data.dof.aperture_fstop=f
    return c
def sun(rot,p,col,ang=.03):a=D.lights.new('s','SUN');a.energy=p;a.color=col;a.angle=ang;o=link(D.objects.new('s',a));o.rotation_euler=rot
def area(l,tg,sz,p,col=(1,1,1)):a=D.lights.new('a','AREA');a.size=sz;a.energy=p;a.color=col;o=link(D.objects.new('a',a));o.location=l;o.rotation_euler=(Vector(tg)-Vector(l)).to_track_quat('-Z','Y').to_euler()
def sky(hor,mid,top,st=1,flat=None):
    w=D.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;b=[n for n in t.nodes if n.type=='BACKGROUND'][0];b.inputs[1].default_value=st
    if flat:b.inputs[0].default_value=srgb(flat);return
    tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=0;e[0].color=srgb(hor);e[1].position=.55;e[1].color=srgb(top);q=e.new(.16);q.color=srgb(mid);t.links.new(tc.outputs['Generated'],sp.inputs[0]);t.links.new(sp.outputs[2],r.inputs[0]);t.links.new(r.outputs[0],b.inputs[0])
def ground(sz,n,fn,m):
    v=[(x,y,fn(x,y)) for x in np.linspace(sz[0],sz[1],n) for y in np.linspace(sz[2],sz[3],n)];v=[tuple(map(float,p)) for p in v];return obj('gr',v,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)],m)
def out(n):S.render.filepath=HERE+n;bpy.ops.render.render(write_still=True);print('OK',n)
def load(*fs):
    r={}
    for f in fs:
        with D.libraries.load(HERE+f+'.blend') as (a,b):b.meshes=list(a.meshes)
        for m in b.meshes:r[m.name.split('.')[0]]=m
    return r
