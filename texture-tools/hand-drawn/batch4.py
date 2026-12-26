# 第四批：DLC4 總部海報、國旗海報、白板、鑰匙登記表
import posters,numpy as np,cv2,sys
from posters import *
_of=posters.font;_H={}
def font(w,px,serif=False):
    if w=='Hand':
        if px not in _H:_H[px]=ImageFont.truetype('/home/claude/fonts/jh/JasonHandwriting1.ttf',px)
        return _H[px]
    return _of(w,px,serif)
posters.font=font
class Q:
    """座標用預覽圖的座標：原圖 = (x-ox)*f"""
    def __init__(s,n,ox,oy,f,xs=1.35): s.p=P(n,xs);s.o=(ox,oy);s.f=f;s.xs=xs;s.n=n
    def X(s,x): return (x-s.o[0])*s.f
    def Yy(s,y): return (y-s.o[1])*s.f
    def rc(s,r):
        h,w=s.p.A.shape[:2];return max(0,int(s.X(r[0]))),max(0,int(s.Yy(r[1]))),min(w,int(np.ceil(s.X(r[2])))),min(h,int(np.ceil(s.Yy(r[3]))))
    def fill(s,r,bg=None):
        x0,y0,x1,y1=s.rc(r);A=s.p.A;E=np.concatenate([A[y0,x0:x1],A[y1-1,x0:x1],A[y0:y1,x0],A[y0:y1,x1-1]]);b=np.median(E,0) if bg is None else np.array(bg)
        n=cv2.GaussianBlur(s.p.rng.normal(size=(y1-y0,x1-x0)),(0,0),.8)*2.5;A[y0:y1,x0:x1]=np.clip(b+n[...,None],0,255)
    def ink(s,r,col,k=1.0): s.p.erase(s.rc(r),col,k)
    def t(s,r,L,px,col,al='c',w='Bold',lh=1.3,y0=None,serif=False,xs=None,x=None):
        L=[L] if isinstance(L,(str,list)) and (isinstance(L,str) or (L and isinstance(L[0],tuple))) else L
        xs=xs or s.xs;x0,y0_,x1,y1=r;c=(y0_+y1)/2;P_=px*s.f
        mx=max(sum(width(a,P_,w,xs,serif) for a,_ in ([(l,0)] if isinstance(l,str) else l)) for l in L);room=(x1-x0)*s.f+3
        if mx>room: xs*=room/mx
        if xs<s.xs*.72: print(s.n,'太擠',L[0],round(xs,2))
        for i,l in enumerate(L):
            y=(y0+i*px*lh) if y0 else c+(i-(len(L)-1)/2)*px*lh
            xx=x if x is not None else {'c':(x0+x1)/2,'l':x0,'r':x1}[al];s.p.t(s.X(xx),s.Yy(y),l,P_,col,al,w,xs,serif)
    def r(s,rect,L,px,col,al='c',bg=None,**k): s.fill(rect,bg);s.t(rect,L,px,col,al,**k)
    def i(s,rect,ic,L,px,col=None,al='c',k=1.0,**kw): s.ink(rect,ic,k);s.t(rect,L,px,col or ic,al,**kw)
    def save(s,**k): s.p.save(**{'grain':0,**k})
F5=512/960;F1=1024/960
def d2():
    q=Q('T_DLC4_StationPosteR_02_B',2,2,F5);W=(246,240,242);K=(28,26,28)
    q.i((76,54,838,180),W,['危險化學物質','安全指南'],54,al='l',w='Black',lh=1.2,k=.75)
    q.r((74,238,422,370),['可疑炸彈威脅的處理程序同樣適用：','接近可疑裝置和包裹時務必小心，','處理前先穿戴合格的','核生化防護裝備。'],21,K,'l')
    q.r((58,416,646,532),['你必須了解神經毒劑中毒時，自己可能出現的症狀。','你會配發一支自動注射器，用來對抗神經毒劑的作用。','如果中毒症狀是由其他化學毒劑造成，使用這項裝置','可能會讓情況更糟。'],19.5,K,'l',lh=1.36)
    q.r((58,538,648,660),['神經毒劑能以液體、氣溶膠或蒸氣散布，有持久性與','非持久性之分。你無法靠嗅覺、味覺或視覺察覺。','如果在沒有防護時遭到攻擊，第一個徵兆可能就是','出現中毒症狀。'],19.5,K,'l',lh=1.36)
    q.r((62,684,412,708),'請留意以下症狀：',22,(214,30,60),'l',w='Black')
    for x0,x1,xa,T in((92,268,302,['早期症狀','流鼻水、唾液增多','胸悶','瞳孔縮小或視線模糊','呼吸困難']),(374,585,618,['後期症狀','頭痛','流口水','頭暈、全身無力','大量出汗']),(690,856,885,['危險症狀','噁心、嘔吐','大小便失禁','肌肉抽搐、痙攣','停止呼吸'])):
        q.fill((x0,734,x1,775));q.fill((x0,765,xa,910));q.t((x0+4,734,xa-2,905),T,20,K,'l',lh=1.5,y0=752)
    q.save()
def d3():
    q=Q('T_DLC4_StationPosteR_03_B',966,2,F1);W=(238,240,246);N=(20,24,66)
    q.r((990,72,1378,250),['惠特菲爾德的','更安全城市','計畫'],52,W,'l',w='Black',lh=1.16)
    q.r((990,440,1444,508),['關於「更安全城市計畫」','（2025–2028）'],27,N,'l',w='Black',lh=1.24)
    q.r((990,518,1446,796),['惠特菲爾德州長推動更安全城市計畫，以應對','洛斯蘇諾斯與舊金山日益嚴重的犯罪。計畫擴大執法','權力與監控範圍，包括臉部辨識，以及無搜索票','調閱影像。','','計畫引進預測性警務與攔截搜身措施，讓警員更能','依演算法預測採取行動；同時擴大用武保障，','強化有限豁免權，並放寬致命武力限制。','','計畫也增加警察經費、更新裝備、增聘警力，並提供','軍規裝備。另與C.O.A.S.T.組成聯合特遣隊，','管轄範圍涵蓋城市與海域。'],16.5,N,'l',w='Bold',lh=1.38)
    q.r((1478,440,1900,508),['對更安全城市計畫','說出你的看法'],27,N,'l',w='Black',lh=1.24)
    q.r((1478,518,1900,738),['惠特菲爾德州長想親自聽聽你對更安全城市計畫','（2025–2028）的看法。你的意見很重要，請告訴','我們，計畫如何影響洛斯蘇諾斯與舊金山的生活。','','問卷只有幾個關於安全、警務與社區信任的簡單','問題。沒有對錯，只要說出真實想法。','','花一分鐘加入討論：www.safercitiespoll.com.gov','讓你的聲音影響城市的未來。'],16.5,N,'l',w='Bold',lh=1.38)
    q.r((980,868,1912,906),'歡迎分享意見：WWW.SAFERCITIESPOLL.COM.GOV',33,W,w='Black',xs=1.1);q.save()
def d4():
    q=Q('T_DLC4_StationPosteR_04_B',2,2,F5);W=(226,228,230)
    q.i((40,40,924,90),W,'面對精神疾患嫌犯的降溫處置',42,w='Black',k=.75);
    B=[((66,130,446,162),'1. 保持冷靜與專業',(56,176,456,288),['－說話放慢、清楚、尊重。','','－壓低音量，','不要帶有威脅。']),((520,130,900,162),'2. 給予空間與時間',(510,176,910,288),['－保持安全距離。','','－不要急，','慢下來才能救命。']),((66,336,446,368),'3. 溝通簡單明瞭',(56,382,456,470),['－使用簡短清楚的指示。','','－避免術語或連續追問。']),((520,336,900,368),'4. 傾聽並展現尊重',(510,382,910,470),['－讓對方說話，不要打斷。','','－認同對方感受，建立信任。']),((66,516,446,548),'5. 避免帶來威脅感',(56,562,456,684),['－除非絕對必要，','否則放低武器。','','－避免突然或具攻擊性的動作。']),((520,516,900,548),'6. 提供選擇',(510,562,910,684),['－盡可能提供安全的選項。','','－鼓勵合作，','不要用武力逼人服從。']),((66,724,446,756),'7. 請求支援',(56,768,456,900),['－情況允許時，請危機處理','小組（CIT）或心理健康專業人員協助。','','－與隊友合作，降溫靠團隊。']),((520,724,900,756),'8. 保全生命優先',(510,768,910,900),['－只使用確保安全所需的武力。','','－有人受傷時，立即提供醫療協助。'])]
    for h,a,b,T in B: q.r(h,a,25,W,w='Black',bg=None);q.r(b,T,20,W,lh=1.24)
    q.save()
def stroke(q,items,col,oc,ow):
    im=q.p.A.astype(np.float32);h,w=im.shape[:2];L=Image.new('L',(w*S,h*S),0)
    for s,x,y,px,xs in items:
        g=glyph(s,px*q.f,'Black',xs);L.paste(255,(int(q.X(x)*S-g.size[0]/2),int(q.Yy(y)*S-g.size[1]/2)),g)
    A=np.asarray(L);k=int(ow*q.f*S)*2+1;O_=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    for M,c in((O_,oc),(A,col)):
        m=cv2.resize(M,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255;im=im*(1-m)+np.array(c,np.float32)*m
    q.p.A[:]=np.clip(im,0,255)
def d5():
    q=Q('T_DLC4_StationPosteR_05_B',966,2,F5);W=(236,238,240);N=(60,70,94)
    q.fill((1066,140,1822,306));q.r((1040,340,1852,570),['7月3日至5日','上午11點至晚上9點'],74,W,w='Black',lh=1.4,xs=1.15)
    # 下方標語：原本的外框底色塊改成整塊深色底
    x0,y0,x1,y1=q.rc((1030,742,1862,872));q.p.A[y0:y1,x0:x1]=N;q.r((1040,882,1852,928),'捐款請至 SAVETHEPIERLS.COM.GOV',29,W,w='Black',xs=1.15)
    stroke(q,[('保護、服務、',1444,182,58,1.35),('守護碼頭',1444,254,72,1.35)],W,N,11);q.t((1040,742,1852,872),['加入我們，','一起清掃碼頭'],52,W,w='Black',lh=1.12);q.save()
def d6():
    q=Q('T_DLC4_StationPosteR_06_B',2,2,F5);G=(222,200,146)
    q.ink((138,396,836,540),G,1.0);q.ink((30,556,930,644),G,1.0);q.ink((408,834,552,860),G,1.0)
    q.t((100,400,870,530),['向和平的守護者','致上感謝'],52,G,serif=True,lh=1.32);q.t((60,560,900,640),'謝謝你們，LSPD',70,G,serif=True);q.t((380,836,580,858),'贊助單位',19,G,serif=True);q.save(dil=5)
def d9():
    q=Q('T_DLC4_StationPosteR_09_B',966,2,F5);W=(240,238,238);K=(44,44,48);B=(50,66,188);R=(200,70,52)
    q.r((1016,54,1660,100),'退伍軍人照護改革：',42,W,'l',w='Black');q.r((1016,100,1486,140),'惠特菲爾德的計畫',38,W,'l',w='Black');q.r((1016,150,1246,180),'重點說明',28,W,'l',w='Black')
    q.r((1010,232,1880,328),['加州新任州長安德魯·惠特菲爾德正帶頭改善退伍軍人照護的缺失。','經歷多年預算刪減與民怨升高後，他把恢復退伍軍人服務列為首要任務。','本文件說明州政府如何重建信任，為退伍軍人帶來實際成果。'],22,K,'l',lh=1.4)
    q.r((1024,360,1420,388),'修補傷害',27,B,'l',w='Black');q.r((1024,398,1424,438),['惠特菲爾德的改革，直接處理退伍軍人','預算遭刪28%所造成的傷害：'],17.5,K,'l',lh=1.2)
    for y,L in((468,['－恢復經費：刪減幅度已縮小到19%，','　目標是2028年降到10%。']),(517,['－退伍軍人改革法案（2025）：','　翻新退伍軍人事務部運作的重大法案。']),(566,['－AI審理申請：服務更快，','　積壓案件已減半。']),(615,['－擴大心理健康照護：','　退伍軍人自殺率下降10%。']),(664,['－退伍軍人關懷小組（VOTF）：','　支援偏鄉與資源不足的社區。'])): q.r((1024,y-19,1424,y+20),L,16.5,K,'l',lh=1.12)
    q.r((1024,698,1420,728),'初步成果',27,B,'l',w='Black');q.r((1024,738,1424,776),'這些改變已經看到成效：',18,K,'l')
    q.r((1024,790,1424,812),'－積壓申請降到5萬件以下。',18,K,'l');q.r((1024,831,1424,853),'－退伍軍人滿意度提高到85%。',18,K,'l');q.r((1024,866,1424,904),['－退伍軍人發動的攻擊已經停止，','　信任逐漸恢復。'],17,K,'l',lh=1.12)
    q.r((1488,360,1862,388),'繼續前進',27,B,'l',w='Black');q.r((1488,398,1862,454),['惠特菲爾德州長深知奮戰','還沒結束。州政府承諾：'],18,K,'l',lh=1.3)
    for y0,h,y1,y2,L in((468,'－縮小偏鄉照護落差',496,580,['擴大行動診所與遠距醫療，','讓偏遠地區的退伍軍人','享有與城市相同的照護。']),(602,'－加強隱私保護',656,740,['確保新的AI與數位工具','保護退伍軍人個資，同時','加快申請與福利審核。']),(760,'－不遺漏任何一位退伍軍人',814,900,['持續推動關懷計畫、同儕','支持網絡與究責措施，讓每位','退伍軍人都得到應有的照護。'])):
        q.r((1488,y0,1862,y1-2),h,21,R,'l',w='Black');q.r((1488,y1-3,1862,y2),L,18,K,'l',lh=1.32,)
    q.save()
def d1():
    q=Q('T_DLC4_StationPosteR_01_B',2,2,F1);W=(255,255,255);q.i((54,796,630,908),W,['LSPD，','我們挺你。'],52,al='l',w='Black',k=.9,lh=1.15);q.save()
def d7():
    q=Q('T_DLC4_StationPosteR_07_B',966,2,F1);W=(238,236,234)
    q.ink((1008,52,1736,160),W,.75);q.ink((1240,690,1866,800),W,.75);q.t((1016,56,1730,156),['當世界','逐漸崩塌'],52,W,'l',serif=True,lh=1.14);q.t((1250,696,1858,796),['我們會是','你的後盾'],52,W,'r',serif=True,lh=1.14);q.save()
def d8():
    q=Q('T_DLC4_StationPosteR_08_B',2,2,F1);N=(22,58,108);W=(228,234,242)
    q.ink((100,10,840,128),N,.75);q.t((100,10,840,128),['不同於','其他新聞媒體'],54,N,w='Black',lh=1.1)
    # 下方：深色人物上的白框藍字，連框一起遮掉
    x0,y0,x1,y1=q.rc((96,724,842,862));A=q.p.A;R=A[y0:y1,x0:x1].astype(int);m=np.zeros(A.shape[:2],np.uint8);wh=(R.min(2)>150).astype(np.uint8);wh=cv2.morphologyEx(wh,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8));m[y0:y1,x0:x1]=wh;m=cv2.dilate(m,np.ones((9,9),np.uint8))
    B=cv2.inpaint(cv2.resize(A,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),cv2.resize(m,None,fx=.25,fy=.25,interpolation=cv2.INTER_NEAREST),3,cv2.INPAINT_TELEA);B=cv2.GaussianBlur(cv2.resize(B,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_CUBIC),(0,0),3);a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None];A[:]=np.clip(A*(1-a)+B*a,0,255)
    stroke(q,[('我們',470,764,58,1.35),('尊重警徽',470,826,66,1.35)],N,W,7);q.save()
def flag():
    n='Posters_Station_ProudToServe_B';A=np.asarray(Image.open(O+n+'.png').convert('RGB')).copy();r=(436,14,496,306);g=A.astype(np.float32)
    md=np.stack([cv2.medianBlur(A[...,c],31) for c in range(3)],2).astype(np.float32);m=np.zeros(A.shape[:2],np.uint8);s=(slice(r[1],r[3]),slice(r[0],r[2]));m[s]=(np.linalg.norm(g[s]-md[s],axis=2)>26);m=cv2.dilate(m,np.ones((7,7),np.uint8))
    B=cv2.inpaint(A,m,7,cv2.INPAINT_TELEA);k=cv2.GaussianBlur(B,(0,0),2.5);a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None];im=np.ascontiguousarray(np.rot90(B*(1-a)+k*a,-1)).astype(np.float32)
    # 遊戲裡是橫掛：貼圖順時針轉 90 度才是正的
    L=Image.new('L',(512*S,512*S),0);q=glyph('以服務為榮',52,'Bold',.8,True);L.paste(q,(int(352*S-q.size[0]/2),int(464*S-q.size[1]/2)));M=np.asarray(L.resize((512,512),Image.LANCZOS)).astype(np.float32)/255
    sh=cv2.GaussianBlur(np.roll(M,(3,2),(0,1)),(0,0),1.6)*.85;im=im*(1-sh[...,None])+40*sh[...,None];im=im*(1-M[...,None])+252*M[...,None]
    Image.fromarray(np.clip(np.rot90(im,1),0,255).astype(np.uint8)).save(OUT+n+'.png')
K=(22,22,24)
def note(q,ox):
    q.r((226+ox,722,296+ox,768),['週二打給','詹姆斯'],17,(50,70,90),w='Hand',xs=1.0,bg=(228,212,62))
def wb():
    q=Q('T_Station_Whiteboard_other_d',2,2,F1,1.0);G=(38,140,120);R=(150,34,40);b=(205,205,206)
    q.fill((46,44,154,90),b);q.t((48,44,154,92),['WiFi密碼','TOC2 N3Tm'],19,R,'l',w='Hand',lh=1.1)
    for r in((140,100,330,172),(170,164,815,232),(140,240,470,282),(180,284,600,318),(136,336,372,374),(166,376,750,452)): q.fill(r,b)
    T=[('應變計畫：',150,120,28,G),('發生槍擊：',184,155,26,G),('退到裝甲車旁，再移往掩體，並通報指揮部。',190,197,29,K),('行動曝光／破門失敗：',146,262,28,G),('改用其他突入點／破門方式',190,301,29,K),('警員受傷倒地：',144,353,28,G),('移往裝甲車，通報醫護指揮。',178,398,29,K),('優先送往麥基斯波特醫院。',178,434,29,K)]
    for s,x,y,px,c in T:
        q.t((x,y-20,850,y+20),s,px,c,'l',w='Hand')
        if c==G: w=width(s,px*q.f,'Hand',1.0);cv2.line(q.p.A,(int(q.X(x-3)),int(q.Yy(y+17))),(int(q.X(x)+w),int(q.Yy(y+15))),G,2,cv2.LINE_AA)
    note(q,0);q.save()
def hand():
    q=Q('T_Station_Whiteboard_TheHand',966,2,F1,1.0);R=(120,44,50);b=(205,205,206)
    q.fill((1100,52,1712,112),b);s='「隻手」在美國境內的成員';q.t((1100,56,1712,96),s,44,R,w='Hand');cv2.line(q.p.A,(int(q.X(1140)),int(q.Yy(107))),(int(q.X(1672)),int(q.Yy(101))),R,3,cv2.LINE_AA)
    q.fill((1286,122,1420,149),b);q.t((1286,122,1412,149),'卡達瑪',28,R,w='Hand');q.r((1422,156,1642,224),['－2015年入境','－在LS City披薩店工作','－住址不明'],21,R,'l',bg=b,w='Hand',lh=1.12)
    for r,l in(((1062,304,1168,362),['安瓦爾','法德利']),((1206,304,1324,362),['穆赫辛','瓦爾基']),((1346,302,1440,361),['艾哈邁德','塞迪克']),((1462,300,1562,360),['法赫德','蘇海爾']),((1604,294,1762,360),['哈立德','薩拉達尼'])): q.r(r,l,26,R,bg=b,w='Hand',lh=1.08)
    note(q,964);q.save()
def keys():
    q=Q('T_board_and_keys_BC',2,2,F1,1.0);R=(196,30,34);b=None
    for r,s,px,c in(((88,239,131,254),'警員',17,K),((140,239,288,254),'地點',18,K),((300,239,452,254),'備註',18,K),((462,239,494,254),'停用',15,K)): q.r(r,s,px,c,w='Hand')
    for r,s in(((298,302,452,318),'修理煞車'),((140,322,288,339),'紀念公園'),((140,409,288,425),'總部前門'),((298,431,452,450),'加油'),((298,517,452,534),'維修中'),((140,581,288,598),'巡邏'),((296,603,452,620),'加油'),((140,625,288,641),'馬卡德岔路口'),((90,668,131,685),'醫師')): q.r(r,s,18,R,'l',w='Hand',x=r[0]+6)
    q.fill((118,820,440,853));q.t((118,820,440,846),'用完別忘了把鑰匙放回來',26,R,w='Hand');cv2.line(q.p.A,(int(q.X(222)),int(q.Yy(850))),(int(q.X(416)),int(q.Yy(848))),R,2,cv2.LINE_AA);q.save()
def notes2():
    import posters as z
    s=open('posters.py',encoding='utf-8').read();
A=[d1,d2,d3,d4,d5,d6,d7,d8,d9,flag,wb,hand,keys]
if __name__=='__main__':
    for f in A:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
