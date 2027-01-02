"""Puzzle 1, the family tree painting, as a flat-coloured cartoon.
python3 p1.py <scale> <out.png> <start|carry|room>
room: the pictures and rocks for the page, without the loose rocks (see export.py)"""
import sys,os,math,json
HERE0=os.path.dirname(os.path.abspath(__file__));SCALE=float(sys.argv[1]);OUT=os.path.abspath(sys.argv[2]);MODE=sys.argv[3]
t=open(HERE0+'/scene.py').read().replace('os.path.abspath(__file__)','os.path.abspath(HERE0+"/scene.py")')
a,b=t.index('# ───────── CLOCK'),t.index('# ───────── ROOM');t=t[:a]+t[b:t.index('# ───────── COURTYARD')]
def r(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
r("x,y0,y1,zt=1.0 if CLOSE else .80,-.40,-.04,.93","x,y0,y1,zt=2.16,-.46,-.04,.93")
r("dallah(-.47,-.23,zt,1.0)","dallah(-2.0,-.25,zt,1.25)");r("lantern(-1.24,-.50,2.20,1.15,3.8,30)","lantern(-1.90,-.30,2.30,1.15,3.8,30);lantern(1.64,-.30,2.42,.95,3.8,30)")
r("lantern(.55,-.24,zt+.20*.86,.86,None,4.5)","lantern(2.02,-.25,zt+.20*.95,.95,None,4.5)")
i,j=t.index("lathe('Tray'"),t.index("# ───────── lanterns");t=t[:i]+t[j:]
exec(t)
L=json.load(open(HERE0+'/layout.json'));CUR[0]=CW;Z0=2.06
IMG={}
def imat(f):
    if f not in IMG:
        m=bpy.data.materials.new('img'+f);m.use_nodes=True;IMG[f]=m;m['img']=f;M['img'+f]=m
    return 'img'+f
def rr(w,h,rad,n=7):
    P=[]
    for cx,cz,a0 in((w/2-rad,h/2-rad,0),(-w/2+rad,h/2-rad,90),(-w/2+rad,-h/2+rad,180),(w/2-rad,-h/2+rad,270)):
        for i in range(n):a=math.radians(a0+90*i/(n-1));P.append((cx+rad*math.cos(a),cz+rad*math.sin(a)))
    return P
def face(name,poly,w,h,y,f):
    ob=add(name,[(x,y,z) for x,z in poly],[list(range(len(poly)))],imat(f))
    # always face the room
    if ob.data.polygons[0].normal.y>0:ob.data.flip_normals()
    uv=ob.data.uv_layers.new(name='UV')
    for l in ob.data.loops:
        v=ob.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(v.x/w+.5,v.z/h+.5)
    return ob
# the painting: gold edge, carved wooden frame, gold slip, canvas
w,h=L['w'],L['h']
def frame(o0,o1,y0,y1,m,bevel):
    V=[];F=[]
    for s,e in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
        P=[(s[0]*(w/2+o0),s[1]*(h/2+o0)),(e[0]*(w/2+o0),e[1]*(h/2+o0)),(e[0]*(w/2+o1),e[1]*(h/2+o1)),(s[0]*(w/2+o1),s[1]*(h/2+o1))]
        add('Frame',*(lambda V,F:(prism(P,y0,y1,V,F),(V,F))[1])([],[]),m,bevel=bevel,loc=(0,0,Z0))
frame(.085,.115,-.050,-.004,'brassd',.006);frame(.018,.090,-.085,-.004,'walnut',.014);frame(-.004,.022,-.070,-.004,'brass',.006)
face('Canvas',[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],w,h,-.03,'painting.png').location=(0,0,Z0)
RW,RH=.405,.205
def rock(name,mx,seed,fixed=False,s=1):
    """a chunky grey stone with a name on its flat front; stands on z=0"""
    r=random.Random(seed);n=13;k=L['names'].index(name);V=[];F=[]
    out=[]
    for i in range(n):
        a=2*pi*(i+.5+r.uniform(-.22,.22))/n;c,q=math.cos(a),math.sin(a);e=.62
        x=math.copysign(abs(c)**e,c)*RW/2*r.uniform(.94,1);z=math.copysign(abs(q)**e,q)*RH/2*r.uniform(.90,1.0)
        out.append((x,max(z,-RH/2*.93)))
    for y,f in((0,.86),(-.055,1),(-.098,.95),(-.128,.80)):
        for x,z in out:
            j=r.uniform(-.006,.006);zz=z*(f if z>0 else (f+2)/3 if y<-.06 or y==0 else 1);V.append((x*(f+ (1-f)*.35)+j*(y!=0),y,zz+RH/2))
    for a in range(3):F+=[[a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i] for i in range(n)]
    F+=[list(range(n)),list(range(3*n,4*n))]
    ob=add('Rock',V,F,imat(f"name_{k}_{'f' if fixed else 'a'}.png"),bevel=.007,seg=2,angle=12)
    uv=ob.data.uv_layers.new(name='UV')
    for l in ob.data.loops:
        v=ob.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(v.x/.42+.5,(v.z-RH/2)/.21+.5)
    if MODE=='room' and not fixed:   # the page moves these itself: hand over the finished shape
        bpy.context.view_layer.update();e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();q=e.uv_layers['UV'].data;nn=e.corner_normals
        ROCKS.append(dict(name=name,home=[mx.translation[i] for i in range(3)],turn=mx.to_euler().z,v=[c for tr in e.loop_triangles for l in tr.loops for c in(*e.vertices[e.loops[l].vertex_index].co,*nn[l].vector,*q[l].uv)]))
        bpy.data.objects.remove(ob);return
    bpy.context.view_layer.update();ob.matrix_world=mx@Matrix.Scale(s,4)
ROCKS=[]
T=Matrix.Translation;R=lambda d,a:Matrix.Rotation(math.radians(d),4,a)
SH=.10   # a stand's top, below the middle of its place
M['plate']=mat('plate',(.1,.5,.5))
def stand(x,z):
    # a small plate resting on a short neck above a solid block: as if it could sink under a weight
    z=Z0+z-SH;box('Stand',x-.125,x+.125,-.158,-.02,z-.016,z,'plate',bevel=.004);box('Stand lip',x-.129,x+.129,-.166,-.152,z-.016,z+.002,'plate',bevel=.003)
    box('Neck',x-.050,x+.050,-.115,-.03,z-.034,z-.014,'brassd',bevel=.003)
    plate('Block',[(x-.098,z-.032),(x+.098,z-.032),(x+.098,z-.060),(x+.078,z-.082),(x-.078,z-.082),(x-.098,z-.060)],-.140,-.02,'walnut',bevel=.005)
for x,z in L['nodes']:stand(x,z)
slot=lambda i:T((L['nodes'][i][0],-.032,Z0+L['nodes'][i][1]-SH))
rock('عبدالرحمن',slot(3),31,True);rock('عبدالعزيز',slot(9),32,True)
order=['مشاري','عيسى','غازي','رزان','عيسى','عبدالعزيز','فيصل','عيسى'];left=dict(enumerate(order))
if MODE=='carry':
    for i,sl in((1,0),(5,2)):rock(left.pop(i),slot(sl),i)
    n=L['nodes'][1];rock(left.pop(2),T((n[0]-.33,-.48,Z0+n[1]-.20))@R(8,'Y'),2,s=1.04)
for i,nm in left.items():rock(nm,T(((i-3.5)*.452,-.25-.03*(i%2),zt))@R((i*37%5-2)*1.5,'Z'),i)
import imageio.v3 as iio
from PIL import Image
hx=lambda h:[int(h[i:i+2],16)/255 for i in(0,2,4)]
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
COL=dict(plate=sys.argv[4] if len(sys.argv)>4 else L['stand_color'],plaster='eebb7c',plaster2='fbe6b8',walnut='9a5129',wood='8f4f2a',brass='f7c443',brassd='dc9c2c',bronze='43212a',turq='2fb7a4',cobalt='2f56b0',cream='fff0cf',grout='27357f',terra='cf7440',glass='ffe98f',beam='8a4d28')
COL={M[k].name:v for k,v in COL.items()};SHINE={M[k].name:v for k,v in dict(brass=.5,brassd=.5,turq=1,cobalt=1).items()}
GRAIN=[M['walnut'].name,M['wood'].name];WALL=M['plaster'].name
CORD={}   # each lantern throws one plain solid shape
for o in list(CW.objects):
    if o.name.startswith('Lantern') and o.type=='MESH':o.visible_shadow=True
    if o.name.startswith(('Rib','Rim','Lattice','Link')):o.visible_shadow=False
    if o.name.startswith(('Ceiling','Beam')):o.hide_render=True
    if o.name.startswith('Link'):CORD.setdefault((round(o.location.x,3),round(o.location.y,3)),[]).append(o.location.z)
for (x,y),z in CORD.items():tube('Cord',[(x,y,min(z)-.02),(x,y,3.8)],.010,'bronze',8).visible_camera=False
bpy.context.view_layer.update()
for o in CW.objects:   # a little wobble in the furniture
    if o.type=='MESH' and o.name.startswith(('Top','Apron','Leg','Skirt','Dado')):
        W=o.matrix_world.copy();Wi=W.inverted()
        for v in o.data.vertices:
            p=W@v.co;p.x+=.011*math.sin(p.z*5.1+p.x*3.3);p.z+=.009*math.sin(p.x*4.3+1.2);v.co=Wi@p
LAMPS=[tuple(o.location) for o in S.objects if o.type=='LIGHT' and o.name.startswith('LanternLight')]
for l in [o for o in S.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
mats=[m for m in bpy.data.materials if m.users]
def setmats(kind):
    for m in mats:
        n=m.name;N=m.node_tree.nodes;K=m.node_tree.links
        for x in [x for x in N if x.name.startswith('CT')]:N.remove(x)
        def new(ty):x=N.new(ty);x.name='CT';return x
        out=[x for x in N if x.type=='OUTPUT_MATERIAL'][0]
        if kind=='light':
            d=new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);K.new(d.outputs[0],out.inputs[0]);continue
        e=new('ShaderNodeEmission');K.new(e.outputs[0],out.inputs[0]);g=new('ShaderNodeNewGeometry')
        if kind=='normal':
            q=new('ShaderNodeVectorMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=q.inputs[2].default_value=(.5,.5,.5);K.new(g.outputs['Normal'],q.inputs[0]);K.new(q.outputs[0],e.inputs[0])
        elif kind=='depth':   # how far each point stands out from the wall
            q=new('ShaderNodeSeparateXYZ');K.new(g.outputs['Position'],q.inputs[0]);z=new('ShaderNodeMath');z.operation='MULTIPLY';z.inputs[1].default_value=-1/.7;K.new(q.outputs[1],z.inputs[0]);K.new(z.outputs[0],e.inputs[0])
        elif kind=='props':e.inputs[0].default_value=(.03 if n=='imgpainting.png' else .12 if n.startswith('imgname') else SHINE.get(n,0),1 if n==WALL else 0,1 if n=='glass' else 0,1)
        elif kind=='lines' and not m.get('img')=='painting.png':e.inputs[0].default_value=(0,0,0,1)
        elif m.get('img'):
            q=new('ShaderNodeTexImage');q.image=bpy.data.images.load(HERE0+'/'+('lines.png' if kind=='lines' else m['img']),check_existing=True);K.new(q.outputs[0],e.inputs[0])
        else:
            k=hx(COL.get(n,'eebb7c'));e.inputs[0].default_value=(*lin(k),1)
            if n in GRAIN or n==WALL:
                mp=new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.5,1.5,26) if n in GRAIN else (1.1,1.1,2.6);K.new(g.outputs['Position'],mp.inputs[0])
                z=new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.5;z.inputs['Detail'].default_value=1;K.new(mp.outputs[0],z.inputs['Vector']);q=new('ShaderNodeValToRGB');q.color_ramp.interpolation='CONSTANT'
                q.color_ramp.elements[0].color=(*lin(k),1);q.color_ramp.elements[1].position=.56;q.color_ramp.elements[1].color=(*lin([c*(.84 if n in GRAIN else .965) for c in k]),1);K.new(z.outputs[0],q.inputs[0]);K.new(q.outputs[0],e.inputs[0])
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co
co.location=(-.25,-4.8,1.95);co.rotation_euler=(pi/2,0,0);cam.sensor_width=36;D=4.8;vw,cz=4.84,1.88
cam.sensor_fit='HORIZONTAL';cam.lens=36*D/vw;cam.shift_x=.25/vw;cam.shift_y=(cz-1.95)/vw
W,H=int(2400*SCALE),int(1080*SCALE);S.render.resolution_x,S.render.resolution_y=W*2,H*2
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.use_denoising=False;c.use_adaptive_sampling=False;c.max_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='16';S.view_settings.look='None'
def layer(kind,spp,view='Raw',sun=None):
    setmats(kind);S.view_settings.view_transform=view;c.samples=spp
    if sun:
        li=bpy.data.lights.new('S','SUN');li.energy=pi;li.angle=0;so=bpy.data.objects.new('S',li);so.rotation_euler=(-Vector(sun)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(so)
    p=OUT[:-4]+'_layer.png';S.render.filepath=p;bpy.ops.render.render(write_still=True)
    if sun:bpy.data.objects.remove(so)
    a=iio.imread(p);a=a.astype('float32')/np.iinfo(a.dtype).max;os.remove(p);return a[...,:3]
base=layer('albedo',4,'Standard');sun=layer('light',4,sun=(-2.0,-3.4,3.0))[...,0]
for o in CW.objects:
    if o.name.startswith(('Lantern','Cord')):o.visible_shadow=False
soft=layer('light',4,sun=(-2.4,-3.0,4.2))[...,0];nor=layer('normal',2)*2-1;pr=layer('props',2);lines=layer('lines',4,'Standard')[...,:1]
step=lambda a,e,w=.02:np.clip((a-e+w)/(2*w),0,1)
L1=step(sun,.30)[...,None];L2=step(soft,.26)[...,None]
deep,mid,lit=np.array(hx('8a5f9a')),np.array(hx('c590a6')),np.array([1.,.94,.82])
tone=deep*(1-L2)+mid*L2;tone=tone*(1-L1)+lit*L1
from bpy_extras.object_utils import world_to_camera_view as w2c
yy,xx=np.mgrid[0:H*2,0:W*2].astype('float32');px=W*2/vw
n=nor/np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-3);sh=pr[...,0];glass=(pr[...,2]>.5)[...,None]
def toward(*h):h=np.array(h);return n@(h/np.linalg.norm(h))
for o in LAMPS:
    v=w2c(S,co,Vector(o));x,y=v.x*2*W,(1-v.y)*2*H;q=np.hypot(xx-x,yy-y)/px;s=1. if o[2]>2 else .7
    for rad,k in((.62,.10),(.40,.13),(.24,.15)):tone=tone+(np.array([1.12,1.04,.84])-tone)*(step(-q,-rad*s,.006)*k)[...,None]
stone=(sh>.06)&(sh<.18);up=toward(-.35,-.25,.9)   # stones: light tops, dark undersides, in hard steps
img=base*np.where(glass,1.,tone);img=img+(np.array(hx('733c14'))*lit-img)*lines*L['line_opacity'];img=img+(1-img)*(stone*step(up,.62,.02)*.38)[...,None];img=img*(1-.22*(stone*step(-up,.12,.02))[...,None])
img=img+(1-img)*(step(toward(-.68,-.50,.54),.990,.003)*(sh>.25)*(.55+.4*L1[...,0]))[...,None]
img=img+(1-img)*(step(toward(.80,-.50,-.10),.970,.006)*(sh>.25)*.22)[...,None]
img=img*(1-.20*(step(np.sin(n[...,0]*5.5+.6),.45,.05)*((sh>.25)&(sh<.75)))[...,None])
if MODE=='room':
    dep=layer('depth',1)[...,0][::2,::2];hole=((sh>.02)&(sh<.045))[...,None]*(1-lines)
    down=lambda a:a.reshape(H,2,W,2,-1).mean((1,3));keep=down(1-hole);line=np.array(hx('733c14'))*lit
    col=down(np.clip(img,0,1)*(1-hole))+0*keep;col=np.where(keep>.004,col/np.maximum(keep,.004),line)
    # the painting's own share of a half-covered pixel was mixed into the line colour; use the plain line colour there
    only=down(((sh>.02)&(sh<.045))[...,None]*1.)>.99;col=np.where(only,line,col)
    u8=lambda a:(np.clip(a,0,1)*255+.5).astype('uint8');save=lambda a,f:Image.fromarray(u8(a)).save(OUT[:-4]+f)
    save(col,'_room.png');save(np.concatenate([down(L1),down(L2),keep],-1),'_light.png');save(np.repeat(dep[...,None],3,-1),'_depth.png')
    json.dump(dict(eye=list(co.location),vw=vw,vh=vw*H/W,cz=cz,canvas=[-w/2,Z0-h/2,w,h],opacity=L['bg_opacity'],table=zt,rocks=ROCKS,
        stands=[[x,-.032,Z0+z-SH] for x,z in L['nodes']]),open(OUT[:-4]+'.json','w'))
img=np.clip(img,0,1).reshape(H,2,W,2,3).mean((1,3));Image.fromarray((img*255+.5).astype('uint8')).save(OUT)
