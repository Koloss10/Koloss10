import sys,os;sys.path.insert(0,__import__('os').environ['VIDEO_ROOT']+'/mix');os.chdir(__import__('os').environ['VIDEO_ROOT']+'/mix')
from kit import *
import time,json
from bpy_extras.object_utils import world_to_camera_view as W2C
BE=__import__('os').environ['VIDEO_ROOT']+'/be/';T0=time.time();R=random.Random(3)
with D.libraries.load(BE+'mod.blend') as(x_,y_):y_.meshes=list(x_.meshes)
A={m.name.split('.')[0]:m for m in y_.meshes};PR={}
def tag(k,p):PR[k]=tuple(map(float,p))
def cam2(l,t,lens):return camera(l,t,lens)
def rend(n):
    C.view_layer.update();json.dump({k:[*(lambda c:(c.x,1-c.y))(W2C(S,S.camera,Vector(v)))] for k,v in PR.items()},open(BE+n+'.json','w'));S.render.filepath=BE+n+'.png';bpy.ops.render.render(write_still=True);print(n,round(time.time()-T0,1),flush=True)
CO=lambda q:A['co%d%s'%(R.choice((0,0,1,2,2,3)),q)]
