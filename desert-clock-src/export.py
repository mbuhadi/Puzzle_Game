"""Turns the Blender output (out/) into the files the page uses (../desert-clock/)."""
import base64,io,json,os
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__));dst=os.path.join(here,'..','desert-clock')
r=lambda v:[r(x) for x in v] if isinstance(v,(list,tuple)) else round(v,5) if isinstance(v,float) else v
j=json.load(open(f'{here}/out/room.json'));pics=[]
for p,q in(('full',88),('dim',84),('win',86)):
    im=Image.open(f'{here}/out/room_{p}.png').convert('RGB');f='room.webp' if p=='full' else f'room-{p}.webp';im.save(f'{dst}/{f}',quality=q,method=6);pics.append(f)
im=Image.open(f'{here}/out/room_full.png').convert('RGB');b=io.BytesIO();im.resize((48,round(48*im.height/im.width)),Image.LANCZOS).save(b,'WEBP',quality=60)
D=dict(camera=dict(aspect=im.width/im.height,mvp=r(j['mvp']),eye=r(j['eye'])),pictures=pics,blur='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())
D.update({k:r(j[k]) for k in('clock','yh','ym','hour','minute','cap')})
open(f'{dst}/scene.js','w').write('/* Written by desert-clock-src/export.py: the camera and the hands. Do not edit by hand. */\nconst DESERT_CLOCK = '+json.dumps(D,separators=(',',':'))+';\n')
