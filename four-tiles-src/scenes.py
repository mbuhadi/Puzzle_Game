"""The Four tiles (puzzle 11): four artworks carved into the mud bays of one stone courtyard fence, drawn in Blender.
python3 scenes.py <1-4> <samples> <scale> <out.png> [save.blend]
Materials and props come from ../desert-clock-src/scene.py. Run ../desert-clock-src/sky.py once first."""
import sys,os,ast,math
import numpy as np
from skimage.measure import marching_cubes
ME=os.path.dirname(os.path.abspath(__file__));SRC=os.path.join(ME,'..','desert-clock-src','scene.py')
src=open(SRC).read();args=sys.argv[1:];__file__=SRC
exec(src.split('# ───────── CLOCK')[0])
LIGHTS=[];CUR[0]=CW
WANT='camels arch cut surround tiles floor dallah lantern palm pot dune crest light pt'.split()
for n in ast.parse(src).body:
    if isinstance(n,ast.FunctionDef) and n.name in WANT:exec(ast.get_source_segment(src,n))
K=int(args[0])
M['mud']=mat('mud',(.64,.40,.22),.80,noise=(2.4,(1,1,1)),col2=(.47,.275,.145),bump=.14,bscale=11,spec=.3)
M['niche']=mat('niche',(.30,.185,.115),.92,noise=(1.6,(1,1,1)),col2=(.23,.135,.085),bump=.4,bscale=7)
# ───────── the artworks: one shape, mirrored left-right and top-bottom. Units follow the inspiration drawings.
def ell(cx,cz,rx,rz,a0=0,a1=360,n=72):
    return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+rz*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def bez(a,b,c,d,n=40):
    return [tuple((1-t)**3*a[k]+3*t*(1-t)**2*b[k]+3*t*t*(1-t)*c[k]+t**3*d[k] for k in(0,1)) for t in [i/n for i in range(n+1)]]
SHAPES={1:[[(-32,0),(-32,146)],[(-32,146),(-103,50)],[(-103,50),(0,50)]],
 2:[ell(-49,100,42,38,180,0)+bez((-7,100),(-7,66),(-52,42),(-95,0)),[(-95,0),(0,0)]],
 3:[ell(-48,106,41,36),[(-7,106),(-7,40)]+ell(-47,40,40,33,0,-160)],
 4:[ell(-49,106,42,33),ell(-49,40,42,33)]}
HW=8.3;SC=.0077;OFF=(0,2.4,2.4,2.4)[K-1]   # OFF keeps a thin ridge where two copies touch
def rmax(a,b,r):return np.minimum(np.maximum(a+r,b+r),0)+np.hypot(np.maximum(a+r,0),np.maximum(b+r,0))-r
def smax(a,b,k):
    h=np.clip(.5-.5*(b-a)/k,0,1);return b*(1-h)+a*h+k*h*(1-h)
def polysdf(P,x,z):
    d=np.full(x.shape,1e9);ins=np.zeros(x.shape,bool)
    for (ax,az),(bx,bz) in zip(P,P[1:]+P[:1]):
        vx,vz=bx-ax,bz-az;L=vx*vx+vz*vz
        if L<1e-12:continue
        t=np.clip(((x-ax)*vx+(z-az)*vz)/L,0,1);d=np.minimum(d,np.hypot(x-ax-t*vx,z-az-t*vz))
        if az!=bz:ins^=((az>z)!=(bz>z))&(x<(bx-ax)*(z-az)/(bz-az)+ax)
    return np.where(ins,-d,d)
def strokes(gx,gz):
    qx,qz=-np.abs(gx),np.abs(gz);D=np.full(gx.shape,1e9)   # one digit, read through the mirror lines
    for P in SHAPES[K]:
        bar=len(P)==2 and P[1][1]==0
        P=[(x if bar else x-OFF,z if bar or K==2 else z+OFF) for x,z in P]
        if bar:P=[(P[0][0]-OFF,0),(0,0)]
        for (ax,az),(bx,bz) in zip(P,P[1:]):
            vx,vz=bx-ax,bz-az;L=vx*vx+vz*vz
            if L<1e-9:continue
            t=np.clip(((qx-ax)*vx+(qz-az)*vz)/L,0,1);D=np.minimum(D,np.hypot(qx-ax-t*vx,qz-az-t*vz))
    return D-HW
def carved(outline,cz,step=.0075,deep=.12,thick=.30):
    """a mud wall panel (front at y=0) with the artwork cut into it as a soft round channel"""
    xs=[x for x,_ in outline];zs=[z for _,z in outline]
    X=np.arange(min(xs)-.03,max(xs)+.03,step);Z=np.arange(min(zs)-.03,max(zs)+.03,step);Y=np.arange(-.03,thick*.6,step)
    gx,gz=np.meshgrid(X,Z,indexing='ij');D=strokes(gx/SC,(gz-cz)/SC)*SC+.0015*np.sin(gx*14+1)*np.sin(gz*11+2)
    B=polysdf(outline,gx,gz);wob=.004*np.sin(gx*3.1+.6)*np.sin(gz*2.7+1)+.002*np.sin(gx*8+gz*6)
    y=Y[None,None]+wob[...,None];w=rmax(B[...,None],-y,.03);g=rmax(D[...,None],y-deep,.045)
    f=smax(w,-g,.03).astype('float32');f[:,:,-1]=1
    v,t,_,_=marching_cubes(f,0);v=np.stack([X[0]+v[:,0]*step,Y[0]+v[:,2]*step,Z[0]+v[:,1]*step],-1)
    dep=np.clip(v[t][:,:,1].mean(1)/deep,0,1);cx=v[t].mean(1);ing=(np.abs(cx[:,0]-(min(xs)+max(xs))/2)<.95)
    k=1-.50*dep**.8*ing;o=add('Carved wall',v.tolist(),t.tolist(),'mudwall',smooth=True,tint=np.stack([k,k*.96,k*.92],-1).tolist())
    md=o.modifiers.new('s','SMOOTH');md.iterations=5;md.factor=.5;return o
M['mudwall']=mat('mudwall',(.62,.41,.245),.86,rand=1,noise=(1.7,(1,1,1)),col2=(.50,.315,.18),bump=.22,bscale=9,spec=.3)
M['block']=mat('block',(.50,.38,.26),.88,rand=1,noise=(5,(1,1,1)),col2=(.37,.27,.18),bump=.7,bscale=14,spec=.3)
# ───────── shared bits of courtyard
def sky(moonat=None):
    im=np.load(HERE+'/out/sky.npy');h,w,_=im.shape;I=bpy.data.images.new('sky',w,h,float_buffer=True);px=np.ones((h,w,4),'float32');px[...,:3]=im[::-1];I.colorspace_settings.name='Non-Color';I.pixels.foreach_set(px.ravel());I.pack()
    def em(n,s):
        m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;N.clear();o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');m.node_tree.links.new(e.outputs[0],o.inputs[0]);e.inputs[1].default_value=s;M[n]=m;return m,e
    m,e=em('sky',.95);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=I;m.node_tree.links.new(t.outputs[0],e.inputs[0])
    sk=add('Sky',[(-50,64,-5),(50,64,-5),(50,64,40),(-50,64,40)],[[0,1,2,3]],'sky');uv=sk.data.uv_layers.new()
    for li,l in enumerate(sk.data.loops):v=sk.data.vertices[l.vertex_index].co;uv.data[li].uv=((v.x+50)/100,(v.z+5)/45)
    sk.visible_diffuse=sk.visible_glossy=sk.visible_shadow=False
    if moonat:
        m,e=em('moon',2.4);e.inputs[0].default_value=(1,.88,.66,1);mx,mz,R=moonat
        P=[(R*math.cos(math.radians(a)),R*math.sin(math.radians(a))) for a in np.linspace(50,310,40)]
        a0=P[-1];cx=.42*R;r=math.hypot(a0[0]-cx,a0[1]);b=math.atan2(P[0][1],P[0][0]-cx)
        P+=[(cx+r*math.cos(a),r*math.sin(a)) for a in np.linspace(2*pi-b,b,40)[1:-1]]
        q=math.radians(22);mo=plate('Moon',[(mx+x*math.cos(q)-z*math.sin(q),mz+x*math.sin(q)+z*math.cos(q)) for x,z in P],60,60.05,'moon');mo.visible_shadow=False
def desert(cam_x):
    xs=np.linspace(-40,46,700);ys=np.linspace(12.6,62,900);X,Y=np.meshgrid(xs,ys);Z=dune(X,Y);nx=len(xs)
    add('Dunes',np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[[j*nx+i,j*nx+i+1,j*nx+nx+i+1,j*nx+nx+i] for j in range(len(ys)-1) for i in range(nx-1)],'sand',smooth=True)
    for x,s in cam_x:
        y,z=crest(x);V,F=[],[];zz=min(crest(x-.7*s)[1],crest(x+.7*s)[1])
        for k,PP in enumerate(camel.PARTS):prism([(x+a*s,zz-.06+b*s) for a,b in PP],y-.12-k*.012,y+.12+k*.012,V,F)
        add('Caravan',V,F,'black')
R9=random.Random(20+K)
def blocks(x0,x1,z0,z1,y0,y1,ch=.24,wmin=.26,wmax=.56,cap=False):
    """rough stones laid in rows"""
    box('Mortar',x0+.02,x1-.02,y0+.035,y1-.03,z0,z1-.02,'grout',bevel=0);V,F,T=[],[],[];n=max(1,round((z1-z0)/ch));h=(z1-z0)/n
    for r in range(n):
        x=x0
        while x<x1-1e-4:
            w=R9.uniform(wmin,wmax)
            if x1-x-w<wmin*.75:w=x1-x
            g=.008;j=lambda:R9.uniform(-.006,.006);f0=len(F);a,b,c,d=x+g,x+w-g,z0+r*h+g,z0+(r+1)*h-g
            prism([(a+j(),c+j()),(b+j(),c+j()),(b+j(),d+j()),(a+j(),d+j())],y0+R9.uniform(0,.022),y1,V,F)
            k=R9.uniform(.72,1.18);T+=[(k,k*R9.uniform(.94,1.02),k*R9.uniform(.88,1.02))]*(len(F)-f0);x+=w
    add('Stones',V,F,'block',bevel=.022,seg=3,tint=T,angle=40)
def coping(x0,x1,z,over=.06,h=.10):blocks(x0,x1,z,z+h,-over,.36+over,h,.45,.75)
def tree(x,y,h,seed,s=1):
    """tall leafy sidr tree"""
    r=random.Random(seed);tips=[]
    def grow(p,d,L,rad,lv):
        P=[p.copy()];n=5
        for i in range(n):
            d=(d+Vector((r.uniform(-.16,.16),r.uniform(-.16,.16),r.uniform(-.03,.12)))).normalized();p=p+d*L/n;P.append(p.copy())
            if lv>=3:tips.append(p.copy())
        tube('Branch',[tuple(q) for q in P],[rad*(1-.38*i/n) for i in range(n+1)],'bark',8 if lv<3 else 4)
        if lv<5:
            m=3 if lv<4 else 2;a0=r.uniform(0,6.3)
            for i in range(m):
                a=a0+i*2*pi/m+r.uniform(-.4,.4);sp=r.uniform(.45,.85);q=Vector((math.cos(a),math.sin(a),0));e=(d*(1-sp*.35)+q*sp).normalized();e.z=max(e.z,.02);grow(p,e.normalized(),L*r.uniform(.62,.80),rad*.60,lv+1)
    grow(Vector((x,y,-.2)),Vector((r.uniform(-.1,.1),0,1)).normalized(),h*.36,.17*s,0)
    V,F,T=[],[],[]
    for p in tips:
        k0=r.uniform(.6,1.4)
        for _ in range(26):
            c=p+Vector((r.gauss(0,.15),r.gauss(0,.15),r.gauss(0,.12)))*s;u=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.6))).normalized();w=u.cross(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))).normalized();l=.075*s*r.uniform(.7,1.2);o=len(V)
            V+=[c-u*l,c+w*l*.42,c+u*l,c-w*l*.42];F.append([o,o+1,o+2,o+3]);k=k0*r.uniform(.8,1.2);T.append((k*1.1,k,k*.8))
    add('Tree leaves',V,F,'leaf',tint=T)
    print('tree top',max(p.z for p in tips),min(p.x for p in tips),max(p.x for p in tips),len(F))
def cypress(x,y,h,seed):
    """tall slim Persian cypress"""
    r=random.Random(seed);tube('Trunk',[(x,y,-.3),(x,y,h*.5),(x,y,h*.93)],[.10,.07,.02],'bark',8);V,F,T=[],[],[]
    for _ in range(11000):
        t=r.random()**1.15;a=r.uniform(0,2*pi);R=h*.095*min(1,(t*7+.25))*(1-t)**.55*(1+.16*math.sin(a*5+t*23+seed)+.10*math.sin(a*3-t*41));q=R*r.uniform(.72,1.04)
        c=Vector((x+q*math.cos(a),y+q*math.sin(a),.35+t*(h-.35)));u=Vector((math.cos(a)*.35+r.gauss(0,.25),math.sin(a)*.35+r.gauss(0,.25),1)).normalized();w=u.cross(Vector((math.cos(a+r.gauss(0,.9)),math.sin(a+r.gauss(0,.9)),0))).normalized();l=r.uniform(.07,.13);o=len(V)
        V+=[c-u*l,c+w*l*.36,c+u*l,c-w*l*.36];F.append([o,o+1,o+2,o+3]);k=r.uniform(.45,1.15)*(.55+.6*q/max(R,.01));T.append((k*.8,k*.85,k*.9))
    add('Cypress',V,F,'leaf',tint=T)
def hook(x,z,e,s=1.0):   # iron bracket on the wall with a hanging lantern
    tube('Bracket',[(x,.03,z),(x,-.16,z+.03),(x,-.30,z+.02),(x,-.36,z-.03)],.011,'bronze',8);lantern(x,-.36,z-.03-.31*s,s,z-.035,e)
def ground():
    floor(-7.8,7.8,-4.2,0,.6,'stone',0);box('Sand ground',-40,46,.3,16,-.5,-.02,'sand',bevel=0)
def floorlantern(x,y,s,e):lantern(x,y,.20*s,s,None,e)
# ───────── the four spots along the same stone courtyard fence. The fence is low, the carved bays stand tall.
ground();AY=0;CZ0=1.47
def rect(hw,top):return [(-hw,-.05),(hw,-.05),(hw,top),(-hw,top)]
def bay(hw,top,q=.36,cap=True):   # stone corners each side of the mud panel
    for s in(-1,1):a,b=sorted((s*hw,s*(hw+q)));blocks(a,b,0,top,-.03,.36,.26,.17,.36)
    if cap:coping(-hw-q-.05,hw+q+.05,top)
def fence(x0,x1,h):blocks(x0,x1,0,h,.02,.34);coping(x0,x1,h,.04)
if K==1:
    carved(rect(1.22,2.82),CZ0);bay(1.22,2.82);fence(-7,-1.58,1.22);fence(1.58,7,1.22)
    sky((-20,13.0,1.4));desert([(-9.6,.78),(-7.4,.84)]);tree(6.8,9,6.2,3);cypress(4.75,11,5.7,1);cypress(9.2,11.5,5.2,2);cypress(-4.15,11,5.8,3);cypress(-7.5,10.5,5.2,4)
    lantern(-2.2,.18,1.32+.24,1.2,None,9);lantern(2.15,.18,1.32+.24,1.2,None,9);floorlantern(-1.95,-.5,1.25,7)
    pot(2.35,-.5,1.2,9);pot(-3.0,-.45,1.15,4)
if K==2:
    A=(0,1.36,-.05,2.30,3.06);carved(arch(*A),CZ0)
    surround(0,1.36,0,2.30,3.06,-.01,.10,-.05,'plaster2');surround(0,1.36,0,2.30,3.06,.10,.14,-.03,'turq')
    P=arch(0,1.44,0,2.30,3.10);box('Core',-1.44,1.44,.2,.34,0,2.35,'plaster',bevel=0);plate('Back',P,.2,.36,'plaster')
    for s in(-1,1):a,b=sorted((s*1.49,s*1.86));blocks(a,b,0,2.34,-.03,.36,.26,.17,.36);coping(a-.04,b+.04,2.34)
    fence(-7,-1.86,1.22);fence(1.86,7,1.22);sky((27,13.2,1.4));desert([(11.4,.84),(13.5,.78)]);tree(-7.4,9,6.4,8);cypress(-4.1,11,5.9,5);palm(-5.7,7.6,4.0,.2,3,1);cypress(5.5,11,5.9,6);cypress(9.5,10.5,5.3,7)
    hook(-1.68,1.98,16);hook(1.68,1.98,16);pot(-2.5,-.45,1.2,4);pot(2.65,-.45,1.1,9);floorlantern(1.95,-.5,1.15,6)
if K==3:
    carved(rect(1.22,2.82),CZ0);bay(1.22,2.82,cap=False);coping(-1.63,1.63,2.82,.05,.08)
    for i in range(7):x=(i-3)*.46;plate('Merlon',[(x-.15,2.90),(x+.15,2.90),(x+.15,3.02),(x,3.16),(x-.15,3.02)],.02,.30,'plaster2',bevel=.02)
    fence(-7,-1.58,1.55);fence(1.58,7,1.55);sky();desert([]);tree(-6.6,9.5,6.0,12);cypress(-4.0,11,6.0,8);palm(5.6,6.5,3.6,-.3,2,1.05);tree(9.6,10.5,6.2,3);cypress(4.6,11.5,6.1,9)
    for x,q in((-2.45,1.0),(2.5,1.0)):hook(x,1.42,9,q)
    for x,y,q in((-1.95,-.55,1.3),(-2.5,-.62,.95),(2.05,-.6,1.2)):floorlantern(x,y,q,6)
    pot(3.05,-.45,1.2,9)
if K==4:
    O=[(-1.22,-.05),(1.22,-.05),(1.22,2.70),(.62,2.94),(-.62,2.94),(-1.22,2.70)];carved(O,CZ0-.02);bay(1.22,2.55,cap=False)
    for s in(-1,1):
        a,b=sorted((s*1.20,s*1.63));coping(a,b,2.55)
    plate('Crown',[(-1.24,2.70),(-.64,2.94),(.64,2.94),(1.24,2.70),(1.24,2.79),(.66,3.04),(-.66,3.04),(-1.24,2.79)],-.06,.36,'plaster2',bevel=.02)
    fence(-7,-1.58,1.22);fence(1.58,7,1.22);sky((-14.5,13,1.3));desert([(-8.6,.8)]);tree(6.9,8.5,6.6,21);palm(-6.9,8,3.9,.2,5,1);cypress(-3.95,11,5.9,10);cypress(4.7,11.5,6.0,11);cypress(9.3,11,5.4,12)
    hook(-1.40,2.12,14,.95);hook(1.40,2.12,14,.95);lantern(2.9,.18,1.32+.24,1.2,None,8);floorlantern(-2.1,-.5,1.3,7);pot(2.3,-.5,1.2,4);pot(-2.9,-.45,1.1,9)
# ───────── light: low warm light raking from the upper left, so the cuts fill with shadow
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.10,.17,.42,1);bg.inputs[1].default_value=.55
light('SUN',(14,16,12),(0,0,0),1.7,(.66,.77,1),.02)
light('AREA',(-2.9,-1.7,4.1),(0,0,1.45),105,(1,.68,.38),.35)
light('AREA',(3.4,-4.5,1.7),(0,0,1.5),12,(1,.62,.40),2)
TX={1:6.8,2:-7.4,3:-6.6,4:6.9}[K];pt((-5.5 if TX>0 else 6.8,8.2,1.0),140,(1,.6,.28),.3);pt((TX-.8,6.6,.8),130,(1,.6,.28),.3);pt((TX+1.2,7,3.2),60,(1,.62,.32),.4)   # garden lanterns under the tree
# ───────── camera: fixed, for a sideways phone (20:9)
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co
VH,CZ=((3.36,1.62),(3.4,1.66),(3.46,1.66),(3.4,1.63))[K-1];D=8.;co.location=(-.75,AY-D,1.5);co.rotation_euler=(pi/2,0,0)
S.render.resolution_x,S.render.resolution_y=int(2400*float(args[2])),int(1080*float(args[2]));VW=VH*2400/1080
cam.sensor_width=36;cam.sensor_fit='HORIZONTAL';cam.lens=36*D/VW;cam.shift_x=.75/VW;cam.shift_y=(CZ-1.5)/VW
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=int(args[1]);c.use_adaptive_sampling=True;c.adaptive_threshold=.015;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=3;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.35;S.render.image_settings.file_format='PNG'
if len(args)>4:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[4]),compress=True)
S.render.filepath=os.path.abspath(args[3]);bpy.ops.render.render(write_still=True)
