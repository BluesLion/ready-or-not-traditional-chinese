import json,tex,os,shutil,numpy as np
from PIL import Image,ImageFilter
J={f[4:-4]:p for f,p,s in json.load(open('all.json'))}
for f in os.listdir('df'): shutil.copy('df/'+f,'textures/'+f[3:])
os.makedirs('textures/alpha',exist_ok=True)
for k,o in [('C__T_island_Plaque_art_B','T_island_Plaque_art_N'),('C__T_island_Plaque_statues_B','T_island_Plaque_statues_N'),('C__T_island_Plaque_fletcher_B','T_island_Plaque_fletcher_N'),('C__T_Valley_Plaques_BC','T_Valley_Plaques_N'),('C__T_Resignation_Letter_B','T_Resignation_Letter_N'),('A__T_Medals_ALBEDO','T_Medals_NOR'),('A__Mementos_B','Mementos_N'),('A__Plaques_Main_BaseColor','Plaques_Main_Normal')]:
    _,w,h,N=tex.top(tex.rd(os.path.dirname(J[k])+'/'+o));a=np.asarray(N.convert('RGB')).astype(np.float32)
    m=Image.open(f'df/{k}.png').split()[3].resize((w,h),0).filter(ImageFilter.MaxFilter(7));m=np.asarray(m)>0
    r=max(w,h)//24;bl=lambda x:np.asarray(Image.fromarray(x.astype(np.float32),'F').resize((max(4,w//r),max(4,h//r)),Image.BOX).resize((w,h),Image.BILINEAR)) 
    W=bl((~m)*1.0);out=a.copy();ok=W>.02
    for c in (0,1): v=bl(a[...,c]*(~m))/np.maximum(W,1e-3); v[~ok]=128; out[...,c][m]=v[m]
    q=np.dstack([out.round().clip(0,255).astype(np.uint8)*m[...,None],m*255]).astype(np.uint8);Image.fromarray(q,'RGBA').save(f'textures/{o}.png');print(o,w,h,m.mean())
for k,mode in (('C__T_Bank_Words_Decal','lum'),('C__T_Ticket_booth_Decals_BC','dif')):
    old=tex.top(tex.rd(J[k]))[3].convert('RGBA');A=np.asarray(old)[...,3].copy();q=np.asarray(Image.open(f'df/{k}.png'));m=q[...,3]>0;R=q[...,:3].astype(int);h,w=A.shape
    if mode=='lum': A[m]=R.max(2)[m]
    else:
        m=m&(np.arange(h)[:,None]<np.where(np.arange(w)<w*.3,h*.143,h*.2)[None])
        ch=(R.max(2)-R.min(2));v=np.clip((ch-18)*11,0,255);A[m]=v[m]
    Image.fromarray(A).save(f'textures/alpha/{k[3:]}.png')
