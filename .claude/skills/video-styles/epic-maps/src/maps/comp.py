import json,sys,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
Image.MAX_IMAGE_PIXELS=None
N='../new/fonts/';OS=lambda s:ImageFont.truetype(N+'oswald-700.ttf',int(s));PB=lambda s:ImageFont.truetype(N+'playfair-display-700.ttf',int(s))
SS=2;CR='#fbf3df';GO='#e2b04a'
COL=dict(fr=('#2d5cc4','#13275c'),en=('#c42f28','#5c0f0f'),pr=('#4b5366','#15181f'),at=('#d9cfb4','#8d7f5c'),ru=('#3d8a4c','#143a1e'))
# (центр x,y, радіус) у частках ширини картинки
CUT=dict(bar=(.486,.178,.125),bul=(.514,.39,.27),dro=(.59,.31,.28),ger=(.524,.178,.125),gro=(.50,.25,.135),hil=(.54,.355,.145),kel=(.435,.41,.29),ney=(.445,.41,.29),ora=(.47,.425,.115),pir=(.44,.49,.29),rei=(.50,.35,.26),sch=(.485,.225,.17),van=(.53,.32,.27))
if os.path.exists('cut2.json'):CUT.update({k:tuple(v) for k,v in json.load(open('cut2.json')).items()})
def face(k,s,side='fr',name=''):
    if k not in('nap','wel','blu') and not os.path.exists(f'por/{k}.img') or (k not in CUT and k not in('nap','wel','blu')):
        m=grad(s,s,side);d=ImageDraw.Draw(m);d.text((s/2,s*.47),name[0],font=PB(s*.62),fill='#ffe7b0',anchor='mm');return m
    if k in('nap','wel','blu'):
        f,cx,cy,r=dict(nap=('nap',388,300,215),wel=('wel',385,290,225),blu=('blu',378,320,240))[k];a=Image.open(f'../w2/wa/c_{f}.png').convert('RGB')
    else:
        a=Image.open(f'por/{k}_s.png' if os.path.exists(f'por/{k}_s.png') else f'por/{k}.img').convert('RGB');x,y,r=CUT[k];cx,cy,r=x*a.width,y*a.width,r*a.width
    return a.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))).resize((s,s),Image.LANCZOS)
def rgb(c):return np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
def grad(w,h,c):a,b=map(rgb,COL[c]);t=np.linspace(0,1,h)[:,None,None];return Image.fromarray(np.clip((a*(1-t)+b*t).repeat(w,1),0,255).astype('u1'))
def card(L,x,y,who,side,name,sub,k=1.0,flip=False,big=False):
    """картка: портрет у колі + табличка; x,y — центр портрета (px кадру)"""
    k*=SS;x*=SS;y*=SS;R=int((62 if big else 47)*k);fn=OS((36 if big else 29)*k);fs=OS((25 if big else 22)*k);d=ImageDraw.Draw(L);w=int(max(fn.getlength(name),fs.getlength(sub))+R+30*k);h=int((84 if big else 70)*k);x0=int(x-w) if flip else int(x);y0=int(y-h/2)
    s=Image.new('RGBA',L.size,(0,0,0,0));q=ImageDraw.Draw(s);q.rounded_rectangle((x0+4*k,y0+7*k,x0+w+4*k,y0+h+7*k),10*k,fill=(0,0,0,150));q.ellipse((x-R+3*k,y-R+7*k,x+R+3*k,y+R+7*k),fill=(0,0,0,150));bx=(int(min(x0,x-R)-20*k),int(y-R-20*k),int(max(x0+w,x+R)+24*k),int(y+R+28*k));bx=(max(0,bx[0]),max(0,bx[1]),min(L.width,bx[2]),min(L.height,bx[3]));L.alpha_composite(s.crop(bx).filter(ImageFilter.GaussianBlur(5*k)),bx[:2])
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),9*k,fill=255);L.paste(grad(w,h,side).convert('RGBA'),(x0,y0),m);d.rounded_rectangle((x0,y0,x0+w,y0+h),9*k,outline=GO,width=int(3*k))
    tx=(x0+(w-R)/2) if flip else (x0+R+(w-R)/2);dk=side=='at';d.text((tx,y0+h*.33),name,font=fn,fill='#1c150c' if dk else CR,anchor='mm');d.text((tx,y0+h*.73),sub,font=fs,fill='#6a1a12' if dk else '#ffd98a',anchor='mm')
    m=Image.new('L',(2*R,2*R),0);ImageDraw.Draw(m).ellipse((0,0,2*R-1,2*R-1),fill=255);d.ellipse((x-R-6*k,y-R-6*k,x+R+6*k,y+R+6*k),fill='#1a1410');d.ellipse((x-R-4*k,y-R-4*k,x+R+4*k,y+R+4*k),fill=GO);L.paste(face(who,2*R,side,name),(int(x-R),int(y-R)),m)
def pin(L,a,b,side):
    d=ImageDraw.Draw(L);a=[v*SS for v in a];b=[v*SS for v in b];d.line(a+b,fill=(20,14,8,210),width=9*SS//2+4);d.line(a+b,fill=(255,240,205,255),width=3*SS);r=8*SS;d.ellipse((b[0]-r,b[1]-r,b[0]+r,b[1]+r),fill=COL[side][0],outline=(255,240,205,255),width=3*SS)
def lab(L,x,y,t,s,an='l',f=PB,col=CR):
    d=ImageDraw.Draw(L);x*=SS;y*=SS;r=9*SS;dx=dict(l=(r+6*SS,0,'lm'),r=(-r-6*SS,0,'rm'),t=(0,-r-4*SS,'mb'),b=(0,r+4*SS,'mt'),c=(0,0,'mm'))[an];d.text((x+dx[0],y+dx[1]),t,font=f(s*SS),fill=col,anchor=dx[2],stroke_width=int(3.2*SS),stroke_fill=(22,15,8,235))
def grade(i,sat=1.22,con=1.18):
    a=np.asarray(i.convert('RGB')).astype('f4')/255;g=a.mean(-1,keepdims=True);a=g+(a-g)*sat;a=np.clip((a-.5)*con+.47,0,1);H,W=a.shape[:2];y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];v=1-.30*np.clip(np.hypot(x*.9,y)-.62,0,1)**1.3;t=np.linspace(0,1,H);top=1-.62*np.clip(1-t/.17,0,1)**.8;return Image.fromarray(np.clip(a*(v*top[:,None])[...,None]*255,0,255).astype('u1'))
def title(L,t,sub,s=96,y=96):
    d=ImageDraw.Draw(L);f=OS(s*SS);
    while f.getlength(t)>980*SS:s-=2;f=OS(s*SS)
    d.text((540*SS+5,y*SS+9),t,font=f,fill=(0,0,0,150),anchor='mm',stroke_width=8*SS,stroke_fill=(0,0,0,120));d.text((540*SS,y*SS),t,font=f,fill=CR,anchor='mm',stroke_width=5*SS,stroke_fill='#1a1410');f=OS(40*SS);w=f.getlength(sub)/2+24*SS;yy=(y+s*.5+44)*SS;d.rectangle((540*SS-w,yy-31*SS,540*SS+w,yy+31*SS),fill='#b5231f');d.text((540*SS,yy),sub,font=f,fill=CR,anchor='mm')
def legend(L,items,y=1868):
    d=ImageDraw.Draw(L);f=OS(27*SS);W=sum(f.getlength(t)+66*SS for _,t in items)-26*SS;x=540*SS-W/2;d.rounded_rectangle((x-24*SS,(y-29)*SS,x+W+24*SS,(y+29)*SS),12*SS,fill=(18,13,9,190))
    for c,t in items:
        if c=='cap':
            d.rectangle((x,(y-11)*SS,x+28*SS,(y+11)*SS),fill=(70,120,220,255),outline=(200,220,255,255),width=2*SS)
        elif c=='man':d.ellipse((x+6*SS,(y-9)*SS,x+24*SS,(y+9)*SS),fill=GO)
        else:d.rounded_rectangle((x,(y-10)*SS,x+28*SS,(y+10)*SS),4*SS,fill=COL[c][0],outline=(255,240,205,255),width=2*SS)
        d.text((x+38*SS,y*SS),t,font=f,fill=CR,anchor='lm');x+=f.getlength(t)+66*SS
from cards import V
if __name__=='__main__':
    pre=sys.argv[1]
    for K in(sys.argv[2:] or V):
        i=grade(Image.open(f'{pre}{K}.png')).resize((1080*SS,1920*SS),Image.LANCZOS).convert('RGBA');P={k:(v[0]*1080,v[1]*1920) for k,v in json.load(open(f'p{K}.json')).items()};v=V[K]
        for k,(x,y) in P.items():
            if '|' in k:_,t,q,an=k.split('|');an=v.get('an',{}).get(t,an);t in v.get('hide',()) or (0<x<1080 and lab(i,x,y,t,31*float(q)**.55,an))
        for k,t in v.get('place',{}).items():lab(i,*P['_'+k],t,29,'t')
        cs=v['cards'];miss=[c[0] for c in cs if not os.path.exists(f'por/{c[0]}.img') and c[0] not in('nap','wel','blu')];miss and print(K,'нема портрета',miss)
        for c in cs:
            if c[5]:pin(i,(c[6],c[7]),P[c[5]] if isinstance(c[5],str) else c[5],c[1])
        for c in cs:card(i,c[6],c[7],*c[:4],**(c[8] if len(c)>8 else {}))
        title(i,*v['title']);legend(i,v['leg']);i.convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'out/{K}.png')
