import types,sys
sys.modules['cards']=types.SimpleNamespace(V={})
from comp import *
import comp
IC={}
def icon(k,s):
    if (k,s) not in IC:
        q=400;L=Image.new('L',(q,q),0);d=ImageDraw.Draw(L)
        if k=='inf':a=Image.open('inf_raw.png').getchannel('A');a=a.crop(a.getbbox());a.thumbnail((390,390));L.paste(a,((q-a.width)//2,(q-a.height)//2))
        elif k=='cav':
            # голова коня
            d.polygon([(120,392),(112,300),(140,220),(196,150),(190,96),(214,40),(236,84),(262,34),(278,96),(318,140),(372,236),(366,276),(328,296),(296,268),(248,258),(262,330),(300,392)],fill=255);d.ellipse((262,140,284,162),fill=0)
            d.polygon([(100,392),(88,290),(120,196),(176,130),(170,160),(128,232),(104,300),(110,392)],fill=255)
        else:
            d.polygon([(60,150),(330,92),(338,134),(80,222)],fill=255);d.rectangle((322,82,350,142),fill=255);d.line((130,230,20,330),fill=255,width=26);d.ellipse((96,166,276,346),fill=0);d.ellipse((102,172,270,340),outline=255,width=22)
            for a in range(4):z=a*math.pi/4;d.line((186-78*math.cos(z),256-78*math.sin(z),186+78*math.cos(z),256+78*math.sin(z)),fill=255,width=13)
        L=L.crop(L.getbbox());IC[k,s]=L.resize((max(1,int(s*L.width/L.height)) if k!='art' else int(s*1.15),s if k!='art' else int(s*1.15*L.height/L.width)),Image.LANCZOS)
    return IC[k,s]
nf=lambda n:f'{n:,}'.replace(',',' ')
def shadow(L,box,r,o=6,bl=6,al=160):
    x0,y0,x1,y1=map(int,box);p=30*SS;s=Image.new('RGBA',(x1-x0+2*p,y1-y0+2*p),(0,0,0,0));ImageDraw.Draw(s).rounded_rectangle((p,p,p+x1-x0,p+y1-y0),r,fill=(0,0,0,al));s=s.filter(ImageFilter.GaussianBlur(bl*SS));a,b=x0-p,y0-p+o*SS;cx,cy=max(0,-a),max(0,-b);s=s.crop((cx,cy,min(s.width,L.width-a),min(s.height,L.height-b)));L.alpha_composite(s,(a+cx,b+cy))
def fit(t,s,w,f=OS):
    s=int(s*SS);q=f(s)
    while q.getlength(t)>w and s>16:s-=1;q=f(s)
    return q
def strip(d,L,st,tx,yy,av,k):
    it=[(a,nf(b)) for a,b in zip(('inf','cav','art'),st) if b];z=26*k
    while True:
        f=OS(z*SS);q=int(z*SS);tot=sum(icon(a,q).width+4*SS+f.getlength(t) for a,t in it)
        if tot+7*SS*(len(it)-1)<=av or z<12:break
        z-=.5
    g=min(22*SS,(av-tot)/max(1,len(it)-1)) if len(it)>1 else 0;xx=tx
    for a,t in it:m=icon(a,q);L.paste(Image.new('RGBA',m.size,GO),(int(xx),int(yy-m.height/2+SS)),m);xx+=m.width+4*SS;d.text((xx,yy),t,font=f,fill='#fff6e0',anchor='lm');xx+=f.getlength(t)+g
def slim(L,x,y,w,h,c):
    who,side,name,role,st,num=c;x,y,w,h=[int(v*SS) for v in(x,y,w,h)];r=int(12*SS);shadow(L,(x,y,x+w,y+h),r);m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255);L.paste(grad(w,h,side).convert('RGBA'),(x,y),m);h1=int(h*.56)
    s=Image.new('RGBA',(w,h),(0,0,0,0));e=ImageDraw.Draw(s);e.rounded_rectangle((0,h1,w-1,h-1),r,fill=(12,9,7,225));e.rectangle((0,h1,w-1,h1+r),fill=(12,9,7,225));L.alpha_composite(s,(x,y));d=ImageDraw.Draw(L);d.rounded_rectangle((x,y,x+w,y+h),r,outline=GO,width=int(2.5*SS))
    q=int(29*SS);cx,cy=x+q+5*SS,y+int(h*.27);d.ellipse((cx-q-3*SS,cy-q-3*SS,cx+q+3*SS,cy+q+3*SS),fill=GO);p=2*q;m=Image.new('L',(p,p),0);ImageDraw.Draw(m).ellipse((0,0,p-1,p-1),fill=255);L.paste(face(who,p,side,name),(cx-q,cy-q),m)
    f=OS(22*SS);bw=(f.getlength(num)+12*SS) if num else 0;tx=cx+q+9*SS;d.text((tx,y+h1/2),name,font=fit(name,28,x+w-tx-bw-14*SS),fill=CR,anchor='lm')
    if num:bx=x+w-bw-8*SS;d.rounded_rectangle((bx,y+h1/2-14*SS,bx+bw,y+h1/2+14*SS),6*SS,fill=(12,9,7,200));d.text((bx+bw/2,y+h1/2-SS),num,font=f,fill='#ffd98a',anchor='mm')
    strip(d,L,st,x+9*SS,y+h*.785,w-18*SS,1.)
def card3(L,x,y,w,h,c):
    """x,y — лівий верхній кут; c=(хто,бік,імʼя,роль,(піх,кін,гарм)|рядок,номер)"""
    who,side,name,role,st,num=c;x,y,w,h=[int(v*SS) for v in(x,y,w,h)];d=ImageDraw.Draw(L);k=h/(96*SS);R=int(h*(.43 if w<300*SS else .5));r=int(12*SS);dk=side=='at';px=x+R*2-int(4*SS)
    shadow(L,(x+R,y,x+w,y+h),r);m=Image.new('L',(w-R,h),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w-R-1,h-1),r,fill=255);L.paste(grad(w-R,h,side).convert('RGBA'),(x+R,y),m)
    h1=int(h*.50);s=Image.new('RGBA',(w-R,h),(0,0,0,0));ImageDraw.Draw(s).rounded_rectangle((0,h1,w-R-1,h-1),r,fill=(12,9,7,215));ImageDraw.Draw(s).rectangle((0,h1,w-R-1,h1+r),fill=(12,9,7,215));L.alpha_composite(s,(x+R,y));d.rounded_rectangle((x+R,y,x+w,y+h),r,outline=GO,width=int(2.5*SS))
    tx=x+R*2+int(9*SS);av=x+w-tx-int(9*SS);rw=0
    if role:fr=fit(role,20*k,av*.5);rw=fr.getlength(role);d.text((x+w-9*SS,y+h*.27),role,font=fr,fill='#6a1a12' if dk else '#ffd98a',anchor='rm')
    d.text((tx,y+h*.26),name,font=fit(name,30*k,av-rw-(8*SS if rw else 0)),fill='#1c150c' if dk else CR,anchor='lm')
    yy=y+h*.745
    if isinstance(st,str):d.text((tx,yy),st,font=fit(st,25*k,av),fill=CR,anchor='lm')
    else:
        it=[(a,nf(b)) for a,b in zip(('inf','cav','art'),st) if b];z=26*k;
        while True:
            f=OS(z*SS);q=int(z*1.0*SS);tot=sum(icon(a,q).width+4*SS+f.getlength(t) for a,t in it)
            if tot+6*SS*(len(it)-1)<=av or z<12:break
            z-=.5
        g=min(22*SS,(av-tot)/max(1,len(it)-1)) if len(it)>1 else 0;xx=tx
        for a,t in it:m=icon(a,q);L.paste(Image.new('RGBA',m.size,GO),(int(xx),int(yy-m.height/2+SS)),m);xx+=m.width+4*SS;d.text((xx,yy),t,font=f,fill='#fff6e0',anchor='lm');xx+=f.getlength(t)+g
    cx,cy=x+R,y+h//2;q=R+int(2*SS);d.ellipse((cx-q-3*SS,cy-q-3*SS,cx+q+3*SS,cy+q+3*SS),fill='#1a1410');d.ellipse((cx-q-1*SS,cy-q-1*SS,cx+q+1*SS,cy+q+1*SS),fill=GO);p=2*(R-SS);m=Image.new('L',(p,p),0);ImageDraw.Draw(m).ellipse((0,0,p-1,p-1),fill=255);L.paste(face(who,p,side,name),(cx-p//2,cy-p//2),m)
    if num:f=fit(num,21*k,44*SS);bw=max(f.getlength(num)+12*SS,26*SS);bx,by=x+int(4*SS),y+h-int(13*SS);d.rounded_rectangle((bx,by-14*SS,bx+bw,by+14*SS),7*SS,fill=COL[side][0],outline='#fff3d6',width=2*SS);d.text((bx+bw/2,by-SS),num,font=f,fill='#fff',anchor='mm',stroke_width=SS,stroke_fill=(0,0,0,160))
def rows(L,y,rs,gap=9):
    for r in rs:
        r,h=(r if isinstance(r,tuple) else (r,86));n=len(r);w=min((1080-16-gap*(n-1))/n,440);tot=w*n+gap*(n-1);x=540-tot/2
        for c in r:(slim if n>3 else card3)(L,x,y,w,h,c);x+=w+gap
        y+=h+gap
def pills(L,P,sc=1.,ymin=0):
    """ярлик над загоном; ті, що накладаються, розсуваємо вгору"""
    T=[];d=ImageDraw.Draw(L)
    for k,(x,y) in P.items():
        if k[0]!='#':continue
        _,side,num,name,men,was=k.split('|');men,was=int(men),int(was);f=OS((24 if name else 20)*sc*SS);fs=OS(17*sc*SS);t=('~' if was else '')+nf(men);l=f'-{nf(was-men)}' if was else '';nw=(f.getlength(num)+12*SS) if num else 0;mw=(f.getlength(name)+8*SS) if name else 0;w=nw+mw+f.getlength(t)+14*SS+((fs.getlength(l)+8*SS) if l else 0);h=(34 if name else 28)*sc*SS;x*=SS;y*=SS
        if not(0<=x<=L.width):continue
        x=min(max(x,w/2+6*SS),L.width-w/2-6*SS);T.append([max(y-h/2,ymin*SS+h/2),x,w,h,side,num,name,t,l,f,fs,nw,mw,y])
    T.sort(key=lambda q:-q[0]);D=[]
    for q in T:
        for _ in range(40):
            o=[z for z in D if abs(z[1]-q[1])<(z[2]+q[2])/2+3*SS and abs(z[0]-q[0])<(z[3]+q[3])/2+2*SS]
            if not o:break
            q[0]-=3*SS
        D.append(q)
    for y,x,w,h,side,num,name,t,l,f,fs,nw,mw,y0 in D:
        x0=x-w/2;shadow(L,(x0,y-h/2,x0+w,y+h/2),7*SS,3,3,150)
        s=Image.new('RGBA',(int(w)+2,int(h)+2),(0,0,0,0));e=ImageDraw.Draw(s);e.rounded_rectangle((0,0,w,h),7*SS,fill=(14,11,9,225),outline=(255,240,205,255),width=int(1.6*SS))
        if nw:e.rounded_rectangle((2*SS,2*SS,nw,h-2*SS),5*SS,fill=COL[side][0]);e.text((nw/2+SS,h/2),num,font=f,fill='#fff',anchor='mm')
        elif side:e.rectangle((2*SS,3*SS,6*SS,h-3*SS),fill=COL[side][0])
        c=nw+7*SS
        if mw:e.text((c,h/2),name,font=f,fill='#ffd98a',anchor='lm');c+=mw
        e.text((c,h/2),t,font=f,fill='#fff6e0',anchor='lm');c+=f.getlength(t)+8*SS
        if l:e.text((c,h/2),l,font=fs,fill='#ff6b5e',anchor='lm')
        L.alpha_composite(s,(int(x0),int(y-h/2)))
def ribbon_title(L,t,sub):
    d=ImageDraw.Draw(L);s=78;f=OS(s*SS)
    while f.getlength(t)>1000*SS:s-=2;f=OS(s*SS)
    d.text((540*SS+4,62*SS+7),t,font=f,fill=(0,0,0,150),anchor='mm',stroke_width=7*SS,stroke_fill=(0,0,0,120));d.text((540*SS,62*SS),t,font=f,fill=CR,anchor='mm',stroke_width=5*SS,stroke_fill='#1a1410');f=OS(32*SS);w=f.getlength(sub)/2+20*SS;d.rectangle((540*SS-w,116*SS,540*SS+w,162*SS),fill='#b5231f');d.text((540*SS,138*SS),sub,font=f,fill=CR,anchor='mm')
def leg(L,extra=()):
    d=ImageDraw.Draw(L);f=OS(23*SS);it=[('inf','піхота'),('cav','кіннота'),('art','гармати')]+list(extra);W=sum(f.getlength(t)+58*SS for _,t in it)-20*SS;x=540*SS-W/2;y=1890*SS;d.rounded_rectangle((x-18*SS,y-23*SS,x+W+18*SS,y+23*SS),10*SS,fill=(14,10,8,215))
    for c,t in it:
        if c in('inf','cav','art'):m=icon(c,25*SS);L.paste(Image.new('RGBA',m.size,GO),(int(x+13*SS-m.width/2),int(y-m.height/2)),m)
        elif c=='cap':d.rectangle((x,y-10*SS,x+26*SS,y+10*SS),fill=(70,120,220,255),outline=(200,220,255,255),width=2*SS)
        elif c=='man':d.ellipse((x+5*SS,y-9*SS,x+23*SS,y+9*SS),fill=GO)
        else:d.text((x+13*SS,y),c,font=f,fill='#ff6b5e',anchor='mm')
        d.text((x+33*SS,y),t,font=f,fill=CR,anchor='lm');x+=f.getlength(t)+58*SS
def main():
    from cards2 import V
    pre=sys.argv[1]
    for K in(sys.argv[2:] or V):
        i=grade(Image.open(f'{pre}{K}.png')).resize((1080*SS,1920*SS),Image.LANCZOS).convert('RGBA');v=V[K];P={k:(q[0]*1080,q[1]*1920) for k,q in json.load(open(f'p{K}.json')).items()}
        for k,(x,y) in P.items():
            if k[0]=='_' and '|' in k:
                _,t,q,an=k.split('|');an=v.get('an',{}).get(t,an);t in v.get('hide',()) or (20<x<1060 and lab(i,x,y,t,30*float(q)**.55,an))
        for k,t in v.get('place',{}).items():lab(i,*P['_'+k],t.strip('^'),26,'b' if t[0]=='^' else 't')
        for t,x,y,s in v.get('notes',()):lab(i,x,y,t,s,'c',OS,'#ffe08a')
        pills(i,P,v.get('ps',1.),182+sum((r[1] if isinstance(r,tuple) else 86)+9 for r in v['top']));rows(i,176,v['top']);hb=sum((r[1] if isinstance(r,tuple) else 86)+9 for r in v['bot']);rows(i,1862-hb,v['bot']);ribbon_title(i,*v['title']);leg(i,v.get('leg',()));i.convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'out/n{K}.png')
if __name__=='__main__':main()
