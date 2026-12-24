# стискаємо довгі паузи, рівняємо гучність
import wave,numpy as np,json
D={}
for i in range(1,9):
    w=wave.open(f'v/v{i}.wav');sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4')/32768;n=sr//100;e=np.array([np.sqrt((a[k:k+n]**2).mean()) for k in range(0,len(a)-n,n)]);q=e<.012;keep=[];run=0
    for k,s in enumerate(q):
        run=run+1 if s else 0
        if run<=34:keep.append(a[k*n:k*n+n])
    b=np.concatenate(keep);v=b[np.abs(b)>.02];b=b*(.13/np.sqrt((v**2).mean()));m=int(sr*.01);b[:m]*=np.linspace(0,1,m);b[-m:]*=np.linspace(1,0,m)
    x=np.interp(np.arange(0,len(b),sr/48000),np.arange(len(b)),b);o=wave.open(f'v/v{i}_f.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(48000);o.writeframes((np.clip(x,-1,1)*32767).astype('i2').tobytes());D[f'v{i}']=round(len(x)/48000,2)
import subprocess,os
for k in D:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'v/{k}_f.wav','-af','atempo=1.05','-ar','48000','-ac','1','v/t.wav'],check=True);os.replace('v/t.wav',f'v/{k}_f.wav');w=wave.open(f'v/{k}_f.wav');D[k]=round(w.getnframes()/48000,2)
    x=np.frombuffer(w.readframes(w.getnframes()),'i2')/32768;F=[]
    for q in range(0,len(x)-2400,2400):
        z=x[q:q+2400]
        if z.std()<.05:continue
        c=np.correlate(z,z,'full')[2399:];l=c[192:800].argmax()+192
        if c[l]>.5*c[0]:F.append(48000/l)
    print(k,D[k],'f0',round(np.median(F)))
print(D,sum(D.values()));json.dump(D,open('vd.json','w'))
