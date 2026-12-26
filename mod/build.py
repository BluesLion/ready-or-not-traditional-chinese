import pak,pakw,locres,conv,opencc,struct,csv,io,re,os,sys,collections,hashlib
OUT=sys.argv[1] if len(sys.argv)>1 else 'pakchunk99-Mods_ZhHant_P.pak'
CODE='zh-Hant'; NAME='繁體中文 (Traditional Chinese)'
k=pak.load(pak.P0); B='../../../ReadyOrNot/'; rd=lambda n:pak.read(k,B+n); tw=opencc.OpenCC('s2tw').convert
F={}; allc=set(); st=collections.Counter()
cache={}
def T(z,en,ui):
    a=(z,en,ui,conv.SCOPE)
    if a not in cache: cache[a]=conv.final(tw(z),en,ui)
    return cache[a]
import norm
KZ=dict(l.rstrip('\n').split('|',1) for l in open('keyzh.txt',encoding='utf-8'))
# 1. 介面 locres + 語系登記
for t in ('Game','EngineOverrides'):
    o=locres.parse(rd(f'Content/Localization/{t}/zh/{t}.locres')); E=locres.todict(locres.parse(rd(f'Content/Localization/{t}/en/{t}.locres')))
    tab={};S=[];cnt=[]; ns=[]
    for h,n,ks in o['ns']:
        q=[]
        for kh,key,sh,ix in ks:
            e0=E.get((n,key),('',0))[0]; v=T(o['st'][ix][0],e0,True); st['ui']+=1
            v={'format.Name.Full':'{Firstname}·{Lastname}','format.Name.First':'，{Firstname}'}.get(key,v)
            if e0.strip()=='Judge': v='判官'
            v=KZ.get(key,v) if n=='InputKeys' else norm.norm(v)
            if v not in tab: tab[v]=len(S);S.append(v);cnt.append(0)
            cnt[tab[v]]+=1; q.append((kh,key,sh,tab[v])); allc|=set(v)
        ns.append((h,n,q))
    add=0
    if t=='Game': # 遊戲沒收進翻譯表的寫死文字
        import json,lochash; i0=[i for i,x in enumerate(ns) if x[1]==''][0]; have={x[1] for x in ns[i0][2]}
        for key,(s0,v) in json.load(open('hardkeys.json',encoding='utf-8')).items():
            assert key not in have
            if v not in tab: tab[v]=len(S);S.append(v);cnt.append(0)
            cnt[tab[v]]+=1; ns[i0][2].append((lochash.key(key),key,lochash.src(s0),tab[v])); allc|=set(v); add+=1
        st['hard']=add
    new=dict(v=o['v'],cnt=o['cnt']+add,ns=ns,st=list(zip(S,cnt))); b=locres.build(new); assert locres.parse(b)==new
    F[f'Content/Localization/{t}/{CODE}/{t}.locres']=b
    m=rd(f'Content/Localization/{t}/{t}.locmeta'); p=17
    _,p=locres.rs(m,p); _,p=locres.rs(m,p); n,=struct.unpack_from('<i',m,p)
    assert m.endswith(locres.ws('zh'))
    F[f'Content/Localization/{t}/{t}.locmeta']=m[:p]+struct.pack('<i',n+1)+m[p+4:]+locres.ws(CODE)
# 2. 字幕
def rows(b):
    t=b.decode('utf-8-sig','replace'); return {r[0]:r[1] for r in csv.reader(io.StringIO(t)) if len(r)>1}
zs=[f for f in k['files'] if '/VO_PC/' in f and re.search(r'/(sub|names)_zh\.csv$',f)]
data={}
BL={conv.nz(x[0]):x[1] for x in conv._rd('blank.txt')}
TM=collections.defaultdict(collections.Counter)
for f in zs:
    zb=pak.read(k,f); e=f.replace('_zh.csv','_en.csv'); en=rows(pak.read(k,e)) if e in k['files'] else {}
    data[f]=(zb,en); z=rows(zb)
    for a,b in z.items():
        if en.get(a) and re.search('[\u4e00-\u9fff]',b): TM[en[a].strip().lower()][b]+=1
AL=r"A-Za-zÀ-ÿ"
def zhonly(s):
    s=re.sub(r"[%s][%s ,]*（([^（）A-Za-z]+?) ?）"%(AL,AL),lambda m:m[1],s)
    s=re.sub(r"\bYo，","喂，",s)
    s=s.replace('FTP（去他媽的警察)','去他媽的警察')
    s=s.replace('TOC... ','指揮中心……').replace('TOC呼叫','指揮中心呼叫')
    return '……' if s.strip('" ')=='N/A' else s.replace('哇啊，神，','哇啊，天啊，')
rx=re.compile(r'("(?:[^"]|"")*"|[^,"\r\n]*)(,|\r\n|\n|\r|$)')
for f,(zb,en) in data.items():
    conv.SCOPE='S' if conv.SRX.match(f.split('VO_PC/')[1]) else 'O'
    t=zb.decode('utf-8-sig'); out=[];p=0;col=0;key='';have=set()
    while p<len(t):
        m=rx.match(t,p)
        if not m: # 不合規引號：整行原樣轉換
            e=t.find('\n',p); e=len(t) if e<0 else e+1; out.append(T(t[p:e],'',False)); p=e;col=0; st['odd']+=1; continue
        a,sep=m[1],m[2]
        if col==0: key=a.strip('"').replace('""','"'); have.add(key)
        if col==1 and a: 
            a=zhonly(T(a,en.get(key,''),False)) if '/sub_' in f else T(a,en.get(key,''),False); st['sub']+=1; allc|=set(a)
        if col==1 and not a.strip('" ') and en.get(key,'').strip():
            h=BL.get(conv.nz(en[key]))
            if h: a='"'+h+'"'; st['blank']+=1; allc|=set(h)
            else: print('未補',f.split('/')[-2],key,en[key][:600])
        out.append(a+sep); p=m.end(); col=col+1 if sep==',' else 0
    s=''.join(out)
    for a,b in en.items():
        if a and a not in have and b.strip():
            c=TM.get(b.strip().lower()) #P5b
            if b.strip() in conv.NEW or b in conv.NEW:
                v=conv.NEW.get(b.strip(),conv.NEW.get(b)); v=zhonly(v) if '/sub_' in f else v; s=s.rstrip('\r\n')+f'\r\n{a},"{v}",\r\n'; st['new']+=1
            elif c:
                v=zhonly(T(c.most_common(1)[0][0],b,False)).replace('"','""'); s=s.rstrip('\r\n')+f'\r\n{a},"{v}",\r\n'; st['tm']+=1
            else: st['nosub']+=1
    if '/sub_' in f: s=s.replace('TOC... ','指揮中心……').replace('TOC呼叫','指揮中心呼叫'); s='\n'.join(norm.norm(x) for x in s.split('\n'))
    F[f[len(B):].replace('_zh.csv',f'_{CODE}.csv')]=b'\xef\xbb\xbf'+s.encode()
# 3. 選單加入選項
def fstr(s): return locres.ws(s)
def patch(n):
    ua=bytearray(rd(n+'.uasset')); ux=rd(n+'.uexp'); L0=len(ua)
    ent=lambda s:struct.pack('<IBI',2,0xff,1)+fstr(s)
    zh=ent('简体中文 (Simplified Chinese)'); assert ux.count(zh)==1; i=ux.index(zh)
    first=ent('English'); j=ux.index(first); assert ux.count(first)==1 and ux[j-4:j]==struct.pack('<i',12)
    codes=b''.join(fstr(c) for c in ('en','fr','de','it','pt','pl','es','tr','ru','zh','ja','ko'))
    alt=None
    for order in [('en','fr','de','it','pt','pl','es','tr','ru','zh','ja','ko')]:
        c=struct.pack('<i',12)+b''.join(fstr(x) for x in order); assert ux.count(c)==1,(n,ux.count(c)); q=ux.index(c)
    zc=q+4+sum(len(fstr(x)) for x in order[:order.index('zh')+1])
    ed=[(j-4,4,struct.pack('<i',13)),(i+len(zh),0,ent(NAME)),(q,4,struct.pack('<i',13)),(zc,0,fstr(CODE))]
    assert ed==sorted(ed)
    new=bytearray(ux); 
    for pos,ln,x in sorted(ed,reverse=True): new[pos:pos+ln]=x
    delta=len(new)-len(ux)
    import ua as U
    d,_=U.info(bytes(ua)); nx,ex=d['exp']; tot=L0+len(ux); hit=None
    for e in range(nx):
        a=ex+e*96+28; sz,off=struct.unpack_from('<qq',ua,a); s0=off-L0
        ins=sum(len(x)-ln for pos,ln,x in ed if s0<=pos<s0+sz); before=sum(len(x)-ln for pos,ln,x in ed if pos<s0)
        if ins: hit=(e,ins,sz)
        struct.pack_into('<qq',ua,a,sz+ins,off+before)
    assert hit and hit[1]==delta,(hit,delta)
    c=[x for x in range(d['names'][1]-8) if struct.unpack_from('<q',ua,x)[0]==tot-4]; assert len(c)==1
    struct.pack_into('<q',ua,c[0],tot-4+delta)
    print(n.split('/')[-1],'export',hit,'delta',delta)
    F[n+'.uasset']=bytes(ua);F[n+'.uexp']=bytes(new)
for n in ('W_Options_Gameplay_UE5','W_InitialOptions_Language'): patch('Content/Blueprints/Widgets/Menus/Options/'+n)
# 3b. 按鍵名稱表（固定字串，不分語言）
KEYS=[('LMB','滑鼠左鍵'),('RMB','滑鼠右鍵'),('MMB','滑鼠中鍵'),('TMB','滑鼠側鍵 1'),('TMB 2','滑鼠側鍵 2'),('Mouse Wheel Up','滑鼠滾輪向上'),('Mouse Wheel Down','滑鼠滾輪向下')]
def patchkeys(n):
    import ua as U
    ua=bytearray(rd(n+'.uasset')); ux=rd(n+'.uexp'); L0=len(ua); new=ux
    for a,c in KEYS:
        o=b'\x03\x00\x07'+locres.ws(a); assert new.count(o)==1,(a,new.count(o)); new=new.replace(o,b'\x03\x00\x07'+locres.ws(c)); allc.update(c)
    delta=len(new)-len(ux); d,_=U.info(bytes(ua)); nx,ex=d['exp']; assert nx==1
    sz,off=struct.unpack_from('<qq',ua,ex+28); assert off==L0 and sz==len(ux)-4,(sz,off,len(ux))
    struct.pack_into('<q',ua,ex+28,sz+delta); tot=L0+len(ux)
    c=[x for x in range(d['names'][1]-8) if struct.unpack_from('<q',ua,x)[0]==tot-4]; assert len(c)==1,c
    struct.pack_into('<q',ua,c[0],tot-4+delta)
    F[n+'.uasset']=bytes(ua);F[n+'.uexp']=new; print('按鍵名稱 delta',delta)
patchkeys('Content/Blueprints/DataTables/InputKeyTable')
# 3c. 角色／語音選單與隨機警員姓名（固定字串，不分語言）
import ua as U2
def put(n,ux,new):
    ua=bytearray(rd(n+'.uasset')); L0=len(ua); d,_=U2.info(bytes(ua)); nx,ex=d['exp']; assert nx==1
    sz,off=struct.unpack_from('<qq',ua,ex+28); assert off==L0 and sz==len(ux)-4; delta=len(new)-len(ux); tot=L0+len(ux)
    struct.pack_into('<q',ua,ex+28,sz+delta)
    c=[x for x in range(d['names'][1]-8) if struct.unpack_from('<q',ua,x)[0]==tot-4]; assert len(c)==1,(n,c)
    struct.pack_into('<q',ua,c[0],tot-4+delta); F[n+'.uasset']=bytes(ua); F[n+'.uexp']=new
CC=dict(l.rstrip('\n').split('|') for l in open('cc.txt',encoding='utf-8')); INV=b'\x02\0\0\0\xff\x01\0\0\0'
for f in k['files']:
    m=re.match(r'\.\./\.\./\.\./ReadyOrNot/(Content/Blueprints/Customization/(?:Characters/CC|Voices/CV)_\w+)\.uexp$',f)
    if not m: continue
    ux=pak.read(k,f); i=ux.find(INV)
    if i<0: print('無名稱',m[1]); continue
    assert ux.count(INV)==1; s,p=locres.rs(ux,i+9)
    put(m[1],ux,ux[:i+9]+locres.ws(CC[s])+ux[p:]); allc.update(CC[s]); st['角色']+=1
NM=dict(l.rstrip('\n').split('|') for l in open('nm2.txt',encoding='utf-8'))
for r in ('Asian','Black','Hispanic','White'):
    n=f'Content/Blueprints/Commander/Characters/RCA_{r}'; ux=rd(n+'.uexp')
    p=[m.end() for m in re.finditer(rb'\x21\0\0\0[0-9A-F]{32}\0',ux)][-1]; _,p=locres.rs(ux,p); out=ux[:p]; two=[]
    for _ in range(2):
        c,=struct.unpack_from('<i',ux,p); assert 5<c<40,(r,c); p+=4; out+=struct.pack('<i',c); q=[]
        for _ in range(c):
            s,p=locres.rs(ux,p); q.append(s); out+=locres.ws(NM[s]); allc.update(NM[s]); st['姓名']+=1
        two.append(q)
    print(r,two,ux[p:]); put(n,ux,out+ux[p:])
# 4. 字幕語言清單
g=rd('Config/DefaultGame.ini').decode('utf-8-sig'); l=re.search(r'^AvailableLocales=.*$',g,re.M)[0].rstrip('\r'); zz='("zh", INVTEXT("简体中文 (Simplified Chinese)"))'; assert zz in l
ini=('[/Script/ReadyOrNot.SubtitlesSettings]\r\n'+l.replace(zz,zz+f',("{CODE}", INVTEXT("{NAME}"))')+'\r\n').encode('utf-8')
F['Config/Custom/Steam/DefaultGame.ini']=ini; F['Config/GeneratedGame.ini']=ini
# 5. 場景圖片
import texzh; F.update(texzh.allf())
clash=[n for n in ('Config/Custom/Steam/DefaultGame.ini','Config/GeneratedGame.ini') if B+n in k['files']]; assert not clash,clash
pakw.write(OUT,B,F)
v=pak.load(OUT); assert all(pak.read(v,B+n)==d for n,d in F.items()) and len(v['files'])==len(F)
print(dict(st),len(F),os.path.getsize(OUT)); open('chars.txt','w').write(''.join(sorted(allc)))
