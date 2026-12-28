"""паузи, гучність, висота голосу: trim.py f1|f2 темп"""
import sys,glob,os,wave,json,subprocess,numpy as np
K,TP=sys.argv[1],sys.argv[2];os.chdir(__import__('os').environ['VIDEO_ROOT']+'/'+K);D={}
for f in sorted(q for q in glob.glob('v/v?.wav')):
    k=f[2:4];w=wave.open(f);sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4')/32768
    if w.getnchannels()==2:a=a[::2]
    n=sr//100;e=np.array([np.sqrt((a[i:i+n]**2).mean()) for i in range(0,len(a)-n,n)]);keep=[];run=0
    for i,s in enumerate(e<.012):
        run=run+1 if s else 0
        if run<=42:keep.append(a[i*n:i*n+n])
    b=np.concatenate(keep);v=b[np.abs(b)>.02];b=b*(.13/np.sqrt((v**2).mean()));m=int(sr*.01);b[:m]*=np.linspace(0,1,m);b[-m:]*=np.linspace(1,0,m);o=wave.open('v/t0.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(b,-1,1)*32767).astype('i2').tobytes());o.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i','v/t0.wav','-af',f'atempo={TP}','-ar','48000','-ac','1',f'v/{k}_f.wav'],check=True);w=wave.open(f'v/{k}_f.wav');D[k]=round(w.getnframes()/48000,2);x=np.frombuffer(w.readframes(w.getnframes()),'i2')/32768;F=[]
    for q in range(0,len(x)-2400,2400):
        z=x[q:q+2400]
        if z.std()<.05:continue
        c=np.correlate(z,z,'full')[2399:];l=c[192:800].argmax()+192
        if c[l]>.5*c[0]:F.append(48000/l)
    q=np.array([np.sqrt((x[i:i+480]**2).mean()) for i in range(0,len(x)-480,480)])<.014;gp=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]:j+=1
        if j-i>=12 and i>5:gp.append((round(i/100,2),round(j/100,2)))
        i=max(j,i+1)
    print(k,D[k],'f0',round(np.median(F)),gp)
print(round(sum(D.values()),1));json.dump(D,open('vd.json','w'))
