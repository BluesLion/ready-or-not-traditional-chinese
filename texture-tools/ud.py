import json,cv2,glob,os,numpy as np,sys
from rapidocr_onnxruntime import RapidOCR
R=RapidOCR();C=R.text_cls
k=int(sys.argv[1])
for f in sorted(glob.glob('zh/*.png'))[k::2]:
    n=os.path.basename(f)[:-4];im=cv2.imread(f'all/{n}.png');D=json.load(open(f'roc/{n}.json'));D.pop('v',0);z=cv2.imread(f)
    df=np.abs(im.astype(int)-z).max(2)>12
    for r in D:
        I=im if r=='0' else np.ascontiguousarray(np.rot90(im,-1 if r=='1' else 1)) ; J=df if r=='0' else np.rot90(df,-1 if r=='1' else 1)
        cr=[];ix=[]
        for i,(p,t,c) in enumerate(D[r]):
            p=np.float32(p);w=np.linalg.norm(p[1]-p[0]);h=np.linalg.norm(p[3]-p[0])
            if h<9 or w<h*1.5 or len(t)<4: continue
            x0,y0=np.maximum(p.min(0),0).astype(int);x1,y1=p.max(0).astype(int)
            if J[y0:y1,x0:x1].size==0 or J[y0:y1,x0:x1].mean()<.04: continue
            M=cv2.getPerspectiveTransform(p,np.float32([[0,0],[w,0],[w,h],[0,h]]));cr.append(cv2.warpPerspective(I,M,(int(w),int(h))));ix.append(i)
        if not cr: continue
        res=C(cr)[1]
        bad=[(ix[j],D[r][ix[j]][1][:26],round(float(s),2)) for j,(l,s) in enumerate(res) if l=='180' and s>.9]
        if bad: print(json.dumps([n,r,[b[0] for b in bad],len(cr)]),flush=True)
