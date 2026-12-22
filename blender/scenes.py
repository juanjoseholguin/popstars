import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from pops import *
O=R+'out/'; import os; os.makedirs(O,exist_ok=True); name=sys.argv[1]; LK='None'
def go(w,h,spp,exp=-.15,look=LK):
    if TEST: w,h,spp=w//2,h//2,14
    s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=8; s.cycles.transmission_bounces=6
    render(O+name+('_t' if TEST else '')+'.png',w,h,spp,exp,look); print('DONE')
bite=[(.215,.43,.0,.19,13),(.02,.545,.0,.15,11)]
def fl(k,loc,rot,b=None,sc=1): return make(k,loc,rot,seed={'strawberry':3,'mango':7,'berry':19,'coconut':11,'pistachio':23}[k],bite=b,sc=sc,nx=None if name.startswith(('cut_','macro')) else (120 if TEST else 300))
def soft(): world('venice_sunset_1k.hdr',.34,1.2); area((-1.6,1.5,2.4),(0,0,0),1.3,64,'#fff3e6'); area((2.2,-.4,1.6),(0,0,0),1.2,24,'#ffe9df'); area((0,2.6,.8),(0,0,.1),1.6,20,'#ffffff')
def catcher(z,col): m=mat('fl',col,.6); return plane(m,30,z)
if name.startswith('cut_'):
    k=name[4:]; fl(k,(0,.12,0),(.06,-.05,0),None); s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; soft(); cam((0,-.35,3.2),(0,0,0),76); go(750,1250,28)
elif name=='bed': bed(); soft(); [berry(l,r,k) for l,r,k in (((-.86,.42,.05),(1.0,.3,.7),.17),((.8,-.4,.05),(1.2,-.4,-2.3),.19))]; cam((0,-.75,3.1),(0,-.06,0),50); go(2000,1254,40)
elif name=='row':
    catcher(-.13,'#f3a5ae'); 
    for i,k in enumerate(['mango','strawberry','coconut','berry','pistachio']): fl(k,((i-2)*.6,.1+(.05 if i%2 else -.05),0),(0,0,(-.05,.04,-.02,.05,-.04)[i]),bite if i==1 else None)
    soft(); cam((0,-.5,4.2),(0,-.03,0),50); go(2000,1126,40)
elif name=='macro': bed(); fl('strawberry',(0,-.2,.03),(.1,-.06,.12),bite); berry((-.52,.42,.06),(1.0,.3,.7),.17); soft(); cam((.55,-.5,1.35),(.02,.12,.05),58,4.5,(.08,.2,.12)); go(2000,1328,40)
elif name=='ice':
    m=mat('ice','#ffffff',.035,Transmission_Weight=1,IOR=1.31); plane(mat('fl','#eaf6ff',.6,emit=.55),30,-.32); meshes=[]
    for q in range(6):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.14,segments=3,affect='EDGES'); bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=1); [setattr(v,'co',v.co*(1+.12*fb(v.co*2+Vector((q*5,0,0))))) for v in bm.verts]; me=bpy.data.meshes.new('i'); bm.to_mesh(me); me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; meshes.append(me)
    for i in range(420): o=bpy.data.objects.new('i',rnd.choice(meshes)); o.location=(rnd.uniform(-1.7,1.7),rnd.uniform(-1.2,1.2),rnd.uniform(-.3,-.1)); o.rotation_euler=[rnd.uniform(0,6) for _ in range(3)]; o.scale=(rnd.uniform(.1,.17),)*3; s.collection.objects.link(o)
    for k,l,r,b in (('strawberry',(-.62,.06,.08),(.1,-.08,.3),bite),('coconut',(0,-.02,.12),(.05,.06,-.12),None),('mango',(.62,.08,.09),(.08,.1,-.42),None)): fl(k,l,r,b)
    for l,r,k in (((-.98,-.48,.08),(1.0,.3,.7),.15),((.36,.62,.08),(1.2,-.4,-2.3),.14),((.95,-.5,.08),(1.1,.6,.4),.16)): berry(l,r,k)
    soft(); area((0,0,3.5),(0,0,0),3.5,70); cam((0,-1.1,3.0),(0,-.03,0),52,5.6,(0,0,.14)); go(2000,1254,40)
def img(path,r=.55):
    m=bpy.data.materials.new('im'); m.use_nodes=True; t=m.node_tree; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path); t.links.new(i.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); t.nodes['Principled BSDF'].inputs['Roughness'].default_value=r; return m
def quad(c,m): # c: four corners bl br tr tl
    me=bpy.data.meshes.new('q'); me.from_pydata([Vector(p) for p in c],[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(m); o=bpy.data.objects.new('q',me); s.collection.objects.link(o); return o
def box(loc,rot,w=.92,h=1.12,d=.42):
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e); A=O+'../lab/'; f=img(A+'front.png'); g=img(A+'side.png'); t=img(A+'top.png'); w/=2;d/=2
    for c,m in ((((-w,-d,0),(w,-d,0),(w,-d,h),(-w,-d,h)),f),(((w,-d,0),(w,d,0),(w,d,h),(w,-d,h)),g),(((-w,d,0),(-w,-d,0),(-w,-d,h),(-w,d,h)),g),(((w,d,0),(-w,d,0),(-w,d,h),(w,d,h)),f),(((-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)),t)): quad(c,m).parent=e
    e.location=loc; e.rotation_euler=(0,0,rot); return e
if name=='box':
    m=mat('sw','#e98f9b',.6); me=bpy.data.meshes.new('sweep'); prof=[(-6,0),(1.2,0)]+[(1.2+1.2*math.sin(a*math.pi/40),1.2-1.2*math.cos(a*math.pi/40)) for a in range(1,21)]+[(2.4,8)]; vs=[(x,y,z) for y,z in prof for x in(-9,9)]; me.from_pydata(vs,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]); link(me,m)
    box((-.42,.1,0),.38); box((.72,.55,0),-.3)
    a=fl('coconut',(.62,-.42,.62),(1.42,0,-.16)); a.location=(.6,-.3,.135); a.rotation_euler=(.0,0,.9)
    b=fl('strawberry',(0,0,0),(0,0,0),bite); b.location=(-.1,-.85,.135); b.rotation_euler=(0,0,1.25)
    for l,r,k in (((-.98,-.5,.13),(1.0,.3,.7),.15),((1.25,-.55,.12),(1.2,-.4,-2.3),.14)): berry(l,r,k)
    world('venice_sunset_1k.hdr',.55,.6); area((-2.6,-2.2,3.4),(0,0,.4),1.4,190,'#fff4ea'); area((3,-1.5,1.6),(0,0,.4),1.2,40,'#ffe3e8'); cam((.1,-4.6,1.75),(.1,0,.5),62,5.6,(-.3,-.35,.5)); go(2000,1440,40,.0)
elif name=='street':
    br=mat('b','#ffffff',.9); tex(br,R+'tex/brick_diffuse.jpg',scale=.42); [setattr(q.inputs['Rotation'],'default_value',(math.pi/2,0,0)) for q in br.node_tree.nodes if q.type=='MAPPING']; quad(((-6,0,-1),(6,0,-1),(6,0,5),(-6,0,5)),br)
    for i in range(3): x=(i-1)*1.25; o=quad(((x-.58,-.012-.004*i,.72),(x+.58,-.012-.004*i,.72),(x+.58,-.012-.004*i,2.36),(x-.58,-.012-.004*i,2.36)),img(O+'../lab/poster%d.png'%i,.75)); o.rotation_euler=(0,(.006,-.008,.005)[i],0)
    w=mat('pv','#8d8781',.85); quad(((-6,-6,0),(6,-6,0),(6,0,0),(-6,0,0)),w); world('venice_sunset_1k.hdr',.5,2); sun((.95,.35,.5),3.6,.02,'#ffe9cf'); cam((-1.3,-4.7,1.35),(.05,0,1.45),40); go(2000,1254,40,0)

if name=='pop':
    bed(); fl('strawberry',(-.34,.02,.03),(.1,-.06,.16),bite); fl('coconut',(.3,-.02,.05),(.08,.08,-.13))
    for l,r,k in (((-.78,-.42,.05),(1.0,.3,.7),.17),((.83,.45,.05),(1.2,-.4,-2.3),.19),((-.02,-.66,.03),(1.3,.2,2.1),.14),((-.8,.56,.04),(.9,0,-.9),.15),((.78,-.55,.03),(1.1,.6,.4),.13)): berry(l,r,k)
    soft(); cam((0,-.75,3.1),(0,-.06,0),55,5.6,(0,.05,.14)); go(1500,1200,28)
