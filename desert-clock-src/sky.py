# starry sky picture: 90m x 45m backdrop, z from -5 to 40
import numpy as np
from PIL import Image, ImageFilter
rng=np.random.default_rng(7); W,H=4096,2048
y=np.linspace(0,1,H)[:,None]; z=40-45*y            # metres
t=np.clip((z-1)/30,0,1)
stops=[(0,(.85,.42,.22)),(.09,(.62,.31,.27)),(.20,(.27,.20,.34)),(.45,(.055,.08,.23)),(1,(.012,.024,.095))]
sky=np.stack([np.interp(t,[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],-1)
sky=np.repeat(sky,W,1)
def noise(sc,seed):
    r=np.random.default_rng(seed);a=np.zeros((H,W))
    for o in range(5):
        n=sc*2**o;g=(r.random((n//2+2,n+2))*255).astype('uint8')
        a+=np.asarray(Image.fromarray(g).resize((W,H),Image.BICUBIC)).astype(float)/255/2**o
    return (a-a.min())/(a.max()-a.min())
X,Y=np.meshgrid(np.arange(W),np.arange(H))
# milky way: a diagonal band through each arch
def band(x0,slope,wd): 
    d=(X-x0-(H-Y)*slope)/np.hypot(1,slope); return np.exp(-(d/wd)**2)
n1,n2=noise(10,1),noise(22,2)
mw=(band(900,.55,210)+band(2350,.55,240))*np.clip(n1*1.7-.45,0,1)*np.clip((z-3)/9,0,1)
sky+=mw[...,None]*np.array([.20,.19,.30])*(.5+n2[...,None])
S=np.zeros((H,W,3))
def stars(n,s,lo,hi,mask=None):
    for _ in range(n):
        x,yy=rng.integers(12,W-12),int(rng.random()*H*.86)
        if mask is not None and rng.random()>mask[yy,x]*1.6: continue
        b=lo+(hi-lo)*rng.random()**2.5
        fade=np.clip((40-45*yy/H-2)/7,0,1); c=np.array([1,.86,.7]) if rng.random()<.3 else np.array([.8,.9,1.])
        r=int(np.ceil(s*3)); g=np.arange(-r,r+1); k=np.exp(-(g[:,None]**2+g[None]**2)/(2*s*s))
        S[yy-r:yy+r+1,x-r:x+r+1]+=(k[...,None]*c*b*fade) if yy>r else 0
stars(6500,.8,.2,1.3); stars(9000,.65,.15,.7,mw); stars(500,1.15,.8,2.4); stars(45,1.7,2,3.5)
sky+=S
import os;OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out');os.makedirs(OUT,exist_ok=True)
np.save(OUT+'/sky.npy',sky.astype('float32'))
