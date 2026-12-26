import sys,json,os,glob,time
import numpy as np,cv2
from rapidocr_onnxruntime import RapidOCR
i,n=int(sys.argv[1]),int(sys.argv[2]);O=RapidOCR(intra_op_num_threads=1,inter_op_num_threads=1);O.max_side_len=2100;O.text_score=0.5
os.makedirs('roc',exist_ok=True)
F=sorted(glob.glob('all/*.png'),key=lambda f:(f[4],f))[i::n]
def run(im,rot,s):
    I=np.ascontiguousarray(np.rot90(im,-rot));J=cv2.resize(I,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA) if s!=1 else I
    r,_=O(J,use_cls=False); R=[]
    for q,t,c in r or []:
        q=np.array(q)/s;ww=np.linalg.norm(q[1]-q[0]);hh=np.linalg.norm(q[3]-q[0])
        if ww<hh*1.05 and len(t)>2: continue
        if ww<hh*.5: continue
        R.append((q.round(1).tolist(),t,round(float(c),2)))
    return R
def msk(q,h,w): m=np.zeros((h//2+1,w//2+1),np.uint8);cv2.fillPoly(m,[(np.array(q)/2).astype(np.int32)],1);return m
for f in F:
    o='roc/'+os.path.basename(f)[:-4]+'.json'
    D=json.load(open(o)) if os.path.exists(o) else {}
    if 'v' in D: continue
    im=cv2.imread(f);t=time.time();M=max(im.shape[:2]);s=2.0 if M<=512 else 1.5 if M<=1024 else 1.0
    for r in(0,1,3):
        if str(r) not in D:
            try:D[str(r)]=run(im,r,s)
            except Exception as e: D[str(r)]=[];print(f,r,repr(e)[:100])
    tot={r:sum(len(x[1]) for x in D[r]) for r in('0','1','3')};best=max(tot,key=tot.get);n0=len(D[best])
    A=np.rot90(im,-int(best));h,w=A.shape[:2];U=np.zeros((h//2+1,w//2+1),np.uint8)
    for x in D[best]: U|=msk(x[0],h,w)
    for s2 in(s*.55,):
        try:
            for x in run(im,int(best),s2):
                m=msk(x[0],h,w)
                if (m&U).sum()<m.sum()*.35: D[best].append(x);U|=m
        except Exception as e: print(f,'2',repr(e)[:100])
    D['v']=2;json.dump(D,open(o,'w'),ensure_ascii=False);print(os.path.basename(f),tot,'+%d'%(len(D[best])-n0),round(time.time()-t,1),flush=True)
