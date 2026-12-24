from base import *
# E Європа · T збір армій · R дороги 15–16 · Q дороги 17–18
name=dict(E='eur',T='bel',R='road',Q='road')[K];tex=dict(E='t_eur.png',T='t_bel0.png',R='t_road1.png',Q='t_road2.png')[K];J=json.load(open(M2+f't_{name}.json'));WD=40.;HT=WD*J['H']/J['W'];lo0,lo1,la0,la1=J['b'];mer=lambda la:math.log(math.tan(math.pi/4+math.radians(la)/2))
L=lambda lo,la:np.array(((lo-lo0)/(lo1-lo0)*WD-WD/2,(mer(la)-mer(la0))/(mer(la1)-mer(la0))*HT-HT/2))
import scipy.ndimage as nd
a=np.maximum(np.load(M2+f'geo/{name}.npy'),0);a=nd.gaussian_filter(a,dict(E=2.,T=2.5)[K] if K in 'ET' else 5);a=(a-(0 if K=='E' else np.percentile(a,3)))*(dict(E=.00042,T=.0030)[K] if K in 'ET' else .0052);a=np.maximum(a,0);Hf=sampler(a,WD,HT)
sky(0,0,0,.55,'#c9d6e6');sun((.80,.42,.6),4.0,(1,.92,.78),.03);terrain(tex,WD,HT,Hf,520);box('und',(0,0,-3),(400,400,.2),mat('und','#1c2a33',.9))
BK=dict(fr=mat('kfr','#2a56b8',.35,coat=.5),en=mat('ken','#b3261e',.35,coat=.5),pr=mat('kpr','#262b38',.35,coat=.5),at=mat('kat','#e8e1cf',.4,coat=.4),ru=mat('kru','#2b6b3a',.35,coat=.4));BT=dict(fr=mat('tfr','#dfe8ff',.5),en=mat('ten','#ffe3da',.5),pr=mat('tpr','#e6e6ea',.5),at=mat('tat','#b03a2e',.5),ru=mat('tru','#f2ecd2',.5))
def block(side,p,rz,s,up=.05):
    z=float(Hf(*p));h=s*.36;box('bk',(p[0],p[1],z+h/2+up),(s,s*.62,h),BK[side],bev=s*.07,rot=(0,0,rz));box('bl',(p[0],p[1],z+h+up),(s*.80,s*.44,s*.03),BT[side],bev=.005,rot=(0,0,rz))
def group(side,pos,nx,ny,s,men=0,num='',nm='',rz=0):
    x,y=L(*pos);c,q=math.cos(rz),math.sin(rz)
    for i in range(nx):
        for j in range(ny):u=(i-(nx-1)/2)*s*1.12;v=(j-(ny-1)/2)*s*.76;block(side,(x+c*u-q*v,y+q*u+c*v),rz,s,.62 if K=='E' else .16)
    if men:pill((x,y+ny*s*.42,float(Hf(x,y))+s*.9+(.5 if K=='E' else 0)),side,men,num,nm)
def dense(P,lin):
    """маршрут точно по дорозі: лише трохи згладжені кути"""
    P=[np.array(p,float) for p in P]
    if not lin:return P
    o=[P[0]]
    for a,b in zip(P,P[1:]):
        k=max(2,int(np.hypot(*(b-a))/1.1));o+=[a+(b-a)*t for t in np.linspace(0,1,k+1)[1:]]
    return o
def march(side,path,n,s,wd,men=0,num='',nm='',start=.02,gap=1.12,at=.5,wide=1,sw=True,fade=.30,dx=(0,0),lin=True,lead=None,**k):
    """колона по дорозі + стрілка напряму"""
    P=[L(*p)+np.array(dx) for p in path];D_=dense(P,lin)
    if sw:sweep(D_,wd,side,Hf,.07,fade=fade,**k)
    q,LL=smooth(D_,500);r=[]
    for i in range(n):
        j=int(min(.985,(start*LL+(i//wide)*s*gap)/LL)*499);e=q[min(499,j+4)]-q[max(0,j-4)];a_=math.atan2(e[1],e[0]);o=((i%wide)-(wide-1)/2)*s*.72;p=q[j]+np.array((-math.sin(a_),math.cos(a_)))*o;block(side,p,a_,s,.13);r.append(p)
    if men:p=r[int(at*(len(r)-1))];pill((p[0],p[1],float(Hf(*p))+s*1.5),side,men,num,nm)
def boom(p,s=.5):
    x,y=L(*p);z=float(Hf(x,y))+.2;fl=mat('fl','#ffb84a',.5,emit=12)
    for a in range(9):q=a*.698;tube('st',[(x+.12*s*math.cos(q),y+.12*s*math.sin(q),z),(x+s*math.cos(q),y+s*math.sin(q),z+.05)],.09*s,fl,radii=[1.3,.15])
if K=='E':
    cx,cy=L(5.75,48.55);camera((cx,cy-20.5,34),(cx,cy-.6,0),43)
if K=='T':
    cx,cy=L(4.44,50.20);camera((cx,cy-14.5,31),(cx,cy+1.9,0),30.5)
if K=='R':
    cx,cy=L(4.525,50.475);camera((cx,cy-15.5,32),(cx,cy+2.2,0),32)
if K=='Q':
    cx,cy=L(4.535,50.606);camera((cx,cy-14,30),(cx,cy+.9,0),45)

c=S.camera;c.data.lens/=1.30
S.render.resolution_x=1404;S.render.resolution_y=2496;S.cycles.samples=SM
C.view_layer.update();dg=C.evaluated_depsgraph_get();P=c.calc_matrix_camera(dg,x=1080,y=1920);M=np.array(P@c.matrix_world.inverted())
np.savez(M2+f'../m3/cam{K}.npz',M=M,H=a,WD=WD,HT=HT,b=J['b'],cam=np.array(c.location))
S.render.filepath=M2+f'../m3/plate{K}.png';bpy.ops.render.render(write_still=True);print('total',K,round(time.time()-T0,1))
