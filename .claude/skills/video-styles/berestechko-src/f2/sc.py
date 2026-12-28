exec(open(__import__('os').environ['VIDEO_ROOT']+'/mv.py').read())
S.render.film_transparent=True
HR=('hbay','hbay','hche','hblk','hgry');HC=lambda k:k+R.choice(HR);CO=lambda w:f'co{R.randrange(4)}{w}'
src=open(SP+'kr/sc.py').read()
def part(k,n):a=src.index(f"if K=='{k}':");b=src.index(f"if K=='{n}':") if n else src.index("rend('s'+K");return src[a:b]
def rp(s,L):
    for a,b in L:
        assert a in s,a;s=s.replace(a,b)
    return s
TRS=[("inst(R.choice(TR)","inst0(R.choice(TR)"),("A[","("),]
if K=='H':  # військо йде
    s=part('H','V');s=rp(s,[("inst(R.choice(TR)","inst0(R.choice(TR)"),("A['fco']","'fco'"),("b:CO(","b:CO("),("ground((-70,70,-14,120),150","state(v=(0,-1.15),jit=0);ground((-70,70,-24,120),150"),(",N_,1.",",0,1."),("inst('fco',(x+q,y+5.6,","inst('fco',(x+q,y-5.4,"),("for y in(2,15,28,41):","for y in(2,15,28,41,54):"),("camera((4.5,-22,11.5),(-1,16,2.6),32)","cams([(0,(6.5,-24,9.0),(-1,14,2.8)),(6,(1.5,-22,13.5),(0,17,2.4))],32)"),("        for y in(14,32,50)","        state(v=(0,-1.3),g='slow',jit=0)\n        for y in(14,32,50)"),("y+9,G(x,y+9)","y-9,G(x,y-9)")]);s=s.replace("blk(x,y,9,7,lambda b:CO('musk' if b%3 else 'pike'),0,1.,.98,1.35,G)","blk(x,y,9,7,lambda b:CO('musk' if b%3 else 'pike'),0,1.,.98,1.35)").replace(",3.6,G,.2)",",3.6,.2)");exec(s)
if K=='V':  # атака гусарів зверху
    s=part('V','S');i=s.index("    for x,y in((-8.5");j=s.index("    M=smoke_mats");exec(s[:i].replace("c=(1.5,-25,19)","").replace("if K=='V':","if 1:"))
    state(g='aim')
    for x,y in((-8.5,-7),(0,-8.5),(8.5,-7)):blk(x,y,11,2,lambda b:CO('aim')[:3]+'aim',N_,1.,.68,1.3);blk(x,y-4.6,9,5,lambda b:CO('musk' if b%2 else 'pike'),N_,1.,.85,1.2);inst('fco',(x,y-1.9,G(x,y)),0,1.3)
    for i in range(8):x=-12.6+i*3.6;inst0(A['wag'],(x,-4.6+J(.2),G(x,-4.6)),1.57+J(.1),1.)
    V0=6.2
    for cx,a in((-8,-.16),(1,.02),(10,.2)):
        for r_ in range(17):
            for i in range(5):y=22+r_*3.7+J(.9)+abs(i-2)*1.2;x=cx+(i-2)*1.75+J(.4)+math.sin(a)*y*.6;state(v=(-math.sin(a)*V0*.6,-V0),g='gal',jit=.03,fall=(.2,(2,4.8)) if r_<5 else 0,stop=(y+1.2-r_*.4)/V0 if r_<9 else None);inst(HC('hus'),(x,y,G(x,y)),J(.10)-a*.6,1.)
        state(v=(-math.sin(a)*V0*.6,-V0),jit=0);inst('fpl',(cx+math.sin(a)*17,30,G(cx,9)+.8),0,1.5)
    def halt(t):
        for m in MV:
            if m['m'].startswith('hus') and m['stop'] and t>m['stop'] and (m['ft'] is None or t<m['ft']):m['o'].rotation_euler.x+=.13*abs(math.sin((t-m['stop'])*3.4+m['ph']))
    ANI.append(halt);cams([(0,(4,-27,16),(.5,7,0)),(5,(-1.0,-24,20.5),(0,2.5,0))],31)
if K=='S':  # хан відходить
    s=part('S','N');i=s.index("    for x,y,rz,k in");exec(s[:i].replace("if K=='S':","if 1:"))
    state(g='slow',v=(0,1.0),jit=0)
    for x,y,rz,h in((-3.0,6.2,.15,'hblk'),(-1.0,5.2,-.1,'hgry'),(1.1,5.6,.1,'hblk'),(3.0,6.4,-.12,'hche')):inst('tat'+h,(x,y,G(x,y)),N_+rz,1.)
    state(v=(0,1.0),jit=0);inst('fta',(-2.0,7.0,G(-2,7)),0,1.4);inst('fta',(2.1,7.2,G(2,7)),0,1.3)
    for sd in(-1,1):
        for r_ in range(10):
            for i in range(15):x=sd*(6.0+i*1.9)+J(.5);y=6+r_*3.8+J(1.0)-i*.2;state(g='slow',v=(-sd*.10,1.35),jit=.08);inst(HC('tat'),(x,y,G(x,y)),N_+sd*.08+J(.1),1.)
        for q in(12,20):state(v=(0,1.35),jit=0);inst('fta',(sd*q,14,G(sd*q,18)+.6),0,1.5)
    cams([(0,(.6,-15,4.4),(0,9,3.4)),(8,(-.6,-13.6,5.6),(0,11,3.3))],36)
if K=='N':  # переправа в тумані
    s=part('N','U');i=s.index("    y=-8.\n");j=s.index("    TR=trees(5");s=s.replace("inst(R.choice(","inst0(R.choice(");i=s.index("    y=-8.\n");j=s.index("    TR=trees(5")
    s=s[:i]+"""    y=-8.
    while y<51:
        for sx in(-.62,.08,.72):
            if R.random()<.9:state(v=(0,-.85),jit=0);inst(CO(R.choice(('musk','musk','pike'))) if R.random()<.62 else R.choice(('pescy','pemusk')),(sx+J(.10),y+J(.25)+sx*.3,.18),J(.12),R.uniform(.94,1.05));MV[-1]['cv']=1
        y+=1.05
    for y in(-1.,12.,26.):state(v=(0,-.85),jit=0);inst('fco',(.9,y,.2),0,1.15);MV[-1]['cv']=1
    for y,sx in((2,2.2),(16,-2.2),(29,2.3)):inst0(A['wag'],(PX(y)+sx,y,-.35),J(1),1.)
"""+s[j:];s=rp(s,[("camera((-1.0,-14.5,7.6),(.8,9.5,.9),36)","cams([(0,(-1.6,-15.2,8.6),(.6,10,.9)),(9,(.4,-13.6,6.6),(1.0,9,.9))],36)")]);exec(s)
    def cv(t):
        for m in MV:
            if m.get('cv'):o=m['o'];y=o.location.y;o.location.x=m['p'][0]+PX(y);o.rotation_euler.z+=ang(y)
    ANI.append(cv)
if K=='U':
    s=part('U','M');s=s.replace("if K=='U':","if 1:").replace("inst(A['mace'],(0,0,1.0),.35,1)","mo=inst0(A['mace'],(0,0,1.0),.35,1)");exec(s);ANI.append(lambda t:setattr(mo,'rotation_euler',(0,.05*math.sin(t*.9),.35+t*.55)))
run()
