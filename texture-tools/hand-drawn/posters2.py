# 第二批：名牌（含凹凸圖）與總部海報
import numpy as np,cv2,sys
from PIL import Image,ImageDraw
from posters import *
def rooms2():
    N=[('警探組',262,71),('警察局長',760,71),('簡報室',297,178),('軍械庫',754,178),('偵訊室',266,292),('靶場',761,292),('監聽室',260,413),('訓練場',750,413),('警方檔案室',256,547),('911勤務中心',742,547),('證物室',253,681),('SWAT小隊',747,681),('更衣室',246,817),('拘留室',760,817),('法務與行政處',254,935),('紀念堂',757,925)]
    K=4;L=Image.new('L',(1024*K,1024*K),0);D=ImageDraw.Draw(L);f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',56*K,index=3)
    for s,x,y in N:
        w=sum(f.getlength(c) for c in s)+4*K*(len(s)-1);cx=x*K-w/2
        for c in s: D.text((cx,(y+20.5)*K),c,font=f,fill=255,anchor='ls');cx+=f.getlength(c)+4*K
    A=np.asarray(L);d=cv2.distanceTransform((A>127).astype(np.uint8),cv2.DIST_L2,5)/K
    dn=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
    op=dn(A);core=dn(np.clip((d-1)/1.4,0,1)*255);Image.fromarray(np.dstack([op,core,op]).round().astype(np.uint8)).save(OUT+'T_Station_TextDecals_M.png')
    # 斜邊：筆畫邊緣 2px 往外傾；字外也延伸一圈避免縮圖時混色
    out=cv2.distanceTransform((A<=127).astype(np.uint8),cv2.DIST_L2,5)/K
    h=cv2.GaussianBlur(np.where(A>127,d,-out),(0,0),K*.45);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3);n=np.sqrt(gx**2+gy**2)+1e-6
    a=np.where((d<2.0)&(out<1.0),1,0)*np.clip(n/(8/K)*1.3,0,1)
    r=128-dn(gx/n*a)*118;g=128-dn(gy/n*a)*118
    Image.fromarray(np.clip(np.dstack([r,g,np.full_like(r,255)]),0,255).round().astype(np.uint8)).save(OUT+'T_Station_TextDecals_N.png')
def rail():
    p=P('Posters_Station_RailRoad_B',.76);K=(16,16,14)
    def job(r,ls,px,x,y0,lh): p.erase(r,K,.75);p.guard=getattr(p,'guard',[]);[p.t(x,y0+i*lh,l,px,K,'l','Bold' if px>30 else 'Medium') for i,l in enumerate(ls)]
    job((48,20,722,98),['洛斯蘇諾斯鐵路史'],72,54,57,0)
    p.erase((37,296,132,313),K,.75);job((37,170,250,298),['第一條橫貫大陸','鐵路完工，連接','東岸與西岸。'],33,41,190,42)
    job((191,348,372,492),['洛斯蘇諾斯附近','的河中首次發現','黃金，大批人潮','隨之湧入。'],30,195,364,38)
    job((388,250,562,464),['一起嚴重列車','事故使車站關閉','16個月整修，並','制定了新的','安全措施。'],30,393,268,38)
    job((575,166,828,344),['鐵路改為運送工業貨物，','車站因此擴建，由知名','建築師克拉倫斯·史密斯','設計。'],31,580,184,41)
    job((854,380,1004,526),['洛斯蘇諾斯','鐵路博物館','正式對外','開放。'],32,858,396,40)
    job((46,898,228,972),['洛斯蘇諾斯第一座','火車站啟用。'],30,50,914,40)
    job((296,676,530,782),['為因應人口成長，','鐵路與車站進行擴建。'],31,301,692,42)
    job((544,714,736,860),['工業蓬勃發展，','橫跨大陸的貨運','需求隨之增加。'],32,549,734,42)
    job((762,740,966,922),['由於需求下降，','有人提議將車站','的一側改建為','博物館。'],32,766,762,42)
    p.save(grain=0,dil=5)
def outline(im,x,y,s,px,col,oc,ow,xs,w='Black'):
    """在 RGB float 圖上畫帶外框的字"""
    L=Image.new('L',(im.shape[1]*S,im.shape[0]*S),0);g=glyph(s,px,w,xs);L.paste(g,(int(x*S-g.size[0]/2),int(y*S-g.size[1]/2)));A=np.asarray(L)
    k=int(ow*S)*2+1;O=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)));sz=(im.shape[1],im.shape[0])
    for M,c in((O,oc),(A,col)):
        m=cv2.resize(M,sz,interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255;im=im*(1-m)+np.array(c,np.float32)*m
    return im
def notabove():
    p=P('Posters_Station_NotAboveLaw_B',1.4);A=p.A;m=np.zeros(A.shape[:2],np.uint8);a=A.astype(int)
    r=(a[...,0]-a[...,1]>70);m[400:545,325:700]|=r[400:545,325:700].astype(np.uint8)
    bl=np.linalg.norm(a-np.array([36,42,92]),axis=2);m[30:100,160:875]|=(bl[30:100,160:875]>45).astype(np.uint8)
    # 底部字：白字黑框，整塊遮罩
    x0,x1,y0,y1=85,945,905,1000
    m=cv2.dilate(m,np.ones((13,13),np.uint8));
    B=cv2.inpaint(A,m,5,cv2.INPAINT_TELEA)
    np.save('/tmp/na.npy',B);im=B.astype(np.float32);rng=np.random.default_rng(2)
    n=rng.normal(size=im.shape[:2])*7;im+=(n*(m>0))[...,None]
    # 底部改用白底色帶（原圖底部兩側就是白底）
    im[900:1011,20:1004]=np.array([252,252,252])
    im=outline(im,512,66,'警察',62,(255,255,255),(20,20,30),3,1.4);im=outline(im,512,474,'絕不',116,(250,0,0),(255,255,255),6,1.4);im=outline(im,512,951,'凌駕於法律之上',80,(255,255,255),(0,0,0),4,1.35)
    Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(OUT+p.n+'.png')
def shot():
    p=P('Posters_Station_TakeTheShot_B',1.4);K=(52,24,16);p.erase((44,4,470,74),K,.8);p.t(256,22,'「我當時就該',34,K,w='Black');p.t(256,56,'開槍的！」',34,K,w='Black')
    p.job((140,382,374,428),(196,30,22),['絕不能讓持槍歹徒','變成據守的嫌犯。'],17.5,x=258,ys=[393,415],k=.9)
    p.job((62,432,460,492),(222,160,136),['立刻執行有缺陷的計畫，','勝過晚一小時的完美計畫。'],21,x=258,ys=[445,474],k=.9,w='Black');p.save()
def stopsign():
    for n,s in(('Posters_Station_StopDV_B','家庭暴力'),('Posters_Station_StopMS_B','大規模槍擊')):
        p=P(n,1.3);K=(0,0,0);p.A[18:108,60:450]=255;p.A[438:490,24:488]=255;p.t(256,62,'停止',72,K,w='Black');p.t(256,464,s,46,K,w='Black');p.save(grain=0)
def helpp():
    p=P('Posters_Station_Help_B',1.3);W=(255,255,255);p.job((30,14,482,76),W,['雖然「藍色流感」','沒有解藥'],27,ys=[28,61],w='Bold',k=1.2);p.erase((420,424,490,461),W,1.2);p.job((30,424,424,494),W,['但有時候，一點協助','就是最好的良方'],27,x=225,ys=[440,474],k=1.2);p.save(grain=0)
def crisis():
    p=P('Posters_Station_CrisisHotline_B',1.35);K=(14,12,14);p.erase((160,40,350,74),None,th=90);p.erase((40,84,476,148),None,th=90);p.t(256,56,'你並不',32,K,w='Black');p.t(256,115,'孤單',66,K,w='Black')
    for r,s,y in(((120,180,392,204),'我們可以協助你。',192),((40,218,474,242),'別保持沉默，我們在這裡陪你。',230),((124,256,386,280),'保密、全年無休、免費。',268)): p.erase(r,None,th=90);p.t(256,y,s,19,K,w='Black',xs=1.3)
    p.A[488:512]=np.median(p.A[487:490,4:].reshape(-1,3),0);p.t(256,500,'有輕生念頭，請撥 1-800-555-0199-52',17.5,(255,255,255),w='Bold',xs=1.25);p.save(grain=0)
def protect():
    p=P('Posters_Station_DoYourJob',1.35);A=p.A;W=(255,255,255);p.job((90,12,420,30),W,'你還在等什麼？',21,x=256,ys=[21],w='Bold',k=.8)
    # 對話框：紅字黑影改掉
    a=A.astype(int);w=np.zeros(A.shape[:2],bool);w[72:158,62:192]=1
    B=A.copy();poly=np.array([[66,122],[90,113],[82,92],[112,93],[134,76],[150,89],[182,80],[176,99],[200,103],[186,114],[196,125],[178,130],[188,146],[160,142],[150,148],[128,166],[114,150],[84,156],[96,142],[70,128]]);
    q=np.zeros(A.shape[:2],np.uint8);cv2.fillPoly(q,[poly],1);q=cv2.erode(q,np.ones((3,3),np.uint8));wh=(a.min(2)>200);red=(a[...,0]>215)&(a[...,1]<80)&(a[...,2]<80)&w;red=cv2.dilate(red.astype(np.uint8),np.ones((9,9),np.uint8));q[:]=1
    A[(q>0)&(red>0)]=255
    # PROTECT 大字：用正上方那排背景往下補，保留小警察
    y0=397
    row=A[384:386].mean(0)
    boy=np.zeros(A.shape[:2],np.uint8);cv2.fillPoly(boy,[np.array([[216,442],[224,442],[232,466],[230,436],[250,428],[270,424],[290,428],[303,436],[303,446],[302,452],[300,470],[298,476],[300,500],[226,500],[228,484],[222,478]])],1)
    keep=A.copy();m=(a.min(2)>225).astype(np.uint8);m[:384]=0;m[:,:14]=0;m[:,497:]=0;m[501:]=0;m[boy>0]=0;m=cv2.dilate(m,np.ones((5,5),np.uint8));m[boy>0]=0;m[501:]=0;m[:,:14]=0;m[:,498:]=0;m[:384]=0
    m[(a.min(2)>225)&(np.arange(512)[:,None]>384)&(np.arange(512)[:,None]<486)&(boy==0)&(np.arange(512)>13)&(np.arange(512)<498)]=1
    F=A.copy()
    for x in range(512):
        col=m[:,x]
        if not col.any(): continue
        edge=cv2.dilate(boy,np.ones((9,9),np.uint8));ok=np.flatnonzero((col==0)&(edge[:,x]==0)&(boy[:,x]==0)&(np.arange(512)<497))
        for y in np.flatnonzero(col):
            dn=ok[ok>y]; up=ok[ok<y]; F[y,x]=A[up[-1],x] if edge[y:,x].any() or not len(dn) else A[dn[0],x]
    fb=cv2.medianBlur(F,5); F[m>0]=fb[m>0]; p.A[:]=F
    im=p.A.astype(np.float32);L=Image.new('L',(512*S,512*S),0)
    for s,x in(('保護',116),('市民',405)): g=glyph(s,70,'Black',1.3);L.paste(g,(int(x*S-g.size[0]/2),int(444*S-g.size[1]/2)))
    M=np.asarray(L.resize((512,512),Image.LANCZOS)).astype(np.float32)/255*(1-boy);p.A[:]=np.clip(im*(1-M[...,None])+255*M[...,None],0,255);p.t(256,389,'做好你的工作，',21,W,w='Bold')
    g=glyph('救命！',37,'Black',1.2).rotate(20,expand=True,resample=Image.BICUBIC);L=Image.new('L',(512*S,512*S),0);L.paste(g,(int(132*S-g.size[0]/2),int(117*S-g.size[1]/2)));M=np.asarray(L.resize((512,512),Image.LANCZOS)).astype(np.float32)/255
    O=cv2.dilate(M,np.ones((3,3)));im=p.A.astype(np.float32);im=im*(1-O[...,None])+30*O[...,None];im=im*(1-M[...,None])+np.array([245,50,50])*M[...,None];p.A[:]=np.clip(im,0,255);p.save(grain=0)
def interview():
    n='Posters_Station_Interview_B';im=Image.open(O+n+'.png').convert('RGB').rotate(-90,expand=True);im.save(O+'_iv.png');p=P('_iv',1.0);K=(20,14,10);W=(250,252,246)
    p.erase((22,8,306,44),None,th=1e9);m=(p.A.astype(int).max(2)<75);p.M[8:82,20:306]|=m[8:82,20:306].astype(np.uint8);p.t(166,28,'偵訊嫌犯',35,K,w='Black',xs=1.25);p.t(166,63,'注意事項',35,K,w='Black',xs=1.25)
    p.job((316,28,362,74),W,'要',42,x=339,ys=[50],k=.9,w='Black');p.job((386,26,484,74),W,'不要',42,x=436,ys=[50],k=.9,w='Black')
    p.job((146,94,272,146),W,['心理學是警察','最有用的','戰術工具之一。'],15,'r',x=270,ys=[104,122,140],k=.8);p.job((136,162,272,232),W,['謹慎引導，','就能讓嫌犯認罪，','而檢察官','要的就是這個。'],15,'r',x=270,ys=[172,190,208,226],k=.65)
    for y0,y1,l,yc in((94,132,['與對方建立','良好關係。'],117),(148,202,['分析言語和','非言語行為。'],176),(220,256,['保持專業','與客觀。'],235),(272,308,['讓嫌犯對你','感到安心。'],289),(326,396,['假裝對嫌犯的','偏見、信仰或','生活方式','感興趣。'],353),(412,466,['確保嫌犯的','權利受到','保障。'],440)): p.job((302,y0,384,y1),W,l,14,'l',x=304,ys=[yc+(i-(len(l)-1)/2)*17.5 for i in range(len(l))],k=.75)
    for y0,y1,l,yc in((100,174,['讓無辜的人','承認自己','沒犯的罪。'],131),(190,244,['因絕望或','情緒而行動。'],219),(262,316,['讓嫌犯封閉','自己或不再','開口。'],290),(332,388,['忘記記錄','嫌犯提供的','資訊。'],360),(404,460,['違反部門的','政策或程序。'],433)): p.job((404,y0,483,y1),W,l,14,'r',x=481,ys=[yc+(i-(len(l)-1)/2)*17.5 for i in range(len(l))],k=.75)
    # 中央直線補回
    p.save(grain=0,dil=4);Image.open(OUT+'_iv.png').rotate(90,expand=True).save(OUT+n+'.png');os.remove(OUT+'_iv.png')
def rehab():
    p=P('Station_Rehabsign_B',1.0);G=(64,116,52);p.A[26:230,24:488]=G;C=(255,150,0);p.t(256,86,'洛斯蘇諾斯監所',58,C,w='Bold');p.t(256,170,'更生輔導計畫',68,C,w='Bold');p.save(grain=0)
def serve():
    n='Posters_Station_ProudToServe_B';A=np.asarray(Image.open(O+n+'.png').convert('RGB')).copy();r=(436,14,494,306)
    g=A.astype(np.float32);R=g[r[1]:r[3],r[0]:r[2]];md=np.stack([cv2.medianBlur(A[...,c],31) for c in range(3)],2).astype(np.float32)[r[1]:r[3],r[0]:r[2]]
    m=np.zeros(A.shape[:2],np.uint8);m[r[1]:r[3],r[0]:r[2]]=(np.linalg.norm(R-md,axis=2)>26);m=cv2.dilate(m,np.ones((7,7),np.uint8));B=cv2.inpaint(A,m,7,cv2.INPAINT_TELEA);k=cv2.GaussianBlur(B,(0,0),2.5);a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None];im=B*(1-a)+k*a
    for i,c in enumerate('以服務為榮'):
        L=Image.new('L',(512*S,512*S),0);q=glyph(c,42,'Bold',1.3,True);L.paste(q,(int(463*S-q.size[0]/2),int((44+i*56)*S-q.size[1]/2)));M=np.asarray(L.resize((512,512),Image.LANCZOS)).astype(np.float32)/255
        sh=cv2.GaussianBlur(np.roll(M,(3,3),(0,1)),(0,0),1.6)*.85;im=im*(1-sh[...,None])+40*sh[...,None];im=im*(1-M[...,None])+252*M[...,None]
    Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(OUT+n+'.png')
def killing():
    n='Posters_Station_StopKillings_B';A=np.asarray(Image.open(O+n+'.png').convert('RGB')).copy();a=A.astype(np.float32);bg=np.array([102,146,196],np.float32);bg=np.median(a[240:400,340:500].reshape(-1,3),0)
    sm=cv2.GaussianBlur(a,(0,0),1.6);white=cv2.GaussianBlur(a,(0,0),.8).min(2)>205;blue=(np.linalg.norm(sm-bg,axis=2)<42)
    warm=(sm[...,0]-sm[...,2]>2)
    logo=np.zeros(white.shape,bool);logo[440:,404:]=1
    sol=(~white&~blue&~logo).astype(np.uint8);sol=cv2.morphologyEx(sol,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));k,l,st,_=cv2.connectedComponentsWithStats(sol);sol=(l==1+np.argmax(st[1:,4])).astype(np.uint8);sol=cv2.morphologyEx(sol,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    lin=(warm&(sol>0)).astype(np.uint8);lin=cv2.morphologyEx(cv2.morphologyEx(lin,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    Y=a.mean(2);I=(cv2.erode(lin,np.ones((3,3),np.uint8))>0);Q=(sol>0)&(cv2.dilate(lin,np.ones((5,5),np.uint8))==0)
    print('兵',sol.sum(),'字內',lin.sum(),np.percentile(Y[I],[5,50,95]),np.percentile(Y[Q],[5,50,95]),np.median(a[Q],0),np.median(a[I],0))
    xi=np.percentile(Y[I],[0,5,25,50,75,95,100]);yq=np.percentile(Y[Q],[0,5,25,50,75,95,100]);Y2=np.interp(Y,xi,yq);tint=np.median(a[Q],0)/np.median(Y[Q])
    wI=cv2.GaussianBlur(lin.astype(np.float32),(0,0),.7)[...,None];im=a*(1-wI)+(Y2[...,None]*tint)*wI
    tex_=a[240:400,340:500]-bg;T=np.tile(np.block([[[tex_],[tex_[:,::-1]]],[[tex_[::-1]],[tex_[::-1,::-1]]]]) if False else np.vstack([np.hstack([tex_,tex_[:,::-1]]),np.hstack([tex_[::-1],tex_[::-1,::-1]])]),(2,2,1))[:512,:512]
    wo=((sol==0)&~logo&((np.linalg.norm(a-bg,axis=2)>38))).astype(np.uint8);wo=cv2.dilate(wo,np.ones((5,5),np.uint8))*(1-sol);wo[logo]=0;ws=cv2.GaussianBlur(wo.astype(np.float32),(0,0),.6)[...,None];im=im*(1-ws)+(bg+T)*ws
    L=Image.new('L',(512*S,512*S),0)
    for s,x,y in(('停止',12,54),('殺戮。',12,158),('停止',12,342),('死亡。',12,446)): g=glyph(s,96,'Black',1.32);L.paste(g,(int(x*S),int(y*S-g.size[1]/2)))
    M=np.asarray(L.resize((512,512),Image.LANCZOS)).astype(np.float32)/255;ss=cv2.GaussianBlur(sol.astype(np.float32),(0,0),.6);al=(M*(.96*(1-ss)+.55*ss))[...,None];im=im*(1-al)+np.array([242,238,238])*al
    Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(OUT+n+'.png')
A2=[serve,killing,rooms2,rail,notabove,shot,stopsign,helpp,crisis,protect,interview,rehab]
if __name__=='__main__':
    for f in A2:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
