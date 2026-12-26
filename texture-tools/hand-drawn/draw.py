import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
H='/home/claude/fonts/jh/JasonHandwriting%s.ttf'; N='/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
S=4
def noto(w,px):
    for i in range(10):
        f=ImageFont.truetype(N%w,px,index=i)
        if f.getname()[0]=='Noto Sans CJK TC': return f
def layer(size): return Image.new('L',(size[0]*S,size[1]*S),0)
def comp(im,L,col,a=1.0,grain=None):
    m=np.asarray(L.resize(im.size,Image.LANCZOS)).astype(np.float32)/255*a
    if grain is not None: m=m*grain
    A=np.asarray(im).astype(np.float32); return Image.fromarray(np.clip(A*(1-m[...,None])+np.array(col,np.float32)*m[...,None],0,255).astype(np.uint8))
# ---------- 紙架
def flip():
    im=Image.open('x_T_Station_Flipchart_C.png').convert('RGB');A=np.asarray(im).copy().astype(int)
    lum=A.min(2); M=np.zeros(lum.shape,np.uint8); red=(A[...,0]-A[...,1]>25)
    M[118:166,101:392]|=(lum<190)[118:166,101:392]
    b=(lum<185)&~red; M[170:318,66:392]|=b[170:318,66:392]
    M[335:626,54:492]|=(lum<190)[335:626,54:492]
    M=cv2.dilate(M.astype(np.uint8)*255,np.ones((5,5),np.uint8))
    # 保住紅框
    keep=red&(lum<150); keep[118:166,101:392]=0; keep[335:626]=0; M[cv2.dilate(keep.astype(np.uint8),np.ones((3,3)))>0]=0
    im=Image.fromarray(cv2.inpaint(A.astype(np.uint8),M,4,cv2.INPAINT_TELEA))
    R=layer(im.size);K=layer(im.size);dr=ImageDraw.Draw(R);dk=ImageDraw.Draw(K)
    f=lambda px,n='1':ImageFont.truetype(H%n,int(px*S))
    def t(d,x,y,s,px,sw=1.0,an='lm'): d.text((x*S,y*S),s,font=f(px),fill=255,anchor=an,stroke_width=int(sw*S/2))
    t(dr,250,137,'生命優先順序',42,1.6,'mm'); dr.line([(124*S,163*S),(250*S,161*S),(384*S,159*S)],fill=255,width=3*S)
    for i,s in enumerate(['1. 人質','2. 無辜民眾','3. 公共安全人員','4. 嫌犯','5. 證物']): t(dk,74+i%2,190+i*26.5,s,26,1.2)
    for i,(c,s) in enumerate([('P','生命優先順序'),('I','情報／資訊'),('E','評估地形與事實'),('T','工具與戰術'),('O','警員直覺')]): t(dr,62,372+i*51,c,46,1.6); t(dk,98,376+i*51,s,25,1.1)
    for i,(c,s) in enumerate([('S','狀況'),('M','任務'),('E','執行'),('A','行政／後勤'),('C','')]): t(dr,316,362+i*53,c,46,1.6); t(dk,356,366+i*53,s,27,1.1)
    t(dk,352,582,'3',24,1.1)
    for y,s in((553,'指揮'),(582,'管制'),(609,'通訊')): t(dk,396,y,s,24,1.1); dk.line([(370*S,(582+(y-582)*.35)*S),(390*S,y*S)],fill=255,width=int(1.8*S))
    return comp(comp(im,R,(176,12,14)),K,(14,14,14))
# ---------- 白板（黑底白字遮罩）
def board():
    o=Image.open('x_T_Decal_Shoothouse_Instructions_SWAT.png').convert('L');A=np.asarray(o).copy()
    keep=np.zeros_like(A); P=np.array([[165,425],[960,235],[985,268],[190,468]],np.int32); m=np.zeros_like(A); cv2.fillPoly(m,[P],255); keep[m>0]=A[m>0]
    # 線附近殘留的字：只留最大連通塊
    n,lb,st,_=cv2.connectedComponentsWithStats((keep>40).astype(np.uint8)); k=1+np.argmax(st[1:,4]); keep[lb!=k]=np.where(cv2.dilate((lb==k).astype(np.uint8),np.ones((5,5)))[lb!=k]>0,keep[lb!=k],0)
    L=Image.new('L',(1024*2,1024*2),0)
    def t(x,y,s,px,rot,sw):
        f=ImageFont.truetype(H%'1',px*2); w=int(f.getlength(s))+80; T=Image.new('L',(w,px*4),0); ImageDraw.Draw(T).text((40,px*2),s,font=f,fill=255,anchor='lm',stroke_width=sw); T=T.rotate(rot,expand=True,resample=Image.BICUBIC)
        L.paste(255,(int(x*2)-40,int(y*2)-T.size[1]//2),T)
    t(95,125,'角色扮演',122,7,6); t(480,232,'規則',122,6,6)
    t(85,520,'1）你是 SWAT',100,7,4); t(80,645,'2）聽從無線電指示',96,5,4); t(85,770,'3）中彈了，就要',96,1,4); t(700,862,'裝死！',112,3,5)
    L=np.asarray(L.resize((1024,1024),Image.LANCZOS)).astype(float)
    D=Image.new('L',(1024,1024),0); d=ImageDraw.Draw(D); d.line([(745,938),(962,915)],fill=235,width=13); d.line([(800,962),(925,952)],fill=235,width=12)
    L=np.maximum(np.maximum(L,keep),np.asarray(D).astype(float))
    rng=np.random.default_rng(3); g=cv2.GaussianBlur(rng.random((1024,1024)).astype(np.float32),(0,0),1.2); g=(g-g.mean())/g.std()
    e=cv2.GaussianBlur(L.astype(np.float32),(0,0),1.3); L=np.clip(e*1.12+g*16*(e>25),0,255)*(e>12)
    return Image.fromarray(L.astype(np.uint8)).convert('RGB')
# ---------- 警告標誌
def signs():
    im=Image.open('x_Warning_Atlas_BO.png').convert('RGB');A=np.asarray(im).copy()
    G=cv2.cvtColor(A,cv2.COLOR_RGB2GRAY).astype(np.float32)
    YE=(205,166,40);BK=(22,20,18);WH=(232,230,224);RD=(196,16,18)
    J=[ # 區域, 文字色, 底色判斷門檻, 字重, [行], 字級, 對齊, 行距
    ((40,29,250,70),BK,60,'Black',['警告'],43,'c',0,0),
    ((138,92,276,200),BK,60,'Black',['小心','腳步'],48,'c',52,0),
    ((332,30,576,60),BK,60,'Black',['小心腳步'],27,'c',0,0),
    ((49,224,239,274),YE,60,'Bold',['注意'],44,'c',0,0),
    ((10,284,281,324),BK,60,'Black',['須穿戴安全吊帶'],34,'c',0,0),
    ((66,340,226,374),BK,60,'Black',['高低差約12公尺'],22,'c',0,0),
    ((314,110,704,220),YE,60,'Bold',['注意'],100,'c',0,0),
    ((300,242,718,364),BK,60,'Black',['須使用','防墜裝備'],58,'c',62,0),
    ((740,212,896,300),WH,45,'Black',['急救箱'],46,'c',0,0),
    ((14,448,404,624),WH,45,'Black',['槍枝裝彈','及退彈區'],76,'c',86,0),
    ((428,418,722,478),WH,45,'Black',['安全第一'],54,'c',0,0),
    ((442,494,708,632),BK,60,'Bold',['• 槍口務必朝向安全方向。','• 準備射擊前，手指務必','　離開扳機。','• 使用前務必保持槍枝','　未裝彈。'],21,'l',27,0),
    ((754,374,1004,428),WH,45,'Black',['告示'],48,'c',0,0),
    ((837,448,1010,546),BK,60,'Bold',['須配戴','聽力護具'],40,'c',46,0),
    ((866,598,1006,648),BK,60,'Black',['檢查','安全吊帶'],25,'c',27,0),
    ((864,654,1010,740),BK,60,'Bold',['• 檢查D型環有無','　變形或裂痕','• 檢查扣具有無損壞','• 束帶收緊至一指寬內'],14,'l',19,0),
    ((757,644,857,682),WH,45,'Black',['停'],58,'c',0,0),
    ((86,708,348,768),WH,45,'Black',['危險'],64,'c',0,0),
    ((20,852,412,922),BK,60,'Black',['爆裂物'],92,'c',0,0),
    ((492,700,640,738),WH,45,'Black',['警告'],40,'c',0,0),
    ((444,790,690,830),BK,60,'Black',['實彈區域'],42,'c',0,0),
    ((440,846,692,924),RD,45,'Black',['請隨時','提高警覺'],38,'c',42,0),
    ((798,790,960,830),BK,60,'Black',['你戴好頭部','護具了嗎？'],20,'c',21,0),
    ((806,834,948,888),BK,60,'Bold',['許多人因未保護','頭部而喪命。','請落實安全措施。'],16,'c',18,0),
    ((748,900,1004,920),BK,60,'Bold',['檢查所有裝備有無裂痕與磨損。'],17,'c',0,0),
    ((750,844,802,868),WH,45,'Black',['停'],34,'c',0,0),
    ((954,844,1006,868),WH,45,'Black',['停'],34,'c',0,0)]
    M=np.zeros(G.shape,np.uint8)
    for (x0,y0,x1,y1),col,th,*_ in J:
        r=A[y0:y1,x0:x1].astype(int); c=np.array(col)
        # 依文字色與底色距離分割
        L=G[y0:y1,x0:x1]; dark=sum(col)<200
        if col==RD: m=(r[...,0]-r[...,1])>45
        elif dark: m=L<(np.percentile(L,85)*.62)
        else: m=(r[...,1]>(np.percentile(r[...,1],12)+55)) if col!=YE else L>75
        M[y0:y1,x0:x1]|=m.astype(np.uint8)
    M=cv2.dilate(M*255,np.ones((5,5),np.uint8)); Z=np.zeros_like(M)
    for r in J: x0,y0,x1,y1=r[0]; Z[y0-2:y1+2,x0:x1]=255
    M&=Z; B=cv2.inpaint(A,M,5,cv2.INPAINT_TELEA)
    for x0,y0,x1,y1 in((757,644,857,682),(750,844,802,868),(954,844,1006,868)):
        r=A[y0:y1,x0:x1]; bg=r[r[...,1]<70]; q=M[y0:y1,x0:x1]>0; B[y0:y1,x0:x1][q]=np.median(bg,0)
    rng=np.random.default_rng(5)
    n=cv2.GaussianBlur(rng.normal(size=B.shape[:2]).astype(np.float32),(0,0),1.1); n/=n.std(); B=np.clip(B+(n*4*(M>0))[...,None],0,255).astype(np.uint8)
    im=Image.fromarray(B)
    g2=cv2.GaussianBlur(rng.normal(size=B.shape[:2]).astype(np.float32),(0,0),1.6); g2/=g2.std(); grain=np.clip(.95-np.clip(g2-1.3,0,2)*.28,0,1)
    for (x0,y0,x1,y1),col,th,w,ls,px,al,lh,_ in J:
        L=layer(im.size);d=ImageDraw.Draw(L);f=noto(w,px*S); W=max(f.getlength(s) for s in ls)/S
        if W>x1-x0+4: print('太寬',ls,W,x1-x0)
        cy=(y0+y1)/2-(len(ls)-1)*lh/2
        for i,s in enumerate(ls):
            b=f.getbbox('國',anchor='ls'); by=(cy+i*lh)*S-(b[1]+b[3])/2
            d.text(((x0+x1)/2*S if al=='c' else x0*S,by),s,font=f,fill=255,anchor='ms' if al=='c' else 'ls')
        im=comp(im,L,col,1,grain)
    return im
if __name__=='__main__':
    flip().save('zh_flip.png'); board().save('zh_board.png'); signs().save('zh_signs.png')
