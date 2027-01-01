"""The Four tiles (puzzle 11): four places in one home (courtyard, majlis, kitchen, entrance hall),
each with a wall niche holding a large vase that carries a mirrored number.
python3 vases.py <1-4> <samples> <scale> <out.png> [save.blend]     Materials and props come from ../desert-clock-src/scene.py."""
import sys,os,ast,math
import numpy as np
ME=os.path.dirname(os.path.abspath(__file__));SRC=os.path.join(ME,'..','desert-clock-src','scene.py')
src=open(SRC).read();args=sys.argv[1:];__file__=SRC
exec(src.split('# ───────── CLOCK')[0])
def borrow(text,names):
    for n in ast.parse(text).body:
        if isinstance(n,ast.FunctionDef) and n.name in names:exec(ast.get_source_segment(text,n),globals())
LIGHTS=[];CUR[0]=CW;K=int(args[0]);R9=random.Random(40+K)
borrow(src,('lantern','light','arch','cut','surround','tiles','floor','palm','pot','dune','crest','dallah','ring'))
four=open(os.path.join(ME,'scenes.py')).read();fin=open(os.path.join(ME,'finjals.py')).read()
exec(four[four.index('def ell('):four.index('HW=')]);borrow(four,('blocks','coping','fence','sky','desert','tree','cypress'));borrow(fin,('image','tex','segdist'));HWP=9.4
M['block']=mat('block',(.50,.38,.26),.88,rand=1,noise=(7,(1,1,1)),col2=(.37,.27,.18),bump=.6,bscale=24,spec=.3)
M['inner']=mat('inner',(.42,.27,.165),.92,noise=(2,(1,1,1)),col2=(.33,.205,.12),bump=.35,bscale=10)
# ───────── vases: outline points (radius, height) as parts of the full height, rounded off
SHAPE=dict(
 amphora=[(0,0),(.15,0),(.17,.015),(.19,.05),(.27,.20),(.325,.38),(.335,.52),(.30,.67),(.20,.79),(.125,.86),(.115,.92),(.15,.975),(.175,.992),(.165,1),(.14,.985),(.095,.92)],
 jar=[(0,0),(.19,0),(.21,.015),(.24,.05),(.32,.18),(.35,.36),(.35,.56),(.32,.72),(.23,.84),(.17,.88),(.165,.94),(.195,.985),(.19,1),(.165,.99),(.14,.94)],
 drop=[(0,0),(.18,0),(.20,.015),(.215,.05),(.31,.20),(.355,.38),(.34,.55),(.25,.70),(.14,.80),(.095,.88),(.09,.94),(.125,.988),(.12,1),(.10,.99),(.07,.94)],
 urn=[(0,0),(.17,0),(.18,.02),(.15,.05),(.17,.09),(.28,.22),(.345,.42),(.35,.60),(.31,.74),(.21,.83),(.16,.87),(.16,.91),(.22,.975),(.235,.99),(.225,1),(.19,.985),(.13,.91)],
 bottle=[(0,0),(.16,0),(.18,.02),(.27,.16),(.29,.30),(.22,.45),(.11,.56),(.07,.68),(.065,.86),(.10,.97),(.10,1),(.08,.985),(.045,.86)],
 bowl=[(0,0),(.25,0),(.27,.03),(.27,.07),(.45,.35),(.54,.68),(.56,.96),(.55,1),(.52,.96),(.49,.68)])
def outline(name,H,n=6):
    P=SHAPE[name];O=[P[0]]
    for i in range(1,len(P)-1):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for j in range(n):
            t=j/n;O.append(tuple(max(0,.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)) for a,b,c,d in zip(p0,p1,p2,p3)))
    return [(r*H,z*H) for r,z in O+[P[-1]]]
def vase(x,y,z,H,shape,glaze,paint,k=None,size=.60,zc=.44,bands=(),zig=None,rough=.3,coat=.3,metal=0,speck=None):
    """paint is laid on straight from the front, so the symbol reads true on the curved side"""
    P=outline(shape,H);top=max(range(len(P)),key=lambda i:P[i][1]);Rm=max(r for r,_ in P)*1.02
    n=1100;gx,gz=np.meshgrid(np.linspace(-Rm,Rm,int(n*2*Rm/H)),np.linspace(0,H,n));px=H/n;a=np.zeros(gx.shape)
    ln=lambda d:np.clip(.5-d/(1.5*px),0,1)
    for zb,w in bands:a=np.maximum(a,ln(np.abs(gz-zb*H)-w*H/2))
    if zig:
        zb,h,m=zig;rz=np.interp(gz[:,0],[p[1] for p in P[:top+1]],[p[0] for p in P[:top+1]])[:,None];u=(np.arcsin(np.clip(gx/rz,-1,1))*m/(2*pi))%1
        a=np.maximum(a,ln(np.abs(gz-(zb+(np.abs(u-.5)*2-.5)*h)*H)-.011*H))
    if k:
        s=size*H/(2*(146+HWP));wob=.5*np.sin(gz/H*41+1)*np.sin(gx/H*33)
        d=np.min([segdist(Q,-np.abs(gx)/s,np.abs(gz-zc*H)/s) for Q in SHAPES[k]],0)-HWP+wob;a=np.maximum(a,ln(d*s))
    nm='v%f%f'%(x,z);m=mat(nm,glaze,rough,coat=coat,noise=(6,(1,1,1)),col2=speck or [c*.8 for c in glaze],bump=.10,bscale=16);N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF']
    t=tex(m,image(nm,a));mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[7].default_value=(*paint,1)
    L.new(t.outputs[0],mx.inputs[0]);L.new(b.inputs['Base Color'].links[0].from_socket,mx.inputs[6]);L.new(mx.outputs[2],b.inputs['Base Color'])
    if metal:
        q=N.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=.4;L.new(t.outputs[0],q.inputs[0]);L.new(q.outputs[0],b.inputs['Metallic'])
    M[nm]=m;o=lathe('Vase',P,nm,n=96,loc=(x,y,z));o.rotation_euler=(0,0,math.atan2(-.22-x,4.6));me=o.data;uv=me.uv_layers.new()
    for p in me.polygons:
        ins=any(v%len(P)>top for v in p.vertices)
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(.5,0) if ins else (.5+v.x/(2*Rm),v.z/H)
# ───────── building parts
def glow(x,y,z,e,c=(1,.62,.30),r=.05):
    li=bpy.data.lights.new('Lamp','POINT');li.energy=e;li.color=c;li.shadow_soft_size=r;o=bpy.data.objects.new('Lamp',li);o.location=(x,y,z);CW.objects.link(o)
def wall(x0,x1,holes,m='plaster',back='inner',top=3.4,thick=.75):
    """holes: (outline, depth). Each gets a darker back."""
    w=box('Wall',x0,x1,0,thick,-.2,top,m,bevel=0)
    for P,d in holes:cut(w,P,-.5,d);plate('Niche back',P,d-.004,d+.02,back)
    md=w.modifiers.new('b','BEVEL');md.width=.014;md.segments=3;md.limit_method='ANGLE';md.angle_limit=math.radians(50);return w
def sill(cx,hw,z,m='plaster2',out=.08):box('Sill',cx-hw-.06,cx+hw+.06,-out,.03,z-.06,z,m,bevel=.014,seg=3)
def rect(cx,hw,z0,z1):return [(cx-hw,z0),(cx+hw,z0),(cx+hw,z1),(cx-hw,z1)]
def foil(cx,hw,z0,sp,ap,n=7):
    """scalloped arch"""
    A=arch(cx,hw,z0,sp,ap)[1:-1];L=[0]
    for p,q in zip(A,A[1:]):L.append(L[-1]+math.hypot(q[0]-p[0],q[1]-p[1]))
    P=[(cx-hw,z0)]
    for i in range(n*12+1):
        t=i/(n*12)*L[-1];x=float(np.interp(t,L,[q[0] for q in A]));z=float(np.interp(t,L,[q[1] for q in A]));x2=float(np.interp(t+.004,L,[q[0] for q in A]));z2=float(np.interp(t+.004,L,[q[1] for q in A]))
        dx,dz=x2-x,z2-z;d=math.hypot(dx,dz) or 1
        if i==n*12:dx,dz,d=0,-1,1
        k=.060*abs(math.sin(i*pi/12));P.append((x+dz/d*k,z-dx/d*k))
    return P+[(cx+hw,z0)]
def cloth(name,bands,rep=1):
    """woven stripes with small teeth: bands are (colour, share)"""
    n=240;a=np.zeros((n,n,3));e=np.cumsum([b for _,b in bands]);e=e/e[-1];v=(np.arange(n)+.5)/n;X=np.arange(n)
    for j in range(n):
        q=(v[j]*rep)%1;i=int(np.searchsorted(e,q));tooth=((X//6)%2==0);a[j]=np.where(tooth[:,None] if min(abs(q-k) for k in e)<.016 else True,np.array(bands[min(i,len(bands)-1)][0]),np.array(bands[(i+1)%len(bands)][0]))
    a*=np.random.default_rng(3).uniform(.85,1.1,(n,n,1));m=mat(name,(.5,.1,.1),.92,bump=.25,bscale=160,spec=.2);N=m.node_tree.nodes;t=tex(m,image(name,a),'REPEAT');g=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(pi/2,0,0)
    m.node_tree.links.new(g.outputs['Generated'],mp.inputs[0]);m.node_tree.links.new(mp.outputs[0],t.inputs[0]);m.node_tree.links.new(t.outputs[0],N['Principled BSDF'].inputs['Base Color']);M[name]=m
def cushion(x,y,z,w,d,h,m,e=.38,tilt=0,turn=0):
    """soft stuffed block"""
    f=lambda c:math.copysign(abs(c)**e,c);V=[];nu,nv=48,20
    for j in range(nv+1):
        b=-pi/2+pi*j/nv
        for i in range(nu):a=2*pi*i/nu;V.append((w/2*f(math.cos(b))*f(math.cos(a)),d/2*f(math.cos(b))*f(math.sin(a)),h/2*(abs(math.sin(b))**.75)*(1 if b>0 else -1)))
    o=add('Cushion',V,[[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(nv) for i in range(nu)],m,smooth=True);o.location=(x,y,z);o.rotation_euler=(tilt,0,turn);return o
M['white']=mat('whitewash',(.80,.74,.64),.9,noise=(1.8,(1,1,1)),col2=(.70,.63,.52),bump=.4,bscale=8)
M['copper']=mat('copper',(.80,.33,.17),.25,1,noise=(6,(1,1,1)),col2=(.62,.22,.10),bump=.04,bscale=30)
M['clay']=mat('clay',(.50,.22,.10),.8,noise=(5,(1,1,1)),bump=.15,bscale=22)
SUNE,WORLD,KEY,VX,DZ=1.7,((.10,.17,.42),.5),((-2.0,-2.6,3.0),62,(1,.70,.42)),0,0
if K==1:   # the courtyard: mud wall, open to the garden and the desert on the right
    VX=-.62;A=(VX,.50,.66,1.50,2.06);B=(-1.86,.24,.80,1.24,1.56)
    wall(-5,.62,[(arch(*A),.42),(arch(*B),.36)]);surround(*A,0,.05,-.035,'plaster2');surround(*B,0,.035,-.03,'plaster2');sill(VX,.5,.66);sill(-1.86,.24,.80)
    blocks(.58,.98,-.1,2.52,-.04,.76,.25,.19,.40);coping(.52,1.04,2.52,.06)
    vase(VX,.14,.66,1.12,'amphora',(.56,.25,.115),(.045,.018,.012),1,.57,.435,bands=((.735,.012),(.765,.006),(.10,.012)),rough=.75,coat=0)
    vase(-1.86,.12,.80,.52,'bottle',(.50,.21,.095),(.05,.02,.012),bands=((.44,.014),(.15,.014)),rough=.8,coat=0)
    floor(-5.4,9,-1.8,6,.6,'stone',0)
    G=CW;_n=set(CW.objects);fence(.9,9,.80)
    for o in set(CW.objects)-_n:o.location.y+=6
    box('Sand ground',-40,46,6.5,16,-.5,-.02,'sand',bevel=0);sky((24.5,14.2,1.4));desert([(9.5,.72),(11.9,.76)])
    glow(2.9,2.6,2.6,70,r=.3);glow(4.6,7.5,2.2,90,r=.3);palm(4.8,4.6,3.0,-.25,2,.9);cypress(3.85,10,5.2,1);cypress(9.6,10.5,5.0,2);tree(8.6,9.5,5.6,3);pot(1.45,.55,1.25,4);pot(2.1,2.6,1.2,9)
    tube('Bracket',[(.22,.03,2.02),(.22,-.16,2.06),(.22,-.30,2.05),(.22,-.36,2.0)],.012,'bronze',8);lantern(.22,-.36,1.70,.9,2.0,8);lantern(1.25,3.4,.27,1.3,None,10)
    glow(3.0,8.0,.8,120,r=.3)
if K==2:   # the majlis: low seats, cushions, beams, lamps
    A=(0,.52,.86,1.66,2.20);wall(-5,5,[(arch(*A),.42)]+[(arch(s*1.45,.33,1.0,1.55,1.86),.36) for s in(-1,1)],m='plaster')
    surround(*A,0,.03,-.03,'plaster2');surround(*A,.03,.075,-.018,'turq');surround(*A,.075,.10,-.028,'plaster2');sill(0,.52,.86)
    vase(0,.14,.86,1.10,'jar',(.80,.76,.66),(.010,.045,.20),2,.60,.435,bands=((.80,.014),(.83,.006),(.07,.014)),rough=.16,coat=.8,speck=(.74,.69,.58))
    for s in(-1,1):   # carved wooden window screens with moonlight behind
        x=s*1.45;surround(x,.33,1.0,1.55,1.86,0,.05,-.03,'wood');sill(x,.33,1.0,'wood',.05)
        for i in range(-9,10):
            for q in(1,-1):tube('Screen',[(x+i*.075-q*.5,.10,.9),(x+i*.075+q*.5,.10,1.9)],.0085,'wood',4) if False else None
        V,F=[],[];pz=.082
        for i in range(-4,5):
            for j in range(11):
                cx,cz=x+i*pz,1.03+j*pz
                h=float(np.interp(abs(cx-x),[0,.33],[1.86,1.45]))
                if abs(cx-x)<.33 and cz<h:
                    O=star(pz*.56,8,cx,cz);I=star(pz*.36,8,cx,cz);b=len(V);n=len(O)
                    for y in(.08,.11):V+=[(a,y,c) for a,c in O]+[(a,y,c) for a,c in I]
                    for k in range(n):
                        l=(k+1)%n;F+=[[b+k,b+l,b+n+l,b+n+k],[b+n+k,b+n+l,b+3*n+l,b+3*n+k],[b+k,b+2*n+k,b+2*n+l,b+l]]
        add('Screen',V,F,'wood');glow(x,.28,1.5,3.0,(.35,.50,1),.1)
    R,Bk,Cr,Or=(.33,.022,.018),(.016,.012,.011),(.66,.56,.40),(.55,.20,.04)
    cloth('sadu',[(R,5),(Bk,1),(Cr,.8),(Bk,1),(R,2),(Or,.8),(Bk,.6),(Cr,.6)],1);cloth('sadu2',[(Bk,2),(Cr,.6),(R,2.5),(Cr,.6),(Bk,2),(Or,.8)],1)
    cloth('seat',[(R,6),(Bk,.8),(Cr,.5),(Bk,.8)],1)
    box('Seat base',-5,5,-.86,0,0,.20,'wood',bevel=.01)
    for i in range(-2,3):cushion(i*1.16,-.42,.31,1.17,.86,.26,'seat',.22)
    for x,m,t in((-1.95,'sadu',.05),(-1.30,'sadu2',-.06),(-.72,'sadu',.08),(.70,'sadu2',-.07),(1.28,'sadu',.05),(1.92,'sadu2',-.04)):cushion(x,-.13,.62,.56,.20,.40,m,.45,-.14,t)
    for i in range(18):x=-2.7+i*.32;tube('Beam',[(x,.02,2.62),(x,-1.6,2.62)],.055,'beam',12)
    lantern(-.90,-.35,1.98,.95,3.4,8);lantern(.90,-.35,1.98,.95,3.4,8);floor(-5.4,5.4,-3,0,.6,'terra',0);DZ=-.05
if K==3:   # the kitchen by day: white walls, copper, sunlight
    VX=.66;P=rect(VX,.50,.84,2.16);wall(-5,5,[(P,.42)],m='white',back='white')
    box('Lintel',VX-.66,VX+.66,-.045,.10,2.16,2.29,'oldbeam' if 'oldbeam' in M else 'wood',bevel=.018);sill(VX,.5,.84,'wood',.07)
    vase(VX,.14,.84,1.12,'urn',(.05,.42,.41),(.008,.014,.03),3,.545,.475,bands=((.775,.012),(.80,.006),(.155,.010)),rough=.18,coat=.8,speck=(.03,.30,.31))
    for z in(1.42,):box('Shelf',-1.98,-.22,-.27,.0,z-.045,z,'wood',bevel=.01);[box('Shelf arm',x-.025,x+.025,-.22,0,z-.16,z-.045,'wood',bevel=.006) for x in(-1.75,-.45)]
    z=1.42;vase(-1.78,-.13,z,.34,'jar',(.56,.25,.115),(.05,.02,.01),bands=((.72,.03),),rough=.75,coat=0);vase(-1.46,-.13,z,.16,'bowl',(.80,.76,.66),(.01,.045,.2),bands=((.85,.06),),rough=.16,coat=.8)
    vase(-1.14,-.13,z,.40,'bottle',(.05,.34,.16),(.01,.03,.02),rough=.15,coat=.8);vase(-.82,-.13,z,.15,'bowl',(.05,.40,.39),(.01,.03,.05),bands=((.85,.06),),rough=.16,coat=.8);vase(-.50,-.13,z,.30,'drop',(.62,.36,.19),(.28,.07,.03),bands=((.62,.03),(.3,.03)),rough=.8,coat=0)
    tube('Rail',[(-1.95,-.10,2.14),(-.25,-.10,2.14)],.012,'bronze',10)
    for x,q in((-1.72,.17),(-1.28,.14),(-.88,.155),(-.50,.12)):   # copper pans on hooks
        zc=2.14-.17-q;lathe('Pan',[(0,.05),(q*.86,.05),(q*.93,.04),(q,-.01),(q*1.03,-.012),(q*.97,.0),(q*.9,.038),(0,.042)],'copper',n=64,axis='y',loc=(x,-.12,zc-.0))
        box('Pan handle',x-.011,x+.011,-.135,-.123,zc+q*.9,2.15,'bronze',bevel=.003)
    box('Counter',-5,5,-.62,0,-.1,.62,'white',bevel=.02);box('Counter top',-5,5,-.67,0,.62,.68,'wood',bevel=.014);p=.11;tiles(-3.3,3.3,.68,.68+p,p,-.010)
    vase(-1.72,-.30,.68,.50,'amphora',(.50,.21,.095),(.05,.02,.012),bands=((.72,.02),),rough=.8,coat=0);dallah(-.62,-.34,.68,1.15)
    lathe('Basket',[(0,0),(.15,0),(.20,.05),(.225,.12),(.215,.125),(.19,.055),(0,.02)],'wood',n=40,loc=(-1.18,-.36,.68))
    M['lemon']=mat('lemon',(.85,.50,.05),.45,bump=.1,bscale=60)
    for x,y,h in((-.10,0,.11),(.02,-.07,.12),(.10,.02,.11),(-.02,.06,.13),(.0,-.01,.19),(-.09,-.09,.11),(.09,-.09,.11)):
        o=lathe('Orange',[(0,-.055),(.03,-.047),(.052,-.018),(.054,.012),(.038,.040),(.012,.053),(0,.054)],'lemon',n=24,loc=(-1.18+x,-.36+y,.68+h))
    vase(1.62,-.32,.68,.38,'bowl',(.60,.33,.17),(.28,.07,.03),bands=((.8,.05),),rough=.8,coat=0);vase(1.92,-.16,.68,.62,'jar',(.56,.25,.115),(.05,.02,.01),bands=((.72,.02),),rough=.75,coat=0)
    SUNE,WORLD,KEY=0,((.60,.70,.95),.42),((-2.8,-3.2,3.6),16,(1,.90,.76))
    # morning sun through a window behind the viewer: boards round an opening, seen only as shadow
    light('SUN',(-3.2,-3.6,3.9),(0,0,0),6.0,(1,.82,.58),.010);n0=set(CW.objects)
    for a,b,c_,d in((-12,-3.70,0,9),(-1.05,8,0,9),(-3.70,-1.05,0,3.86),(-3.70,-1.05,5.72,9),(-2.93,-2.85,3.8,5.8)):box('Blind',a,b,-3.02,-3,c_,d,'wood',bevel=0)
    for o in set(CW.objects)-n0:o.visible_camera=o.visible_glossy=o.visible_diffuse=False
if K==4:   # the entrance hall: big carved door, tiled wall, one large hanging lantern
    VX=-.72;A=(VX,.47,.86,1.58,2.10);P=foil(*A);DX=1.28;DA=(DX,.62,-.6,1.62,2.24);wall(-5,5,[(P,.42),(arch(*DA),.30)])
    zt=2.25;pl=plate('Panel',rect(VX,.70,.86,zt),-.03,.01,'plaster2');cut(pl,P,-.5,.5);b=plate('Panel edge',rect(VX,.755,.83,zt+.055),-.018,.01,'cobalt');cut(b,rect(VX,.70,.86,zt),-.5,.5);sill(VX,.64,.86)
    for s in(-1,1):plate('Rosette',star(.085,8,VX+s*.51,2.06),-.045,-.02,'cobalt',bevel=.004);plate('Rosette2',star(.045,8,VX+s*.51,2.06),-.055,-.02,'brass',bevel=.004)
    vase(VX,.14,.86,1.08,'drop',(.012,.04,.17),(.98,.66,.24),4,.54,.385,bands=((.685,.012),(.71,.006),(.075,.012)),rough=.17,coat=.7,metal=1,speck=(.008,.022,.10))
    D2=(DX,.62,0,1.62,2.24);surround(*D2,0,.07,-.05,'plaster2');surround(*D2,.07,.115,-.03,'turq');surround(*D2,.115,.14,-.045,'plaster2')
    o=plate('Door',arch(DX,.62,-.1,1.62,2.24),.20,.27,'walnut')
    for s in(-1,1):   # two leaves with raised star panels and brass studs
        for z0,z1 in((.12,.60),(.68,1.16),(1.24,1.70)):
            a,b=sorted((DX+s*.05,DX+s*.56));box('Door panel',a,b,.165,.21,z0,z1,'wood',bevel=.02);c0=(a+b)/2;q=(z0+z1)/2
            plate('Door star',star(.19,8,c0,q),.145,.17,'walnut',bevel=.008);plate('Door star2',star(.11,8,c0,q),.130,.15,'wood',bevel=.006);plate('Door boss',star(.045,8,c0,q),.118,.14,'brass',bevel=.005)
            for u in(a+.035,b-.035):
                for w in(z0+.035,z1-.035):lathe('Stud',[(0,.148),(.010,.151),(.016,.160),(.017,.168)],'brass',n=16,axis='y',loc=(u,0,w))
        ring('Knocker',.050,.066,.135,.150,'brass',.004,loc=(DX+s*.10,0,1.20))
    box('Door gap',DX-.006,DX+.006,.16,.21,0,2.2,'dark',bevel=0)
    p=.125;zt=.10+5*p
    for a,b in((-5.0,DX-.77),(DX+.77,5)):
        n=round((b-a)/p);b2=a+n*p;tiles(b-n*p,b,.10,zt,p,-.012) if a<0 else tiles(a,b2,.10,zt,p,-.012);box('Dado',a,b,-.035,.01,zt,zt+.045,'plaster2',bevel=.01)
    lantern(.20,-.45,1.86,1.45,3.4,22);lantern(-1.95,-.16,1.86,.9,3.4,7);pot(2.15,-.38,1.35,4);floor(-5.4,5.4,-3,0,.6,'terra',0)
    KEY=((-2.2,-2.4,3.0),46,(1,.66,.38))
glow(VX-.28,.03,1.98,1.0);glow(VX+.28,.05,1.96,.7)
# ───────── light and camera
wd=bpy.data.worlds.new('W');S.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(*WORLD[0],1);bg.inputs[1].default_value=WORLD[1]
light('AREA',KEY[0],(VX*.5,.1,1.4),KEY[1],KEY[2],.5);light('AREA',(2.2,-3.2,1.3),(0,0,1.35),12,(1,.68,.46),1.4)
if SUNE and K<3:light('SUN',(14,16,12),(0,0,0),SUNE,(.66,.77,1),.02)
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Cam',cam);S.collection.objects.link(co);S.camera=co
VH,CZ,D=1.98,1.38+DZ,4.6;VW=VH*2400/1080;co.location=(-.22,-D,1.42);co.rotation_euler=(pi/2,0,0);cam.sensor_width=36;cam.lens=36*D/VW;cam.shift_x=.22/VW;cam.shift_y=(CZ-1.42)/VW
S.render.resolution_x,S.render.resolution_y=int(2400*float(args[2])),int(1080*float(args[2]))
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=int(args[1]);c.use_adaptive_sampling=True;c.adaptive_threshold=.015;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=3;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.2;S.render.image_settings.file_format='PNG'
if len(args)>4:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[4]),compress=True)
S.render.filepath=os.path.abspath(args[3]);bpy.ops.render.render(write_still=True)
