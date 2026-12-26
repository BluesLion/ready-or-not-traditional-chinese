import pak,tex,glob,os,sys
import numpy as np
from PIL import Image
o=pak.load(sys.argv[1]);n=pak.load('pakchunk99-Mods_ZhHant_P.pak');N=[f for f in n['files'] if f not in o['files']]
print('新',len(N),'變',[f.rsplit('/',1)[1] for f in o['files'] if pak.read(o,f)!=pak.read(n,f)],'少',[f for f in o['files'] if f not in n['files']],'大小不符',[f for f in N if len(pak.read(n,f))!=len(tex.rd(f.rsplit('.',1)[0])[f.rsplit('.',1)[1]])])
m=[]
for g in glob.glob('textures/*.png'):
    nm,_,at=os.path.basename(g)[:-4].partition('@');d={f.rsplit('.',1)[1]:pak.read(n,f) for f in n['files'] if f.rsplit('.',1)[0].endswith('/'+nm) and at in f};im=tex.top(d)[3]
    q=np.asarray(Image.open(g).convert('RGBA'));z=q[...,3]>0;a=np.asarray(im.convert('RGB')).astype(float);w=np.asarray(tex.top(tex.rd([x for x in tex.find('/'+nm) if '/'+at in x or not at][0]))[3].convert('RGB'))
    big=np.asarray(Image.fromarray((z*255).astype(np.uint8)).resize((z.shape[1]//4,z.shape[0]//4),Image.BOX).resize(z.shape[::-1],0))>0
    m.append((round(float(abs(a-q[...,:3])[z].mean()),2),float(abs(a-w)[~big].max()) if (~big).any() else 0,nm))
print(len(m),'張 最大誤差',sorted(m)[-4:],'沒改處最大差',max(x[1] for x in m))
