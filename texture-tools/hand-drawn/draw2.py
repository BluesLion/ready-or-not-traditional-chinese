import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from draw import H
def brush(L,seed):
    rng=np.random.default_rng(seed); n=cv2.GaussianBlur(rng.normal(size=L.shape).astype(np.float32),(0,0),sigmaX=5,sigmaY=1.1); n/=n.std()
    e=cv2.GaussianBlur(L.astype(np.float32),(0,0),1.0); return np.clip(e*(.95-np.clip(n-.9,0,2)*.12),0,255)*(e>10)
def txt(size,items):
    K=2;L=Image.new('L',(size[0]*K,size[1]*K),0)
    for cx,cy,s,px,rot,sw,*sq in items:
        f=ImageFont.truetype(H%'1',px*K); w=int(f.getlength(s))+100; T=Image.new('L',(w,px*K*2),0); ImageDraw.Draw(T).text((w//2,px*K),s,font=f,fill=255,anchor='mm',stroke_width=sw); T=T.rotate(rot,expand=True,resample=Image.BICUBIC)
        L.paste(255,(int(cx*K)-T.size[0]//2,int(cy*K)-T.size[1]//2),T)
    return np.asarray(L.resize(size,Image.LANCZOS)).astype(np.float32)
def door():
    A=np.asarray(Image.open('x_T_Training_Decal_M.png').convert('L')).copy()
    for x0,y0,x1,y1 in((400,115,690,285),(20,410,362,548),(98,740,320,850),(98,858,320,950),(455,615,725,784),(800,475,916,910)): 
        q=A[y0:y1,x0:x1]; 
        q[:]=0
    o=np.asarray(Image.open('x_T_Training_Decal_M.png').convert('L'))
    A[955:1010,140:255]=o[955:1010,140:255]
    L=txt((1024,1024),[(545,205,'開門',138,4,9),(190,480,'放門楔',112,-2,8),(196,795,'撬鎖',92,2,6),(198,905,'窺視',88,-1,6),(592,705,'踹門',132,2,9),(858,692,'鏡槍探查',102,90,7)])
    return Image.fromarray(np.maximum(A,brush(L,1)).astype(np.uint8)).convert('RGB')
def mirror():
    A=np.asarray(Image.open('x_T_Decal_Shoothouse_MirrorgunCourse.png').convert('L')).copy()
    A[0:300,440:]=0; A[300:512,0:560]=0
    L=txt((1024,512),[(740,62,'盡可能找出',92,2,6),(770,170,'更多目標！',92,2,6),(280,335,'進房前先用鏡槍檢查，',46,0,2),(262,388,'別讓自己暴露在外。',46,0,2),(280,455,'門縫和通風口也要檢查',46,0,2)])
    return Image.fromarray(np.maximum(A,brush(L,2)).astype(np.uint8)).convert('RGB')
if __name__=='__main__':
    door().save('T_Training_Decal_M.png'); mirror().save('T_Decal_Shoothouse_MirrorgunCourse.png')
