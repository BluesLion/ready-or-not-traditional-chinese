import pak,struct,re,glob,os,io
from PIL import Image
PK={}
def paks():
    if not PK:
        for p in sorted(glob.glob(os.path.dirname(pak.P0)+'/pakchunk*-Windows.pak')): PK[p]=pak.load(p)
    return PK
def rd(n):
    """n: 完整路徑不含副檔名"""
    for p,k in paks().items():
        if n+'.uasset' in k['files']: return {e:pak.read(k,n+'.'+e) for e in('uasset','uexp','ubulk') if n+'.'+e in k['files']}
def find(s): return [f[:-7] for k in paks().values() for f in k['files'] if f.endswith(s+'.uasset')]
def info(d):
    x=d['uexp']; m=re.search(rb'PF_\w+',x); fmt=m[0].decode(); i=m.start()-4
    w,h=struct.unpack_from('<ii',x,i-12) ; return fmt,i,w,h
BPB={'PF_DXT1':8,'PF_DXT5':16,'PF_BC7':16,'PF_BC5':16,'PF_BC4':8}
def dds(fmt,w,h,b):
    fc={'PF_DXT1':b'DXT1','PF_DXT5':b'DXT5','PF_BC7':b'DX10'}[fmt]
    H=b'DDS '+struct.pack('<7I',124,0x81007,h,w,len(b),0,0)+b'\0'*44+struct.pack('<2I4s5I',32,4,fc,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)
    if fc==b'DX10': H+=struct.pack('<5I',98,3,0,1,0)
    return Image.open(io.BytesIO(H+b))
def bare(d):
    '''沒有 ubulk 的圖：整張只有一層，資料就在 uexp 裡 (起點,長度,w,h)'''
    f,i,w,h=info(d);x=d['uexp'];n=max(1,(w+3)//4)*max(1,(h+3)//4)*BPB[f];q=x.find(struct.pack('<iii',w,h,1),i);assert q>n,(q,n); return q-n,n,w,h
def first(d):
    """ubulk 裡第一個實際存在的 mip（有些圖最大一層被遊戲拿掉）"""
    import itertools
    f,i,w,h=info(d);L=len(d['ubulk'])
    while w>64 or h>64:
        s=0;a,b=w,h
        while a and b and s<L:
            s+=max(1,(a+3)//4)*max(1,(b+3)//4)*BPB[f]; a//=2;b//=2
            if s==L: return f,w,h
        w//=2;h//=2
    raise ValueError(('mip',info(d),L))
def bc4(b,w,h):
    import numpy as np
    B=np.frombuffer(b,np.uint8).reshape(-1,8);a=B[:,0].astype(int);c=B[:,1].astype(int);P=np.zeros((len(B),8),int);P[:,0]=a;P[:,1]=c;g=a>c
    for k in range(2,8): P[:,k]=np.where(g,((8-k)*a+(k-1)*c)//7,0 if k==6 else 255 if k==7 else ((6-k)*a+(k-1)*c)//5)
    v=np.zeros(len(B),np.uint64)
    for k in range(6): v|=B[:,2+k].astype(np.uint64)<<np.uint64(8*k)
    I=np.stack([(v>>np.uint64(3*k))&np.uint64(7) for k in range(16)],1).astype(int)
    return np.take_along_axis(P,I,1).reshape(h//4,w//4,4,4).transpose(0,2,1,3).reshape(h,w).astype(np.uint8)
def top(d):
    if 'ubulk' not in d:
        p,n,w,h=bare(d);f=info(d)[0];b=d['uexp'][p:p+n]
    else: f,w,h=first(d); n=max(1,w//4)*max(1,h//4)*BPB[f]; b=d['ubulk'][:n]
    if f=='PF_BC5':
        import numpy as np
        B=np.frombuffer(b,np.uint8).reshape(-1,16);r=bc4(B[:,:8].tobytes(),w,h);g=bc4(B[:,8:].tobytes(),w,h)
        return f,w,h,Image.fromarray(np.dstack([r,g,np.full_like(r,255),np.full_like(r,255)]),'RGBA')
    return f,w,h,dds(f,w,h,b).convert('RGBA')
