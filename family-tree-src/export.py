"""Turns the Blender output (out/room*) and the drawn names into the files the page uses (../family-tree/)."""
import base64,json,math,os
import numpy as np
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__));dst=os.path.join(here,'..','family-tree');O=here+'/out/room'
j=json.load(open(O+'.json'));L=json.load(open(here+'/layout.json'));names=L['names']
Image.open(O+'_room.png').convert('RGB').save(dst+'/room.webp',quality=90,method=6)
# light: R main light, G soft light, B covered by something in front of the painting.  depth: distance out from the wall.
for f in('light','depth'):Image.open(f'{O}_{f}.png').convert('RGB').save(f'{dst}/{f}.webp',lossless=True,method=6,exact=True)
Image.open(here+'/background.png').convert('RGB').resize((1404,816),Image.LANCZOS).save(dst+'/background.webp',quality=88,method=6)
used=sorted({r['name'] for r in j['rocks']},key=names.index);A=Image.new('RGB',(1024,768))
for i,n in enumerate(used):A.paste(Image.open(f'{here}/name_{names.index(n)}_a.png').convert('RGB').resize((512,256),Image.LANCZOS),(i%2*512,i//2*256))
A.save(dst+'/names.webp',quality=90,method=6)
rocks=[]
for r in j['rocks']:
    v=np.array(r['v'],'float64').reshape(-1,8);v[:,:3]/=.25;u,idx=np.unique(np.round(v*16000).clip(-32767,32767).astype('<i2'),axis=0,return_inverse=True)
    b=lambda a:base64.b64encode(a.tobytes()).decode();rocks.append(dict(name=r['name'],cell=used.index(r['name']),home=[round(c,4) for c in r['home']],turn=round(r['turn'],4),v=b(u),f=b(idx.ravel().astype('<u2'))))
D={k:j[k] for k in('eye','vw','vh','cz','canvas','opacity','table','stands')};D['rocks']=rocks
open(dst+'/scene.js','w').write('/* Written by family-tree-src/export.py: the camera, the stands and the rocks. Do not edit by hand. */\nconst FAMILY_TREE = '+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
