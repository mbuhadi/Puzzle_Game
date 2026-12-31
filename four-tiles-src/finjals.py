"""The Four tiles (puzzle 11): seven coffee finjals and a dallah on an engraved tray; four carry a mirrored number.
python3 finjals.py <samples> <scale> <out.png> [save.blend]     Materials and props come from ../desert-clock-src/scene.py."""
import sys,os,ast,math
import numpy as np
ME=os.path.dirname(os.path.abspath(__file__));SRC=os.path.join(ME,'..','desert-clock-src','scene.py')
src=open(SRC).read();args=sys.argv[1:];__file__=SRC
exec(src.split('# ───────── CLOCK')[0])
LIGHTS=[];CUR[0]=CW
for n in ast.parse(src).body:
    if isinstance(n,ast.FunctionDef) and n.name in('lantern','dallah','light'):exec(ast.get_source_segment(src,n))
four=open(os.path.join(ME,'scenes.py')).read();exec(four[four.index('def ell('):four.index('HW=')])   # ell, bez, SHAPES
# ───────── helpers: pictures made in numpy, used as paint or as engraving
def image(name,a,colour=True):
    a=np.asarray(a,'float32');h,w=a.shape[:2]
    if a.ndim==2:a=np.repeat(a[...,None],3,-1)
    I=bpy.data.images.new(name,w,h,float_buffer=True);I.colorspace_settings.name='Non-Color'
    px=np.ones((h,w,4),'float32');px[...,:3]=a;I.pixels.foreach_set(px.ravel());I.pack();return I   # row 0 = bottom
def tex(m,I,ext='EXTEND',interp='Linear'):
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=I;t.extension=ext;t.interpolation=interp;return t
def segdist(P,x,z):
    d=np.full(x.shape,1e9)
    for (ax,az),(bx,bz) in zip(P,P[1:]):
        vx,vz=bx-ax,bz-az;L=vx*vx+vz*vz
        if L<1e-12:continue
        t=np.clip(((x-ax)*vx+(z-az)*vz)/L,0,1);d=np.minimum(d,np.hypot(x-ax-t*vx,z-az-t*vz))
    return d
# ───────── finjals. The motif: strokes either side of a mirror line sit 7 from it and are 8.6 wide each way, so they always fuse.
HWP=9.4;SPAN=175.
def motif(k,n=900):
    v=np.linspace(-SPAN,SPAN,n);x,z=np.meshgrid(v,v);d=np.min([segdist(P,-np.abs(x),np.abs(z)) for P in SHAPES[k]],0)-HWP
    return np.clip(.5-d/(2*SPAN/n)/1.5,0,1)
CS=1.45;PROF=[(0,.0035),(.0150,.0035),(.0158,.0),(.0185,.0),(.0190,.0035),(.0225,.0095),(.0262,.0180),(.0286,.0290),(.0300,.0400),(.0312,.0500),(.0306,.0508),(.0297,.0500),(.0284,.0400),(.0270,.0290),(.0245,.0185),(.0200,.0105),(.0120,.0068),(0,.0060)]
def smoothprof(P,a,b):   # rounder belly between two corners of the outline
    from scipy.interpolate import PchipInterpolator as I
    Q=P[a:b+1];r,z=zip(*Q);f=I(z if z[0]<z[-1] else [-q for q in z],r);zz=np.linspace(z[0],z[-1],18);return P[:a]+[(float(f(q if z[0]<z[-1] else -q)),float(q)) for q in zz]+P[b+1:]
PROF=smoothprof(PROF,11,16);PROF=smoothprof(PROF,4,9)
MOTIF_H=.0395   # height of the whole mirrored motif on the cup (before CS)
def cup(x,y,z,k=None,coffee=True):
    if k:
        m=mat('cup%d'%k,(.86,.82,.73),.16,coat=.8);b=m.node_tree.nodes['Principled BSDF'];t=tex(m,image('motif%d'%k,motif(k)))
        mx=m.node_tree.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(.86,.82,.73,1);mx.inputs[7].default_value=(.008,.035,.17,1)
        m.node_tree.links.new(t.outputs[0],mx.inputs[0]);m.node_tree.links.new(mx.outputs[2],b.inputs['Base Color']);M['cup%d'%k]=m
    o=lathe('Finjal',[(r*CS,h*CS) for r,h in PROF],'cup%d'%k if k else 'plain',n=128,loc=(x,y,z))
    if k:
        me=o.data;uv=me.uv_layers.new();u=2*SPAN*(MOTIF_H/(2*(146+HWP)))*CS;zc=.0262*CS
        for l in me.loops:
            v=me.vertices[l.vertex_index].co;r=math.hypot(v.x,v.y);a=math.atan2(v.x,-v.y);inner=v.z>.049*CS or False
            uv.data[l.index].uv=(.5+a*r/u,.5+(v.z-zc)/(u*.965))
        # paint only the outside
        N=len(PROF);cut=max(range(N),key=lambda i:PROF[i][1])
        for p in me.polygons:
            if all((vi%N)>=cut for vi in p.vertices):
                for li in p.loop_indices:uv.data[li].uv=(0,0)
        o.rotation_euler=(0,0,math.atan2(CAM.x-x,-(CAM.y-y)))
    for z0,z1 in((.0476,.0498),(.0030,.0046)):   # gold lines
        q=[(r,h) for r,h in PROF[:max(range(len(PROF)),key=lambda i:PROF[i][1])] if h>.003];R=lambda h:float(np.interp(h,[a[1] for a in q],[a[0] for a in q]))
        lathe('Gold line',[((R(h)+d)*CS,h*CS) for h,d in((z0,-.0002),(z0,.00018),((z0+z1)/2,.00022),(z1,.00018),(z1,-.0002))],'gold',n=128,loc=(x,y,z))
    if coffee:lathe('Coffee',[(0,.0385*CS),(.0270*CS,.0385*CS),(.0281*CS,.0390*CS)],'coffee',n=96,loc=(x,y,z))
M['plain']=mat('plain',(.86,.82,.73),.16,coat=.8);M['gold']=mat('gold',(.90,.58,.20),.22,1);M['coffee']=mat('coffee',(.20,.085,.018),.05,coat=1)
CAM=Vector((0,-.79,.280))
# ───────── tray: oval brass with a worn star pattern
TX,TY,TC=.285,.158,(0,.012);TZ=.012
def pattern(w,h,px,p):
    """eight-point stars and crosses drawn as fine double lines, with a border band"""
    X,Y=np.meshgrid(np.linspace(-w,w,int(2*w/px)),np.linspace(-h,h,int(2*h/px)))
    x=(X+p/2)%p-p/2;y=(Y+p/2)%p-p/2;ax,ay=np.abs(x),np.abs(y);R=p/2
    s1=np.maximum(ax,ay)-R*.7071;s2=(ax+ay)*.7071-R*.7071;star_=np.minimum(s1,s2)
    ln=lambda d,t:np.clip(1-np.abs(d)/t,0,1)
    a=np.maximum(ln(star_,.0013),.8*ln(star_+.0036,.0009));r=np.hypot(x,y);th=np.arctan2(y,x)
    a=np.maximum(a,.8*ln(r-R*(.30+.07*np.cos(8*th)),.0010));a=np.maximum(a,.6*ln(r-R*.12,.0006))
    e=np.hypot(X/w,Y/h)*min(w,h)*1.0;edge=(1-np.hypot(X/w,Y/h))*h   # distance to rim, roughly
    a*=edge>.026
    t=np.arctan2(Y/h,X/w);band=(edge>.006)&(edge<.022);u=t*72/(2*pi);f=np.abs((u%1)-.5)*2;g=(edge-.006)/.016
    a=np.maximum(a,band*.8*ln((g-.5)-(f-.5)*.8,.10));a=np.maximum(a,band*.8*ln((g-.5)+(f-.5)*.8,.10))
    for q in(.006,.022,.025):a=np.maximum(a,ln(edge-q,.0009))
    return a
def tray():
    m=mat('tray',(.80,.52,.20),.27,1,noise=(9,(1,1,1)),col2=(.62,.37,.13));N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF']
    I=image('engraving',pattern(TX,TY,.00028,.052));t=tex(m,I);old=b.inputs['Base Color'].links[0].from_socket
    mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=.85;L.new(t.outputs[0],mu.inputs[0])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[7].default_value=(.14,.065,.02,1);L.new(mu.outputs[0],mx.inputs[0]);L.new(old,mx.inputs[6]);L.new(mx.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.invert=True;bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.0006;L.new(t.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);M['tray']=m
    n=160;P=[(0,TZ-.001),(.90,TZ-.001),(.955,TZ),(.985,TZ+.006),(1.0,TZ+.013),(1.018,TZ+.015),(1.022,TZ+.012),(1.0,TZ+.004),(.965,TZ-.007),(.90,TZ-.010),(0,TZ-.010)]
    V=[(TC[0]+r*TX*math.cos(2*pi*i/n),TC[1]+r*TY*math.sin(2*pi*i/n),z) for i in range(n) for r,z in P];k=len(P)
    F=[[i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1] for i in range(n) for j in range(k-1)]
    o=add('Tray',V,F,'tray',smooth=True);uv=o.data.uv_layers.new()
    for l in o.data.loops:v=o.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(.5+(v.x-TC[0])/(2*TX),.5+(v.y-TC[1])/(2*TY))
tray()
# ───────── rug: black and white threads, one picture point per knot
def rug(x0,x1,y0,y1,th=.0016):
    nx,ny=int((x1-x0)/th),int((y1-y0)/th);i,j=np.meshgrid(np.arange(nx),np.arange(ny));r=np.random.default_rng(5)
    c=np.zeros((ny,nx));B=[('line',4),('tri',22),('line',4),('dia',44),('line',4),('tri',22),('line',4),('zig',26)];tot=sum(b for _,b in B);v=j%tot;s=0
    for kind,h in B:
        q=(v>=s)&(v<s+h);a=v-s
        if kind=='line':f=(a>=1)&(a<3)
        if kind=='tri':w=22;f=np.abs((i%w)-w/2)<(h-a)/2
        if kind=='dia':
            w=44;d=np.abs((i%w)-w/2)+np.abs(a-h/2);f=(d<6)|((d>10)&(d<15))|(d>20)&(d<22)|(d>=26)&(((i//2)+(a.astype(int)//2))%2==0)
        if kind=='zig':w=26;f=(np.abs(a-(np.abs((i%w)-w/2)+h/2-w/4))%9)<4.5
        c=np.where(q,f,c);s+=h
    k=r.uniform(.72,1.1,c.shape);col=np.where(c[...,None]>.5,np.array([.74,.69,.60]),np.array([.022,.019,.018]))*k[...,None]
    m=mat('rug',(.5,.5,.5),.95,spec=.15);N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];t=tex(m,image('rug',col),interp='Closest');L.new(t.outputs[0],b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value=.25
    n=10;a=np.linspace(-1,1,n);gx,gy=np.meshgrid(a,a);bump=np.clip(1-(gx**2+gy**4*.8),0,1)   # one knot, repeated
    t2=tex(m,image('knot',bump),'REPEAT');uvn=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(nx,ny,1);L.new(uvn.outputs['UV'],mp.inputs[0]);L.new(mp.outputs[0],t2.inputs[0])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.9;bp.inputs['Distance'].default_value=.0012;L.new(t2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);M['rug']=m
    X=np.linspace(x0,x1,90);Y=np.linspace(y0,y1,90);V=[(x,y,.0012*math.sin(x*17+y*9)+.0009*math.sin(y*31-x*6)) for y in Y for x in X]
    o=add('Rug',V,[[q*90+p,q*90+p+1,q*90+p+91,q*90+p+90] for q in range(89) for p in range(89)],'rug',smooth=True);uv=o.data.uv_layers.new()
    for l in o.data.loops:v=o.data.vertices[l.vertex_index].co;uv.data[l.index].uv=((v.x-x0)/(x1-x0),(v.y-y0)/(y1-y0))
    # loose thread ends
    V,F,T=[],[],[]
rug(-.75,.75,-.42,.47)
# ───────── things on the tray
for (x,y),k in zip(((-.192,-.052),(-.087,-.070),(.018,-.070),(.123,-.052)),(1,2,3,4)):cup(x,y,TZ,k)
for x,y in((-.142,.048),(-.036,.040),(.070,.046)):cup(x,y,TZ)
_t=tube
def tube(name,pts,rad,*a,**k):   # rounder spout and handle than the clock scene needed, as this is a close-up
    if name in('Spout','Handle'):
        n=len(pts);q=[Vector(p) for p in pts];q=[q[0]*2-q[1]]+q+[q[-1]*2-q[-2]];P=[];R=[]
        for i in range(n-1):
            for j in range(8):
                t=j/8;p0,p1,p2,p3=q[i:i+4];P.append(tuple(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)));R.append(rad[i]*(1-t)+rad[i+1]*t)
        pts,rad=P+[pts[-1]],R+[rad[-1]]
    return _t(name,pts,rad,*a,**k)
dallah(.176,.075,TZ,.66)
M['glass'].node_tree.nodes['Emission'].inputs[1].default_value=2.2
# ───────── behind: plaster wall, lanterns standing on the floor
box('Floor',-3,3,-1,.8,-.06,-.004,'terra',bevel=0,tint=[(1,1,1)]*6);box('Wall',-3,3,.62,.8,-.1,2.5,'plaster',bevel=0)
lantern(-.36,.50,.20*.62-.004,.62,None,1.5);lantern(.02,.54,.20*.5-.004,.5,None,.9);lantern(.40,.47,.20*.62-.004,.62,None,1.5)
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.45,.38,.42,1);bg.inputs[1].default_value=.22
light('AREA',(-.55,-.62,.75),(0,0,.04),5.0,(1,.76,.50),.35)
light('AREA',(.75,-.55,.45),(.05,0,.04),1.6,(1,.70,.45),.4)
light('AREA',(.1,.35,.8),(0,0,.03),2.2,(1,.62,.32),.3)
# ───────── camera
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co
co.location=CAM;aim=Vector((0,0,.070));co.rotation_euler=(aim-CAM).to_track_quat('-Z','Y').to_euler();cam.sensor_width=36;cam.clip_start=.01
cam.lens=36*(aim-CAM).length/.575;cam.dof.use_dof=True;cam.dof.focus_distance=(Vector((-.035,-.10,.05))-CAM).length;cam.dof.aperture_fstop=3.2
S.render.resolution_x,S.render.resolution_y=int(2400*float(args[1])),int(1080*float(args[1]))
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=int(args[0]);c.use_adaptive_sampling=True;c.adaptive_threshold=.015;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=4;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=0;S.render.image_settings.file_format='PNG'
if len(args)>3:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[3]),compress=True)
S.render.filepath=os.path.abspath(args[2]);bpy.ops.render.render(write_still=True)
