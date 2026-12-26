import json,tex,os,shutil,numpy as np
from PIL import Image,ImageFilter
J={f[4:-4]:p for f,p,s in json.load(open('all.json'))}
def nm(o,p):
    c=tex.find('/'+o)
    if len(c)==1: return o
    return o+'@'+next(d for d in reversed(p.split('/')[:-1]) if sum('/'+d in x for x in c)==1)
os.makedirs('textures/alpha',exist_ok=True)
for k,o in [('B__T_Political_Protection_Service_Note_and_Pin_B', 'T_Political_Protection_Service_Note_and_Pin_RM'), ('B__T_Police_Raport_B', 'T_Police_Raport_RM'), ('B__T_Left_Behind_s_Plan_of_Attack_B', 'T_Left_Behind_s_Plan_of_Attack_RM'), ('A__T_Rating_button_BC', 'T_Rating_button_ORM'), ('A__Plaques_Main_BaseColor', 'Plaques_Main_OcclusionRoughnessMetallic'), ('B__T_Penthouse_notes2_BaseColor', 'T_Penthouse_notes2_OcclusionRoughnessMetallic'), ('A__Mementos_B', 'Mementos_ORM'), ('C__T_Valley_Plaques_BC', 'T_Valley_Plaques_ORM'), ('C__T_CeasersSign_02_BC', 'T_CeasersSign_02_ORM'), ('B__T_LSPD_Internal_Report_BC', 'T_LSPD_Internal_Report_ORM'), ('C__T_Signs_Albedo', 'T_Signs_RMA'), ('C__T_Signs_Set_01_D', 'T_Signs_Set_01_ORM'), ('C__T_ridgeline_signs_pack1_BaseColor', 'T_ridgeline_signs_pack1_OcclusionRoughnessMetallic'), ('C__TX_Wallboard_01a_ALB', 'TX_Wallboard_01a_RMA'), ('B__T_Letter_of_Audit_B', 'T_Letter_of_Audit_RM'), ('C__T_Resignation_Letter_B', 'T_Resignation_Letter_RM')]:
    _,w,h,N=tex.top(tex.rd(os.path.dirname(J[k])+'/'+o));a=np.asarray(N.convert('RGB')).astype(np.float32)
    m=Image.open(f'df/{k}.png').split()[3].resize((w,h),0).filter(ImageFilter.MaxFilter(7));m=np.asarray(m)>0
    r=max(w,h)//24;bl=lambda x:np.asarray(Image.fromarray(x.astype(np.float32),'F').resize((max(4,w//r),max(4,h//r)),Image.BOX).resize((w,h),Image.BILINEAR)) 
    W=bl((~m)*1.0);out=a.copy();ok=W>.02
    for c in (0,1,2): v=bl(a[...,c]*(~m))/np.maximum(W,1e-3); v[~ok]=128; out[...,c][m]=v[m]
    q=np.dstack([out.round().clip(0,255).astype(np.uint8)*m[...,None],m*255]).astype(np.uint8);Image.fromarray(q,'RGBA').save(f'textures/{nm(o,J[k])}.png');print(o,w,h,m.mean())
