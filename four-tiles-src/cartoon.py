"""The Four tiles (puzzle 11): the kitchen scene from vases.py as a flat-coloured cartoon.
python3 cartoon.py <scale> <out.png>
Blender draws plain layers (colour, sunlight, soft light, surface direction) and they are put together here in hard steps."""
import sys,os,math
HERE0=os.path.dirname(os.path.abspath(__file__));SCALE=float(sys.argv[1]);OUT=os.path.abspath(sys.argv[2]);TMP=OUT[:-4]+'_layer_'
t=open(os.path.join(HERE0,'vases.py')).read();t=t[:t.index('# ───────── light and camera')]
def r(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
# bolder, rounder shapes than the realistic scene
r("def outline(","""SHAPE.update(urn=[(0,0),(.19,0),(.205,.02),(.17,.055),(.19,.095),(.32,.24),(.385,.44),(.375,.62),(.30,.75),(.19,.825),(.145,.87),(.155,.91),(.235,.965),(.265,.985),(.255,1),(.21,.985),(.13,.91)],
 bottle=[(0,0),(.20,0),(.22,.02),(.33,.17),(.34,.31),(.25,.45),(.12,.56),(.08,.68),(.08,.84),(.14,.96),(.145,1),(.11,.985),(.05,.86)],
 jar=[(0,0),(.22,0),(.25,.015),(.29,.05),(.39,.20),(.42,.40),(.40,.60),(.33,.74),(.23,.83),(.19,.875),(.20,.925),(.25,.975),(.245,1),(.20,.985),(.15,.93)])
def outline(""")
r("dallah(-.62,-.34,.68,1.15)","dallah(-.62,-.34,.68,1.45)")
r("((-1.72,.17),(-1.28,.14),(-.88,.155),(-.50,.12))","((-1.66,.20),(-1.13,.165),(-.60,.185))")
r("'bottle',(.05,.34,.16),","'bottle',(.20,.55,.20),")
sys.argv=['vases.py','3','1','1','x'];__file__=os.path.join(HERE0,'vases.py');exec(t)
from PIL import Image
def hx(h):return [int(h[i:i+2],16)/255 for i in(0,2,4)]
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
COL=dict(white='f7e6bf',plaster='f0cf98',plaster2='f4dcae',wood='a8622f',copper='ee8a4c',bronze='5b3a2e',turq='2fb7b0',cobalt='2f56b0',cream='fff0cf',grout='b98d5e',brass='f4bd3c',brassd='d99a2e',lemon='ffa726',terra='cf7440',inner='d9b47c',dark='3a2530')
COL={M[k].name:v for k,v in COL.items() if k in M}   # by Blender's own material names
VASE={(.05,.42,.41):'35cfc6',(.56,.25,.115):'e08347',(.50,.21,.095):'d4713a',(.62,.36,.19):'f0ad6c',(.60,.33,.17):'eda362',(.80,.76,.66):'fff6df',(.20,.55,.20):'6cc04a',(.05,.40,.39):'2fb7b0'}
SHINE={M[k].name:v for k,v in {'copper':.5,'brass':.5,'brassd':.5,'turq':1,'cobalt':1,'lemon':1}.items()}
WOOD,WHITE=M['wood'].name,M['white'].name
# a touch of wobble so nothing is ruler-straight
for o in CW.objects:
    if o.type!='MESH' or o.name.startswith(('Blind','Vase','Tile','cut','Niche','Wall','Lantern','Sill')):continue
    W=o.matrix_world.copy();Wi=W.inverted()
    for v in o.data.vertices:
        p=W@v.co;a=.011;p.x+=a*math.sin(p.z*5.1+p.x*3.3);p.z+=a*math.sin(p.x*4.3+1.2);v.co=Wi@p
for l in [o for o in S.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
mats={m.name:m for m in bpy.data.materials if m.users};glz={}
for n,m in mats.items():
    if n[0]=='v' and n in bpy.data.images:   # find the glaze this vase was given
        q=[x for x in m.node_tree.nodes if x.type=='VALTORGB'];c=tuple(round(x,3) for x in q[0].color_ramp.elements[0].color[:3]);glz[n]=min(VASE,key=lambda k:sum((a-b)**2 for a,b in zip(k,c)))
def setmats(kind):
    for n,m in mats.items():
        if not m.use_nodes:continue
        N=m.node_tree.nodes;L=m.node_tree.links
        for x in [x for x in N if x.name.startswith('CT')]:N.remove(x)
        def new(ty):x=N.new(ty);x.name='CT';return x
        out=[x for x in N if x.type=='OUTPUT_MATERIAL'][0]
        if kind=='light':
            d=new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);L.new(d.outputs[0],out.inputs[0]);continue
        e=new('ShaderNodeEmission');L.new(e.outputs[0],out.inputs[0])
        if kind=='normal':
            g=new('ShaderNodeNewGeometry');a=new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=(.5,.5,.5);a.inputs[2].default_value=(.5,.5,.5);L.new(g.outputs['Normal'],a.inputs[0]);L.new(a.outputs[0],e.inputs[0])
        elif kind=='props':
            sh=SHINE.get(n,0)
            if n in glz:sh=0 if VASE[glz[n]] in('e08347','d4713a','f0ad6c','eda362') else 1
            e.inputs[0].default_value=(sh,0,0,1)
        else:
            c=VASE[glz[n]] if n in glz else COL.get(n,'f0cf98');c=lin(hx(c));e.inputs[0].default_value=(*c,1)
            if n in glz:
                t=new('ShaderNodeTexImage');t.image=bpy.data.images[n];x=new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*c,1);x.inputs[7].default_value=(*lin(hx('1d2452' if VASE[glz[n]] not in('e08347','d4713a','f0ad6c','eda362') else '8a3322')),1);L.new(t.outputs[0],x.inputs[0]);L.new(x.outputs[2],e.inputs[0])
            elif n in(WOOD,WHITE):   # a few flat brush marks
                g=new('ShaderNodeNewGeometry');mp=new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.5,1.5,26) if n==WOOD else (1.1,1.1,2.6);L.new(g.outputs['Position'],mp.inputs[0])
                z=new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.5;z.inputs['Detail'].default_value=1;L.new(mp.outputs[0],z.inputs['Vector']);q=new('ShaderNodeValToRGB');q.color_ramp.interpolation='CONSTANT'
                q.color_ramp.elements[0].color=(*c,1);q.color_ramp.elements[1].position=.56;q.color_ramp.elements[1].color=(*lin(hx('8f4f27' if n==WOOD else 'f4e0b6')),1);L.new(z.outputs[0],q.inputs[0]);L.new(q.outputs[0],e.inputs[0])
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co
VH,CZ,D=1.98,1.38,4.6;VW=VH*2400/1080;co.location=(-.22,-D,1.42);co.rotation_euler=(pi/2,0,0);cam.sensor_width=36;cam.lens=36*D/VW;cam.shift_x=.22/VW;cam.shift_y=(CZ-1.42)/VW
W,H=int(2400*SCALE),int(1080*SCALE);S.render.resolution_x,S.render.resolution_y=W*2,H*2
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.use_denoising=False;c.use_adaptive_sampling=False;c.max_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='16';S.view_settings.look='None'
blinds=[o for o in CW.objects if o.name.startswith('Blind')]
def layer(name,kind,spp,view='Raw',sun=None,window=False):
    setmats(kind);S.view_settings.view_transform=view;c.samples=spp
    for b in blinds:b.hide_render=not window
    if sun:l=light('SUN',sun,(0,0,0),pi,(1,1,1),.0)
    S.render.filepath=TMP+name+'.png';bpy.ops.render.render(write_still=True)
    if sun:bpy.data.objects.remove([o for o in S.objects if o.type=='LIGHT'][-1])
    import imageio.v3 as iio
    a=iio.imread(TMP+name+'.png');a=a.astype('float32')/np.iinfo(a.dtype).max;os.remove(TMP+name+'.png');return a[...,:3]
base=layer('colour','albedo',4,'Standard');sun=layer('sun','light',4,sun=(-3.2,-3.6,3.9),window=True)[...,0];soft=layer('soft','light',4,sun=(-2.4,-3.0,4.2))[...,0]
nor=layer('normal','normal',2)*2-1;pr=layer('props','props',2)
# ───────── put the layers together in hard steps
step=lambda a,e,w=.02:np.clip((a-e+w)/(2*w),0,1)
L1=step(sun,.30)[...,None];L2=step(soft,.26)[...,None]
deep,mid,lit=np.array(hx('8d7cc0')),np.array(hx('d3c4ea')),np.array([1.,1,1])
tone=deep*(1-L2)+mid*L2;tone=tone*(1-L1)+lit*L1;img=base*tone
img=img*(1-L1*.0)+0;n=nor/np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-3)
h=np.array([-.68,-.50,.54]);h/=np.linalg.norm(h);s=(n@h);sh=pr[...,0]
img+=(1-img)*(step(s,.990,.003)*(sh>.25)*(.55+.4*L1[...,0]))[...,None]                       # one crisp highlight
h2=np.array([.80,-.50,-.10]);h2/=np.linalg.norm(h2);img+=(1-img)*(step(n@h2,.970,.006)*(sh>.25)*.22)[...,None]   # bounce on the far side
metal=(sh>.25)&(sh<.75);band=step(np.sin(n[...,0]*5.5+.6),.45,.05)*metal;img=img*(1-.20*band[...,None])
img=np.clip(img,0,1).reshape(H,2,W,2,3).mean((1,3));Image.fromarray((img*255+.5).astype('uint8')).save(OUT)
