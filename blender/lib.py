import bpy,math,random,numpy as np
from mathutils import Vector
R=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
WAYS={ # upper, accent, sole, lining, stack, width, glow
 'Ghost':('#f3f4f2','#c8ff00','#fbfbf9','#e3e6e2',1.0,1.0,0),
 'Volt':('#f7f8f5','#0b0c0a','#c6ff00','#d9ddd4',1.45,1.06,.35),
 'Static':('#c9ced3','#ff3d8b','#f4f5f6','#23262a',1.15,1.0,0),
 'Ember':('#ff5a1f','#ffffff','#fff4ea','#2a1712',.8,.97,0),
 'Tide':('#2f6bff','#c8ff00','#eef3ff','#10204d',1.25,1.0,0),
 'Null':('#17181a','#c8ff00','#1f2123','#0d0e0f',1.6,1.08,0)}
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return [((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c]+[1]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.use_denoising=True; s.view_settings.view_transform='AgX'; return s
def mat(name,col='#ffffff',r=.5,metal=0,emit=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def tex(m,path,sock='Base Color',nc=False,scale=1,normal=0):
    t=m.node_tree; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path,check_existing=True)
    if nc: i.image.colorspace_settings.name='Non-Color'
    c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(c.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],i.inputs[0]); b=t.nodes['Principled BSDF']
    if normal:
        n=t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value=normal; n.inputs['Distance'].default_value=.004; t.links.new(i.outputs[0],n.inputs['Height']); t.links.new(n.outputs[0],b.inputs['Normal'])
    else: t.links.new(i.outputs[0],b.inputs[sock])
_mesh=None
def shoe(way,loc=(0,0,0),rot=0,mirror=False,tilt=(0,0),scale=1):
    up,ac,so,li,stack,wid,glow=WAYS[way]
    if 'ShoeBase' not in bpy.data.objects:
        bpy.ops.import_scene.gltf(filepath=R+'ref/shoe.glb'); o=bpy.data.objects['Shoe']; o.name='ShoeBase'; mw=o.matrix_world.copy(); o.parent=None; o.data.transform(mw); o.matrix_world.identity(); o.hide_render=True; o.hide_viewport=True
        v=np.array([x.co for x in o.data.vertices]); c=(v.max(0)+v.min(0))/2; o.data.transform(__import__('mathutils').Matrix.Translation((-c[0],-c[1],-v[:,2].min())))
    base=bpy.data.objects['ShoeBase']; me=base.data.copy(); o=bpy.data.objects.new('S_'+way,me); bpy.context.scene.collection.objects.link(o)
    H=.034
    for x in me.vertices:
        z=x.co.z; x.co.z= z*stack if z<H else z+H*(stack-1); x.co.y*=wid
    m=base.data.materials[0].copy(); t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    mk=t.nodes.new('ShaderNodeTexImage'); mk.image=bpy.data.images.load(R+'ref/mask.png',check_existing=True); mk.image.colorspace_settings.name='Non-Color'
    de=t.nodes.new('ShaderNodeTexImage'); de.image=bpy.data.images.load(R+'ref/detail.png',check_existing=True); de.image.colorspace_settings.name='Non-Color'
    sp=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(mk.outputs[0],sp.inputs[0]); prev=None
    for col,ch in ((up,0),(ac,1),(so,2)):
        x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; t.links.new(sp.outputs[ch],x.inputs[0]); x.inputs[6].default_value=lin(li)
        if prev: t.links.new(prev.outputs[2],x.inputs[6])
        x.inputs[7].default_value=lin(col); prev=x
    ramp=t.nodes.new('ShaderNodeMapRange'); ramp.inputs[1].default_value=.2; ramp.inputs[2].default_value=.8; ramp.inputs[3].default_value=.72; ramp.inputs[4].default_value=1.18; t.links.new(de.outputs[0],ramp.inputs[0])
    vm=t.nodes.new('ShaderNodeVectorMath'); vm.operation='SCALE'; t.links.new(prev.outputs[2],vm.inputs[0]); t.links.new(ramp.outputs[0],vm.inputs['Scale']); 
    for l in list(b.inputs['Base Color'].links): t.links.remove(l)
    t.links.new(vm.outputs[0],b.inputs['Base Color'])
    for q in t.nodes:
        if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith('normal'): q.image=bpy.data.images.load(R+'ref/normal_clean.png',check_existing=True); q.image.colorspace_settings.name='Non-Color'
    if glow:
        mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=glow*2; t.links.new(sp.outputs[2],mu.inputs[0]); b.inputs['Emission Color'].default_value=lin(so); t.links.new(mu.outputs[0],b.inputs['Emission Strength'])
    me.materials.clear(); me.materials.append(m)
    if len(me.materials)<1: pass
    for p in me.polygons: p.material_index=0
    o.scale=(scale,-scale if mirror else scale,scale); o.rotation_euler=(tilt[0],tilt[1],rot); o.location=loc; return o
def plane(m,s=6,z=0): bpy.ops.mesh.primitive_plane_add(size=s,location=(0,0,z)); o=bpy.context.object; o.data.materials.append(m); return o
def world(hdr=None,strength=1,rot=0,col='#ffffff'):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; b=t.nodes['Background']; b.inputs[1].default_value=strength; b.inputs[0].default_value=lin(col)
    if hdr:
        e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(R+'tex/'+hdr); c=t.nodes.new('ShaderNodeTexCoord'); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,rot); t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0])
def area(loc,to,size,power,col='#ffffff'):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=lin(col)[:3]; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def sun(rot,power,ang=.01,col='#ffffff'):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.angle=ang; l.color=lin(col)[:3]; o=bpy.data.objects.new('s',l); o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o)
def cam(loc,to,lens=50,f=0,focus=None,roll=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_start=.001; o=bpy.data.objects.new('c',c); o.location=loc; q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler(); o.rotation_euler.rotate_axis('Z',roll); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
def render(path,w,h,spp=48,exp=0,look='None'):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.view_settings.exposure=exp
    s.view_settings.look=look; s.render.image_settings.file_format='PNG'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
