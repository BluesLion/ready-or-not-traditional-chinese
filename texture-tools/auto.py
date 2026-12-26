# 半自動換字：tr/*.txt 寫「行號|中文」，依 roc/*.json 的位置擦掉英文、照原本的顏色大小重畫
import json,sys,os,re,glob
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S=3;_F={}
NOB='，。、：；！？）」』”%…,.:;!?)／/'; NOE='（「『“(—－-$#'
def font(w,px):
    px=max(4,int(round(px)));k=(w,px)
    if k in _F: return _F[k]
    if w=='Hand': f=ImageFont.truetype(os.environ.get('HAND_FONT','JasonHandwriting1.ttf'),px)
    else:
        se=w.startswith('S');f=None
        for i in range(10):
            f=ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto%sCJK-%s.ttc'%('Serif' if se else 'Sans',w[1:] if se else w),px,index=i)
            if f.getname()[0].endswith('CJK TC'): break
    _F[k]=f;return f
def toks(s): return re.findall(r"[A-Za-z0-9@#$&'’_.,:/%+\-–?!]+ ?|\s|.",s)
def wrap(s,f,W):
    out=[]
    for para in s.split('\\'):
        cur='';T=toks(para)
        for t in T:
            if cur and f.getlength(cur+t.rstrip())>W and t[0] not in NOB:
                mv=''
                if cur[-1] in NOE: mv=cur[-1];cur=cur[:-1]
                out.append(cur.rstrip());cur=mv+t.lstrip()
            else: cur+=t
        out.append(cur.rstrip())
    return out
FLIP=json.load(open('flip.json'))
class Im:
    def __init__(s,name):
        s.name=name;s.im=cv2.cvtColor(cv2.imread(f'all/{name}.png'),cv2.COLOR_BGR2RGB);s.D=json.load(open(f'roc/{name}.json'));s.rng=np.random.default_rng(1);s.opt={}
    def group(s,rot,ids,txt,o):
        A=np.ascontiguousarray(np.rot90(s.im,-rot));Q=[np.array(s.D[str(rot)][i][0],np.float32) for i in ids]
        if 'box' in o: b=[float(v) for v in o['box'].split(',')];Q=[np.float32([[b[0],b[1]],[b[2],b[1]],[b[2],b[3]],[b[0],b[3]]])]
        ang=np.median([np.arctan2(q[1][1]-q[0][1],q[1][0]-q[0][0]) for q in Q]);ang=0 if abs(ang)<.012 else ang
        fz=set(FLIP.get(s.name,{}).get(str(rot),[]));nf=sum(i in fz for i in ids)
        if 'rv' in o or nf and nf>=len(ids)*.6 and 'nf' not in o and not(s.name[0]=='A' and str(rot)=='0' and len(ids)==1): ang+=np.pi;print('倒字',s.name,rot,ids[:4],txt[:16])
        hs=[np.linalg.norm(q[3]-q[0]) for q in Q];lh=float(np.median(hs));h,w=A.shape[:2]
        # 顏色
        M=np.zeros((h,w),np.uint8);[cv2.fillPoly(M,[q.round().astype(np.int32)],1) for q in Q]
        x0,y0=np.concatenate(Q).min(0);x1,y1=np.concatenate(Q).max(0);pad=int(max(4,lh*.35));X0,Y0,X1,Y1=max(0,int(x0)-pad),max(0,int(y0)-pad),min(w,int(x1)+pad+1),min(h,int(y1)+pad+1)
        P=A[Y0:Y1,X0:X1].copy();m=M[Y0:Y1,X0:X1];px=P[m>0].astype(np.float32)
        K=px[s.rng.choice(len(px),min(len(px),4000),replace=False)];_,lab,cen=cv2.kmeans(K,2,None,(3,30,.5),3,cv2.KMEANS_PP_CENTERS);c=np.bincount(lab.ravel(),minlength=2)
        # 背景＝框邊較常出現的那群
        ed=cv2.dilate(m,np.ones((3,3),np.uint8))-cv2.erode(m,np.ones((3,3),np.uint8));e=P[ed>0].astype(np.float32);d0=np.linalg.norm(e-cen[0],axis=1);d1=np.linalg.norm(e-cen[1],axis=1);bi=0 if (d0<d1).mean()>.5 else 1
        bg,fg=cen[bi],cen[1-bi];dd=np.linalg.norm(K-bg,axis=1);far=K[dd>=np.quantile(dd[lab.ravel()==1-bi],.6)] if (lab.ravel()==1-bi).any() else K;fg=np.median(far,0);con=np.linalg.norm(fg-bg);dens=c[1-bi]/c.sum()
        if 'c' in o: fg=np.float32([int(o['c'][i:i+2],16) for i in(0,2,4)])
        # 擦除
        g=max(1,int(round(lh*.09)));mm=cv2.dilate(m,np.ones((2*g+1,2*g+1),np.uint8))
        if o.get('e')=='fill' : t=mm
        else:
            loc=cv2.medianBlur(P,min(51,int(lh*1.6)|1)) if o.get('e')=='tex' else None
            D=np.linalg.norm(P.astype(np.float32)-(bg if loc is None else loc),axis=2);t=((D>max(12,con*float(o.get('k',.15))))&(mm>0)).astype(np.uint8);t=cv2.dilate(t,np.ones((3,3),np.uint8));
            flat=float(np.median(np.abs(e[(d0<d1) if bi==0 else (d1<=d0)]-bg).max(1)))<5 if len(e) else False
            if flat and loc is None:
                dg=np.linalg.norm(P.astype(np.float32)-fg,axis=2);oth=((D>30)&(dg>con*.55)&(cv2.erode(m,np.ones((3,3),np.uint8))==0));t=(mm>0)&~oth;t=t.astype(np.uint8)
            if t.sum()>mm.sum()*.8 and not flat: t=mm
        fl=o.get('e')!='fill' and 'flat' in locals() and flat and loc is None;B=np.where(t[...,None]>0,(np.float32([int(o['b'][i:i+2],16) for i in(0,2,4)]) if 'b' in o else bg),P).astype(np.float32) if fl or 'b' in o else cv2.inpaint(P,t,3,cv2.INPAINT_TELEA).astype(np.float32);ns=P[(mm>0)&(t==0)].astype(np.float32);sd=min(6,float(np.std(ns-ns.mean(0)))) if len(ns)>30 else 1.5
        B+=cv2.GaussianBlur(s.rng.normal(size=t.shape).astype(np.float32),(0,0),.7)[...,None]*sd*.9*(t>0)[...,None]
        A[Y0:Y1,X0:X1]=np.clip(B,0,255).astype(np.uint8)
        if txt.strip() and txt!='x':
            xs=float(o.get('xs',s.opt.get('xs',1)));wt=o.get('w',s.opt.get('w')) or ('Black' if dens>.36 else 'Bold' if dens>.2 else 'Medium')
            R=np.float32([[np.cos(-ang),-np.sin(-ang)],[np.sin(-ang),np.cos(-ang)]]);U=[q@R.T for q in Q];a0,b0=np.concatenate(U).min(0);a1,b1=np.concatenate(U).max(0)
            W=(a1-a0)*float(o.get('wx',1.03 if len(Q)>1 else 1.12 if (o.get('al') or s.opt.get('al'))=='c' else 1.4 if (a1-a0)<lh*7 else 1.12));H=(b1-b0)*float(o.get('hx',1.06));base=lh*float(o.get('px',s.opt.get('px',.80)));p=base*(1.3 if len(Q)>2 and 'px' not in o else 1.12)
            while True:
                f=font(wt,p*S);L=wrap(txt.replace('·','.') if wt=='Hand' else txt,f,W*S/xs);nh=(len(L)-1)*p*1.28+p
                if (nh<=H*(.86 if len(Q)>2 and p>base else 1) and max(f.getlength(l) for l in L)*xs<=W*S*1.01) or p<5: break
                p*=.965
            l=np.array([u[:,0].min() for u in U]);r=np.array([u[:,0].max() for u in U]);al=o.get('al') or s.opt.get('al')
            if not al:
                if len(U)>1: al='l' if l.std()<=min(r.std(),((l+r)/2).std())+1.5 or len(U)<3 and abs(l[0]-l[-1])<lh else 'r' if r.std()<((l+r)/2).std()*.3 and l.std()>lh else 'c' if ((l+r)/2).std()<lh*.7 else 'l'
                else: al='l'
            step=p*1.28
            if len(L)>1 and nh<H*.8 and o.get('v')!='t': step=min(p*1.6,(H-p)/(len(L)-1))
            tot=(len(L)-1)*step+p;y=(b0+b1)/2-tot/2 if o.get('v')!='t' else b0;ow,oh=int((a1-a0)*S+8*S+W*S),int((b1-b0)*S+8*S+tot*S);T=Image.new('L',(ow,oh),0);d=ImageDraw.Draw(T);ox,oy=a0-W*.5-4,b0-tot*.5-4
            bb=f.getbbox('國',anchor='ls')
            for i,s_ in enumerate(L):
                wd=f.getlength(s_)*xs/S;x=a0 if al=='l' else a1-wd if al=='r' else (a0+a1)/2-wd/2;cy=y+i*step+p/2
                G=Image.new('L',(int(f.getlength(s_))+8,int(p*S*1.6)+4),0);ImageDraw.Draw(G).text((4,G.size[1]/2-(bb[1]+bb[3])/2),s_,font=f,fill=255,anchor='ls')
                if xs!=1: G=G.resize((max(1,int(G.size[0]*xs)),G.size[1]),Image.LANCZOS)
                T.paste(255,(int((x-ox)*S-4*xs),int((cy-oy)*S-G.size[1]/2)),G)
            C,Sn=np.cos(ang),np.sin(ang);Mt=np.float32([[C/S,-Sn/S,C*ox-Sn*oy],[Sn/S,C/S,Sn*ox+C*oy]])
            big=cv2.warpAffine(cv2.GaussianBlur(np.asarray(T),(0,0),S*.36),Mt,(w,h),flags=cv2.INTER_LINEAR|0) if ang else None
            if big is None:
                cv=np.zeros((h*S,w*S),np.uint8);X,Y=int(round(ox*S)),int(round(oy*S));t_=np.asarray(T);sx,sy=max(0,-X),max(0,-Y);ex,ey=min(t_.shape[1],w*S-X),min(t_.shape[0],h*S-Y)
                if ex>sx and ey>sy: cv[Y+sy:Y+ey,X+sx:X+ex]=t_[sy:ey,sx:ex]
                big=cv2.resize(cv,(w,h),interpolation=cv2.INTER_AREA)
            ys,xs_=np.nonzero(big)
            if len(ys):
                v=(slice(ys.min(),ys.max()+1),slice(xs_.min(),xs_.max()+1));a=big[v].astype(np.float32)[...,None]/255;A[v]=np.clip(A[v]*(1-a)+fg*a,0,255).astype(np.uint8)
            if p<7: print(s.name,'字太小',round(float(p),1),txt[:14])
        s.im=np.ascontiguousarray(np.rot90(A,rot))
    def save(s): os.makedirs('zh',exist_ok=True);cv2.imwrite(f'zh/{s.name}.png',cv2.cvtColor(s.im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,4])
def clus(L,vg=1.0):
    n=len(L);B=[(min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q),np.linalg.norm(np.array(q[3])-np.array(q[0]))) for q,_,_ in L];P=list(range(n))
    def f(i):
        while P[i]!=i:i=P[i]
        return i
    for i in range(n):
        for j in range(n):
            if i==j: continue
            a,b=B[i],B[j];hr=a[4]/max(b[4],1)
            if not .58<hr<1.72: continue
            h=min(a[4],b[4]);ov=min(a[2],b[2])-max(a[0],b[0]);vov=min(a[3],b[3])-max(a[1],b[1]);w=min(a[2]-a[0],b[2]-b[0])
            if (b[1]>=a[1] and -.6*h<b[1]-a[3]<vg*h and ov>.3*w) or (vov>.6*h and -ov<1.0*h and ov<=.3*w): P[f(i)]=f(j)
    G={}
    for i in range(n): G.setdefault(f(i),[]).append(i)
    R=[]
    for g in G.values():
        g.sort(key=lambda i:(B[i][1]+B[i][3])/2);S=[]   # 同一列由左到右
        for i in g:
            if S and abs((B[i][1]+B[i][3])/2-(B[S[-1][0]][1]+B[S[-1][0]][3])/2)<.5*B[i][4]: S[-1].append(i)
            else: S.append([i])
        R.append([i for s in S for i in sorted(s,key=lambda i:B[i][0])])
    R.sort(key=lambda g:(B[g[0]][1],B[g[0]][0]));return R
def rng(t):
    r=[]
    for p in t.split(','):
        a,_,b=p.partition('-');r+=range(int(a),int(b or a)+1)
    return r
def opts(l): return dict((x.split('=',1) if '=' in x else (x,'1')) for x in l)
CL={}
def nz(t): return re.sub(r'[^a-z0-9#]','',t.lower())
def run(fn,only=None):
    # 「## 名稱[,名稱 或 萬用字元] 選項」；行：編號|中文|選項、r1:編號|…、=英文|中文（照文字比對）、*檔（引用另一段）
    import fnmatch
    names=sorted(os.path.basename(x)[:-5] for x in glob.glob('roc/*.json'));B={};cur=[]
    for ln in open(fn,encoding='utf-8'):
        ln=ln.rstrip('\n')
        if not ln.strip() or ln.startswith('//'): continue
        if ln.startswith('## '):
            p=ln[3:].split();cur=[]
            for pat in p[0].split(','):
                m=[n for n in names if fnmatch.fnmatch(n,pat) or fnmatch.fnmatch(n.split('__',1)[1],pat)]
                if not m: print('沒有',pat)
                cur+=m
            for n in cur: B.setdefault(n,[{},[]])[0].update(opts(p[1:]))
        else:
            for n in cur: B[n][1].append(ln)
    for n,(o,L) in B.items():
        if only and not any(x in n for x in only): continue
        c=Im(n);c.opt=o;used=set()
        for ln in L:
            if ln[0]=='=': continue
            P=ln.split('|');rot=0;ids=P[0]
            if ids[0]=='r': rot=int(ids[1]);ids=ids[3:]
            try:
                if ids[0]=='@':
                    if (n,rot) not in CL: CL[n,rot]=clus(c.D[str(rot)],float(o.get('vg',1.0)))
                    I=[]
                    for z in ids[1:].split('+'): I+=next(g for g in CL[n,rot] if int(z) in g)
                else: I=rng(ids)
                if ids[0]!='@' and len(I)>1 and 'j=1' not in ln:
                    k=clus([c.D[str(rot)][i] for i in I],2.6)
                    if len(k)>1: print('分散，略過',n,ln[:60]);continue
                used|={(rot,i) for i in I};c.group(rot,I,P[1],opts(P[2].split()) if len(P)>2 else {})
            except Exception as e: print(n,ln[:40],repr(e)[:120])
        T={}
        for ln in L:
            if ln[0]=='=': P=ln[1:].split('|');T[nz(P[0])]=(P[1],opts(P[2].split()) if len(P)>2 else {})
        if T:
            for rot in [k for k in c.D if k!='v']:
                for i,(q,t,cf) in enumerate(c.D[rot]):
                    if (int(rot),i) in used or nz(t) not in T: continue
                    z,oo=T[nz(t)]
                    try: c.group(int(rot),[i],z,oo)
                    except Exception as e: print(n,t,repr(e)[:120])
        c.save()
def dump(names,mn=0):
    for n in names:
        D=json.load(open(f'roc/{n}.json'));D.pop('v',0);im=Image.open(f'all/{n}.png').size;print('##',n,'x'.join(map(str,im)))
        best=max(D,key=lambda r:sum(len(t)*c for _,t,c in D[r]))
        for r in D:
            if r!=best and sum(len(t) for _,t,c in D[r] if c>.8)<14: continue
            for g in clus(D[r]):
                t=' '.join(D[r][i][1] for i in g)
                if len(re.sub(r'[^A-Za-z]','',t))<3: continue
                h=np.linalg.norm(np.array(D[r][g[0]][0][3])-np.array(D[r][g[0]][0][0]))
                if h<9: t='(小)'+t[:60]
                print(('r'+r+':' if r!='0' else '')+f'@{g[0]}|{t}')
def brief(names):
    W=set(w.strip().lower() for w in open('words.txt'))
    for n in names:
        D=json.load(open(f'roc/{n}.json'));D.pop('v',0);best=max(D,key=lambda r:sum(len(t)*c for _,t,c in D[r]));out=[]
        for r in D:
            if r!=best and sum(len(t) for _,t,c in D[r] if c>.8)<25: continue
            for g in clus(D[r]):
                t=' '.join(D[r][i][1] for i in g);h=np.linalg.norm(np.array(D[r][g[0]][0][3])-np.array(D[r][g[0]][0][0]));w=[x for x in re.findall(r"[A-Za-z']{2,}",t)]
                if h<8.5 or not w: continue
                ok=sum(len(x) for x in w if x.lower().strip("'") in W)/max(1,sum(map(len,w)))
                if ok<.45 and not(len(t)>10 and ok>.25) : continue
                out.append(('r'+r+':' if r!='0' else '')+f'@{g[0]}|{t[:420]}')
        if out: print('##',n[3:]);print('\n'.join(out))
if __name__=='__main__':
    if sys.argv[1]=='dump': dump(sys.argv[2:])
    elif sys.argv[1]=='brief': brief(sys.argv[2:])
    else: run(sys.argv[1],sys.argv[2:])
