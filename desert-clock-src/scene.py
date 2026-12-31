"""Desert Clock, built and drawn in Blender. See README.md."""
import bpy,bmesh,math,random,sys,json,numpy as np
from mathutils import Vector,Matrix
import os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import camel
random.seed(3);
# True: only the clock on its wall. False: opens the arches to the courtyard, dunes and caravan.
CLOSE=True
rng=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; pi=math.pi
def coll(n):
    c=bpy.data.collections.new(n);S.collection.children.link(c);return c
CW,CH,CT=coll('Room'),coll('Hands'),coll('Clock')
CUR=[CW]
# ───────── materials
def mat(name,col,rough=.5,metal=0,noise=None,bump=0,bscale=40,coat=0,emit=0,rand=0,col2=None,spec=.5):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links
    b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.08
    b.inputs['Specular IOR Level'].default_value=spec
    if emit:
        b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    tc=N.new('ShaderNodeTexCoord')
    if noise:
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=noise[0];n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.62
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=noise[1];L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],n.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.68
        r.color_ramp.elements[0].color=(*col,1);r.color_ramp.elements[1].color=(*(col2 or [c*.6 for c in col]),1)
        L.new(n.outputs['Fac'],r.inputs[0]);out=r.outputs[0]
        L.new(out,b.inputs['Base Color'])
    if rand:
        m['rand']=1
        a=N.new('ShaderNodeAttribute');a.attribute_name='tint'
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
        src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
        if src:L.new(src,mx.inputs[6])
        else:mx.inputs[6].default_value=(*col,1)
        L.new(a.outputs['Color'],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color'])
    if bump:
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bscale;n.inputs['Detail'].default_value=7
        L.new(tc.outputs['Object'],n.inputs['Vector'])
        bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02
        L.new(n.outputs['Fac'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    return m
M=dict(
 plaster=mat('plaster',(.62,.43,.27),.9,noise=(1.6,(1,1,1)),col2=(.50,.33,.20),bump=.45,bscale=7),
 plaster2=mat('trim',(.70,.52,.35),.85,bump=.25,bscale=22),
 far=mat('farwall',(.50,.36,.25),.9,noise=(1.2,(1,1,1)),bump=.4,bscale=6),
 walnut=mat('walnut',(.20,.085,.035),.36,noise=(3.2,(1,1,9)),col2=(.075,.028,.012),bump=.08,bscale=30,coat=.35),
 wood=mat('oldwood',(.17,.075,.035),.5,noise=(3,(9,1,1)),col2=(.06,.025,.012),bump=.15,bscale=25,coat=.15),
 beam=mat('beam',(.23,.12,.06),.8,noise=(5,(4,1,4)),bump=.4,bscale=20),
 brass=mat('brass',(.86,.56,.20),.24,1),
 brassd=mat('agedbrass',(.55,.33,.12),.38,1,noise=(7,(1,1,1)),col2=(.38,.21,.08),bump=.05,bscale=30),
 bronze=mat('bronze',(.10,.05,.025),.35,.6),
 ivory=mat('ivory',(.84,.74,.56),.42,noise=(3,(1,1,1)),col2=(.76,.64,.46),coat=.25),
 enamel=mat('enamel',(.012,.035,.13),.30,noise=(2.2,(1,1,1)),col2=(.02,.065,.19),coat=.6),
 dune1=mat('dune1',(.36,.17,.12),.6,bump=.1,bscale=60),
 dune2=mat('dune2',(.50,.24,.11),.6,bump=.1,bscale=60),
 dune3=mat('dune3',(.62,.36,.16),.6,bump=.1,bscale=60),
 black=mat('camel',(.035,.016,.012),.6),
 turq=mat('turquoise',(.02,.30,.31),.13,coat=.8,rand=1,noise=(9,(1,1,1)),col2=(.015,.20,.24)),
 cobalt=mat('cobalt',(.015,.05,.24),.13,coat=.8,rand=1,noise=(9,(1,1,1)),col2=(.01,.03,.15)),
 cream=mat('creamtile',(.72,.62,.44),.18,coat=.6,rand=1),
 grout=mat('grout',(.33,.25,.17),.95),
 terra=mat('terracotta',(.36,.15,.075),.6,rand=1,noise=(4,(1,1,1)),col2=(.27,.105,.055),bump=.15,bscale=25),
 pot=mat('pot',(.42,.17,.08),.75,noise=(5,(1,1,1)),bump=.2,bscale=25),
 stone=mat('courtstone',(.36,.25,.17),.75,rand=1,bump=.2,bscale=12),
 leaf=mat('leaf',(.045,.13,.035),.5,rand=1),
 bark=mat('bark',(.17,.10,.06),.9,bump=.6,bscale=18),
 water=mat('water',(.01,.05,.07),.04,coat=1),
 date=mat('date',(.10,.025,.01),.25,coat=.4),
 glaze=mat('cup',(.80,.74,.62),.2,coat=.6),
 dark=mat('hole',(.02,.012,.01),.9),
)
# warm glass of the lanterns
g=bpy.data.materials.new('glass');g.use_nodes=True;N=g.node_tree.nodes;L=g.node_tree.links;N.clear()
o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');r=N.new('ShaderNodeValToRGB')
L.new(tc.outputs['Generated'],sp.inputs[0]);L.new(sp.outputs[2],r.inputs[0]);L.new(r.outputs[0],e.inputs[0]);L.new(e.outputs[0],o.inputs[0]);e.inputs[1].default_value=3.2
cr=r.color_ramp;cr.elements[0].color=(1,.30,.05,1);cr.elements[1].color=(.75,.13,.02,1);k=cr.elements.new(.38);k.color=(1,.62,.22,1)
M['glass']=g
# dune sand
sd=mat('sand',(1.0,.37,.10),.95,bump=0);N=sd.node_tree.nodes;L=sd.node_tree.links
w=N.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=2.2;w.inputs['Distortion'].default_value=5;w.inputs['Detail'].default_value=3;w.bands_direction='Y'
b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=0;b.inputs['Distance'].default_value=.05
L.new([n for n in N if n.type=='TEX_COORD'][0].outputs['Object'],w.inputs['Vector']);L.new(w.outputs['Fac'],b.inputs['Height']);L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal']);M['sand']=sd
ge=N.new('ShaderNodeNewGeometry');sx=N.new('ShaderNodeSeparateXYZ');mr=N.new('ShaderNodeMapRange');ms=N.new('ShaderNodeMixShader');em=N.new('ShaderNodeEmission')
em.inputs[0].default_value=(.36,.20,.22,1);em.inputs[1].default_value=.8;mr.inputs[1].default_value=22;mr.inputs[2].default_value=62;mr.inputs[4].default_value=.75
L.new(ge.outputs['Position'],sx.inputs[0]);L.new(sx.outputs[1],mr.inputs[0]);L.new(mr.outputs[0],ms.inputs[0]);L.new(N['Principled BSDF'].outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],[n for n in N if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
# ───────── geometry helpers (x right, y away from camera, z up)
def add(name,verts,faces,m,smooth=False,bevel=0,seg=2,loc=(0,0,0),tint=None,angle=35):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in verts],[],faces);me.validate()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name,me);ob.location=loc;CUR[0].objects.link(ob)
    for mm in (m if isinstance(m,list) else [m]): me.materials.append(M[mm])
    if smooth:
        me.shade_smooth()
    if bevel:
        md=ob.modifiers.new('b','BEVEL');md.width=bevel;md.segments=seg;md.limit_method='ANGLE';md.angle_limit=math.radians(angle);md.harden_normals=True;me.shade_smooth()
    if tint is None and any(M[mm].get('rand') for mm in (m if isinstance(m,list) else [m])):tint=[(1,1,1)]*len(me.polygons)
    if tint is not None:
        a=me.color_attributes.new('tint','FLOAT_COLOR','CORNER')
        for p in me.polygons:
            c=tint[p.index] if p.index<len(tint) else tint[-1]
            for li in p.loop_indices:a.data[li].color=(*c,1)
    return ob
def prism(poly,y0,y1,V,F):
    """polygon in the wall plane (x,z), solid from y0 (front) to y1 (back)"""
    b=len(V);n=len(poly);V+= [(x,y0,z) for x,z in poly]+[(x,y1,z) for x,z in poly]
    F.append([b+i for i in range(n)]);F.append([b+n+i for i in range(n)][::-1])
    F+= [[b+i,b+(i+1)%n,b+n+(i+1)%n,b+n+i] for i in range(n)]
def plate(name,poly,y0,y1,m,**k):
    V,F=[],[];prism(poly,y0,y1,V,F);return add(name,V,F,m,**k)
def box(name,x0,x1,y0,y1,z0,z1,m,bevel=.006,**k):
    return plate(name,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m,bevel=bevel,**k)
def lathe(name,prof,m,n=48,loc=(0,0,0),smooth=True,axis='z',closed=False):
    V=[];F=[];k=len(prof)
    for i in range(n):
        a=2*pi*i/n
        for r,h in prof:
            V.append((r*math.cos(a),r*math.sin(a),h) if axis=='z' else (r*math.cos(a),h,r*math.sin(a)))
    for i in range(n):
        for j in range(k if closed else k-1):
            j2=(j+1)%k;F.append([i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j2,i*k+j2])
    ob=add(name,V,F,m,loc=loc)
    if smooth:
        ob.data.shade_smooth();ob.data.set_sharp_from_angle(angle=math.radians(40))
    return ob
def tube(name,pts,rad,m,n=8,loc=(0,0,0),cyc=False):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=max(1,n//4);cu.use_fill_caps=True
    s=cu.splines.new('POLY');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):
        s.points[i].co=(*p,1);s.points[i].radius=rad[i] if isinstance(rad,(list,tuple)) else rad
    s.use_cyclic_u=cyc;s.use_smooth=True
    ob=bpy.data.objects.new(name,cu);ob.location=loc;cu.materials.append(M[m]);CUR[0].objects.link(ob);return ob
def star(R,n=8,cx=0,cz=0,rot=0,ratio=None):
    """n-point star; for 8 = two overlapped squares (rub el hizb)"""
    ratio=ratio or math.cos(pi/4)/math.cos(pi/8)
    return [(cx+(R if i%2==0 else R*ratio)*math.sin(rot+i*pi/n),cz+(R if i%2==0 else R*ratio)*math.cos(rot+i*pi/n)) for i in range(2*n)]
def circ(R,n=96,cx=0,cz=0):return [(cx+R*math.sin(2*pi*i/n),cz+R*math.cos(2*pi*i/n)) for i in range(n)]
def ring(name,r0,r1,y0,y1,m,bevel=.004,loc=(0,0,0)):
    ob=lathe(name,[(r0,y0),(r1,y0),(r1,y1),(r0,y1)],m,n=128,axis='y',closed=True,loc=loc)
    md=ob.modifiers.new('b','BEVEL');md.width=bevel;md.segments=3;md.limit_method='ANGLE';return ob
# ───────── CLOCK  (local: centre at origin, wall at y=0, front = -y)
CUR[0]=CT; C=Vector((0,0,1.9)); Rf,Ri=.450,.335
clock=[]
def ck(o):clock.append(o);return o
ck(plate('Star back',star(.700),-.030,-.002,'brassd',bevel=.006))
ck(plate('Star frame',star(.672),-.085,-.022,'walnut',bevel=.014,seg=4))
for i in range(8):
    a=i*pi/4;R=.572;tri=star(.034,8,R*math.sin(a),R*math.cos(a))
    ck(plate('Inlay',tri,-.0925,-.08,'brass',bevel=.0025))
    ck(plate('Gem',star(.019,8,R*math.sin(a),R*math.cos(a)),-.097,-.08,'turq',bevel=.003,tint=[(1,1,1)]*40))
ck(lathe('Bezel',[(Rf+.034,-.07),(Rf+.034,-.108),(Rf+.024,-.121),(Rf+.012,-.124),(Rf+.003,-.117),(Rf-.004,-.098),(Rf-.004,-.07)],'brass',n=160,axis='y'))
ck(plate('Dial base',circ(Rf),-.092,-.05,'ivory'))
ck(ring('Inner ring',Ri-.004,Ri+.006,-.0985,-.085,'brass',.002))
ck(plate('Night',circ(Ri),-.0935,-.08,'enamel'))
for i in range(60):
    a=i*pi/30;big=i%5==0;r1=Rf-.010;r0=r1-(.018 if big else .011);w=.0032 if big else .0013
    s,c=math.sin(a),math.cos(a);P=[(r0*s-w*c,r0*c+w*s),(r1*s-w*c,r1*c+w*s),(r1*s+w*c,r1*c-w*s),(r0*s+w*c,r0*c-w*s)]
    ck(plate('Tick',P,-.0945,-.09,'bronze'))
font=bpy.data.fonts.load(HERE+'/cinzel.ttf')
for n in range(1,13):
    cu=bpy.data.curves.new('Num','FONT');cu.body=str(n);cu.font=font;cu.size=.077;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.0022;cu.bevel_depth=.0007;cu.offset=.0014
    ob=bpy.data.objects.new('Num%d'%n,cu);CT.objects.link(ob);cu.materials.append(M['bronze']);bpy.context.view_layer.update()
    bb=[Vector(v) for v in ob.bound_box];mx=(min(v.x for v in bb)+max(v.x for v in bb))/2;my=(min(v.y for v in bb)+max(v.y for v in bb))/2
    a=n*pi/6;r=.384;ob.rotation_euler=(pi/2,0,0);ob.location=(r*math.sin(a)-mx,-.094,r*math.cos(a)-my);ck(ob)
# picture inside the dial: dunes, caravan, crescent, stars
def hill(f,y0,y1,m,R=Ri-.006):
    xs=np.linspace(-R*.9999,R*.9999,90);top=[];bot=[]
    for x in xs:
        c=math.sqrt(max(R*R-x*x,0));t=min(f(x),c)
        if t>-c: top.append((x,t));bot.append((x,-c))
    ck(plate('Hill',top+bot[::-1],y0,y1,m,bevel=.0012,angle=50))
h1=lambda x:-.085+.035*math.sin(x*9+.9)+.012*math.sin(x*21)
h2=lambda x:-.150+.040*math.sin(x*7.5+3.4)
h3=lambda x:-.225+.035*math.sin(x*8+.2)
hill(h1,-.0962,-.09,'dune1');hill(h2,-.0982,-.09,'dune2');hill(h3,-.1002,-.09,'dune3')
def camels(px,pz,s,y0,y1,m,coll_ck=True):
    V,F=[],[]
    for k,P in enumerate(camel.PARTS):prism([(px+x*s,pz+z*s) for x,z in P],y0-k*.00012,y1,V,F)
    return add('Camel',V,F,m)
for x,s in((-.175,.037),(-.085,.040),(.105,.038)):ck(camels(x,min(h1(x-.02),h1(x+.02))-.001,s,-.0966,-.092,'brass'))
cres=[];
for i in range(33):
    a=math.radians(48+i*264/32);cres.append((.046*math.cos(a),.046*math.sin(a)))
a0=cres[-1];cx=.019;r=math.hypot(a0[0]-cx,a0[1]);a1=math.atan2(a0[1],a0[0]-cx);a2=math.atan2(cres[0][1],cres[0][0]-cx)+2*pi if False else math.atan2(cres[0][1],cres[0][0]-cx)
a1=a1%(2*pi)
for i in range(1,32):
    a=a1+(a2-a1)*i/32;cres.append((cx+r*math.cos(a),r*math.sin(a)))
rt=math.radians(22);cres=[(x*math.cos(rt)-z*math.sin(rt)+.125,x*math.sin(rt)+z*math.cos(rt)+.165) for x,z in cres]
ck(plate('Crescent',cres,-.0975,-.09,'brass',bevel=.001))
sr=random.Random(11);pts=[]
while len(pts)<34:
    a,rr=sr.uniform(0,2*pi),(Ri-.03)*math.sqrt(sr.random());x,z=rr*math.sin(a),rr*math.cos(a)
    if z<.03 or math.hypot(x-.125,z-.165)<.075 or any(math.hypot(x-p,z-q)<.036 for p,q in pts):continue
    pts.append((x,z));s=.0105 if len(pts)<7 else sr.choice([.0032,.0045,.006])
    ck(plate('Star',star(s,4,x,z,0,.38),-.0952,-.09,'brass'))
# hands: faceted leaf with a raised spine; hour hand carries a crescent
def handmesh(L,w,tail,ringr,ringat):
    """returns verts (x,z,height) and tris; pointing to 12"""
    prof=[(-tail,w*.35),(-tail*.55,w*.85),(0,w*.55),(L*.30,w*1.0),(L*.62,w*.62),(L,.0006)]
    V=[];F=[]
    for z,hw in prof:V+=[(-hw,z,0),(0,z,min(.0045,hw*.55)),(hw,z,0)]
    for i in range(len(prof)-1):
        b=i*3
        for q in((b,b+3,b+4,b+1),(b+1,b+4,b+5,b+2)):F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    if ringr: # open crescent
        n=40;b=len(V)
        for i in range(n+1):
            a=2*pi*i/n;tk=ringr*(.10+.17*(1-math.cos(a))/2*1.6)
            for rr,h in((ringr,0),(ringr-tk/2,.004),(ringr-tk,0)):V.append((rr*math.sin(a),ringat+rr*math.cos(a),h))
        for i in range(n):
            for j in(0,1):
                q=(b+i*3+j,b+i*3+3+j,b+i*3+4+j,b+i*3+1+j);F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    return V,F
HM=handmesh(.408,.0125,.075,0,0);HH=handmesh(.255,.0175,.062,.034,.165)
CUR[0]=CH
def handobj(name,vf,y,deg):
    V,F=vf;V3=[(x,-h,z) for x,z,h in V]
    # sides down to give thickness
    ob=add(name,V3,[list(f) for f in F],'brass');md=ob.modifiers.new('s','SOLIDIFY');md.thickness=.0025;md.offset=1
    ob.location=C+Vector((0,y,0));ob.rotation_euler=(0,math.radians(deg),0);return ob
YH,YM=-.1085,-.1165
handobj('HourHand',HH,YH,305);handobj('MinuteHand',HM,YM,60)
cap=lathe('Cap',[(.0,-.127),(.008,-.1262),(.014,-.123),(.019,-.118),(.021,-.112),(.021,-.09)],'brass',n=40,axis='y');cap.location=C
CUR[0]=CT
for o in clock:o.location=o.location+C
# ───────── ROOM
CUR[0]=CW
AX,AW,SP,AP=1.62,.80,1.95,2.80       # arch centre, half width, spring, apex
def arch(cx,hw,z0,sp,ap,n=44,off=0):
    """pointed Persian arch outline, counter clockwise from bottom left"""
    h=ap-sp;L=[]
    for i in range(n+1):
        t=i/n;x=-hw+hw*t; # superellipse easing to a soft point
        z=sp+h*(1-(1-t)**2.25)**(1/1.75)*(.93+.07*t)
        L.append((x,z))
    P=[(-hw,z0)]+L+[(-x,z) for x,z in L[-2::-1]]+[(hw,z0)]
    if off:
        Q=[]
        for i,(x,z) in enumerate(P):
            a=P[max(i-1,0)];b=P[min(i+1,len(P)-1)];dx,dz=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dz) or 1
            Q.append((x-dz/d*off,z+dx/d*off))
        Q[0]=(-hw-off,z0);Q[-1]=(hw+off,z0);P=Q
    return [(cx+x,z) for x,z in P]
WT=.42
wall=box('Wall',-4.5,4.5,0,WT,-.2,4.2,'plaster',bevel=0)
def cut(ob,poly,y0=-.5,y1=1.2):
    CUR[0]=CW;c=plate('cut',poly,y0,y1,'plaster');md=ob.modifiers.new('c','BOOLEAN');md.object=c;md.operation='DIFFERENCE';md.solver='EXACT'
    c.hide_render=True;c.hide_viewport=False;c.display_type='WIRE';return c
for s in(() if CLOSE else (-1,1)):cut(wall,arch(s*AX,AW,-.19,SP,AP))

md=wall.modifiers.new('b','BEVEL');md.width=.012;md.segments=3;md.limit_method='ANGLE';md.angle_limit=math.radians(50)
def surround(cx,hw,z0,sp,ap,o0,o1,y,m):
    A,B=arch(cx,hw,z0,sp,ap,off=o0),arch(cx,hw,z0,sp,ap,off=o1);V=[];F=[];n=len(A)
    for (x,z),(u,w) in zip(A,B):V+=[(x,.01,z),(x,y,z),(u,y,w),(u,.01,w)]
    for i in range(n-1):
        for j in range(3):F.append([i*4+j,i*4+4+j,i*4+5+j,i*4+1+j])
    F+=[[0,1,2,3],[n*4-4,n*4-3,n*4-2,n*4-1]]
    return add('Surround',V,F,m,bevel=.006,angle=50)
for a in(() if CLOSE else ((-AX,AW,0,SP,AP),(AX,AW,0,SP,AP))):
    surround(*a,.0,.032,-.035,'plaster2');surround(*a,.032,.058,-.016,'turq');surround(*a,.058,.078,-.028,'plaster2')
# star-and-cross tiles
def tiles(x0,x1,z0,z1,p,y):
    for kind in('star','cross'):
        V,F,T=[],[],[];R=p/2*1.0;g=.965
        nx,nz=round((x1-x0)/p),round((z1-z0)/p)
        for i in range(nx+(kind=='cross')):
            for j in range(nz+(kind=='cross')):
                if kind=='star':P=star(R*g,8,x0+(i+.5)*p,z0+(j+.5)*p)
                else:
                    # the gap between four stars
                    st=star(R,8);o=[]
                    for (sx,sz) in((-1,-1),(1,-1),(1,1),(-1,1)):
                        c=(sx*p/2,sz*p/2);q=[(c[0]+x,c[1]+z) for x,z in st]
                        q=[v for v in q if abs(v[0])<=p/2+1e-6 and abs(v[1])<=p/2+1e-6 ]
                        q.sort(key=lambda v:math.atan2(v[1]-c[1],v[0]-c[0])%(2*pi) if (sx,sz)!=(-1,1) else math.atan2(v[1]-c[1],v[0]-c[0]))
                        o+=q[::-1]
                    # drop repeated points where star tips meet
                    u=[]
                    for v in o:
                        if not u or math.hypot(v[0]-u[-1][0],v[1]-u[-1][1])>1e-4:u.append(v)
                    if math.hypot(u[0][0]-u[-1][0],u[0][1]-u[-1][1])<1e-4:u.pop()
                    P=[(x0+i*p+a*.95,z0+j*p+b*.95) for a,b in u]
                    P=[(min(max(a,x0),x1),min(max(b,z0),z1)) for a,b in P]
                f0=len(F);prism(P,y-.010-rng.random()*.0015,y+.01,V,F);k=.72+.5*rng.random();c=(k,k*(.94+.12*rng.random()),k*(.94+.12*rng.random()))
                T+=[c]*(len(F)-f0)
        add('Tiles '+kind,V,F,'cobalt' if kind=='star' else 'turq',bevel=.0025,tint=T,angle=30)
        if kind=='star':
            V,F,T=[],[],[]
            for i in range(nx):
                for j in range(nz):f0=len(F);prism(star(R*.42,8,x0+(i+.5)*p,z0+(j+.5)*p),y-.0135,y,V,F);T+=[(1,1,1)]*(len(F)-f0)
            add('Tile hearts',V,F,'cream',bevel=.0015,tint=T)
PW,NT=(2.72,33) if CLOSE else (AX-AW-.085,9);P=2*PW/NT
for a,b,n in((-PW,PW,NT),):
    zt=.14+6*P;box('Grout',a,b,-.012,.01,.10,zt,'grout',bevel=0);tiles(a,b,.14,zt,P,-.012)
    box('Skirting',a,b,-.03,.01,-.01,.14,'plaster2');box('Dado',a-.004,b+.004,-.035,.01,zt,zt+.04,'plaster2',bevel=.01);box('Dado tile',a,b,-.018,.01,zt+.04,zt+.065,'cream',bevel=.003,tint=[(1,1,1)]*6)
print('tile top',zt)
# floor
def floor(x0,x1,y0,y1,p,m,z=0):
    V,F,T=[],[],[]
    nx,ny=int((x1-x0)/p),int((y1-y0)/p)
    for i in range(nx):
        for j in range(ny):
            g=p*.012;a,b,c,d=x0+i*p+g,x0+(i+1)*p-g,y0+j*p+g,y0+(j+1)*p-g;h=z+rng.random()*.002;o=len(V)
            V+=[(a,c,h),(b,c,h),(b,d,h),(a,d,h),(a,c,z-.02),(b,c,z-.02),(b,d,z-.02),(a,d,z-.02)]
            F+=[[o,o+1,o+2,o+3],[o,o+4,o+5,o+1],[o+1,o+5,o+6,o+2],[o+2,o+6,o+7,o+3],[o+3,o+7,o+4,o]];k=.7+.5*rng.random();T+=[(k,k*(.95+.1*rng.random()),k)]*5
    add('Floor',V,F,m,tint=T);box('Under',x0,x1,y0,y1,z-.05,z-.012,'grout',bevel=0)
floor(-3.9,3.9,-3.0,.6,.30,'terra')
# ceiling: round mangrove beams over woven mats
box('Ceiling',-4.5,4.5,-4,0,3.86,3.95,'beam',bevel=0)
for i in range(27):
    x=-3.9+i*.3;tube('Beam',[(x+random.uniform(-.02,.02),0.05,3.80+random.uniform(-.01,.01)),(x,-2,3.80),(x+random.uniform(-.02,.02),-4,3.8)],[.058,.052,.056],'beam',12)
# console table
def console():
    x,y0,y1,zt=1.0 if CLOSE else .80,-.40,-.04,.93
    box('Top',-x-.04,x+.04,y0-.03,y1,zt-.04,zt,'wood',bevel=.01);box('Top lip',-x-.01,x+.01,y0-.012,y1,zt-.06,zt-.04,'brassd',bevel=.004)
    box('Apron',-x,x,y0,y1,zt-.21,zt-.06,'wood',bevel=.006)
    for i in range(5):
        cx=(i-2)*x*.375;plate('Inlay',star(.052,8,cx,zt-.135),y0-.006,y0+.01,'brassd',bevel=.002);plate('Inlay2',star(.033,8,cx,zt-.135),y0-.010,y0+.01,'turq',bevel=.003,tint=[(1,1,1)]*30)
        if i<4:plate('Dia',star(.024,4,cx+x*.1875,zt-.135,0,.6),y0-.005,y0+.01,'cream',bevel=.001,tint=[(1,1,1)]*30)
    for s in(-1,1):
        for y in(y0,y1-.06):box('Leg',s*x-(.06 if s>0 else 0),s*x+(0 if s>0 else .06),y,y+.06,0,zt-.2,'wood')
    # carved arches between the legs
    b=box('Skirt',-x+.06,x-.06,y0+.012,y0+.034,zt-.40,zt-.20,'wood',bevel=0)
    for i in range(3):cut(b,arch((i-1)*x*.6166,x*.269,.2,zt-.37,zt-.235),-1,1)
    box('Shelf',-x+.02,x-.02,y0+.01,y1,.16,.19,'wood')
    return zt
zt=console()
lathe('Jar',[(0,0),(.07,0),(.13,.07),(.15,.15),(.13,.23),(.075,.29),(.065,.32),(.085,.345),(.075,.35),(.05,.32),(0,.3)],'cobalt',n=48,loc=(-.45,-.22,.19))
lathe('Jar2',[(0,0),(.06,0),(.10,.05),(.115,.11),(.095,.17),(.055,.21),(.05,.23),(.065,.25),(.04,.24),(0,.22)],'glaze',n=48,loc=(-.14,-.20,.19))
for i,(m,w) in enumerate((('turq',.17),('walnut',.16),('pot',.145))):box('Book',.45-w,.45+w,-.33,-.10,.19+i*.05,.235+i*.05,m,bevel=.004)
def dallah(x,y,z,s):
    p=[(0,0),(.055,0),(.060,.008),(.056,.016),(.072,.045),(.078,.075),(.070,.108),(.044,.142),(.036,.160),(.040,.178),(.054,.192),(.056,.198),(.050,.203),(.040,.220),(.022,.244),(.008,.256),(.006,.268),(.012,.276),(.009,.288),(.002,.306),(0,.308)]
    lathe('Dallah',[(a*s,b*s) for a,b in p],'brass',n=64,loc=(x,y,z))
    V=[(-.050,0,.118),(-.075,0,.150),(-.105,0,.186),(-.150,0,.196),(-.168,0,.180)]
    tube('Spout',[(a*s,b*s,c*s) for a,b,c in V],[.018*s,.017*s,.014*s,.009*s,.002*s],'brass',12,loc=(x,y,z))
    H=[(.045,0,.188),(.085,0,.200),(.115,0,.180),(.118,0,.130),(.100,0,.080),(.072,0,.055)]
    tube('Handle',[(a*s,b*s,c*s) for a,b,c in H],[.008*s,.009*s,.010*s,.009*s,.007*s,.006*s],'brass',12,loc=(x,y,z))
dallah(-.47,-.23,zt,1.0)
lathe('Tray',[(0,0),(.13,0),(.142,.010),(.145,.014),(.138,.013),(.126,.005),(0,.005)],'brassd',n=64,loc=(-.12,-.24,zt))
for x,y in((-.18,-.25),(-.11,-.29),(-.07,-.21)):lathe('Finjan',[(0,.004),(.014,.004),(.016,.010),(.026,.030),(.031,.050),(.029,.050),(.023,.030),(.010,.014),(0,.013)],'glaze',n=32,loc=(x,y,zt+.004));lathe('Band',[(.0285,.038),(.0296,.0385),(.0306,.044),(.0296,.0445)],'cobalt',n=32,loc=(x,y,zt+.004))
lathe('Bowl',[(0,.004),(.035,0),(.04,.012),(.07,.030),(.098,.062),(.102,.066),(.094,.064),(.06,.036),(0,.026)],'turq',n=48,loc=(.20,-.23,zt))
for i in range(46):
    a=random.uniform(0,2*pi);r=.072*math.sqrt(random.random());h=.046+.032*(1-(r/.075)**2)
    d=lathe('Date',[(0,-.019),(.006,-.017),(.0095,-.008),(.0098,.006),(.006,.016),(0,.019)],'date',n=10,loc=(.20+r*math.cos(a),-.23+r*math.sin(a),zt+h));d.rotation_euler=(random.uniform(1.1,1.9),random.uniform(-.3,.3),random.uniform(0,6.3))
# ───────── lanterns
LIGHTS=[]
def lantern(x,y,z,s=1,chain=None,power=16):
    n=8;loc=(x,y,z)
    def oct(p,m):return lathe('Lantern',[(a*s,b*s) for a,b in p],m,n=n,loc=loc,smooth=False)
    oct([(0,-.20),(.012,-.195),(.012,-.180),(.045,-.165),(.088,-.150),(.092,-.140),(.082,-.136),(0,-.136)],'brassd')
    gl=oct([(.070,-.136),(.093,0.0),(.070,.12)],'glass');gl.visible_shadow=False
    oct([(0,.118),(.084,.118),(.094,.124),(.094,.134),(.080,.142),(.066,.175),(.040,.215),(.016,.238),(.010,.250),(.018,.262),(.010,.276),(0,.282)],'brassd')
    prof=[(.074,-.138),(.0975,0.0),(.074,.122)]
    pt=lambda a,t,o=0:(( np.interp(t,[0,.53,1],[p[0] for p in prof])+o)*s*math.cos(a),(np.interp(t,[0,.53,1],[p[0] for p in prof])+o)*s*math.sin(a),(-.138+.26*t)*s)
    for i in range(n):
        a,b=2*pi*i/n,2*pi*(i+1)/n
        tube('Rib',[pt(a,0),pt(a,.53),pt(a,1)],.0050*s,'brassd',4,loc=loc)
        tube('Rim',[pt(a,.53),pt(b,.53)],.0042*s,'brassd',4,loc=loc)
        def mix(u,t):
            A,B=Vector(pt(a,t)),Vector(pt(b,t));return tuple(A.lerp(B,u))
        for lo,hi in((0,.53),(.53,1)):
            f=lambda u,v:mix(u,lo+(hi-lo)*v)
            for q in([(.5,0),(1,.5),(.5,1),(0,.5)],[(.15,.15),(.85,.15),(.85,.85),(.15,.85)]):tube('Lattice',[f(*u) for u in q],.0022*s,'brassd',4,loc=loc,cyc=True)
    for i in range(4):
        pass
    if chain:
        k=0;zz=z+.285*s
        while zz<chain:
            o=tube('Link',[(.008*math.cos(t*pi/6),0,.015*math.sin(t*pi/6)) for t in range(12)],.0022,'brassd',4,loc=(x,y,zz+.012),cyc=True);o.rotation_euler=(0,0,(k%2)*pi/2);zz+=.023;k+=1
    li=bpy.data.lights.new('LanternLight','POINT');li.energy=power;li.color=(1,.56,.24);li.shadow_soft_size=.045*s
    lo=bpy.data.objects.new('LanternLight',li);lo.location=loc;CW.objects.link(lo);LIGHTS.append(li)

if CLOSE: # one lantern hangs left of the clock; another, above the picture on the right, is only seen as light
    lantern(-1.24,-.50,2.20,1.15,3.8,30)
    for x in(1.40,):
        li=bpy.data.lights.new('HallLantern','POINT');li.energy=36;li.color=(1,.56,.24);li.shadow_soft_size=.05;lo=bpy.data.objects.new('HallLantern',li);lo.location=(x,-.62,2.85);CW.objects.link(lo);LIGHTS.append(li)
else:lantern(-1.68,-.55,2.36,.95,3.8,36);lantern(1.62,-.55,2.33,.95,3.8,36)
lantern(.55,-.24,zt+.20*.86,.86,None,4.5)
INSIDE=set(CW.objects)
# ───────── COURTYARD
floor(-9.6,13.2,.6,12,.6,'stone',-.02)
def parapet():
    y=12;box('Parapet',-12,18,y,y+.3,-.1,.95,'far',bevel=.02);box('Cap',-12,18,y-.05,y+.35,.95,1.03,'plaster2',bevel=.02)
    for x in np.arange(-11.7,18,1.8):box('Pier',x-.2,x+.2,y-.06,y+.36,-.1,1.16,'far',bevel=.02);lathe('Ball',[(0,.24),(.06,.22),(.11,.15),(.10,.06),(.05,.0)],'plaster2',n=16,loc=(x,y+.15,1.16))
parapet()
FX,FY=-2.55,6.3
lathe('Basin',[(1.02,-.02),(1.02,.42),(1.10,.46),(1.10,.54),(.94,.54),(.92,.40),(.92,.0)],'plaster2',n=8,loc=(FX,FY,0),smooth=False)
lathe('Basin tile',[(1.028,.10),(1.034,.10),(1.034,.38),(1.028,.38)],'turq',n=8,loc=(FX,FY,0),smooth=False)
plate('Water',circ(.95,40),0,.01,'water').matrix_world=Matrix.Translation((FX,FY,.46))@Matrix.Rotation(-pi/2,4,'X')
lathe('Stem',[(.16,.3),(.12,.6),(.07,.85),(.10,.98),(.40,1.12),(.44,1.18),(.40,1.17),(.10,1.08),(.05,1.1),(.045,1.32),(.09,1.38),(.20,1.46),(.19,1.48),(.05,1.44),(.03,1.52),(0,1.54)],'plaster2',n=40,loc=(FX,FY,0))
# side building with a lit window, seen through the left arch
b=box('House',-9.5,-4.75,7.5,11.9,-.1,3.35,'far',bevel=.03)
cut(b,arch(-6.0,.50,.0,1.35,2.0),7.0,8.3);cut(b,arch(-5.25,.2,1.1,1.7,2.05),7.0,8.0)
box('House cap',-9.6,-4.65,7.4,12,3.35,3.47,'plaster2',bevel=.02)
for x in np.arange(-9.4,-4.7,.42):plate('Merlon',[(x-.13,3.47),(x+.13,3.47),(x+.13,3.62),(x,3.78),(x-.13,3.62)],7.45,7.6,'plaster2',bevel=.01)
box('Glow',-5.6,-4.95,7.95,8.0,1.0,2.2,'glass',bevel=0);box('Glow2',-6.55,-5.45,8.25,8.3,-.0,2.1,'glass',bevel=0)
# palms
def palm(x,y,h,lean,seed,s=1):
    r=random.Random(seed);n=16;pts=[(x+lean*(i/n)**1.7,y,h*i/n) for i in range(n+1)]
    rad=[];P2=[]
    for i in range(n*3+1):
        t=i/(n*3);P2.append((x+lean*t**1.7,y,h*t));rad.append((.17-.06*t)*s*(1.10 if i%3 else .92)+(.05*s*max(0,t-.9)*10 if t>.9 else 0))
    tube('Trunk',P2,rad,'bark',12)
    top=Vector((x+lean,y,h));V,F,T=[],[],[]
    for k in range(34):
        az=k*2.39996+r.uniform(-.2,.2);el=math.radians(78-k*3.6+r.uniform(-6,6));L=(1.55+.35*r.random())*s;d=Vector((math.cos(az),math.sin(az),0));p=top.copy();e=el;rach=[]
        seg=16
        for i in range(seg+1):
            rach.append((p.copy(),e));p=p+(d*math.cos(e)+Vector((0,0,math.sin(e))))*L/seg;e-=math.radians(5.6+2.2*i/seg*3)
        side=Vector((-d.y,d.x,0));tn=.6+.6*r.random()
        for i in range(1,seg):
          for hf in(0,.5):
            q=rach[i][0].lerp(rach[i+1][0],hf);e=rach[i][1];u=d*math.cos(e)+Vector((0,0,math.sin(e)));up=side.cross(u);t=(i+hf)/seg;l=.46*s*math.sin(pi*min(1,.12+t*.86))**.7
            for sg in(-1,1):
                dirv=(side*sg*.8+u*.62-Vector((0,0,.22+r.random()*.15))).normalized();w=u*.017*s;o=len(V)
                V+=[q-w,q+w,q+dirv*l*.55+w*.9,q+dirv*l,q+dirv*l*.55-w*.9];F.append([o,o+1,o+2,o+3,o+4]);T.append((tn,tn*(.9+.2*r.random()),tn*.8))
        tube('Rachis',[tuple(a) for a,_ in rach],[.014*s*(1-i/seg*.8) for i in range(seg+1)],'leaf',4)
    add('Fronds',V,F,'leaf',tint=T)
palm(9.75,10.6,3.2,-.35,1,1.0);palm(-4.15,9.9,3.05,-.25,2,.95);palm(-10.5,16,3.0,.3,5)
# potted plants by the arches
def pot(x,y,s,seed):
    lathe('Pot',[(0,0),(.12*s,0),(.17*s,.14*s),(.18*s,.24*s),(.15*s,.31*s),(.175*s,.33*s),(.175*s,.36*s),(.15*s,.36*s),(.14*s,.30*s),(0,.30*s)],'pot',n=40,loc=(x,y,0))
    r=random.Random(seed);V,F,T=[],[],[]
    for k in range(26):
        az=r.uniform(0,2*pi);el=math.radians(r.uniform(48,86));L=r.uniform(.55,.95)*s;d=Vector((math.cos(az),math.sin(az),0));sd=Vector((-d.y,d.x,0));p=Vector((x,y,.30*s))+d*.05*s;e=el;t=.6+.7*r.random()
        for i in range(9):
            w=.030*s*math.sin(pi*(.12+.88*i/8))**.8;V+=[p-sd*w,p+sd*w];p=p+(d*math.cos(e)+Vector((0,0,math.sin(e))))*L/8;e-=.13
            if i:o=len(V);F.append([o-4,o-3,o-1,o-2]);T.append((t,t,t*.7))
    add('Leaves',V,F,'leaf',smooth=True,tint=T)
pot(-2.12,.75,.95,4);pot(2.42,1.0,1.05,9)
# desert
xs=np.linspace(-34,46,420);ys=np.linspace(12.6,62,300)
def dune(x,y):
    z=np.full_like(x,-.6)
    for yk,h,w1,w2,f,ph in((23,2.75,10,3.6,.17,.6),(36,3.5,11,5,.13,2.4),(52,4.9,13,6,.09,.8)):
        c=yk+2.6*np.sin(x*f*2.1+ph)+.8*np.sin(x*f*4.7);hh=h*(.76+.24*np.sin(x*f*1.6+ph*1.7)+.05*np.sin(x*f*3.9))
        d=y-c;p=np.where(d<0,np.clip(1+d/w1,0,1)**1.5,np.clip(1-d/w2,0,1)**1.2);z=np.maximum(z,hh*p-.4*(1-p))
    return z
X,Y=np.meshgrid(xs,ys);Z=dune(X,Y);nx=len(xs)
add('Dunes',np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[[j*nx+i,j*nx+i+1,j*nx+nx+i+1,j*nx+nx+i] for j in range(len(ys)-1) for i in range(nx-1)],'sand',smooth=True)
def crest(x):
    yy=np.linspace(18,28,400);z=dune(np.full(400,x),yy);k=int(z.argmax());return yy[k],z[k]
for x,s in((9.7,.70),(11.6,.76),(13.5,.72)):
    y,z=crest(x);V,F=[],[]
    zz=min(crest(x-.7*s)[1],crest(x+.7*s)[1])
    for k,PP in enumerate(camel.PARTS):prism([(x+a*s,zz-.06+b*s) for a,b in PP],y-.12-k*.012,y+.12+k*.012,V,F)
    add('Caravan',V,F,'black')
# sky
im=np.load(HERE+'/out/sky.npy');h,w,_=im.shape;I=bpy.data.images.new('sky',w,h,float_buffer=True);px=np.ones((h,w,4),'float32');px[...,:3]=im[::-1];I.colorspace_settings.name='Non-Color';I.pixels.foreach_set(px.ravel());I.pack() if False else None
m=bpy.data.materials.new('sky');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');t=N.new('ShaderNodeTexImage');t.image=I;L.new(t.outputs[0],e.inputs[0]);L.new(e.outputs[0],o.inputs[0]);e.inputs[1].default_value=.9;M['sky']=m
sk=add('Sky',[(-50,64,-5),(50,64,-5),(50,64,40),(-50,64,40)],[[0,1,2,3]],'sky');uv=sk.data.uv_layers.new()
for li,l in enumerate(sk.data.loops):v=sk.data.vertices[l.vertex_index].co;uv.data[li].uv=((v.x+50)/100,(v.z+5)/45)
sk.visible_diffuse=sk.visible_glossy=sk.visible_shadow=False
# crescent moon in the right arch
mm=bpy.data.materials.new('moon');mm.use_nodes=True;mm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.90,.70,1);mm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.6;M['moon']=mm
def moon(mx,mz,R):
    q=[(x-.125,z-.165) for x,z in cres];mo=plate('Moon',[(mx+x/.046*R,mz+z/.046*R) for x,z in q],60,60.05,'moon');mo.visible_shadow=False
moon(27.2,13.0,1.05)
if CLOSE:
    for o in CW.objects:
        if o not in INSIDE:o.hide_render=True
# ───────── LIGHT
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.10,.17,.42,1);bg.inputs[1].default_value=.42
def light(kind,loc,target,energy,col,size):
    li=bpy.data.lights.new(kind,kind);li.energy=energy;li.color=col
    if kind=='AREA':li.size=size
    if kind=='SUN':li.angle=size
    o=bpy.data.objects.new(kind,li);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();CW.objects.link(o);return li
MOON=light('SUN',(14,16,12),(0,0,0),1.7,(.66,.77,1),.02)
KEY=light('AREA',(-1.5,-2.6,3.3),(0,0,1.8),17,(1,.70,.42),.55)
FILL=light('AREA',(1.8,-3.6,1.6),(0,0,1.4),7,(1,.62,.40),1.8)
# warm light inside the court so the far walls read
def pt(loc,e,c=(1,.5,.2),s=.12):
    li=bpy.data.lights.new('P','POINT');li.energy=e;li.color=c;li.shadow_soft_size=s;o=bpy.data.objects.new('P',li);o.location=loc;CW.objects.link(o);return li
COURT=[pt((-3.3,7.0,2.2),70),pt((-1.0,9.8,1.5),60),pt((5.2,10.4,1.3),75),pt((FX,FY-.2,.75),12)]
# ───────── CAMERA
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co
co.location=(-.62,-4.5,1.72);aim=Vector((0,0,1.72))-co.location;co.rotation_euler=(pi/2,0,-math.atan2(aim.x,aim.y))
cam.sensor_width=36;D=aim.length
def view(scale=1):
    # one very wide picture: any sideways phone sees its full height
    w,h,vw,cz=(2496,960,4.99,1.705) if CLOSE else (2496,960,4.99,1.765)
    S.render.resolution_x,S.render.resolution_y=int(w*scale),int(h*scale)
    cam.sensor_fit='HORIZONTAL';cam.lens=36*D/vw;cam.shift_x=0;cam.shift_y=(cz-1.72)/vw
def setup(samples):
    S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.015;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=3;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=EXPO;S.render.image_settings.file_format='PNG'
EXPO=.35
def shoot(path):
    S.render.filepath=path;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[1:]
    setup(int(a[0]));view(float(a[1]))
    if len(a)<4:shoot(a[2]);sys.exit()
    # final passes: reference with hands, then empty dial with lanterns full / dim
    dg=bpy.context.evaluated_depsgraph_get();MP=cam and co.calc_matrix_camera(dg,x=S.render.resolution_x,y=S.render.resolution_y)@co.matrix_world.inverted()
    ce=cap.evaluated_get(dg);cm=ce.to_mesh();cm.calc_loop_triangles()
    json.dump(dict(mvp=[list(r) for r in MP],eye=list(co.location),clock=list(C),yh=YH,ym=YM,hour=HH,minute=HM,cap=[[tuple(v.co) for v in cm.vertices],[tuple(t.vertices) for t in cm.loop_triangles]]),open(a[2]+'.json','w'))
    
    for o in CH.objects:o.hide_render=True
    shoot(a[2]+'_full.png')
    for l in LIGHTS:l.energy*=.45
    M['glass'].node_tree.nodes['Emission'].inputs[1].default_value*=.5
    shoot(a[2]+'_dim.png')
    for o in CH.objects:o.hide_render=False
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/out/desert-clock.blend',compress=True)
