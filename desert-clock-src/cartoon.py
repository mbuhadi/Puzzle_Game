"""The Desert Clock as a flat-coloured cartoon, in the look of the Four Tiles vase scenes.
python3 cartoon.py <scale> <out.png>          a quick look, hands included
python3 cartoon.py 1 out/room.png final       the pictures for the page: full, dim (lantern flicker) and win
Blender draws plain layers (colour, sunlight, soft light, surface direction); they are put together here in hard steps."""
import sys,os,math
HERE0=os.path.dirname(os.path.abspath(__file__));SCALE=float(sys.argv[1]);OUT=os.path.abspath(sys.argv[2]);FINAL=len(sys.argv)>3
t=open(HERE0+'/scene.py').read();t=t[:t.index('# ───────── LIGHT')].replace('os.path.abspath(__file__)','os.path.abspath(HERE0+"/scene.py")')
def r(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
r('/cinzel.ttf','/cinzel-numerals.ttf')   # digits with clean, single outlines
# bolder, rounder shapes than the realistic clock
r("w=.0032 if big else .0013","w=.0055 if big else .0024");r("r0=r1-(.018 if big else .011)","r0=r1-(.020 if big else .012)")
r("cu.size=.077","cu.size=.088");r("cu.offset=.0014","cu.offset=.0008");r("cu.extrude=.0022;cu.bevel_depth=.0007","cu.extrude=.0006;cu.bevel_depth=0")
r("star(.034,8,R*math.sin(a)","star(.047,8,R*math.sin(a)");r("star(.019,8,R*","star(.027,8,R*")
r("s=.0105 if len(pts)<7 else sr.choice([.0032,.0045,.006])","s=.019 if len(pts)<7 else sr.choice([.009,.012])");r("while len(pts)<34","while len(pts)<22")
r("handmesh(.408,.0125,.075,0,0)","handmesh(.408,.021,.085,0,0)");r("handmesh(.255,.0175,.062,.034,.165)","handmesh(.262,.027,.075,.042,.165)")
r("dallah(-.47,-.23,zt,1.0)","dallah(-.50,-.23,zt,1.22)");r("lantern(-1.24,-.50,2.20,1.15,3.8,30)","lantern(-1.30,-.50,2.20,1.25,3.8,30)")
r("(Rf+.034,-.07),(Rf+.034,-.108),(Rf+.024,-.121),(Rf+.012,-.124)","(Rf+.046,-.07),(Rf+.046,-.110),(Rf+.034,-.128),(Rf+.014,-.132)")
exec(t)
cap.scale=(1.45,1,1.45)
import imageio.v3 as iio
from PIL import Image
hx=lambda h:[int(h[i:i+2],16)/255 for i in(0,2,4)]
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
COL=dict(plaster='eebb7c',plaster2='fbe6b8',walnut='9a5129',wood='8f4f2a',brass='f7c443',brassd='dc9c2c',bronze='43212a',ivory='fff0cf',enamel='2c42a0',dune1='b4553f',dune2='df7c3a',dune3='f4b25a',turq='2fb7a4',cobalt='2f56b0',cream='fff0cf',grout='27357f',glaze='fff6df',date='7a3324',pot='d4713a',terra='cf7440',glass='ffe98f',beam='8a4d28')
COL={M[k].name:v for k,v in COL.items()};SHINE={M[k].name:v for k,v in dict(brass=.5,brassd=.5,turq=1,cobalt=1,glaze=1).items()}
GRAIN=[M['walnut'].name,M['wood'].name];WALL=M['plaster'].name
# a lantern throws one solid shape: body closed, lattice and chain left out, a plain cord instead
CORD=[]
for o in list(CW.objects):
    if o.name.startswith('Lantern') and o.type=='MESH':o.visible_shadow=True
    if o.name.startswith(('Rib','Rim','Lattice','Link')):o.visible_shadow=False
    if o.name.startswith(('Ceiling','Beam')):o.hide_render=True   # above the picture, and in the way of the light
    if o.name.startswith('Link'):CORD.append(o.location.copy())
CUR[0]=CW;c=tube('Cord',[(CORD[0].x,CORD[0].y,min(v.z for v in CORD)-.02),(CORD[0].x,CORD[0].y,3.8)],.010,'bronze',8);c.visible_camera=False
# a little wobble so the furniture isn't ruler-straight (the clock stays true: it has to be read)
for o in CW.objects:
    if o.type=='MESH' and o.name.startswith(('Top','Apron','Leg','Skirt','Dado')):
        W=o.matrix_world.copy();Wi=W.inverted()
        for v in o.data.vertices:
            p=W@v.co;p.x+=.011*math.sin(p.z*5.1+p.x*3.3);p.z+=.009*math.sin(p.x*4.3+1.2);v.co=Wi@p
LAMPS=[(tuple(o.location)) for o in S.objects if o.type=='LIGHT' and o.name.startswith('LanternLight')]
for l in [o for o in S.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
mats=[m for m in bpy.data.materials if m.users]
def setmats(kind):
    for m in mats:
        n=m.name;N=m.node_tree.nodes;L=m.node_tree.links
        for x in [x for x in N if x.name.startswith('CT')]:N.remove(x)
        def new(ty):x=N.new(ty);x.name='CT';return x
        out=[x for x in N if x.type=='OUTPUT_MATERIAL'][0]
        if kind=='light':
            d=new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);L.new(d.outputs[0],out.inputs[0]);continue
        e=new('ShaderNodeEmission');L.new(e.outputs[0],out.inputs[0]);g=new('ShaderNodeNewGeometry')
        if kind=='normal':
            a=new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=a.inputs[2].default_value=(.5,.5,.5);L.new(g.outputs['Normal'],a.inputs[0]);L.new(a.outputs[0],e.inputs[0])
        elif kind=='props':e.inputs[0].default_value=(SHINE.get(n,0),1 if n==WALL else 0,1 if n=='glass' else 0,1)
        else:
            k=hx(COL.get(n,'eebb7c'));e.inputs[0].default_value=(*lin(k),1)
            if n in GRAIN or n==WALL:   # a few flat brush marks
                mp=new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.5,1.5,26) if n in GRAIN else (1.1,1.1,2.6);L.new(g.outputs['Position'],mp.inputs[0])
                z=new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.5;z.inputs['Detail'].default_value=1;L.new(mp.outputs[0],z.inputs['Vector']);q=new('ShaderNodeValToRGB');q.color_ramp.interpolation='CONSTANT'
                q.color_ramp.elements[0].color=(*lin(k),1);q.color_ramp.elements[1].position=.56;q.color_ramp.elements[1].color=(*lin([a*(.84 if n in GRAIN else .965) for a in k]),1);L.new(z.outputs[0],q.inputs[0]);L.new(q.outputs[0],e.inputs[0])
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co   # same camera as scene.py
co.location=(-.62,-4.5,1.72);aim=Vector((0,0,1.72))-co.location;co.rotation_euler=(pi/2,0,-math.atan2(aim.x,aim.y));cam.sensor_width=36;D=aim.length
vw,cz=4.99,1.705;cam.sensor_fit='HORIZONTAL';cam.lens=36*D/vw;cam.shift_y=(cz-1.72)/vw
W,H=int(2496*SCALE),int(960*SCALE);S.render.resolution_x,S.render.resolution_y=W*2,H*2
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.use_denoising=False;c.use_adaptive_sampling=False;c.max_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='16';S.view_settings.look='None'
bpy.context.view_layer.update()
if FINAL:   # the page draws the hands itself
    dg=bpy.context.evaluated_depsgraph_get();MP=co.calc_matrix_camera(dg,x=W,y=H)@co.matrix_world.inverted()
    cm=cap.evaluated_get(dg).to_mesh();cm.calc_loop_triangles()
    json.dump(dict(mvp=[list(q) for q in MP],eye=list(co.location),clock=list(C),yh=YH,ym=YM,hour=HH,minute=HM,cap=[[(v.co.x*1.45,v.co.y,v.co.z*1.45) for v in cm.vertices],[tuple(q.vertices) for q in cm.loop_triangles]]),open(OUT[:-4]+'.json','w'))
    for o in CH.objects:o.hide_render=True
def layer(kind,spp,view='Raw',sun=None):
    setmats(kind);S.view_settings.view_transform=view;c.samples=spp
    if sun:
        li=bpy.data.lights.new('S','SUN');li.energy=pi;li.angle=0;so=bpy.data.objects.new('S',li);so.rotation_euler=(-Vector(sun)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(so)
    p=OUT[:-4]+'_layer.png';S.render.filepath=p;bpy.ops.render.render(write_still=True)
    if sun:bpy.data.objects.remove(so)
    a=iio.imread(p);a=a.astype('float32')/np.iinfo(a.dtype).max;os.remove(p);return a[...,:3]
base=layer('albedo',4,'Standard');sun=layer('light',4,sun=(-2.0,-3.4,3.0))[...,0]
CUR[0]=CW
for o in CW.objects:   # one light only, so the lantern's shadow is never doubled
    if o.name.startswith(('Lantern','Cord')):o.visible_shadow=False
soft=layer('light',4,sun=(-2.4,-3.0,4.2))[...,0];nor=layer('normal',2)*2-1;pr=layer('props',2)
step=lambda a,e,w=.02:np.clip((a-e+w)/(2*w),0,1)
L1=step(sun,.30)[...,None];L2=step(soft,.26)[...,None]
deep,mid,lit=np.array(hx('8a5f9a')),np.array(hx('c590a6')),np.array([1.,.94,.82])
tone=deep*(1-L2)+mid*L2;tone=tone*(1-L1)+lit*L1
bpy.context.view_layer.update();from bpy_extras.object_utils import world_to_camera_view as w2c
yy,xx=np.mgrid[0:H*2,0:W*2].astype('float32');px=W*2/vw
n=nor/np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-3);sh=pr[...,0];glass=(pr[...,2]>.5)[...,None];wall=pr[...,1]
def toward(*h):h=np.array(h);return n@(h/np.linalg.norm(h))
def at(p):v=w2c(S,co,Vector(p));return v.x*2*W,(1-v.y)*2*H
def finish(pool,win=False):
    T=tone.copy();B=base
    for o in LAMPS:   # stepped pools of light round each lantern
        x,y=at(o);q=np.hypot(xx-x,yy-y)/px;s=(1.0 if o[2]>2 else .8)*(.86+.14*pool)
        for rad,k in((.62,.10),(.40,.13),(.24,.15)):T=T+(np.array([1.12,1.04,.84])-T)*(step(-q,-rad*s,.006)*k*(.55+.45*pool))[...,None]
    if win:   # solved: rays burst from behind the clock and the night on its face lights up
        x,y=at(C+Vector((0,-.1,0)));q=np.hypot(xx-x,yy-y)/px;a=np.arctan2(yy-y,xx-x)
        ray=step(np.sin(a*12+.0),0,.03);near=step(-q,-1.02,.006)*.5+step(-q,-1.55,.006)*.5
        T=T+(np.array([1.16,1.14,.92])-T)*(wall*ray*(.35+.55*near)*(.35+.65*L1[...,0]))[...,None]
        T=T+(np.array([1.10,1.05,.86])-T)*(wall*(1-ray)*.35*near*L1[...,0])[...,None]
        face=step(-q,-.335,.004);gold=face*(base[...,0]>.8)*(base[...,2]<.31)*(base[...,1]>.66);night=face*(base[...,2]>.5)*(base[...,0]<.4);gem=(q<.68)*(base[...,1]>.6)*(base[...,0]<.4)*(1-face)
        B=base.copy()
        for m,h in((gold,'fff3a0'),(night,'4a6ce0'),(gem,'7ff5dc')):B=B+(np.array(hx(h))-B)*m[...,None]
        T=T+(1.-T)*np.maximum(gold,gem)[...,None]
    img=B*np.where(glass,1.,T)
    img=img+(1-img)*(step(toward(-.68,-.50,.54),.990,.003)*(sh>.25)*(.55+.4*L1[...,0]))[...,None]
    img=img+(1-img)*(step(toward(.80,-.50,-.10),.970,.006)*(sh>.25)*.22)[...,None]
    img=img*(1-.20*(step(np.sin(n[...,0]*5.5+.6),.45,.05)*((sh>.25)&(sh<.75))*(1-gold if win else 1))[...,None])
    if win:   # a few big cartoon sparkles on the wall
        for a,d,r in((22,.95,.10),(48,.80,.05),(135,.80,.055),(160,.90,.085),(188,.86,.05),(-16,1.02,.06),(27,1.34,.05),(6,1.42,.075)):
            cx,cy=x+math.cos(math.radians(a))*d*px,y-math.sin(math.radians(a))*d*px;u=(np.sqrt(np.abs(xx-cx))+np.sqrt(np.abs(yy-cy)))/math.sqrt(r*px)
            img=img+(np.array(hx('fffbe0'))-img)*(step(-u,-1,.02)*wall)[...,None]
    img=np.clip(img,0,1).reshape(H,2,W,2,3).mean((1,3));return Image.fromarray((img*255+.5).astype('uint8'))
if FINAL:
    for k,a in(('full',(1,)),('dim',(0,)),('win',(1,True))):finish(*a).save(OUT[:-4]+f'_{k}.png')
else:finish(1).save(OUT)
