"""Детальні мапи: рельєф із справжніх висот + кордони 1815 + річки/міста"""
import json,math,sys,numpy as np,cv2,shapefile
from PIL import Image,ImageDraw,ImageFont,ImageFilter
N='../new/fonts/';PF=lambda s:ImageFont.truetype(N+'playfair-display-900.ttf',s);PB=lambda s:ImageFont.truetype(N+'playfair-display-700.ttf',s);OS=lambda s:ImageFont.truetype(N+'oswald-700.ttf',s)
mer=lambda la:math.log(math.tan(math.pi/4+math.radians(la)/2))
class Map:
    def __init__(s,name,lo0,lo1,la0,la1,W):
        s.b=(lo0,lo1,la0,la1);s.W=W;s.H=int(W*(mer(la1)-mer(la0))/math.radians(lo1-lo0));s.name=name;s.dem=cv2.resize(np.load(f'geo/{name}.npy'),(s.W,s.H),interpolation=cv2.INTER_CUBIC)
    def P(s,lo,la):lo0,lo1,la0,la1=s.b;return((lo-lo0)/(lo1-lo0)*s.W,(mer(la1)-mer(la))/(mer(la1)-mer(la0))*s.H)
def noise(W,H,o0,o1,seed=1):
    r=np.random.default_rng(seed);z=np.zeros((H,W),'f4')
    for o in range(o0,o1):z+=cv2.resize(r.random((2**o+2,2**o+2)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*.55**(o-o0)
    return (z-z.min())/(z.max()-z.min())
def shade(d,k,blur=0):
    d=cv2.GaussianBlur(d,(0,0),blur) if blur else d;gy,gx=np.gradient(d);nx,ny=-gx*k,-gy*k;n=np.sqrt(nx*nx+ny*ny+1);L=np.array([-.55,-.55,.63]);return(nx*L[0]+ny*L[1]+L[2])/n
def ramp(d,stops):
    x=[s[0] for s in stops];c=np.array([[int(s[1][i:i+2],16) for i in(1,3,5)] for s in stops],'f4');return np.stack([np.interp(d,x,c[:,k]) for k in range(3)],-1).astype('f4')
def poly_mask(m,geoms,ss=1):
    i=Image.new('L',(m.W,m.H),0);d=ImageDraw.Draw(i)
    for g in geoms:
        for poly in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
            for q,r in enumerate(poly):
                if len(r)>2:d.polygon([m.P(a,max(-60,min(84,b))) for a,b in [p[:2] for p in r]],fill=0 if q else 255)
    return np.asarray(i).astype('f4')/255
def land(m):
    """берег 10 м з Natural Earth"""
    t=json.load(open('../new/node_modules/world-atlas/land-10m.json'));sc,tr=t['transform']['scale'],t['transform']['translate'];A=[]
    for a in t['arcs']:
        x=y=0;o=[]
        for p in a:x+=p[0];y+=p[1];o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
        A.append(o)
    G=[]
    for g in t['objects']['land']['geometries']:
        for poly in(g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):G.append(dict(type='Polygon',coordinates=[sum((A[i] if i>=0 else A[~i][::-1] for i in r),[]) for r in poly]))
    return poly_mask(m,G)
def rivers(m,d,w,col=(70,116,140,235)):
    big={'Rhein','Rhin','Rhine','Donau','Loire','Seine','Rhône','Elbe','Po','Maas','Oder','Garonne'}
    for f in('10m_rivers_europe','10m_rivers_lake_centerlines'):
        for q in shapefile.Reader('dl/riv/ne_'+f,encoding='utf-8',encodingErrors='replace').iterShapeRecords():
            p=q.shape.points
            if not p:continue
            b=q.shape.bbox;L=m.b
            if b[2]<L[0] or b[0]>L[1] or b[3]<L[2] or b[1]>L[3]:continue
            n=q.record.as_dict().get('name');ps=list(q.shape.parts)+[len(p)];ww=w*(1.7 if n in big else 1)
            for a,c in zip(ps,ps[1:]):
                z=[m.P(*k[:2]) for k in p[a:c]]
                if len(z)>1:d.line(z,fill=(26,50,66,120),width=int(ww+3),joint='curve');d.line(z,fill=col,width=max(1,int(ww)),joint='curve')
def text(d,xy,t,f,fill,st=5,sf=(20,16,10,200),an='mm',sp=0):
    if sp:
        w=sum(f.getlength(c)+sp for c in t)-sp;x=xy[0]-w/2
        for c in t:d.text((x,xy[1]),c,font=f,fill=fill,anchor='lm',stroke_width=st,stroke_fill=sf);x+=f.getlength(c)+sp
    else:d.text(xy,t,font=f,fill=fill,anchor=an,stroke_width=st,stroke_fill=sf)
F1815=[f for f in json.load(open('/home/user/aourednik/historical-basemaps/geojson/world_1815.geojson'))['features'] if f['geometry']]
def nm(f):
    p=f['properties'];a=p.get('ABBREVN') or '';n=(p.get('NAME') or '').strip()
    if a=='Netherlands':return 'NL'
    if n=='Luxembourg':return 'NL'
    if p.get('SUBJECTO')=='Austrian Empire' or n=='Austrian Empire':return 'AT'
    return dict(France='FR',Prussia='PR',Spain='ES',Portugal='PT',Switzerland='CH',Denmark='DK',Bavaria='BY',Saxony='SX',Hanover='HN').get(n) or ('UK' if n.startswith('United Kingdom') else 'RU' if n.startswith('Russian') else 'SE' if n.startswith('Sweden') else 'SA' if 'Sardinia' in n else 'IT' if n in('Papal States','Tuscany','Lucca','Kingdom of the Two Sicilies','Modena','Parma','Massa') else 'DE' if n else '')
def split_nl():
    """у наборі даних Бельгія приписана Австрії — 1815 року це Королівство Нідерландів"""
    global F1815
    o=[]
    for f in F1815:
        g=f['geometry']
        if nm(f)!='AT':o.append(f);continue
        P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']];be=[p for p in P if max(q[0] for q in p[0])<7.5 and min(q[1] for q in p[0])>49];re=[p for p in P if p not in be]
        for G,a in((be,'Netherlands'),(re,'Austria-Hung')):
            if G:o.append(dict(properties=dict(ABBREVN=a,NAME='' if a=='Netherlands' else 'Austrian Empire'),geometry=dict(type='MultiPolygon',coordinates=G)))
    F1815=o
split_nl()
def modern():
    t=json.load(open('../new/node_modules/world-atlas/countries-10m.json'));sc,tr=t['transform']['scale'],t['transform']['translate'];A=[]
    for a in t['arcs']:
        x=y=0;o=[]
        for p in a:x+=p[0];y+=p[1];o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
        A.append(o)
    R={}
    for g in t['objects']['countries']['geometries']:
        n=g['properties']['name']
        if n in('France','Belgium','Netherlands','Luxembourg','Germany'):
            ar=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']];R.setdefault(dict(France='FR',Germany='PR').get(n,'NL'),[]).append(dict(type='MultiPolygon',coordinates=[[sum((A[i] if i>=0 else A[~i][::-1] for i in r),[]) for r in p] for p in ar]))
    return R
COL=dict(FR='#2f5fd0',UK='#c23a30',NL='#e08a2c',PR='#39465e',AT='#e6c65a',RU='#4f8a4a',ES='#b98a3a',PT='#8a5a8a',CH='#c9a0a0',DK='#b56a6a',BY='#6fa3c8',SX='#7fae8a',HN='#c96a5a',SE='#8aa0c0',SA='#9a7ab8',IT='#a9b46a',DE='#a8957a')
hx=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],'f4')
def world(m,k,rw,tint,bw,stops,lm=None,C=None):
    """рельєф + країни + кордони"""
    L=land(m) if lm is None else lm;W,H=m.W,m.H;d=np.where(L>.5,np.maximum(m.dem,0),0).astype('f4');b=ramp(d,stops);n1=noise(W,H,5,11,3);n2=noise(W,H,3,6,8)
    f=np.clip((n1-.52)*6,0,1)[...,None]*np.clip(1.2-np.abs(d-250)/500,0.15,1)[...,None];b=b*(1-f*.42)+hx('#3c4a26')*f*.42;b*=(.88+.24*n2)[...,None]
    s=shade(d,k)*.65+shade(d,k*.8,3)*.55;s=np.clip(s/.63/1.2,.25,1.65);b*=(s**1.15)[...,None]
    sea=hx('#29485a')*np.ones((H,W,1),'f4');ds=cv2.distanceTransform((L<.5).astype('u1'),cv2.DIST_L2,5);sea=sea*(1-np.exp(-ds/(W*.02)))[...,None]+hx('#5d8a94')*np.exp(-ds/(W*.02))[...,None];sea*=(.93+.14*noise(W,H,4,9,5))[...,None]
    if C is None:
        C={}
        for q in F1815:C.setdefault(nm(q),[]).append(q['geometry'])
    M={k_:poly_mask(m,g)*L for k_,g in C.items() if k_};own=np.zeros((H,W),'i4')
    for i,(k_,a) in enumerate(M.items(),1):own[a>.5]=i
    miss=(own==0)&(L>.5)&(ds<1)
    # клаптики берега поза контуром → найближча держава
    _,lb=cv2.distanceTransformWithLabels((own==0).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ids=np.zeros(lb.max()+1,'i4');ids[lb[own>0]]=own[own>0];own=np.where(miss,ids[lb],own);own=own*(L>.5)
    names=[''] + list(M);gray=b.mean(-1,keepdims=True)
    for i,k_ in enumerate(names):
        if not k_:continue
        a=(own==i).astype('f4')
        if a.sum()<20:continue
        a=cv2.GaussianBlur(a,(0,0),1.0);c=hx(COL[k_]);di=cv2.distanceTransform((own==i).astype('u1'),cv2.DIST_L2,5);w=(tint+.42*np.exp(-di/(bw*3.2)))*a;t=c*(gray/118);b=b*(1-w[...,None])+np.clip(t,0,255)*w[...,None]
    o=b*L[...,None]+sea*(1-L[...,None]);e=np.zeros((H,W),'f4')
    for dx,dy in((1,0),(0,1)):r=np.roll(own,(dy,dx),(0,1));e=np.maximum(e,((r!=own)&(r>0)&(own>0)).astype('f4'))
    e=cv2.dilate(e,np.ones((int(bw*.55)|1,)*2));e=cv2.GaussianBlur(e,(0,0),1.1);g=cv2.GaussianBlur(cv2.dilate(e,np.ones((int(bw*1.6)|1,)*2)),(0,0),bw*.8);o*=(1-.45*g)[...,None];o=o*(1-e[...,None])+hx('#f4e6bf')*e[...,None]
    co=cv2.morphologyEx((L>.5).astype('u1'),cv2.MORPH_GRADIENT,np.ones((3,3),'u1')).astype('f4');co=cv2.GaussianBlur(co,(0,0),1)*.8;o=o*(1-co[...,None])+hx('#1b2a30')*co[...,None]
    i=Image.fromarray(np.clip(o,0,255).astype('u1'));dr=ImageDraw.Draw(i,'RGBA');rivers(m,dr,rw);return i,dr,own,names,L
TW=[]
def town(d,p,t,s,an='l',big=False,cap=False):
    x,y=p;r=s*(.30 if big else .2);d.ellipse((x-r-3,y-r+1,x+r+5,y+r+6),fill=(0,0,0,110))
    if cap:d.regular_polygon((x,y,r*1.7),5,rotation=0,fill=(250,214,110,255),outline=(30,20,10,255))
    else:d.ellipse((x-r,y-r,x+r,y+r),fill=(246,236,210,255),outline=(30,20,10,255),width=max(2,int(s*.07)))
    TW.append((t,s,an,p));return
    dx=dict(l=(r+10,0,'lm'),r=(-r-10,0,'rm'),t=(0,-r-8,'mb'),b=(0,r+8,'mt'))[an];d.text((x+dx[0],y+dx[1]),t,font=PB(s),fill=(252,244,220,255),anchor=dx[2],stroke_width=max(3,int(s*.10)),stroke_fill=(24,18,10,225))
def capture(i,m,pts,own=None):
    """захоплена територія: синя штриховка з яскравим краєм"""
    W,H=m.W,m.H;k=Image.new('L',(W,H),0);ImageDraw.Draw(k).polygon([m.P(*p) for p in pts],fill=255);a=np.asarray(k).astype('f4')/255;a=(cv2.GaussianBlur(a,(0,0),W*.006)>.5).astype('f4');y,x=np.mgrid[0:H,0:W];h=(((x+y)%int(W*.0125))<W*.0125*.45).astype('f4');w=a*(.26+.24*h);ed=cv2.GaussianBlur(cv2.morphologyEx(a,cv2.MORPH_GRADIENT,np.ones((9,9),'u1')),(0,0),1.2);b=np.asarray(i).astype('f4');c=hx('#2f6bff');b=b*(1-w[...,None])+c*w[...,None];b=b*(1-ed[...,None])+hx('#bcd4ff')*ed[...,None];return Image.fromarray(np.clip(b,0,255).astype('u1'))
