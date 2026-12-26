import tex,struct,io,os,glob,numpy as np
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'textures')
def bc4e(a):
    h,w=a.shape; B=a.reshape(h//4,4,w//4,4).transpose(0,2,1,3).reshape(-1,16).astype(int)
    hi=B.max(1);lo=B.min(1);P=np.zeros((len(B),8),int);P[:,0]=hi;P[:,1]=lo
    for k in range(2,8): P[:,k]=((8-k)*hi+(k-1)*lo)//7
    I=np.abs(B[:,:,None]-P[:,None,:]).argmin(2).astype(np.uint64); I[hi==lo]=0
    v=np.zeros(len(B),np.uint64)
    for k in range(16): v|=I[:,k]<<np.uint64(3*k)
    o=np.zeros((len(B),8),np.uint8);o[:,0]=hi;o[:,1]=lo
    for k in range(6): o[:,2+k]=((v>>np.uint64(8*k))&np.uint64(255)).astype(np.uint8)
    return o
def enc(im,fmt):
    if fmt=='PF_BC5':
        a=np.asarray(im); return np.hstack([bc4e(a[...,0]),bc4e(a[...,1])]).tobytes()
    b=io.BytesIO(); im.save(b,'DDS',pixel_format={'PF_DXT1':'DXT1','PF_DXT5':'DXT5'}[fmt]); return b.getvalue()[128:]
def mips(d):
    """回傳 [(寬, 檔案, 起點, 長度)]"""
    if 'ubulk' not in d:
        p,n,w,h=tex.bare(d);f=tex.info(d)[0];return f,tex.BPB[f],[(w,h,'uexp',p,n)]
    _,i,_,_=tex.info(d);f,w,h=tex.first(d);B=tex.BPB[f];r=[];p=0;x=d['uexp']
    while w and h:
        n=max(1,(w+3)//4)*max(1,(h+3)//4)*B
        if p+n<=len(d['ubulk']) : r.append((w,h,'ubulk',p,n)); p+=n
        else:
            q=x.find(struct.pack('<iii',w,h,1),i); assert q>0 and x.count(struct.pack('<iii',w,h,1),i)>=1; r.append((w,h,'uexp',q-n,n))
        if w==1 and h==1: break
        w=max(1,w//2);h=max(1,h//2)
    assert p==len(d['ubulk']); return f,B,r
def make(png):
    s,_,at=os.path.basename(png)[:-4].partition('@'); n=[x for x in tex.find('/'+s) if '/'+at in x or not at]; assert len(n)==1,(s,n); d=tex.rd(n[0]); f,B,ms=mips(d)
    out={k:bytearray(v) for k,v in d.items()}; new=Image.open(png); old=tex.top(d)[3].convert('RGBA'); assert new.size==old.size
    if new.mode=='RGBA': # 只存有改的部分，透明處＝原圖
        q=np.asarray(new); new=np.asarray(old)[...,:3].copy(); new[q[...,3]>0]=q[q[...,3]>0][:,:3]; new=Image.fromarray(new)
    else: new=new.convert('RGB')
    al=np.asarray(old)[...,3]; pa=os.path.join(D,'alpha',os.path.basename(png)) # 文字形狀存在透明度裡的貼圖
    if os.path.exists(pa): al=np.asarray(Image.open(pa).convert('L'))
    img=np.dstack([np.asarray(new),al]); I=Image.fromarray(img,'RGBA'); ch=0
    diff=(np.abs(np.asarray(new).astype(int)-np.asarray(old)[...,:3].astype(int)).max(2)>0)|(al!=np.asarray(old)[...,3])
    for w,h,k,p,l in ms:
        m=I if (w,h)==I.size else I.resize((w,h),Image.BOX)
        W,Hh=max(4,(w+3)//4*4),max(4,(h+3)//4*4)
        if (w,h)!=(W,Hh): m=m.resize((W,Hh),Image.NEAREST)
        e=enc(m if f=='PF_DXT5' else m.convert('RGB'),f)[:l]; assert len(e)==l,(len(e),l)
        # 只換有改到的 4x4 區塊，其他保持原檔
        dm=np.asarray(Image.fromarray((diff*255).astype(np.uint8)).resize((W,Hh),Image.BOX))>0; bl=dm.reshape(Hh//4,4,W//4,4).any((1,3)).ravel()
        for q in np.flatnonzero(bl): out[k][p+q*B:p+q*B+B]=e[q*B:q*B+B]; ch+=1
    print('圖片',s,f,'區塊',ch); return n[0],{k:bytes(v) for k,v in out.items()}
def job(g):
    import hashlib,pickle
    c=os.path.join(os.path.dirname(D),'tcache'); os.makedirs(c,exist_ok=True); pa=os.path.join(D,'alpha',os.path.basename(g))
    h=hashlib.sha1(b'2'+os.path.basename(g).encode()+open(g,'rb').read()+(open(pa,'rb').read() if os.path.exists(pa) else b'')).hexdigest(); p=os.path.join(c,h)
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    r=make(g); pickle.dump(r,open(p+'.t','wb')); os.replace(p+'.t',p); return r
def allf():
    import multiprocessing as mp
    r={}
    L=sorted(glob.glob(D+'/*.png'))
    def add(it):
        for n,o in it:
            for k,v in o.items(): r[n.split('../../../ReadyOrNot/')[1]+'.'+k]=v
    if os.name=='nt': add(map(job,L)) # Windows 沒有 fork，改成逐張處理
    else:
        with mp.Pool() as P: add(P.imap(job,L))
    return r
