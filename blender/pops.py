# Five pops, five recipes. Each flavour has its own fruit, cut the way a shop would cut it.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
import numpy as np
try:
    bpy.ops.preferences.addon_enable(module='cycles'); _p=bpy.context.preferences.addons['cycles'].preferences; _p.compute_device_type='OPTIX'; _p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in _p.devices]; bpy.context.scene.cycles.device='GPU'
except Exception as e: print('cpu',e)
_perm=np.random.RandomState(4).permutation(512); _perm=np.concatenate([_perm,_perm,_perm]); _g=np.random.RandomState(9).normal(size=(512,3)); _g/=np.linalg.norm(_g,axis=1)[:,None]
def noise(x,y,z=0.):
    x,y,z=np.broadcast_arrays(np.asarray(x,float),y,z); i=[np.floor(a).astype(int) for a in (x,y,z)]; f=[a-b for a,b in zip((x,y,z),i)]; u=[t*t*t*(t*(t*6-15)+10) for t in f]; out=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                h=_perm[(_perm[(_perm[(i[0]+a)&511]+i[1]+b)&511]+i[2]+c)&511]&511; g=_g[h]; d=g[...,0]*(f[0]-a)+g[...,1]*(f[1]-b)+g[...,2]*(f[2]-c); out=out+d*(u[0] if a else 1-u[0])*(u[1] if b else 1-u[1])*(u[2] if c else 1-u[2])
    return out*1.5
def fbm(x,y,z=0.,o=4): return sum(noise(x*2**k+k*7.3,y*2**k,z*2**k)/2**k for k in range(o))
def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1); return t*t*(3-2*t)
def lay(c,col,m): return c*(1-m[:,None])+np.asarray(col)*m[:,None]
W,H,D=.235,.47,.105
def body(nx=460):
    """Moulded block: rounded slab with a slightly domed top, as one closed mesh."""
    ny=int(nx*H/W); nz=int(nx*D/W); R=np.array((.085,.085,.07)); inn=np.array((W,H,D))-R; P=[];F=[];o=0
    for ax in range(3):
        a,b=[(1,2),(0,2),(0,1)][ax]; na,nb=[(ny,nz),(nx,nz),(nx,ny)][ax]; hs=np.array((W,H,D))
        for sg in(-1,1):
            u,v=np.meshgrid(np.linspace(-1,1,na+1),np.linspace(-1,1,nb+1),indexing='ij'); q=np.zeros(u.shape+(3,)); q[...,ax]=sg; q[...,a]=u; q[...,b]=v; P.append((q*hs).reshape(-1,3)); idx=np.arange((na+1)*(nb+1)).reshape(na+1,nb+1)+o; f=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); F.append(f if (sg>0)==(ax!=1) else f[:,::-1]); o+=(na+1)*(nb+1)
    P=np.concatenate(P);F=np.concatenate(F); _,first,inv=np.unique(np.round(P*1e5).astype(np.int64),axis=0,return_index=True,return_inverse=True); P=P[first]; F=inv.reshape(-1)[F]
    c=np.clip(P,-inn,inn); e=(P-c)/R; m=np.abs(e).max(1,keepdims=True); l=np.linalg.norm(e,axis=1,keepdims=True); n=e/np.maximum(l,1e-9); p=c+n*R*m; 
    p[:,2]*=1-.08*(p[:,0]/W)**2-.05*(p[:,1]/H)**4; t=(p[:,1]/H+1)/2; p[:,0]*=.955+.045*np.clip(1-t,0,1)*1.0+.0*t; return p,n,F
def spots(k,r,seed,mx=.165,my=.37,tries=6000):
    g=np.random.RandomState(seed); out=[]
    for _ in range(tries):
        x,y=g.uniform(-mx,mx),g.uniform(-my,my); q=g.uniform(*r)
        if all((x-a)**2+(y-b)**2>(1.02*(q+c))**2 for a,b,c,_ in out): out.append((x,y,q,g.uniform(0,6.28)))
        if len(out)>=k: break
    return out
def polar(x,y,sp): cx,cy,r,a=sp; dx,dy=(x-cx)/r,(y-cy)/r; return dx*math.cos(a)+dy*math.sin(a),-dx*math.sin(a)+dy*math.cos(a)
_a=np.interp(np.linspace(0,math.pi,2000),[0,.22,.5,.9,1.4,1.9,2.3,2.7,3.0,math.pi],[1.08,1.0,.84,.71,.67,.72,.79,.76,.63,.55]); _edge=np.convolve(np.pad(_a,120,mode='reflect'),np.hanning(241)/np.hanning(241).sum(),'same')[120:-120]
def berrycut(u,v):
    """0 centre, 1 edge of a strawberry sliced lengthways (tip towards -v)."""
    th=np.arctan2(u,-v); r=np.hypot(u,v); edge=_edge[np.clip((np.abs(th)/math.pi*2000).astype(int),0,1999)]; return r/np.maximum(edge,.2),th
def make(k,loc=(0,0,0),rot=(0,0,0),seed=1,bite=None,sc=1,nx=None):
    nx=nx or (150 if TEST else 460); p,n,F=body(nx); x,y,z=p.T; front=ss(-.01,.03,z)*ss(.35,.8,n[:,2]); s0=seed*3.1; h=.0035*fbm(x*6+s0,y*6,z*6)+.0011*fbm(x*42,y*42+s0,z*42,3); 
    pore=np.maximum(0,noise(x*60+s0,y*60,z*60)-.38); h-=.006*pore; g=np.zeros(len(x))+.05; col=None; extra=[]
    wx=fbm(x*3+s0,y*3,z*3+2,3)*.09; wy=fbm(x*3+9,y*3+s0,z*3,3)*.09
    def fruit(m,c,gl,lift):
        nonlocal col,g,h
        col=col*(1-m[:,None])+c*m[:,None]; g=np.maximum(g*(1-m),gl*m); h=h+lift*m
    if k=='strawberry':
        col=np.tile(L('#fbc3c4'),(len(x),1)); r=fbm((x+wx)*3.2+s0,(y+wy)*7,z*3.2,3); col=lay(col,L('#f58d98'),ss(-.15,.45,r)); j=ss(.30,.52,r); col=lay(col,L('#c21a2c'),j*.8); g=np.maximum(g,j*.8); h-=.003*j; f=noise(x*95,y*95,z*95); col=lay(col,L('#d5283a'),ss(.42,.5,f)*.75)
        for sp in [(-.115,.29,.142,.35),(.105,.245,.138,-2.7),(-.10,.03,.140,2.85),(.115,-.03,.145,.45),(-.11,-.235,.138,-.35),(.10,-.30,.140,2.75)]:
            u,v=polar(x,y,sp); d,th=berrycut(u,v); w=d+.035*fbm(u*3+sp[0]*90,v*3,1.,3); m=(1-ss(.965,1.0,w))*front
            fib=noise(th*13+sp[1]*40,d*1.4,3.); c=np.tile(L('#fff0e4'),(len(x),1)); c=lay(c,L('#f7a196'),ss(.16,.5,d+.10*fib)); c=lay(c,L('#e4323c'),ss(.46,.80,d+.10*fib)); c=lay(c,L('#a50717'),ss(.86,.97,w)); vein=np.exp(-((np.mod(th*17/6.28318,1)-.5)/.10)**2)*ss(.22,.4,d)*(1-ss(.72,.85,d)); c=lay(c,L('#ffd9cc'),vein*.55); hol=(1-ss(.10,.20,np.hypot(u*2.6,v*.62-.03))); c=lay(c,L('#e98d86'),hol*.75)
            sd=np.exp(-((np.mod(th*24/6.28318,1)-.5)/.17)**2)*np.exp(-((w-.925)/.028)**2); c=lay(c,L('#f0c45c'),ss(.35,.6,sd)); fruit(m,c,.8,.0045-.005*hol+.0016*fib*(d>.3)); h-=.0035*np.exp(-((w-1.0)/.03)**2)*front
    elif k=='mango':
        col=np.tile(L('#ffc34d'),(len(x),1)); r=fbm((x+wx)*2.6+s0,(y+wy)*4,z*2.6,3); col=lay(col,L('#ffdc8c'),ss(.0,.5,-r)); j=ss(.18,.40,r); col=lay(col,L('#f39a0a'),j*.85); g=np.maximum(g,j*.75); h-=.003*j
        for i,sp in enumerate(spots(12,(.052,.085),21)):
            u,v=polar(x,y,sp); q=np.random.RandomState(i); a=np.sort(q.uniform(0,6.28,5)+0) ; a=np.arange(5)*1.2566+q.uniform(-.3,.3,5); b=q.uniform(.72,.98,5); d=np.sum([np.maximum(0,(u*math.cos(t)+v*math.sin(t))/e)**7 for t,e in zip(a,b)],0)**(1/7)+.10*noise(u*2+i,v*2,2.); m=(1-ss(.93,1.0,d))*front; fi=noise(u*2.2+i*9,v*11,4.); c=np.tile(L('#ff9d0a'),(len(x),1)); c=lay(c,L('#ffc23c'),ss(-.2,.5,fi+u*.25)); c=lay(c,L('#e06f00'),ss(.80,.98,d)*.8); fruit(m,c,.95,.0085*(1-np.clip(d,0,1)**6)+.0012*fi)
        for i,sp in enumerate(spots(15,(.013,.017),5,.17,.4)):
            u,v=polar(x,y,sp); v=v*.72; d=np.hypot(u*(1+.35*v),v); hal=(1-ss(1.2,2.3,d))*front; fruit(hal*.8,np.tile(L('#e88400'),(len(x),1)),.95,.002); m=(1-ss(.86,1.0,d))*front; c=np.tile(L('#1c120c'),(len(x),1)); fruit(m,c,1.,.011*np.sqrt(np.clip(1-d*d,0,1)))
    elif k=='berry':
        col=np.tile(L('#d9bfe8'),(len(x),1)); a=np.sin((y*9+x*3+fbm(x*2.4+s0,y*2.4,z*2.4,3)*5.5)*2.2); b=np.sin((y*5-x*6+fbm(x*2+3,y*2+s0,z*2,3)*6)*2.6); col=lay(col,L('#b07fd0'),ss(-.1,.9,b)); j=ss(.55,.86,a); col=lay(col,L('#5a1377'),j*.93); col=lay(col,L('#f4eafa'),ss(.72,.96,-a)*.9); g=np.maximum(g,j*.85); h+=.0035*a
        for i,sp in enumerate([(-.09,.29,.088,.4),(.115,.13,.08,1.9),(-.105,-.03,.086,2.7),(.085,-.165,.09,.2),(-.095,-.315,.082,4.),(.13,.36,.06,1.)]):
            cx,cy,r,an=sp; u,v=polar(x,y,sp); dm=np.hypot(u*1.12,v*.92); best=np.full(len(x),9.); q=np.random.RandomState(i+3); cs_=[(0,0)]+[(.42*math.cos(t),.42*math.sin(t)) for t in np.arange(6)*1.047+.2]+[(.80*math.cos(t),.80*math.sin(t)) for t in np.arange(12)*.5236]
            tone=np.zeros(len(x))
            for (a1,b1) in cs_: a1+=q.uniform(-.03,.03); b1+=q.uniform(-.03,.03); d=np.hypot(u-a1,v-b1)/.235; t=q.uniform(0,1); up=d<best; tone=np.where(up,t,tone); best=np.where(up,d,best)
            m=(1-ss(1.0,1.12,best))*front; dome=np.sqrt(np.clip(1-(best*.86)**2,0,1)); c=np.tile(L('#2a0838'),(len(x),1)); c=np.tile(L('#3c0b4d'),(len(x),1)); c=lay(c,L('#8a1b5e'),tone*.7); c=lay(c,L('#1a0424'),ss(.80,1.1,best)*.8); fruit(m,c,1.,.004+.016*dome)
    elif k=='pistachio':
        col=np.tile(L('#c9d88f'),(len(x),1)); r=fbm((x+wx)*4+s0,(y+wy)*4,z*4,3); col=lay(col,L('#a9bf62'),ss(-.2,.5,r)); f=noise(x*70,y*70,z*70+s0); col=lay(col,L('#7d8f3c'),ss(.36,.46,f)*.9); f=noise(x*48+9,y*48,z*48); col=lay(col,L('#7b4a35'),ss(.47,.54,f)*.8); h+=.0022*ss(.3,.5,f)
    else: # coconut
        col=np.tile(L('#fdf6ea'),(len(x),1)); f=noise(x*34+s0,y*90,z*34); h+=.0016*f; j=ss(.24,.34,np.sin((y*11+fbm(x*3+s0,y*3,z*3,3)*5)*2)*.36)*ss(-.12,-.2,y-.05*np.sin(x*9))*ss(-.34,-.27,y)*ss(.03,.06,z); col=lay(col,L('#c02238'),j*.85); g=np.maximum(g,j*.8)
        an=np.arctan2(z/D,x/W); edge=-.02-.075*np.abs(np.cos(an*3.5+.6))**.55*(.55+.45*np.sin(an*5+1.3))-.02*np.sin(an*2); m=ss(-.004,.004,y-edge); e=np.maximum(y-edge,0); lip=.0125*np.minimum(1,np.sqrt(e/.016))+.0035*np.exp(-((e-.012)/.010)**2); choc=np.tile(L('#43190a'),(len(x),1)); h=h*(1-m)+(lip+.0022*fbm(x*5,y*5,z*5+s0,2)+h*.12)*m; col=col*(1-m[:,None])+choc*m[:,None]; g=np.where(m>.5,.78,g)
    sur=p.copy(); p=p+n*h[:,None]; me=bpy.data.meshes.new(k); me.from_pydata([],[],[]); me=bpy.data.meshes.new(k); me.vertices.add(len(p)); me.vertices.foreach_set('co',p.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.validate(); fixn(me); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); paint(me,np.column_stack([np.clip(col,0,1),g])); m=cream('c_'+k,.5,.32); me.materials.append(m); o=bpy.data.objects.new(k,me); o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3; s.collection.objects.link(o)
    # loose pieces pressed into the surface
    def scatter(meshes,cnt,sd,yr,size,sink,lie):
        q=np.random.RandomState(sd); ok=np.where((sur[:,1]>yr[0])&(sur[:,1]<yr[1])&(np.abs(n[:,1])<.95))[0]; w=ok[q.randint(0,len(ok),cnt)]
        for i in w:
            P=Vector(p[i]); N_=Vector(n[i])
            if bite and any(((P.x-b[0])**2+(P.y-b[1])**2)<(b[3]+.03)**2 for b in bite): continue
            c=bpy.data.objects.new('bit',meshes[q.randint(len(meshes))]); s.collection.objects.link(c); c.parent=o; c.location=P-N_*sink; c.rotation_mode='QUATERNION'; c.rotation_quaternion=N_.to_track_quat('Z','Y') @ __import__('mathutils').Euler((q.uniform(-lie,lie),q.uniform(-lie,lie),q.uniform(0,6.28))).to_quaternion(); c.scale=(q.uniform(*size),)*3
    if k=='pistachio':
        ms=[]; q=np.random.RandomState(8)
        for i in range(26):
            bm=bmesh.new(); [bm.verts.new((q.uniform(-1,1)*q.uniform(.6,1),q.uniform(-.75,.75),q.uniform(-.5,.5))) for _ in range(11)]; bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.bevel(bm,geom=[e for e in bm.edges],offset=.07,segments=2,affect='EDGES'); me2=bpy.data.meshes.new('nut'); bm.to_mesh(me2); bm.free(); [setattr(f,'use_smooth',True) for f in me2.polygons]; base=[('#a9b84a','#c6c96a'),('#8fa838','#b9c25a'),('#c9c87c','#dcd79a'),('#7a4638','#9a6a4a')][i%4 if i%4<3 or i%8==7 else 0]; mt=mat('nut%d'%i,base[0],.55,Subsurface_Weight=.12); t=mt.node_tree; nn=t.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=2.2; rp=t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=lin(base[0]); rp.color_ramp.elements[0].position=.38; rp.color_ramp.elements[1].color=lin(base[1]); rp.color_ramp.elements[1].position=.62; tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],nn.inputs[0]); t.links.new(nn.outputs[0],rp.inputs[0]); t.links.new(rp.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); me2.materials.append(mt); ms.append(me2)
        scatter(ms,240,3,(-.44,.44),(.016,.034),.005,.5); scatter(ms,620,4,(.06,.47),(.018,.036),.004,.9); scatter(ms,420,6,(-.44,.46),(.004,.009),.001,1.)
    if k=='coconut':
        ms=[]; q=np.random.RandomState(8); mt=mat('flake','#fffaf0',.5,Subsurface_Weight=.25)
        for i in range(14):
            cu=q.uniform(.2,1.1); wd=q.uniform(.14,.3); vs=[];fs=[]
            for a in range(13):
                t=a/12-.5; ww=wd*(1-(2*t)**4*.6); vs+=[(t*2,-ww,cu*t*t*1.2+.05*math.sin(t*9+i)),(t*2,ww,cu*t*t*1.2+.05*math.sin(t*9+i)+.04)]
            for a in range(12): fs.append((2*a,2*a+1,2*a+3,2*a+2))
            me2=bpy.data.meshes.new('fl'); me2.from_pydata(vs,[],fs); me2.materials.append(mt); [setattr(f,'use_smooth',True) for f in me2.polygons]; ms.append(me2)
        scatter(ms,190,3,(-.45,-.05),(.012,.024),-.001,.45); scatter(ms,330,4,(.2,.47),(.013,.027),-.001,.5); scatter(ms,60,7,(.02,.2),(.012,.022),-.001,.4)
    if bite:
        ins={'strawberry':('#fbd2d0','#d9384a'),'mango':('#ffd98a','#f59a12'),'berry':('#d6b8e6','#5a1377'),'coconut':('#fffaf0','#c02238'),'pistachio':('#d5dfac','#8a9c45')}[k]
        for bb in bite:
            nA,nB=(120,70) if TEST else (360,220); ph=np.linspace(-math.pi/2,math.pi/2,nB+1)[1:-1]; th=np.arange(nA)*2*math.pi/nA; T,Q=np.meshgrid(th,ph); d=np.stack([np.cos(Q)*np.cos(T),np.cos(Q)*np.sin(T),np.sin(Q)],-1).reshape(-1,3); d=np.concatenate([d,[[0,0,-1],[0,0,1]]]); tt=np.abs(np.sin(np.arctan2(d[:,1],d[:,0])*bb[4]/2))**.6; v=np.array(bb[:3])+d*np.array((1,1,1.5))*bb[3]*(.9+.1*tt)[:,None]; X,Y,Z=v.T
            f=.007*fbm(X*22+seed,Y*22,Z*22,3)+.006*np.abs(noise(X*60,Y*60,Z*26)); v=v+d*f[:,None]; r=fbm(X*6,Y*8,Z*14+seed,3); jm=ss(.12,.34,r); c=np.tile(L(ins[0]),(len(X),1)); c=lay(c,L('#ffffff'),ss(-.2,.5,noise(X*50,Y*50,Z*50))*.45); c=lay(c,L(ins[1]),jm*.9); R_=len(ph); fc=[]
            i=np.arange(nA); a=(np.arange(R_-1)[:,None]*nA+i).ravel(); b=(np.arange(R_-1)[:,None]*nA+(i+1)%nA).ravel(); fc=np.stack([a,b,b+nA,a+nA],-1).tolist()+[(R_*nA,(q+1)%nA,q) for q in range(nA)]+[(R_*nA+1,(R_-1)*nA+q,(R_-1)*nA+(q+1)%nA) for q in range(nA)]
            cm=bpy.data.meshes.new('cut'); cm.from_pydata(v.tolist(),[],fc); fixn(cm); paint(cm,np.column_stack([np.clip(c,0,1),jm*.55])); [setattr(f,'use_smooth',True) for f in cm.polygons]; cm.materials.append(m); co=bpy.data.objects.new('cut',cm); s.collection.objects.link(co); co.parent=o; co.hide_render=True; mo=o.modifiers.new('bite','BOOLEAN'); mo.object=co; mo.operation='DIFFERENCE'; mo.solver='MANIFOLD'; bpy.context.view_layer.update(); nn=len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices); print('bite',nn,len(p))
            if nn in(0,len(p)): mo.solver='EXACT'
    stick(o); return o
def stick(o):
    st=bpy.data.materials.get('w') or None
    if not st:
        st=bpy.data.materials.new('w'); st.use_nodes=True; t=st.node_tree; b=t.nodes['Principled BSDF']; c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(30,1.3,30); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=5; n.inputs['Detail'].default_value=10; r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=lin('#d9ab74'); r.color_ramp.elements[1].color=lin('#f3dab2'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.62; t.links.new(c.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs[0]); t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.002; t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    bm=bpy.data.curves.new('sk','CURVE'); bm.dimensions='2D'; bm.fill_mode='BOTH'; bm.extrude=.0125; bm.bevel_depth=.005; bm.bevel_resolution=3; sp=bm.splines.new('POLY'); pts=[(.05*math.cos(a),-.72-.05*math.sin(a)) for a in [math.pi*k/20 for k in range(21)]]+[(-.05,-.2),(.05,-.2)]; sp.points.add(len(pts)-1); [setattr(q,'co',(x,y,0,1)) for q,(x,y) in zip(sp.points,pts)]; sp.use_cyclic_u=True; k=bpy.data.objects.new('sk',bm); bm.materials.append(st); s.collection.objects.link(k); k.parent=o
