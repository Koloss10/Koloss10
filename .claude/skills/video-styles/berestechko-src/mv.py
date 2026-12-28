"""рушій анімації для обох фільмів: exec у сценах. args: K F samples threads frames(список або a-b) [n]"""
import sys,os
FILM,K,F,SM,TH=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);FR=sys.argv[6];SP=__import__('os').environ['VIDEO_ROOT']+'/';sys.path.insert(0,SP+'m2');HERE_=SP+FILM+'/'
if K=='B':
    _a=sys.argv;sys.argv=['x',K,str(F),str(SM),str(TH)];import base;from base import *;sys.argv=_a
else:
    sys.path.insert(0,SP+'mix');os.chdir(SP+'mix');from kit import *
import json,time
from mathutils import Matrix,Quaternion
from bpy_extras.object_utils import world_to_camera_view as W2C
R=random.Random(3);N_=math.pi
with D.libraries.load(HERE_+'mod.blend') as(x_,y_):y_.meshes=list(x_.meshes)
A={m.name.split('.')[0]:m for m in y_.meshes}
setup(int(1080*F),int(1920*F),SM,TH);S.render.use_persistent_data=True;MT=mats();inst0=inst
def J(v):return R.uniform(-v,v)
flat=lambda x,y:0.
MV=[];G=flat;ST=dict(v=(0,0),g='walk',stop=None,fall=0,jit=.06)
def state(**k):ST.update(dict(v=(0,0),g='walk',stop=None,fall=0,jit=.06));ST.update(k)
def inst(m,loc,rz=0,s=1,**k):
    """рядок = жива фігура (6 фаз кроку), сітка = нерухома річ"""
    if not isinstance(m,str):return inst0(m,loc,rz,s,**k)
    o=inst0(A[m+'_0'] if m+'_0' in A else A[m],loc,rz,s);q=1+J(ST['jit']);MV.append(dict(o=o,m=m,p=tuple(loc),rz=rz,s=s,v=(ST['v'][0]*q,ST['v'][1]*q),g=ST['g'],ph=R.random()*(6 if ST['g']!='walk' else 1.2),stop=ST['stop'] and ST['stop']+J(.35),ft=(R.uniform(*ST['fall'][1]) if ST['fall'] and R.random()<ST['fall'][0] else None),sg=R.choice((-1,1)),z0=loc[2]-G(loc[0],loc[1])));return o
def blk(x,y,nx,ny,fn,rz=0,s=1.,gx=.9,gy=1.2,j=.06):
    c,q=math.cos(rz),math.sin(rz)
    for a in range(nx):
        for b in range(ny):u,v=((a-(nx-1)/2)*gx+J(j))*s,((b-(ny-1)/2)*gy+J(j))*s;px,py=x+c*u-q*v,y+q*u+c*v;inst(fn(b),(px,py,G(px,py)),rz+J(.05),s*R.uniform(.95,1.05))
RATE=dict(walk=5.4,gal=11.5,slow=6.5,stand=0,aim=0)
def pose(t):
    for m in MV:
        o=m['o'];T=t
        if m['stop']:T=min(t,m['stop'])
        if m['ft'] is not None:T=min(T,m['ft'])
        x=m['p'][0]+m['v'][0]*T;y=m['p'][1]+m['v'][1]*T;g=m['g'];s=m['s'];z=G(x,y)+m['z0'];rx=ry=0
        k=m['ph']+RATE[g]*T
        if m['m']+'_0' in A:o.data=A[f"{m['m']}_{int(k)%6}"]
        if g in('gal','slow'):a=k*2*N_/6;z+=s*(.10 if g=='gal' else .04)*(1+math.sin(a));rx=.055*math.sin(a+.8)*(1 if g=='gal' else .4)
        elif g=='walk':z+=.03*s*abs(math.sin(k*N_/3));ry=.03*math.sin(k*N_/3)
        else:ry=.02*math.sin(t*2+m['ph']);rx=.05*max(0,1-abs((t*.55+m['ph']*.31)%1.6-.4)*9)
        if m['ft'] is not None and t>m['ft']:q=min(1,(t-m['ft'])/.45);ry=m['sg']*1.45*q*q;z+=.12*s*q
        o.location=(x,y,z);o.rotation_euler=(Quaternion((0,0,1),m['rz'])@Euler((rx,ry,0)).to_quaternion()).to_euler()
ANI=[]  # додаткові функції часу
def cams(L,lens):
    """L: (t,камера,ціль)"""
    c=camera(L[0][1],L[0][2],lens)
    def f(t):
        for (a,p,q),(b,r,u) in zip(L,L[1:]):
            if t<=b or b==L[-1][0]:k=min(1,max(0,(t-a)/(b-a)));k=k*k*(3-2*k)*.6+k*.4;l=Vector(p).lerp(Vector(r),k);w=Vector(q).lerp(Vector(u),k);break
        c.location=l;c.rotation_euler=(w-l).to_track_quat('-Z','Y').to_euler()
    ANI.append(f)
PR={}
def tag(k,p):PR[k]=tuple(map(float,p))
def run():
    d=HERE_+'fr'+K+('' if '-' in FR else 'p');os.makedirs(d,exist_ok=True);a,b,st=(list(map(int,FR.split('-')))+[1])[:3] if '-' in FR else (0,0,1);L=range(a,b,st) if '-' in FR else [int(q) for q in FR.split(',')];T0=time.time()
    for i in L:
        fn=f'{d}/{i:04d}.png'
        if '-' in FR and os.path.exists(fn):continue
        t=i/12;pose(t);[f(t) for f in ANI];C.view_layer.update();M=S.camera.calc_matrix_camera(C.evaluated_depsgraph_get(),x=S.render.resolution_x,y=S.render.resolution_y)@S.camera.matrix_world.inverted();json.dump(dict(M=[list(r) for r in M],tag={k:[*(lambda c:(c.x,1-c.y))(W2C(S,S.camera,Vector(v)))] for k,v in PR.items()}),open(fn[:-3]+'json','w'));S.render.filepath=fn;bpy.ops.render.render(write_still=True);print('@',K,i,round(time.time()-T0,1),flush=True)
def trees(n=5,c=('#2c4420','#38532a','#243a1c')):
    LF=[mat('lf%d'%i,q,.95) for i,q in enumerate(c)];return [join([tube('t',[(0,0,0),(0,0,.6)],.06,MT['wood'])]+[ball('l',(J(.2),J(.2),.6+R.uniform(0,.7)),R.uniform(.22,.36),LF[(k+i)%3],seg=8) for i in range(6)],f'tr{k}') for k in range(n)]
