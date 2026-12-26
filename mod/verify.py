import pak,re,io,csv,pickle,hashlib,conv,locres,collections
from fontTools.ttLib import TTFont
k=pak.load(pak.P0); V='pakchunk99-Mods_ZhHant_P.pak'; v=pak.load(V)
ch=set(c for c in open('chars.txt',encoding='utf-8').read() if '\u4e00'<=c<='\u9fff'); bad={}
for f in k['files']:
    if re.search(r'Noto(Sans|Serif)SC-.*\.ufont$',f):
        d=pak.read(k,f)
        for o in (0,4,8,16):
            try: cm=TTFont(io.BytesIO(d[o:])).getBestCmap(); break
            except Exception: cm=None
        bad[f.split('/')[-1]]='讀取失敗' if cm is None else ''.join(sorted(c for c in ch if ord(c) not in cm))
print('缺字',bad,len(ch))
import os
if os.path.exists('D.pkl'): # 選用：中英對照資料，沒有就略過這兩項
    U,S,O,m=pickle.load(open('D.pkl','rb'))
    tg=lambda s:sorted(re.findall(r'</?[A-Za-z]*>|\{[^}]*\}|%[sd]',s))
    print('標籤不符',sum(1 for D in(U,S,O) for e,z in D if e and tg(e)!=tg(z)))
    olds=collections.Counter()
    for D in(U,S,O):
        for e,z in D:
            for r,os_,n in conv.NAMES:
                if r.search(e):
                    for o in os_:
                        if o in z and o not in n: olds[(o,n)]+=1
    print('舊譯名殘留',dict(olds))
B='../../../ReadyOrNot/'; n=x=0
rows=lambda b:{r[0]:r[1] for r in csv.reader(io.StringIO(b.decode('utf-8-sig','replace'))) if len(r)>1}
for f in v['files']:
    if f.endswith('sub_zh-Hant.csv'):
        H=rows(pak.read(v,f)); E=rows(pak.read(k,f.replace('_zh-Hant','_en'))) if f.replace('_zh-Hant','_en') in k['files'] else {}
        for a,b in E.items():
            if b.strip() and a!='Key':
                n+=1
                if not H.get(a,'').strip(): x+=1; print('空',f.split('VO_PC/')[1],a,b[:50]) if x<80 else 0
print('字幕句數',n,'空白',x); print(hashlib.sha1(open(V,'rb').read()).hexdigest(),len(v['files']))
