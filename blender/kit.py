import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from lib import *
import numpy as np; from mathutils import noise as N, Matrix
TEST='test' in sys.argv; rnd=random.Random(5)
s=reset(); s.view_settings.view_transform='Khronos PBR Neutral'
def link(me,m,loc=(0,0,0),rot=(0,0,0),sc=1):
    me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; o=bpy.data.objects.new('o',me); o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3; s.collection.objects.link(o); return o
def fb(p,o=4): return N.fractal(Vector(p),1.0,2.0,o)
# ---- materials: a colour attribute carries cream / jam / crumb
def cream(name,rough=.42,sss=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='c'; t.links.new(a.outputs[0],b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.05,.022,.014); b.inputs['Subsurface Scale'].default_value=.6; sp=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(a.outputs[1],b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value=.12
    mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=rough; mr.inputs[4].default_value=.12; t.links.new(a.outputs[1],mr.inputs[0]); t.links.new(mr.outputs[0],b.inputs['Roughness'])
    c=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=95; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.65; v=t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=70; t.links.new(c.outputs['Object'],n.inputs[0]); t.links.new(c.outputs['Object'],v.inputs[0]); mx=t.nodes.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=.35; t.links.new(v.outputs[0],mx.inputs[0]); t.links.new(n.outputs[0],mx.inputs[2]); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.38; bu.inputs['Distance'].default_value=.006; t.links.new(mx.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal']); return m
def paint(me,cols):
    a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.asarray(cols,np.float32).ravel())
import bmesh
def fixn(me,weld=False):
    b=bmesh.new(); b.from_mesh(me)
    if weld:
        pass
    bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.update(); print('edges open',sum(1 for e in me.edges if False))
L=lambda h:np.array(lin(h)[:3])
def mixc(a,b,t): t=max(0,min(1,t)); return a*(1-t)+b*t
RED=L('#b3101f'); 
# ---- the pop: churned body, jam ripple, fruit pieces, a real bite
def pop(base,loc,rot,seed,bite=None,jam=RED,dark=None,sc=1,frag=('#f7b9a4','#d3202c','#c4101f','#a30b18')):
    W,H,D=.235,.47,.115; vs=[];cs=[];fs=[]; B=L(base); B2=mixc(B,L('#ffffff'),.4); bits=[(rnd.uniform(-.17,.17),rnd.uniform(-.36,.36),rnd.uniform(.028,.05),rnd.uniform(0,6)) for _ in range(17)]
    n1=(70,140,34) if TEST else (190,380,84); key={}; R3=(.125,.13,.098); inn=(W-R3[0],H-R3[1],D-R3[2])
    def vert(u,v,wz):
        k=(round(u*1e4),round(v*1e4),round(wz*1e4))
        if k in key: return key[k]
        q=Vector((u*W,v*H,wz*D)); c=Vector([max(-inn[i],min(inn[i],q[i])) for i in range(3)]); d=q-c; e=Vector([d[i]/R3[i] for i in range(3)]); l=e.length
        # cube corner to sphere, evenly spread
        if l>1e-6:
            m=max(abs(e.x),abs(e.y),abs(e.z)); f=e*(m/l) if l>0 else e; n=e.normalized(); p=c+Vector([n[i]*R3[i]*m for i in range(3)])
        else: p=q; n=Vector((0,0,1 if wz>0 else -1))
        p.z*=1-.1*(p.x/W)**2-.06*(p.y/H)**4; key[k]=len(vs); vs.append(p); cs.append(n); return key[k]
    for ax in range(3):
        o=[(1,2),(0,2),(0,1)][ax]
        for sg in (-1,1):
            A_,B_=n1[o[0]],n1[o[1]]
            def P(i,j):
                t=[0,0,0]; t[ax]=sg; t[o[0]]=2*i/A_-1; t[o[1]]=2*j/B_-1; return vert(*t)
            for i in range(A_):
                for j in range(B_):
                    f=(P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)); fs.append(f if (sg>0)==(ax!=1) else f[::-1])
    nor=cs; cs=[]; src=vs; vs=[]
    for p0,n in zip(src,nor):
        for _ in (0,):
            p=p0.copy(); x,y,z=p
            w=fb((x*2.4+seed,y*2.4,z*3))*.11; sw=y*7+w*22+x*2.2; rid=abs(((sw)%1)-.5)*2; churn=.0055*(rid**2.2)+.010*fb((x*7+seed,y*13,z*7+3))+.0035*fb((x*30,y*44+seed,z*30)); por=N.voronoi(Vector((x*34+seed,y*34,z*34)))[0][0]; churn-=.007*max(0,.24-por)/.24
            r=fb((x*3.1-seed,y*8.5+w*16,z*3.1+9),3); jm=max(0,min(1,(r-.17)*7)); col=mixc(B,B2,.5+fb((x*5,y*9,z*5+seed))*1.1); g=.0
            churn-=.010*jm; g=jm*.9; col=mixc(col,jam,jm*.95)
            if z>0:
                for bx,by,br,ba in bits:
                    dx,dy=x-bx,y-by; dd=math.hypot(dx*math.cos(ba)+dy*math.sin(ba),(-dx*math.sin(ba)+dy*math.cos(ba))*1.35)/br*(1+.18*fb((x*40,y*40,bx*9)))
                    if dd<1: 
                        core=mixc(L(frag[0]),L(frag[1]),dd*1.5-.2); fib=.5+.5*math.sin(math.atan2(dy,dx)*22); col=mixc(core,mixc(L(frag[2]),core,.4),fib*.35) if dd<.86 else L(frag[3]); g=.95; churn+=.012*(1-dd**4)
            edge=(dark or 0)-.085*abs(math.cos(x*15+seed))**.45*(.55+.45*math.sin(x*9+z*6+seed))-.02*math.sin(z*20)
            if dark and y>edge:
                e=y-edge; col=L('#3a1608'); g=.75; churn=.017*min(1,(e/.02)**.5)+.003*fb((x*9,y*9,z*9+seed))
            p+=n*churn
            vs.append(p); cs.append((*col,g))
    me=bpy.data.meshes.new('pop'); me.from_pydata(vs,[],fs); fixn(me); paint(me,cs); o=link(me,cream('cream%d'%seed,.46,.4),loc,rot,sc)
    if bite:
        o.data.materials.append(o.data.materials[0])
        for bi,bb in enumerate(bite):
            nA,nB=(90,60) if TEST else (260,170); cv=[];cc=[];cf=[]
            for j in range(nB+1):
                ph=-math.pi/2+math.pi*j/nB
                for i in range(nA):
                    th=2*math.pi*i/nA; d=Vector((math.cos(ph)*math.cos(th),math.cos(ph)*math.sin(th),math.sin(ph))); tooth=abs(math.sin(th*bb[4]/2))**.6; q=Vector((bb[0],bb[1],bb[2]))+Vector((d.x*bb[3],d.y*bb[3],d.z*bb[3]*1.5))*(.9+.1*tooth); f=fb((q.x*16+seed,q.y*16,q.z*16))*.012+fb((q.x*48,q.y*48,q.z*20))*.006; q+=d*f; r=fb((q.x*4,q.y*6,q.z*15+seed)); jm=max(0,min(1,(r-.13)*6)); cv.append(q); cc.append((*mixc(mixc(B2,L('#ffffff'),.35+fb((q.x*9,q.y*9,q.z*9))),jam,jm*.9),jm*.6))
            for j in range(1,nB-1):
                for i in range(nA): a=j*nA+i;b=j*nA+(i+1)%nA; cf.append((a,b,b+nA,a+nA))
            for i in range(nA): cf.append((0,nA+(i+1)%nA,nA+i)); cf.append((nB*nA,(nB-1)*nA+i,(nB-1)*nA+(i+1)%nA))
            use=sorted({q for f in cf for q in f}); mp={q:i for i,q in enumerate(use)}; cv=[cv[q] for q in use]; cc=[cc[q] for q in use]; cf=[tuple(mp[q] for q in f) for f in cf]
            cm=bpy.data.meshes.new('cut'); cm.from_pydata(cv,[],cf); fixn(cm,True); paint(cm,cc); co=link(cm,o.data.materials[0]); bpy.context.view_layer.update(); co.parent=o; co.hide_render=True; co.hide_viewport=False; bo=o.modifiers.new('bite','BOOLEAN'); bo.object=co; bo.operation='DIFFERENCE'; bo.solver='MANIFOLD'; dg=bpy.context.evaluated_depsgraph_get(); n=len(o.evaluated_get(dg).data.vertices); print('after bite',n)
            if n<100: bo.solver='EXACT'; dg=bpy.context.evaluated_depsgraph_get(); print('exact',len(o.evaluated_get(dg).data.vertices))
    # stick, sanded birch
    st=bpy.data.materials.new('w'); st.use_nodes=True; t=st.node_tree; b=t.nodes['Principled BSDF']; c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26,1.6,26); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=5; n.inputs['Detail'].default_value=9; r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=lin('#c98f55'); r.color_ramp.elements[1].color=lin('#f0cf9c'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.62; t.links.new(c.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs[0]); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.002; t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    bm=bpy.data.curves.new('sk','CURVE'); bm.dimensions='2D'; bm.fill_mode='BOTH'; bm.extrude=.0125; bm.bevel_depth=.005; bm.bevel_resolution=3; sp=bm.splines.new('POLY'); pts=[(.05*math.cos(a),-.72-.05*math.sin(a)*1) for a in [math.pi*k/20 for k in range(21)]]+[(-.05,-.2),(.05,-.2)]; sp.points.add(len(pts)-1); [setattr(q,'co',(x,y,0,1)) for q,(x,y) in zip(sp.points,pts)]; sp.use_cyclic_u=True; k=bpy.data.objects.new('sk',bm); bm.materials.append(st); s.collection.objects.link(k); k.parent=o; return o
# ---- strawberries (same recipe as the portfolio, more seeds and a wet skin)
def berry(loc,rot,sc):
    seeds=[]; 
    for i in range(190):
        y=.88-i/189*1.84; a=i*2.39996; r=math.sqrt(max(0,1-y*y)); 
        if y>-.97: seeds.append(Vector((math.cos(a)*r,y,math.sin(a)*r)))
    from mathutils.kdtree import KDTree
    kd=KDTree(len(seeds)); [kd.insert(q,i) for i,q in enumerate(seeds)]; kd.balance()
    def shp(d): y=d.y; r=(.86+.16*y)*(1-.1*max(y,0)**4); return Vector((d.x*r,y*1.14-.2*max(y,0)**6,d.z*r))
    A,Bn=(120,90) if TEST else (260,200); vs=[];fs=[];cs=[]
    for j in range(Bn+1):
        ph=-math.pi/2+math.pi*j/Bn
        for i in range(A):
            th=2*math.pi*i/A; d=Vector((math.cos(ph)*math.cos(th),math.sin(ph),math.cos(ph)*math.sin(th))); q=kd.find(d)[2]; m=math.exp(-(q*q)/.0062); v=shp(d)*(1-m*.062+.012*fb(d*2.2)); vs.append(v); cs.append((*mixc(mixc(L('#d10f1b'),L('#8f0510'),.5+fb(d*1.7)*1.2),L('#f2b39a'),max(0,(d.y-.8)*4)),1))
    for j in range(Bn):
        for i in range(A): a=j*A+i;b=j*A+(i+1)%A; fs.append((a,b,b+A,a+A))
    me=bpy.data.meshes.new('b'); me.from_pydata(vs,[],fs); paint(me,cs); m=cream('skin',.3,.12); o=link(me,m,loc,rot,sc); sm=mat('seed','#e8b74c',.35); bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.034); u=bpy.context.object; ume=u.data; ume.materials.append(sm); bpy.data.objects.remove(u)
    for q in seeds:
        k=bpy.data.objects.new('s',ume); s.collection.objects.link(k); k.parent=o; k.location=shp(q)*.965; k.rotation_mode='QUATERNION'; k.rotation_quaternion=q.to_track_quat('Z','Y'); k.scale=(.7,1.2,.6)
    gm=mat('leaf','#3f7f22',.5,Subsurface_Weight=.15)
    for i in range(10):
        vs=[];fs=[]; 
        for a in range(17):
            t=a/16; w=max(0,math.sin(t**.72*math.pi))*.17
            for b in range(7): x=(b/6-.5)*2*w; vs.append((x,.05+.24*math.sin(t*2.6)-abs(x)*.5+.01*math.sin(t*30),t*.92))
        for a in range(16):
            for b in range(6): c=a*7+b; fs.append((c,c+1,c+8,c+7))
        me=bpy.data.meshes.new('l'); me.from_pydata(vs,[],fs); f=link(me,gm); f.parent=o; f.location=(0,.86,0); f.rotation_euler=(0,i/10*6.283+(i%2)*.2,0); f.scale=(.9+(i%3)*.12,)*3
    bpy.ops.mesh.primitive_cylinder_add(radius=.045,depth=.42,vertices=16); k=bpy.context.object; k.data.materials.append(gm); k.parent=o; k.location=(0,1.08,0); k.rotation_euler=(1.4,0,.2); return o
# ---- bed of strawberry cream, spread with a spatula
def bed():
    n=260 if TEST else 620; S=3.4; vs=[];cs=[];fs=[]; P1,P2=L('#ffb3b6'),L('#ffe3de')
    for j in range(n+1):
        for i in range(n+1):
            x=(i/n-.5)*S; y=(j/n-.5)*S; w=fb((x*1.1+3,y*1.1,0))*.5; q=y+w*.7+math.sin(x*1.7)*.12; b=q*3.4; f=b-math.floor(b); h=.085*(f**2.2)*((1-f)/.07 if f>.93 else 1)+.03*fb((x*2.6,q*24,1))+.07*w+.012*fb((x*9,y*40,2)); r=max(0,min(1,(fb((x*1.3+7,q*5,3))-.12)*5)); h-=.03*r; vs.append((x,y,h)); cs.append((*mixc(mixc(P1,P2,.5+fb((x*2,y*2,5))),L('#c21a2c'),r*.9),r*.85))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1))
    me=bpy.data.meshes.new('bed'); me.from_pydata(vs,[],fs); paint(me,cs); return link(me,cream('bedc',.4,.4),(0,0,-.17))
if __name__=='__main__':
    bed()
    pop('#f8a3ac',(-.34,.02,.03),(.1,-.06,.16),3,bite=[(.25,.46,.0,.2,13),(.06,.56,.0,.15,11)])
    pop('#fff0dc',(.3,-.02,.05),(.08,.08,-.13),11,jam=L('#a60e1e'),dark=.1)
    for l,r,k in (((-.78,-.42,.05),(1.0,.3,.7),.17),((.83,.45,.05),(1.2,-.4,-2.3),.19),((-.02,-.66,.03),(1.3,.2,2.1),.14),((-.8,.56,.04),(.9,0,-.9),.15),((.78,-.55,.03),(1.1,.6,.4),.13)): berry(l,r,k)
    world('venice_sunset_1k.hdr',.55,1.2); area((-1.6,1.5,2.4),(0,0,0),1.3,62,'#fff6ee'); area((2.2,-.4,1.2),(0,0,0),.6,16,'#ffd9e2'); area((0,2.6,.8),(0,0,.1),1.6,20,'#ffffff')
    cam((0,-.75,3.1),(0,-.06,0),55,5.6,(0,.05,.14)); W=700 if TEST else 1800; render('%s.png'%('t' if TEST else 'pop'),W,int(W*.8),24 if TEST else 60,.25,'AgX - Medium High Contrast'); print('DONE')
