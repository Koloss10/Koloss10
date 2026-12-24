import cv2,glob,json,numpy as np
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml');p2=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml');F={};s=Image.new('RGB',(1500,1100));d=ImageDraw.Draw(s)
for n,f in enumerate(sorted(glob.glob('por/*.img'))):
    k=f[4:7];a=Image.open(f).convert('RGB');a.thumbnail((900,1300));a.save(f'por/{k}_s.png');g=cv2.equalizeHist(np.asarray(a.convert('L')));r=[tuple(map(int,q)) for q in c.detectMultiScale(g,1.05,4,minSize=(int(a.width*.09),)*2)] or [tuple(map(int,q)) for q in p2.detectMultiScale(g,1.05,3)]
    F[k]=r;b=a.copy();e=ImageDraw.Draw(b);[e.rectangle((x,y,x+w,y+h),outline='red',width=6) for x,y,w,h in r];z=b.size;b.thumbnail((205,335));s.paste(b,(n%7*214,n//7*365+16));d.text((n%7*214,n//7*365),f'{k} {z}',fill='yellow')
json.dump(F,open('face.json','w'));s.save('q.png');print({k:v for k,v in F.items()})
