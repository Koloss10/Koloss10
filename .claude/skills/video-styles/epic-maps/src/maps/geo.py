import math,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor as T
import numpy as np;from PIL import Image
def tile(z,x,y):
    f=f'dl/{z}_{x}_{y}.png'
    if not os.path.exists(f):subprocess.run(['curl','-sf','-m','25','-o',f,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'])
    return f
X=lambda lo,z:(lo+180)/360*2**z
Y=lambda la,z:(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*2**z
def dem(lo0,lo1,la0,la1,z,name):
    x0,x1,y0,y1=X(lo0,z),X(lo1,z),Y(la1,z),Y(la0,z);xs=range(int(x0),int(x1)+1);ys=range(int(y0),int(y1)+1);print(name,len(xs)*len(ys))
    with T(8) as P:list(P.map(lambda q:tile(z,*q),[(x,y) for x in xs for y in ys]))
    A=np.zeros((256*len(ys),256*len(xs)),'f4')
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):a=np.asarray(Image.open(tile(z,x,y)).convert('RGB')).astype('f4');A[j*256:j*256+256,i*256:i*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    c=lambda v,o:int(round((v-o)*256));A=A[c(y0,ys[0]):c(y1,ys[0]),c(x0,xs[0]):c(x1,xs[0])];np.save('geo/'+name+'.npy',A);print(A.shape,A.min(),A.max())
dem(4.02,5.08,50.12,50.92,11,'road')
