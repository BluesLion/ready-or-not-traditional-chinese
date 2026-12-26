import numpy as np,cv2,os,sys
from PIL import Image,ImageDraw,ImageFont
import draw
O='o/';OUT='out/';os.makedirs(OUT,exist_ok=True)
S=3;_F={}
def font(w,px,serif=False):
    k=(w,px,serif)
    if k not in _F:
        p='/usr/share/fonts/opentype/noto/Noto%sCJK-%s.ttc'%('Serif' if serif else 'Sans',w)
        for i in range(10):
            f=ImageFont.truetype(p,px,index=i)
            if f.getname()[0].endswith('CJK TC') : _F[k]=f;break
    return _F[k]
def width(s,px,w,xs,serif=False): return font(w,int(px*S),serif).getlength(s)*xs/S
def glyph(s,px,w,xs,serif=False):
    f=font(w,int(px*S),serif);W=int(f.getlength(s))+12;T=Image.new('L',(W,int(px*S*1.7)),0)
    b=f.getbbox('國',anchor='ls');y=T.size[1]/2-(b[1]+b[3])/2
    ImageDraw.Draw(T).text((6,y),s,font=f,fill=255,anchor='ls'); return T.resize((max(1,int(W*xs)),T.size[1]),Image.LANCZOS)
class P:
    def __init__(s,n,xs=1.4,seed=1): s.n=n;s.im=Image.open(O+n+'.png').convert('RGB');s.A=np.asarray(s.im).copy();s.M=np.zeros(s.A.shape[:2],np.uint8);s.T=[];s.xs=xs;s.rng=np.random.default_rng(seed)
    def erase(s,r,col=None,k=1.0,th=None):
        x0,y0,x1,y1=r;R=s.A[y0:y1,x0:x1].astype(np.float32);bg=np.median(R.reshape(-1,3),0)
        db=np.linalg.norm(R-bg,axis=2)
        if col is None: m=db>(th or 60)
        else: m=np.linalg.norm(R-np.array(col,np.float32),axis=2)<db*k
        s.M[y0:y1,x0:x1]|=m.astype(np.uint8)
    def t(s,x,y,seg,px,col,al='c',w='Bold',xs=None,serif=False):
        """seg 可為字串或 [(字串,顏色)...]"""
        xs=xs or s.xs
        if isinstance(seg,str): seg=[(seg,col)]
        tot=sum(width(a,px,w,xs,serif) for a,_ in seg); cx=x-tot/2 if al=='c' else x-tot if al=='r' else x
        if cx<4 or cx+tot>s.A.shape[1]-4: print(s.n,'超出',seg,cx,cx+tot)
        for a,c in seg: s.T.append((cx,y,a,px,c,w,xs,serif)); cx+=width(a,px,w,xs,serif)
    def job(s,r,col,lines,px,al='c',x=None,ys=None,w='Bold',k=1.0,**kw):
        s.erase(r,col,k); lines=[lines] if isinstance(lines,str) else lines
        x=x if x is not None else {'c':(r[0]+r[2])/2,'l':r[0]+4,'r':r[2]-4}[al]
        if ys is None:
            c=(r[1]+r[3])/2;lh=px*1.3; ys=[c+(i-(len(lines)-1)/2)*lh for i in range(len(lines))]
        for l,y in zip(lines,ys): s.t(x,y,l,px,col,al,w,**kw)
    def save(s,grain=.10,dil=5):
        M=cv2.dilate(s.M*255,np.ones((dil,dil),np.uint8)); B=cv2.inpaint(s.A,M,4,cv2.INPAINT_TELEA).astype(np.float32)
        n=cv2.GaussianBlur(s.rng.normal(size=M.shape).astype(np.float32),(0,0),.8);n/=n.std();B+=(n*3.2*(M>0))[...,None]
        g=cv2.GaussianBlur(s.rng.normal(size=M.shape).astype(np.float32),(0,0),1.1);g/=g.std();G=np.clip(.97-np.clip(g-1.2,0,2)*grain,0,1)
        h,wd=M.shape
        for cx,y,a,px,c,w,xs,sf in s.T:
            L=Image.new('L',(wd*S,h*S),0);g1=glyph(a,px,w,xs,sf);L.paste(g1,(int(cx*S-6*xs),int(y*S-g1.size[1]/2)));m=np.asarray(L.resize((wd,h),Image.LANCZOS)).astype(np.float32)/255*G
            B=B*(1-m[...,None])+np.array(c,np.float32)*m[...,None]
        Image.fromarray(np.clip(B,0,255).astype(np.uint8)).save(OUT+s.n+'.png')
def door():
    p=P('T_Training_DoorCommands_Poster');D=(50,22,18);C=(247,240,214)
    p.job((60,50,965,112),C,'開門指令',62,w='Black')
    for r,a,x,y in(((340,142,690,180),'探查',516,161),((365,364,685,398),'門邊列隊',525,381),((420,586,636,620),'突入',528,603),((174,814,438,848),'破門',306,831),((690,814,854,848),'其他',772,831)): p.job(r,D,a,37,x=x,ys=[y],w='Black')
    for r,a,x,y in(((220,185,790,204),'命令小隊評估環境中的潛在威脅。',505,195),((212,404,835,422),'指示小隊在門外列隊，準備精準突入。',523,413),((330,627,714,645),'命令小隊精準開門突入。',522,636),((124,857,482,874),'指示小隊強行破門。',303,866)): p.job(r,D,a,18,x=x,ys=[y],w='Regular',k=1.5)
    for r,a,x,y in(((168,218,262,244),'動態探查',215,231),((478,220,536,246),'切角',507,232),((762,218,838,242),'靜態探查',800,230),((178,448,252,470),'左側',215,459),((466,448,552,470),'兩側',509,459),((750,448,850,470),'右側',800,459),((136,722,290,744),'投擲彈',213,733),((420,722,590,744),'發射器',505,733),((742,722,864,744),'領隊',803,733)): p.job(r,D,a,23,x=x,ys=[y],k=1.2)
    for r,a,x,y in(((90,890,208,908),'霰彈槍',149,898),((230,890,288,908),'踹門',259,898),((406,890,468,908),'破門錘',437,898),((624,882,784,902),'鏡槍',704,891),((818,882,912,902),'門楔',865,891)): p.job(r,D,a,19,x=x,ys=[y],k=1.2)
    p.save()
def traps():
    p=P('T_Training_Traps_Poster');W=(250,250,250);p.job((84,40,626,208),W,['如何處理','有陷阱的門'],66,'l',ys=[82,162],w='Black')
    for r,l,x in(((80,462,486,516),['用鏡槍或窺視門縫，','檢查有沒有陷阱。'],283),((556,462,876,516),['把門打開一條縫，','找出引線。'],716),((112,756,454,810),['用多功能工具','剪斷引線。'],283),((536,756,896,810),['爆裂物現在','已經解除。'],715)): p.job(r,W,l,24,x=x)
    p.job((262,876,764,956),W,['多功能工具也能','解除土製炸彈。'],36,x=520,ys=[894,942]); p.save()
def noise():
    p=P('T_Training_Noise_Poster');K=(12,12,12);p.job((56,30,636,130),K,['破門方式','噪音等級'],48,'l',x=62,ys=[53,108],w='Black')
    H=[((54,160,78,234),(62,68,190),'安靜',[180,206]),((54,302,78,376),(28,150,90),'吵雜',[322,348]),((54,444,78,502),(140,150,20),'大聲',[462,488]),((54,584,78,698),(160,92,24),'很大聲',[612,640,668]),((54,724,78,852),(160,20,22),'震耳欲聾',[742,772,802,832])]
    for r,c,s,ys in H:
        p.erase(r,None,th=40)
        for ch,y in zip(s,ys): p.t(66,y,ch,19,c,'c','Black',xs=1.1)
    for r,c,s,y in(((306,170,546,206),(62,68,190),'撬鎖',186),((306,318,456,354),(28,150,90),'踹門',336),((306,454,602,488),(140,150,20),'破門錘',470),((306,594,486,630),(160,92,24),'霰彈槍',611),((306,730,516,764),(160,20,22),'C2炸藥',746)): p.erase(r,None,th=70);p.t(310,y,s,32,c,'l','Black')
    for r,s,y in(((306,212,668,264),'最安靜的開門方式。',234),((306,366,714,390),'會驚動附近的嫌犯。',377),((306,500,644,552),'比踹門再大聲一點。',522),((306,638,690,690),'聲音等同開槍。',662),((306,774,658,826),'隔著牆也能感受到震波。',798)): p.job(r,K,s,25,'l',x=310,ys=[y])
    L=(228,222,232)
    for r,s,ys in(((790,262,920,318),['腳步聲'],[290]),((776,402,938,428),['喊叫'],[414]),((782,510,930,594),['非致命','武器射擊'],[535,568]),((804,684,914,738),['步槍射擊'],[711])): p.job(r,L,s,26,x=856,ys=ys)
    p.job((272,882,856,970),L,['巨大聲響會提高嫌犯的壓力，','讓他們更容易失控。'],30,'l',x=278,ys=[906,946]); p.save()
def tools():
    p=P('T_Training_Tools_Poster');C=(247,234,204);R=(250,120,105);B=(222,216,198);p.job((126,42,888,98),C,'大型戰術裝備',54,w='Black')
    for r,s,y in(((62,165,440,196),'破門錘',180),((62,312,362,342),'鏡槍',326),((62,504,464,534),'戰術盾牌',518),((62,672,456,702),'M320發射器',686),((62,848,496,878),'破門霰彈槍',862)): p.job(r,R,s,31,'l',x=65,ys=[y],w='Black')
    for r,l,ys in(((60,198,548,248),['用來快速、有效地破門。'],[222]),((60,344,520,420),['可以查看門縫下方和轉角。'],[372]),((60,536,628,584),['抵擋正面火力，','只能搭配隨身武器使用。'],[549,580]),((60,704,610,776),['非致命發射器，可發射','閃光、催淚瓦斯和刺痛彈。'],[722,754]),((60,880,508,982),['使用易碎彈頭快速破開門鎖。','不適合用於戰鬥。'],[902,936])): p.job(r,B,l,24,'l',x=65,ys=ys)
    p.save()
def threat():
    p=P('T_TrainingPoster_game_02');C=(250,248,226);R=(236,72,92);G=(104,240,104)
    p.erase((126,34,920,116),C);p.t(520,55,'威脅評估',46,C,w='Black');p.t(520,99,'是否有理由使用致命武力？',33,C,w='Black')
    for r,c,s,x,y in(((194,136,296,174),R,'不行！',245,153),((460,136,564,172),R,'不行！',512,153),((714,134,846,170),G,'可以！',780,152),((362,636,496,674),G,'可以！',428,655)): p.job(r,c,s,34,x=x,ys=[y],w='Black')
    for r,l,x,ys in(((140,508,358,564),['嫌犯沒有武器，','而且配合。'],249,[522,550]),((404,510,658,574),['嫌犯沒有舉槍瞄準，','仍可能配合。'],531,[524,552]),((690,508,908,564),['嫌犯正在瞄準，','拒不配合。'],799,[522,550]),((158,920,460,978),['嫌犯企圖','傷害他人。'],309,[934,964])): p.job(r,C,l,22,x=x,ys=ys)
    p.job((614,620,924,718),C,['動用致命武力前，','情況允許的話：'],29,x=768,ys=[648,692],w='Black')
    p.job((630,728,936,778),C,'先要求嫌犯配合',26,'l',x=634,ys=[752]);p.job((630,800,944,850),C,'確認看得到雙手',26,'l',x=634,ys=[826]);p.job((630,880,910,944),C,['有非致命武器','就優先使用'],26,'l',x=634,ys=[898,932]); p.save()
def lesslethal():
    p=P('T_TrainingPoster_game_05');W=(245,245,245);Y=(100,195,225);p.job((150,50,880,216),(250,152,28),'非致命彈藥',92,w='Black',k=1.1)
    for r,s,x,y,al in(((342,300,538,321),'閃光彈',346,311,'l'),((386,568,652,589),'催淚瓦斯彈',649,578,'r'),((454,800,788,821),'刺痛彈',457,810,'l')): p.job(r,W,s,23,al,x=x,ys=[y],w='Black',k=1.2)
    for r,l,x,ys,al in(((342,324,890,370),['引爆時發出巨響與強烈閃光，','用來分散注意力。'],346,[338,364],'l'),((342,392,898,437),['在突入或破門前使用，','可短暫震懾附近的嫌犯。'],346,[402,428],'l'),((68,592,652,637),['釋放化學物質，','刺激呼吸系統。'],649,[604,630],'r'),((86,660,652,705),['在密閉空間使用，','可以把嫌犯逼出來。'],649,[670,696],'r'),((454,824,930,869),['鎮暴裝置，會射出數十顆','.30口徑橡膠球。'],457,[837,863],'l'),((454,892,896,960),['用於控制人群，可短暫震懾','爆炸範圍內的嫌犯。'],457,[906,932],'l')): p.job(r,Y,l,20,al,x=x,ys=ys,k=1.2)
    # 連同文字陰影一起清掉，再補木紋
    m=p.M*255; sh=np.zeros_like(m)
    for dx,dy in((0,0),(6,6),(12,12)): sh|=cv2.dilate(np.roll(np.roll(m,dy,0),dx,1),np.ones((11,11),np.uint8))
    Z=np.zeros_like(m); Z[40:232,130:900]=1; Z[560:716,60:672]=1; Z[796:840,450:800]=1; sh=sh*Z
    obj=np.zeros_like(m); obj[236:,60:330]=1; obj[560:716,60:330]=0; sh[obj>0]=0; sh[560:716,656:]=0
    lo=cv2.inpaint(cv2.GaussianBlur(p.A,(0,0),2),sh,9,cv2.INPAINT_TELEA); lo=cv2.GaussianBlur(lo,(0,0),5).astype(np.float32)
    d=p.A[216:298,330:880].astype(np.float32); d=d-cv2.GaussianBlur(d,(0,0),5); d=np.vstack([d,d[::-1]]*7)[:1024]; d=np.hstack([d,d[:,::-1]])[:,:1024]
    a=cv2.GaussianBlur((sh>0).astype(np.float32),(0,0),2)[...,None]; p.A=np.clip(p.A*(1-a)+(lo+d*.9)*a,0,255).astype(np.uint8); p.M[sh>0]=0
    p.save()
def armor():
    p=P('T_Training_Armor_Poster');L=(202,206,216);R=(202,42,56);p.job((118,34,908,152),L,'你的防護夠嗎？',72,w='Black')
    p.job((48,170,306,242),R,'防彈背心',38,ys=[206],w='Black');p.job((664,170,960,242),R,'裝甲材質',38,ys=[206],w='Black');p.job((382,586,662,660),R,'裝甲覆蓋範圍',36,ys=[623],w='Black')
    for r,s,x,y in(((48,290,262,309),'輕型背心',52,299),((44,440,268,459),'重型背心',48,449),((718,268,836,287),'凱夫拉',722,277),((718,364,852,383),'陶瓷',722,373),((718,462,810,481),'鋼板',722,471)): p.job(r,L,s,22,'l',x=x,ys=[y],w='Black',k=1.2)
    for r,l,x,ys,px in(((48,309,314,369),['防護力中等，裝備空間較多，','對機動性影響較小。'],52,[322,343],15.5),((44,459,308,519),['防護力最高，但會拖慢移動，','裝備空間也較少。'],48,[472,493],15.5),((718,287,990,347),['輕巧有彈性，能有效抵擋','利器和多數手槍彈。'],722,[300,321],15.5),((718,383,984,443),['重量和防護力中等，破裂前可','吸收衝擊，之後就幾乎無效。'],722,[396,417],14.5),((718,481,998,555),['防護力最佳，但笨重。','會隨時間劣化，還可能','產生飛濺碎片。'],722,[494,515,536],15.5)): p.job(r,L,l,px,'l',x=x,ys=ys,k=1.3,w='Bold')
    p.job((110,692,268,758),L,'僅正面',32,x=189,w='Black');p.job((366,692,604,758),L,'正面與背面',31,x=485,w='Black');p.job((656,692,952,758),L,['正面、背面','與側面'],29,x=804,ys=[707,743],w='Black')
    for x0,x1,x,d in((60,193,190,0),(356,490,487,0),(674,806,803,2)):
        p.job((x0,953+d,x1,970+d),L,'防護：',17,'r',x=x,ys=[962+d],k=1.3);p.job((x0,970+d,x1,987+d),L,'機動：',17,'r',x=x,ys=[979+d],k=1.3)
    p.save()
def slow():
    p=P('T_Training_LowReady_Poster');K=(26,22,22);R=(195,28,34);Gn=(44,186,44);Y=(188,168,40)
    p.erase((74,40,968,176),None,th=62);p.t(520,68,[('慢',R),('就是穩，',K)],70,K,w='Black');p.t(520,148,[('穩就是',K),('快',Gn)],70,K,w='Black')
    for r,c,s,y in(((530,250,976,284),R,'慢走',267),((708,506,978,542),Y,'步行',524),((484,764,984,802),Gn,'高／低預備姿勢',782)): p.job(r,c,s,36,'r',x=974,ys=[y],w='Black',k=1.1)
    for r,s,y in(((610,314,978,364),'完全掌控武器，瞄準穩定',338),((658,392,978,414),'腳步聲較輕',402),((562,570,978,620),'武器控制普通，瞄準不穩',594),((646,648,978,670),'聽得到腳步聲',658),((638,836,978,884),'槍口朝上或朝下',860),((548,914,978,934),'移動速度較快',923)): p.job(r,K,s,25,'r',x=974,ys=[y])
    p.save()
def elem():
    p=P('T_Training_Elements_Poster');Pk=(250,186,250);Or=(220,142,38);Rd=(222,28,34);Bl=(42,34,222)
    p.job((108,42,918,162),Pk,'SWAT小隊編制',74,w='Black')
    for r,c,s,x,y,px in(((78,216,286,237),Or,'領隊',182,226,28),((360,216,544,237),Rd,'紅隊',452,226,28),((682,216,886,237),Bl,'藍隊',784,226,28),((494,604,762,634),Or,'金隊',627,618,34)): p.job(r,c,s,px,x=x,ys=[y],w='Black',k=1.1)
    for r,c,s,x in(((106,738,258,802),Or,'金隊',182),((438,738,590,802),Rd,'紅隊',514),((764,738,916,802),Bl,'藍隊',840)): p.job(r,c,[s,'列隊'],30,x=x,ys=[752,790],w='Black',k=1.1)
    p.erase((50,902,992,972),None,th=60);p.t(520,920,[('將',Pk),('小隊',Or),('分成',Pk),('藍隊',Bl),('和',Pk),('紅隊',Rd),('，',Pk)],32,Pk,w='Black');p.t(520,960,'就能同時從不同入口突入',32,Pk,w='Black');p.save()
def evid():
    p=P('T_Training_Evidence_Poster');W=(248,248,248);R=(200,34,34);p.job((142,34,892,119),W,'回報並收取現場證物',48,w='Black')
    p.erase((94,131,944,187),None,th=60);p.t(531,144,[('有些證物需要',R),('回報',W),('，',R)],24,R);p.t(531,174,[('有些則要',R),('收取',W),('，交給鑑識小組。',R)],24,R)
    for r,s,x,y in(((212,422,392,454),'毒品',302,438),((590,422,850,454),'武器',719,438),((166,676,438,708),'人質',302,692),((606,676,834,708),'逮捕',720,692),((116,934,486,966),'人體遺骸',300,950),((568,934,866,966),'非法影像',715,950)): p.job(r,W,s,34,x=x,ys=[y],w='Black')
    p.save()
def yell():
    p=P('T_Training_Yell_Poster');W=(252,252,252);p.erase((86,50,562,120),W,.8);p.erase((88,132,500,202),W,.8);p.t(92,86,'口頭',72,W,'l','Black');p.t(92,168,'威嚇',72,W,'l','Black')
    p.erase((90,228,728,306),W,.8);p.t(94,250,'寡不敵眾時，嫌犯更容易',28,W,'l','Black');p.t(94,288,'聽從口頭命令投降。',28,W,'l','Black');p.save()
def scen():
    p=P('T_Training_Scenario_Poster');N=(40,26,112);R=(126,16,16);p.job((200,18,812,126),(236,230,216),'情境處置程序',62,w='Black')
    p.job((184,168,820,204),N,'嫌犯據守',38,x=502,w='Black');p.job((110,508,920,568),N,['謹慎而有條理地推進，','壓縮嫌犯可利用的空間。'],28,x=514,ys=[521,557])
    p.job((268,600,756,638),R,'持槍歹徒',38,w='Black');p.job((68,950,974,1010),R,['迅速推進並交戰，','把槍手的注意力從平民身上引開。'],28,x=519,ys=[963,998]);p.save()
def entry():
    p=P('T_TrainingPoster_game_03');C=(62,84,108);p.job((240,16,776,112),C,'四人小組進房基礎',50,w='Black')
    for r,s,y in(((258,132,786,160),'中央入口：鉤形進入',146),((312,430,698,458),'中央入口：交叉進入',444),((316,722,696,750),'角落入口',736)): p.job(r,C,s,28,x=506,ys=[y],w='Black',k=1.2)
    p.save()
def detain():
    p=P('T_TrainingPoster_game_01');p.job((96,82,922,220),(216,186,186),'拘留現場所有人',76,w='Black',k=1.3);R=(168,22,22)
    for r in((386,684,634,728),(254,742,776,786),(112,812,912,856),(240,882,782,942)): p.erase(r,R,1.6)
    p.t(511,716,'在證明清白之前，',46,R,w='Black');p.t(511,790,'把每個人都當成',46,R,w='Black');p.t(511,890,'嫌犯',96,R,w='Black');p.save(grain=.3)
def clear():
    p=P('T_Training_RoomClear_Poster');p.A[13:80,34:724]=np.median(p.A[90:130,300:480].reshape(-1,3),0);p.job((38,16,718,76),(252,62,22),'房間安全！',60,'l',x=44,ys=[47],w='Black');p.job((398,862,818,922),(240,240,240),'……真的嗎？',48,x=612,ys=[892],w='Black',k=1.2);p.save(dil=7)
def right():
    p=P('T_TrainingPoster_game_06');G=(96,200,52);p.job((50,42,950,236),G,['不是每個問題','都用同一種方法解決'],66,'l',x=56,ys=[88,178],w='Black',k=1.1);p.job((50,960,822,988),(240,240,240),'依任務選擇合適的工具',30,'l',x=54,ys=[974],k=1.1);p.save()
def banner():
    p=P('Posters_Station_BringOrder_B',1.0);p.A[:]=np.median(p.A.reshape(-1,3),0);K=(12,12,12);R=(214,42,46);B=(58,46,214)
    p.t(512,72,[('別忘了：',R),('我們的使命',K),('不是',K),('製造孤兒寡母，',K)],54,K,w='Black');p.t(512,178,[('而是',K),('為混亂帶來秩序',B),('。',K)],76,K,w='Black')
    x=512-width('別忘了：我們的使命不是製造孤兒寡母，',54,'Black',1)/2+width('別忘了：我們的使命',54,'Black',1); p.T.append((x,102,'▬▬▬▬',27,K,'Black',1.0,False)) if False else None
    p.save(grain=0);im=Image.open(OUT+p.n+'.png');ImageDraw.Draw(im).rectangle((x+2,104,x+106,109),fill=K);im.save(OUT+p.n+'.png')
def notes():
    p=P('T_Station_Notes',1.0);W=p.A.copy();red=(W[...,0].astype(int)-W[...,1]>90);rows=np.where(red.mean(1)>.4)[0];q=np.full_like(W,254);q[rows]=(230,10,10);p.A=q;K=(25,25,25)
    for x,ls in((62,[(40,'我們無法處理'),(66,'德班科的問題。'),(122,'賠錢不歸警方管。')]),(296,[(40,'加密貨幣既不安全，'),(66,'也不可靠。'),(122,'我們無法處理'),(148,'獵頭網的問題。')]),(26,[(322,'歡迎捐款支持本地警察！'),(378,'任何幫助我們都感激，'),(406,'你也能帶來改變。')]),(290,[(320,'油漆施工中'),(382,'警方檔案目前暫存於'),(410,'警探辦公室和一號監聽室')])):
        for y,s in ls: p.t(x,y,s,19,K,'l','Bold',serif=True)
    for x,y in((178,178),(456,178),(178,456),(456,456)): p.t(x,y,'LSPD 敬上',16,K,'c','Bold',serif=True)
    p.save(grain=0)
def fire():
    p=P('T_Signs_002_C',1.0);W=(232,232,230);p.job((24,270,250,328),W,'滅火器',48,w='Black',k=1.1);p.job((272,226,496,318),W,'火警警報',50,w='Black',k=1.1);p.job((46,388,304,476),W,'出口',92,w='Black',k=1.1);p.save()
def rooms():
    N=[('警探組',262,71),('警察局長',760,71),('簡報室',297,178),('軍械庫',754,178),('偵訊室',266,292),('靶場',761,292),('監聽室',260,413),('訓練場',750,413),('警方檔案室',256,547),('911勤務中心',742,547),('證物室',253,681),('SWAT小隊',747,681),('更衣室',246,817),('拘留室',760,817),('法務與行政處',254,935),('紀念堂',757,925)]
    L=Image.new('L',(1024*S,1024*S),0)
    for s,x,y in N:
        s2='\u2009'.join(s) if False else s; g=glyph(s2,48,'Bold',1.0);L.paste(g,(int(x*S-g.size[0]/2),int(y*S-g.size[1]/2)))
    core=np.asarray(L.resize((1024,1024),Image.LANCZOS)).astype(np.float32);wide=cv2.dilate(np.asarray(L),np.ones((9,9),np.uint8));wide=np.asarray(Image.fromarray(wide).resize((1024,1024),Image.LANCZOS)).astype(np.float32)
    Image.fromarray(np.dstack([np.clip(cv2.GaussianBlur(wide,(0,0),.6),0,255),core,np.clip(cv2.GaussianBlur(wide,(0,0),.6),0,255)]).astype(np.uint8)).save(OUT+'T_Station_TextDecals_M.png')
    p=P('T_Station_Services_M',1.0);p.A[:]=0;W=(255,255,255)
    for s,x,y in[('靶場',260,127),('拘留室',776,129),('勤務中心',260,230),('法務與行政',776,230),('訓練場',260,322),('接待處',776,321),('鍋爐室',260,423),('監聽室',776,423),('證物室',260,517),('簡報室',776,517),('警探組',260,609),('軍械庫',776,608),('紀念堂',260,702),('SWAT更衣室',776,698)]: p.t(x,y,s,42,W,w='Bold')
    p.t(501,805,'地下樓層',98,W,w='Bold');p.t(501,950,'一樓',98,W,w='Bold');p.save(grain=0)
def startexit():
    for n,s in(('Decal_START','起點'),('Decal_EXIT','出口')):
        p=P(n,1.0);p.A[243:277,374:488]=255;p.t(431,260,s,38,(0,0,0),w='Black');p.save(grain=0)
def lose():
    p=P('Posters_Station_LosingMoney_Warning_B',1.3);W=(248,248,248);p.job((60,28,618,88),W,'賠錢，',56,'l',x=72,ys=[58],w='Black',k=1.0);p.job((500,88,962,146),W,'不歸警察管。',56,'r',x=952,ys=[118],w='Black',k=1.0);p.save()
A=[door,traps,noise,tools,threat,lesslethal,armor,slow,elem,evid,yell,scen,entry,detain,clear,right,banner,notes,fire,rooms,startexit,lose]
if __name__=='__main__':
    for f in A:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
