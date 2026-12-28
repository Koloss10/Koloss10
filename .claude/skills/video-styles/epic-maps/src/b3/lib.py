import bpy,math,random
from mathutils import Vector,Matrix,Euler
D=bpy.data;C=bpy.context
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o):C.scene.collection.objects.link(o);return o
def srgb(h):
    h=h.lstrip('#');f=lambda c:c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
def mat(n,col,rough=.6,sss=0,metal=0,emit=0,bump=0,bscale=40,coat=0,col2=None,cscale=4):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'] if 'Principled BSDF' in t.nodes else [x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]
    c=srgb(col);b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.12,.05,.03);b.inputs['Subsurface Scale'].default_value=.5
    if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=emit
    if bump or col2:
        tc=t.nodes.new('ShaderNodeTexCoord');n1=t.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=bscale;n1.inputs['Detail'].default_value=5;t.links.new(tc.outputs['Object'],n1.inputs['Vector'])
        if bump:
            bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;t.links.new(n1.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal'])
        if col2:
            n2=t.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=cscale;t.links.new(tc.outputs['Object'],n2.inputs['Vector']);r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.38;r.color_ramp.elements[1].position=.62;r.color_ramp.elements[0].color=c;r.color_ramp.elements[1].color=srgb(col2);t.links.new(n2.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color'])
    return m
def obj(name,v,f,m=None,smooth=True,par=None):
    me=D.meshes.new(name);me.from_pydata(v,[],f);me.update();o=link(D.objects.new(name,me))
    if m:me.materials.append(m)
    if smooth:me.shade_smooth()
    if par:o.parent=par
    return o
def ball(name,c,r,m=None,par=None,rot=None,seg=48):
    r=(r,r,r) if isinstance(r,(int,float)) else r;v=[];f=[];R=seg//2
    for i in range(R+1):
        a=math.pi*i/R
        for j in range(seg):
            b=2*math.pi*j/seg;v.append((math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)))
    for i in range(R):
        for j in range(seg):f.append((i*seg+j,(i+1)*seg+j,(i+1)*seg+(j+1)%seg,i*seg+(j+1)%seg))
    o=obj(name,v,f,m,True,par);o.location=c;o.scale=r
    if rot:o.rotation_euler=rot
    mod=o.modifiers.new('w','WELD');return o
def lathe(name,prof,m,par=None,seg=72,fn=None):
    v=[];f=[]
    for r,z in prof:
        for j in range(seg):
            a=2*math.pi*j/seg;p=(r*math.cos(a),r*math.sin(a),z);v.append(fn(*p) if fn else p)
    for i in range(len(prof)-1):
        for j in range(seg):f.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    return obj(name,v,f,m,True,par)
def tube(name,pts,r,m,par=None,radii=None,cyc=False,flat=None):
    cu=D.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=5;cu.resolution_u=12;cu.use_fill_caps=True
    s=cu.splines.new('BEZIER');s.bezier_points.add(len(pts)-1);s.use_cyclic_u=cyc
    for i,(p,b) in enumerate(zip(pts,s.bezier_points)):
        b.co=p;b.handle_left_type=b.handle_right_type='AUTO';b.radius=radii[i] if radii else 1
    if flat:cu.bevel_depth=0;cu.extrude=flat;cu.bevel_depth=r
    o=link(D.objects.new(name,cu));cu.materials.append(m)
    if par:o.parent=par
    return o
def box(name,c,s,m,par=None,bev=.03,rot=None):
    x,y,z=[a/2 for a in s];v=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj(name,v,f,m,True,par);o.location=c
    if rot:o.rotation_euler=rot
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;return o
def bake(o):
    C.view_layer.update();dg=C.evaluated_depsgraph_get();me=D.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();old=o.data;o.data=me;return o
def fuse(name,balls,vox=.028,smooth=14,cut=None,mats=()):
    """balls: (center, radii[, rot])"""
    v=[];f=[]
    for q in balls:
        o=ball('t',q[0],q[1],seg=40,rot=q[2] if len(q)>2 else None);C.view_layer.update();n=len(v);v+=[tuple(o.matrix_world@x.co) for x in o.data.vertices];f+=[tuple(i+n for i in p.vertices) for p in o.data.polygons];D.objects.remove(o)
    o=obj(name,v,f);
    for m in mats:o.data.materials.append(m)
    w=o.modifiers.new('w','WELD');r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;s=o.modifiers.new('s','SMOOTH');s.iterations=smooth;s.factor=.5
    if cut:
        b=o.modifiers.new('b','BOOLEAN');b.object=cut;b.operation='DIFFERENCE';b.solver='EXACT';b.material_mode='TRANSFER'
    bake(o)
    for p in o.data.polygons:p.use_smooth=True
    if cut:cut.hide_render=True
    return o
def fur(o,m,n,length,kids,dens=None,comb=(0,0,-.35),rad=.0045,rough=.012,clump=.35,seed=1):
    if m.name not in [x.name for x in o.data.materials if x]:o.data.materials.append(m)
    idx=[x.name if x else '' for x in o.data.materials].index(m.name)+1
    p=o.modifiers.new('fur','PARTICLE_SYSTEM');ps=o.particle_systems[-1];ps.seed=seed;s=ps.settings;s.type='HAIR';s.count=n;s.use_advanced_hair=True;s.hair_length=length;s.hair_step=4;s.render_step=3;s.display_step=3
    s.emit_from='FACE';s.use_modifier_stack=True;s.normal_factor=.012;s.object_align_factor=tuple(c*.02 for c in comb);s.factor_random=.004
    s.child_type='INTERPOLATED';s.rendered_child_count=kids;s.child_percent=2;s.child_length=1;s.clump_factor=clump;s.clump_shape=.2;s.roughness_1=rough*.4;s.roughness_2=rough;s.roughness_endpoint=rough*1.6
    s.root_radius=rad/.01;s.tip_radius=.15*rad/.01;s.radius_scale=.01;s.material=idx
    if dens:
        g=o.vertex_groups.new(name='d')
        for v in o.data.vertices:
            w=dens(o.matrix_world@v.co)
            if w>0:g.add([v.index],w,'REPLACE')
        ps.vertex_group_density='d';ps.vertex_group_length='d'
    return ps
