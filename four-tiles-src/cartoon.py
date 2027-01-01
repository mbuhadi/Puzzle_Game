"""The Four tiles (puzzle 11): the four home scenes from vases.py as flat-coloured cartoons.
python3 cartoon.py <1-4> <scale> <out.png>
Blender draws plain layers (colour, sunlight, soft light, surface direction) and they are put together here in hard steps."""
import sys,os,math
HERE0=os.path.dirname(os.path.abspath(__file__));KK=int(sys.argv[1]);SCALE=float(sys.argv[2]);OUT=os.path.abspath(sys.argv[3]);TMP=OUT[:-4]+'_layer_'
t=open(os.path.join(HERE0,'vases.py')).read();t=t[:t.index('# ───────── light and camera')]
def r(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
# bolder, rounder shapes than the realistic scene
r("def outline(","""SHAPE.update(amphora=[(0,0),(.17,0),(.19,.015),(.215,.05),(.31,.20),(.375,.38),(.385,.53),(.335,.68),(.215,.79),(.135,.855),(.13,.91),(.20,.975),(.225,.992),(.21,1),(.17,.985),(.10,.92)],
 drop=[(0,0),(.20,0),(.225,.015),(.245,.05),(.345,.20),(.39,.38),(.375,.55),(.275,.70),(.15,.795),(.10,.87),(.105,.93),(.165,.985),(.16,1),(.13,.985),(.07,.93)],
 urn=[(0,0),(.19,0),(.205,.02),(.17,.055),(.19,.095),(.32,.24),(.385,.44),(.375,.62),(.30,.75),(.19,.825),(.145,.87),(.155,.91),(.235,.965),(.265,.985),(.255,1),(.21,.985),(.13,.91)],
 bottle=[(0,0),(.20,0),(.22,.02),(.33,.17),(.34,.31),(.25,.45),(.12,.56),(.08,.68),(.08,.84),(.14,.96),(.145,1),(.11,.985),(.05,.86)],
 jar=[(0,0),(.22,0),(.25,.015),(.29,.05),(.39,.20),(.42,.40),(.40,.60),(.33,.74),(.23,.83),(.19,.875),(.20,.925),(.25,.975),(.245,1),(.20,.985),(.15,.93)])
def outline(""")
r("dallah(-.62,-.34,.68,1.15)","dallah(-.62,-.34,.68,1.45)")
r("((-1.72,.17),(-1.28,.14),(-.88,.155),(-.50,.12))","((-1.66,.20),(-1.13,.165),(-.60,.185))")
r("'bottle',(.05,.34,.16),","'bottle',(.20,.55,.20),")
r("rng(3).uniform(.85,1.1","rng(3).uniform(.999,1")
r("sky((24.5,14.2,1.4))","sky((24.0,12.7,1.5))")
r('desert([(9.5,.72),(11.9,.76)])','desert([(8.7,.66),(10.9,.70)])');r('palm(4.8,4.6','palm(5.2,4.6')
r("m='plaster2',out=.08","m='plaster2',out=.17");r("sill(VX,.5,.84,'wood',.07)","sill(VX,.5,.84,'wood',.14)")   # the big vases stand fully on their sills
_f=open(os.path.join(HERE0,'finjals.py')).read();_f=_f[_f.index('_t=tube'):_f.index('dallah(.176')].replace("('Spout','Handle')","('Spout','Handle','Bracket')").replace('n=len(pts);','n=len(pts);rad=rad if isinstance(rad,(list,tuple)) else [rad]*n;')
r("# ───────── building parts",_f+"# ───────── building parts")
# puffy cartoon trees instead of thousands of leaves
r("if K==1:   # the courtyard","def cypress(x,y,h,seed):\n    lathe('Puff',[(0,.2),(h*.05,.25),(h*.09,h*.15),(h*.10,h*.32),(h*.082,h*.55),(h*.05,h*.78),(h*.018,h*.95),(0,h)],'leaf',n=40,loc=(x,y,0));tube('Trunk',[(x,y,-.3),(x,y,.4)],[.1,.1],'bark',8)\ndef tree(x,y,h,seed,s=1):\n    r=random.Random(seed);tube('Trunk',[(x,y,-.3),(x+.1,y,h*.3),(x-.05,y,h*.6)],[.2,.15,.12],'bark',12)\n    for i in range(7):\n        q=r.uniform(.55,.95);a=i*2.4;cushion(x+math.cos(a)*.95*(i>0),y+math.sin(a)*.6,h*(.66+.07*r.random()+.12*(i==0)),q*2.1,q*2,q*1.5,'leaf',.95)\nif K==1:   # the courtyard")
sys.argv=['vases.py',str(KK),'1','1','x'];__file__=os.path.join(HERE0,'vases.py');exec(t)
from PIL import Image
def hx(h):return [int(h[i:i+2],16)/255 for i in(0,2,4)]
lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
COL=dict(white='f7e6bf',plaster='f0cf98',plaster2='f4dcae',wood='a8622f',copper='ee8a4c',bronze='5b3a2e',turq='2fb7b0',cobalt='2f56b0',cream='fff0cf',grout='b98d5e',brass='f4bd3c',brassd='d99a2e',lemon='ffa726',terra='cf7440',inner='d9b47c',dark='3a2530',walnut='7d4023',oldbeam='8a4d28',beam='8a4d28',pot='d4713a',leaf='3fa356',bark='8a5230',sand='f0b56a',black='3a2a58',stone='d9b48c',block='d8a871',far='e0b27c',plaster_='f0cf98',
 moon='fff3c4',glass='ffe38a',sky='3a4fa8',night='4668c8')
COL.update({1:dict(plaster='eebb7c',plaster2='f8dca6',inner='c98a5a'),2:dict(plaster='f3c684',plaster2='fbe6b8',inner='c98a5c',wood='8f4f2a'),3:{},4:dict(plaster='f2b892',plaster2='fdeccb',inner='c07f66')}[KK])
if KK==2:   # moonlight behind the window screens
    M['night']=mat('night',(0,0,1))
    for o in [o for o in CW.objects if o.name.startswith('Niche back.')]:o.data.materials[0]=M['night']
COL={M[k].name:v for k,v in COL.items() if k in M}   # by Blender's own material names
VASE={(.05,.42,.41):'35cfc6',(.56,.25,.115):'e08347',(.50,.21,.095):'d4713a',(.62,.36,.19):'f0ad6c',(.60,.33,.17):'eda362',(.80,.76,.66):'fff6df',(.20,.55,.20):'6cc04a',(.05,.40,.39):'2fb7b0',(.02,.07,.25):'2b46a8',(.012,.04,.17):'2c3f9e',(.80,.74,.62):'fff0cf',(.02,.27,.28):'2a9a96'}
CLAY=('e08347','d4713a','f0ad6c','eda362')
def paint(h):return ('43141a' if KK==1 else '8a3322') if h in CLAY else 'ffd257' if h=='2c3f9e' else '2746a8' if h in('fff6df','fff0cf') and KK!=3 else '1d2452'
SHINE={M[k].name:v for k,v in {'copper':.5,'brass':.5,'brassd':.5,'turq':1,'cobalt':1,'lemon':1}.items() if k in M}
WOOD,WHITE=M['wood'].name,M['white'].name
# each lantern throws one solid shape: the body closed, the fine lattice and chain left out, a plain cord instead
BODY=[o for o in CW.objects if o.name.startswith('Lantern') and o.type=='MESH'];CORDS={}
for o in BODY:o.visible_shadow=True
for o in CW.objects:
    if o.name.startswith(('Rib','Rim','Lattice')):o.visible_shadow=False
    if o.name.startswith('Link'):o.visible_shadow=False;CORDS.setdefault((round(o.location.x,3),round(o.location.y,3)),[]).append(o.location.z)
for (x,y),z in CORDS.items():
    o=tube('Cord',[(x,y,min(z)-.02),(x,y,max(z)+.02)],.009,'bronze',8);o.visible_camera=False;BODY.append(o)
BODY+=[o for o in CW.objects if o.name.startswith('Bracket')]
for o in CW.objects:
    if KK==4 and o.name.startswith('Leaves'):o.visible_shadow=False
# a touch of wobble so nothing is ruler-straight
for o in CW.objects:
    if o.type!='MESH' or o.name.startswith(('Blind','Vase','Tile','cut','Niche','Wall','Lantern','Sill','Surround','Panel','Rosette','Screen','Leaves','Fronds','Dunes','Sky','Moon','Puff','Cushion')):continue
    W=o.matrix_world.copy();Wi=W.inverted()
    for v in o.data.vertices:
        p=W@v.co;a=.011;p.x+=a*math.sin(p.z*5.1+p.x*3.3);p.z+=a*math.sin(p.x*4.3+1.2);v.co=Wi@p
LAMPS=[tuple(o.location) for o in S.objects if o.type=='LIGHT' and o.name.startswith('LanternLight')]
for o in [o for o in CW.objects if o.name.startswith('Beam') and KK==2]:bpy.data.objects.remove(o)   # above the picture; their shadows crossed the symbol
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
            if n in glz:sh=0 if VASE[glz[n]] in CLAY else 1
            g=new('ShaderNodeNewGeometry');sp=new('ShaderNodeSeparateXYZ');gt=new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.85;cb=new('ShaderNodeCombineXYZ')
            L.new(g.outputs['Position'],sp.inputs[0]);L.new(sp.outputs[1],gt.inputs[0]);L.new(gt.outputs[0],cb.inputs[1]);cb.inputs[0].default_value=sh;cb.inputs[2].default_value={'sky':1,'moon':.5,'glass':.5,'night':.5}.get(n,0);L.new(cb.outputs[0],e.inputs[0])
        else:
            c=VASE[glz[n]] if n in glz else COL.get(n,'f0cf98');c=lin(hx(c));e.inputs[0].default_value=(*c,1)
            if n in glz:
                t=new('ShaderNodeTexImage');t.image=bpy.data.images[n];x=new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*c,1);x.inputs[7].default_value=(*lin(hx(paint(VASE[glz[n]]))),1);L.new(t.outputs[0],x.inputs[0]);L.new(x.outputs[2],e.inputs[0])
            elif n in('sadu','sadu2','seat'):
                x=new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[3].default_value=1.75;L.new([q for q in N if q.type=='TEX_IMAGE'][0].outputs[0],x.inputs[0]);L.new(x.outputs[0],e.inputs[0])
            elif n in [M[q].name for q in('block','stone','terra')]:   # each stone a little different
                q=new('ShaderNodeAttribute');q.attribute_name='tint';x=new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.55;x.inputs[6].default_value=(*c,1);L.new(q.outputs['Color'],x.inputs[7]);L.new(x.outputs[2],e.inputs[0])
            elif n in(WOOD,WHITE,M['plaster'].name,M['walnut'].name):   # a few flat brush marks
                g=new('ShaderNodeNewGeometry');mp=new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.5,1.5,26) if n==WOOD and KK!=4 else (20,20,1.2) if n in(WOOD,M['walnut'].name) else (1.1,1.1,2.6);L.new(g.outputs['Position'],mp.inputs[0])
                z=new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.5;z.inputs['Detail'].default_value=1;L.new(mp.outputs[0],z.inputs['Vector']);q=new('ShaderNodeValToRGB');q.color_ramp.interpolation='CONSTANT'
                q.color_ramp.elements[0].color=(*c,1);q.color_ramp.elements[1].position=.56;q.color_ramp.elements[1].color=(*lin([a*(.86 if n in(WOOD,M['walnut'].name) else .965) for a in hx(VASE[glz[n]] if n in glz else COL[n])]),1);L.new(z.outputs[0],q.inputs[0]);L.new(q.outputs[0],e.inputs[0])
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co
VH,CZ,D=1.98,1.38+DZ,4.6;VW=VH*2400/1080;co.location=(-.22,-D,1.42);co.rotation_euler=(pi/2,0,0);cam.sensor_width=36;cam.lens=36*D/VW;cam.shift_x=.22/VW;cam.shift_y=(CZ-1.42)/VW
W,H=int(2400*SCALE),int(1080*SCALE);S.render.resolution_x,S.render.resolution_y=W*2,H*2
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=0
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.use_denoising=False;c.use_adaptive_sampling=False;c.max_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='16';S.view_settings.look='None'
blinds=[o for o in CW.objects if o.name.startswith('Blind')]
def layer(name,kind,spp,view='Raw',sun=None,window=False):
    setmats(kind);S.view_settings.view_transform=view;c.samples=spp
    for b in blinds:b.hide_render=not window
    for o in BODY:o.visible_shadow=name!='soft'   # one light only, so the shadow is never doubled
    if sun:l=light('SUN',sun,(0,0,0),pi,(1,1,1),.0)
    S.render.filepath=TMP+name+'.png';bpy.ops.render.render(write_still=True)
    if sun:bpy.data.objects.remove([o for o in S.objects if o.type=='LIGHT'][-1])
    import imageio.v3 as iio
    a=iio.imread(TMP+name+'.png');a=a.astype('float32')/np.iinfo(a.dtype).max;os.remove(TMP+name+'.png');return a[...,:3]
base=layer('colour','albedo',4,'Standard');sun=layer('sun','light',4,sun=(-3.2,-3.6,3.9) if KK==3 else (-2.0,-3.4,3.0),window=KK==3)[...,0];soft=layer('soft','light',4,sun=(-2.4,-3.0,4.2))[...,0]
nor=layer('normal','normal',2)*2-1;pr=layer('props','props',2)
# ───────── put the layers together in hard steps
step=lambda a,e,w=.02:np.clip((a-e+w)/(2*w),0,1)
L1=step(sun,.30)[...,None];L2=step(soft,.26)[...,None]
deep,mid,lit=np.array(hx('8d7cc0')),np.array(hx('d3c4ea')),np.array([1.,1,1])
if KK!=3:deep,mid,lit=np.array(hx('8a5f9a')),np.array(hx('c590a6')),np.array([1.,.94,.82])   # lamplight at night
tone=deep*(1-L2)+mid*L2;tone=tone*(1-L1)+lit*L1
yy,xx=np.mgrid[0:H*2,0:W*2].astype('float32');px=W*2/VW
if KK!=3:   # soft-stepped pools of light round each lamp
    for o in LAMPS:
        d=D+o[1];cx=W+((o[0]+.22)*D/d-.22)*px;cz=H-(((o[2]-1.42)*D/d+1.42)-CZ)*px;q=np.hypot(xx-cx,yy-cz)/px
        for rad,k in((.62,.10),(.40,.13),(.24,.15)):tone=tone+(np.array([1.12,1.04,.84])-tone)*(step(-q,-rad,.006)*k*(pr[...,1]<.5 if o[1]<1 else pr[...,1]>.5))[...,None]
    out=(pr[...,1]>.5)[...,None];tone=np.where(out,tone*np.array(hx('b9c0ff')),tone)
img=base*np.where((pr[...,2]>.3)[...,None],1.,tone)
if KK==1:   # banded night sky with a few big stars
    v=yy/(2*H);cols=[hx(h) for h in('27357f','3a4a9c','5b5db4','8c74bd','c793b6','eeb3a4')];k=np.clip(((v+.012*np.sin(xx/px*5))*9.2),0,5).astype(int);sk=np.array(cols)[k]
    R=np.random.default_rng(4)
    for _ in range(90):
        x,y=R.uniform(0,2*W),R.uniform(0,.36)*2*H;
        if math.hypot(x/2/W-.838,(y/2/H-.075)*.45)<.045:continue   # clear of the moon
        a=R.choice([.010,.014,.024],p=[.5,.35,.15])*px;x0,x1,y0,y1=int(max(x-a*1.2,0)),int(x+a*1.2)+1,int(max(y-a*1.2,0)),int(y+a*1.2)+1
        X,Y=np.abs(xx[y0:y1,x0:x1]-x),np.abs(yy[y0:y1,x0:x1]-y);sk[y0:y1,x0:x1][(np.sqrt(X)+np.sqrt(Y))<math.sqrt(a)]=(1,.97,.84)
    img=np.where((pr[...,2]>.85)[...,None],sk,img)
n=nor/np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-3)
h=np.array([-.68,-.50,.54]);h/=np.linalg.norm(h);s=(n@h);sh=pr[...,0]
img+=(1-img)*(step(s,.990,.003)*(sh>.25)*(.55+.4*L1[...,0]))[...,None]                       # one crisp highlight
h2=np.array([.80,-.50,-.10]);h2/=np.linalg.norm(h2);img+=(1-img)*(step(n@h2,.970,.006)*(sh>.25)*.22)[...,None]   # bounce on the far side
metal=(sh>.25)&(sh<.75);band=step(np.sin(n[...,0]*5.5+.6),.45,.05)*metal;img=img*(1-.20*band[...,None])
img=np.clip(img,0,1).reshape(H,2,W,2,3).mean((1,3));Image.fromarray((img*255+.5).astype('uint8')).save(OUT)
