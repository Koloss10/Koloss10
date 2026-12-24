import sys,os;sys.path.insert(0,os.environ['VIDEO_ROOT']+'/mix');os.chdir(os.environ['VIDEO_ROOT']+'/mix')
from kit import *
import json,time
from bpy_extras.object_utils import world_to_camera_view as W2C
M2=os.environ['VIDEO_ROOT']+'/m2/';K=sys.argv[1];F=float(sys.argv[2]);SM=int(sys.argv[3]);TH=int(sys.argv[4]);T0=time.time();R=random.Random(3);PR={}
setup(int(1080*F),int(1920*F),SM,TH);MT=mats()
def terrain(tex,wd,ht,Hf,n=420,cx=0,cy=0,rough=.85):
    ny=int(n*ht/wd);xs=np.linspace(-wd/2,wd/2,n)+cx;ys=np.linspace(-ht/2,ht/2,ny)+cy;X,Y=np.meshgrid(xs,ys);Z=Hf(X,Y);v=np.stack([X,Y,Z],-1).reshape(-1,3).astype('f4');i=np.arange((ny-1)*n).reshape(ny-1,n)[:,:-1].ravel();f=np.stack([i,i+1,i+1+n,i+n],1)
    me=D.meshes.new('T');me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f))*4);me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));me.update(calc_edges=True);me.validate()
    uv=me.uv_layers.new();c=np.stack([np.tile((np.arange(n))/(n-1),ny),np.repeat(np.arange(ny)/(ny-1),n)],1)[f.ravel()];uv.data.foreach_set('uv',c.astype('f4').ravel())
    m=mat('ter','#ffffff',rough);t=m.node_tree;im=t.nodes.new('ShaderNodeTexImage');im.image=D.images.load(M2+tex);im.interpolation='Cubic';b=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0];t.links.new(im.outputs[0],b.inputs['Base Color']);b.inputs['Specular IOR Level'].default_value=.15;me.materials.append(m);o=link(D.objects.new('ter',me));return o
def sampler(a,wd,ht,cx=0,cy=0):
    """a[рядок зверху вниз]"""
    H,W=a.shape
    def f(x,y):
        u=np.clip((np.asarray(x)-cx)/wd+.5,0,1)*(W-1);v=np.clip(.5-(np.asarray(y)-cy)/ht,0,1)*(H-1);i=np.minimum(u.astype(int),W-2);j=np.minimum(v.astype(int),H-2);p=u-i;q=v-j
        return a[j,i]*(1-p)*(1-q)+a[j,i+1]*p*(1-q)+a[j+1,i]*(1-p)*q+a[j+1,i+1]*p*q
    return f
def smooth(P,n=90):
    P=[np.array(p,float) for p in P];P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,24,endpoint=False):o.append(.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(-P[i-1]+3*P[i]-3*P[i+1]+P[i+2])*t**3))
    o.append(P[-2]);o=np.array(o);s=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))];u=np.linspace(0,s[-1],n);return np.stack([np.interp(u,s,o[:,k]) for k in(0,1)],1),s[-1]
def ribbon(P,wd,m,Hf,up=.05,head=2.4,taper=.45,th=None,hl=2.2):
    """стрілка, що лежить на рельєфі"""
    c,L=smooth(P);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;n=np.stack([-d[:,1],d[:,0]],1);h=max(2,int(len(c)*(1-min(.5,wd*hl/L))));v=[]
    def z(p):return max(float(Hf(p[0]+a*wd*.6,p[1]+b*wd*.6)) for a in(-1,0,1) for b in(-1,0,1))+up
    for i in range(h):ww=wd*(taper+(1-taper)*i/h);v+=[(*(c[i]+n[i]*ww/2),z(c[i])),(*(c[i]-n[i]*ww/2),z(c[i]))]
    for i in range(h-1,len(c)):ww=wd*head*(len(c)-1-i)/max(1,len(c)-h);v+=[(*(c[i]+n[i]*ww/2),z(c[i])),(*(c[i]-n[i]*ww/2),z(c[i]))]
    f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(v)//2-1)];o=obj('rb',[tuple(map(float,q)) for q in v],f,m,False);q=o.modifiers.new('s','SOLIDIFY');q.thickness=th or wd*.22;q.offset=1;return c
def tag(k,p):PR[k]=tuple(map(float,p))
def finish(pre):
    C.view_layer.update();P={k:[*(lambda c:(c.x,1-c.y))(W2C(S,S.camera,Vector(v)))] for k,v in PR.items()};json.dump(P,open(M2+f'p{K}.json','w'));print('built',round(time.time()-T0,1),len(S.objects));S.render.filepath=M2+f'{"f" if F==1 else "s"}{K}.png';bpy.ops.render.render(write_still=True);print('total',K,round(time.time()-T0,1))
def emat(n,c,e=.35,r=.45):return mat(n,c,r,emit=e)
CM=dict(fr=emat('afr','#2f6be0'),en=emat('aen','#d0342a'),pr=emat('apr','#717b92',.35),at=emat('aat','#e9e2cf',.12),ru=emat('aru','#2f7a3e',.25))
# ---- великі стрілки: шеврони показують рух, хвіст розчиняється, світлий кант
AC=dict(fr=('#1f55d8','#79a8ff'),en=('#c3201b','#ff8272'),pr=('#3c465c','#aab6cf'),at=('#d8cfb6','#ffffff'),ru=('#1f7a36','#7fdc93'))
def amat(n,a,b,chev=True,fade=.30,emit=.42):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;N=t.nodes;Lk=t.links;p=[q for q in N if q.type=='BSDF_PRINCIPLED'][0];p.inputs['Roughness'].default_value=.45
    def lin(h):return tuple(((int(h[i:i+2],16)/255)**2.2) for i in(1,3,5))+(1,)
    def M(op,x,y=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((x,y)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:Lk.new(v,q.inputs[i])
        return q.outputs[0]
    u=N.new('ShaderNodeUVMap');u.uv_map='U';s=N.new('ShaderNodeSeparateXYZ');Lk.new(u.outputs[0],s.inputs[0]);w=N.new('ShaderNodeUVMap');w.uv_map='F';f=N.new('ShaderNodeSeparateXYZ');Lk.new(w.outputs[0],f.inputs[0])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=lin(a);mx.inputs[7].default_value=lin(b)
    if chev:
        fr=M('FRACT',M('MULTIPLY',M('ADD',s.outputs[0],M('MULTIPLY',M('ABSOLUTE',s.outputs[1]),.55)),.62));Lk.new(M('MULTIPLY',M('LESS_THAN',fr,.30),.62),mx.inputs[0])
    else:mx.inputs[0].default_value=0
    Lk.new(mx.outputs[2],p.inputs['Base Color']);Lk.new(mx.outputs[2],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=emit
    if fade:Lk.new(M('MINIMUM',M('ADD',M('DIVIDE',f.outputs[0],fade),.0),1.0),p.inputs['Alpha'])
    return m
_AM={}
def sweep(P,wd,side,Hf,up=.10,head=2.3,taper=.42,hl=1.75,fade=.30,n=130,bd=.11,sm=9):
    """глобальна стрілка на рельєфі"""
    import scipy.ndimage as nd
    c,L=smooth(P,n);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;nn=np.stack([-d[:,1],d[:,0]],1);h=max(3,int(n*(1-min(.55,wd*hl/L))));z=np.array([max(float(Hf(p[0]+a*wd*.6,p[1]+b*wd*.6)) for a in(-1,0,1) for b in(-1,0,1)) for p in c]);z=nd.gaussian_filter1d(nd.maximum_filter1d(z,sm),sm/2)+up
    for k,(ex,dz,key) in enumerate(((wd*bd,-.03,'bd'),(0,0,'in'))):
        v=[];uv=[];fu=[]
        def add(i,ww):
            for q in(1,-1):v.append((*(c[i]+nn[i]*q*ww/2),z[i]+dz));uv.append((i/(n-1)*L/wd,float(q)));fu.append((i/(n-1),0))
        for i in range(h):add(i,wd*(taper+(1-taper)*i/h)+2*ex)
        for i in range(h-1,n):add(i,wd*head*(n-1-i)/max(1,n-h)+2*ex*1.5)
        f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(v)//2-1)]
        kk=(side,key,fade)
        if kk not in _AM:_AM[kk]=amat('sw'+side+key,*(('#fff3d6','#fff3d6') if key=='bd' else AC[side]),chev=key=='in',fade=fade)
        o=obj('sw'+key,[tuple(map(float,q)) for q in v],f,_AM[kk],False);me=o.data
        for nm,dat in(('U',uv),('F',fu)):
            l=me.uv_layers.new(name=nm)
            for lp in me.loops:l.data[lp.index].uv=dat[lp.vertex_index]
        if key=='in':s=o.modifiers.new('s','SOLIDIFY');s.thickness=wd*.10;s.offset=1
    return c
_pn=[0]
def pill(p,side,men,num='',name='',was=0):
    """число над загоном: малюється поверх кадру"""
    _pn[0]+=1;tag(f'#{_pn[0]}|{side}|{num}|{name}|{men}|{was}',p)
