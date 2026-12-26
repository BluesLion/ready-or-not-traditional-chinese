# 滅火器圓貼紙、出口燈牌、急救箱
from batch4 import *
def disc():
    q=Q('Kitchen_Signage_B',0,0,.5,1.0);A=q.p.A;W=(196,196,196)
    for cx,cy,rad,base,band,name,nc,L in((387,891,112,(203,20,42),(840,892),'CO₂',W,['適用於','易燃液體與','電氣火災']),(640,893,110,(0,84,168),(832,886),'泡沫',(0,84,168),['適用於汽油、機油','與其他易燃液體火災','不可用於','電氣火災']),(895,896,111,(203,20,42),(846,897),'濕化學藥劑',(203,20,42),['適用於動物脂肪','與植物油火災','不可用於','電氣火災'])):
        yy,xx=np.mgrid[0:512,0:512];r2=(xx*2-cx)**2+(yy*2-cy)**2;ins=r2<(rad-.5)**2
        top=ins&(yy*2<band[0]-2);bot=ins&(yy*2>band[1]+3);mid=ins&(yy*2>band[0]+4)&(yy*2<band[1]-3)
        dark=cv2.dilate((A.max(2)<75).astype(np.uint8),np.ones((3,3),np.uint8))>0
        A[top&~dark]=base;A[bot]=base
        # 手寫編號邊緣混色保留，只清淺色字
        lt=top&(A.min(2)>90);A[lt]=base
        if name!='CO₂': A[mid&~dark]=np.median(A[band[0]//2+4:band[0]//2+8,(cx-90)//2:(cx-70)//2].reshape(-1,3),0);q.t((cx-98,band[0],cx+98,band[1]),name,34 if len(name)>3 else 40,nc,w='Black')
        q.t((cx-60,790,cx+60,812),'本滅火器　編號',15,W,w='Black')
        big=len(L)==3;q.t((cx-92,band[1]+6,cx+92,cy+rad-8),L,25 if big else 20.5,W,w='Black',lh=1.22)
    q.save()
def rot_txt(shape,cx,cy,s,px,xs,cw):
    L=Image.new('L',(shape[1]*S,shape[0]*S),0);g=glyph(s,px,'Bold',xs).transpose(Image.ROTATE_270 if cw else Image.ROTATE_90);L.paste(255,(int(cx*S-g.size[0]/2),int(cy*S-g.size[1]/2)),g);return np.asarray(L.resize((shape[1],shape[0]),Image.LANCZOS)).astype(np.float32)[...,None]/255
def exits():
    for n in('T_Exit_01_D','T_Exit_01_E'):
        A=np.asarray(Image.open(O+n+'.png').convert('RGB')).astype(np.float32).copy();E=n.endswith('E')
        f=256/800
        for y0,y1,cy,cw in((258,648,452,False),(1032,1422,1227,True)):
            X0,X1,Y0,Y1=int(150*f),int(315*f),int(y0*f),int(y1*f)
            if E:
                m=np.zeros(A.shape[:2],np.uint8);m[Y0:Y1,X0:X1]=(A[Y0:Y1,X0:X1].min(2)>105);m=cv2.dilate(m,np.ones((5,5),np.uint8));A=cv2.inpaint(A.astype(np.uint8),m,5,cv2.INPAINT_TELEA).astype(np.float32);c=255
            else: A[Y0:Y1,X0:X1]=np.median(A[Y0:Y1,X0:X0+3].reshape(-1,3),0);c=np.array([222,220,222],np.float32)
            M=rot_txt(A.shape,235*f,cy*f,'出口',50,1.05,cw);A=A*(1-M)+c*M
        Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(OUT+n+'.png')
def aid():
    n='T_FirstAid_D@StorageHouse';A=np.asarray(Image.open(O+n+'.png').convert('RGB')).astype(np.float32).copy();B=(20,88,140)
    def put(r,s,px,c,xs=1.0):
        x0,y0,x1,y1=[v//2 for v in r];A[y0:y1,x0:x1]=np.median(np.concatenate([A[y0,x0:x1],A[y1-1,x0:x1]]),0);M=rot_txt(A.shape,(x0+x1)/2,(y0+y1)/2,s,px/2,xs,False);A[:]=A*(1-M)+np.array(c,np.float32)*M
    put((180,626,220,924),'急救箱',42,B,1.6);put((224,680,240,884),'職業安全衛生標準',14,B)
    K=(30,30,30)
    put((848,880,866,962),'緊急聯絡',18,K)
    for x,s in((884,'警察'),(905,'消防'),(926,'救護車'),(947,'醫院'),(968,'警報'),(989,'電力')): put((x-7,950,x+7,1000),s,15,K)
    Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(OUT+n+'.png')
if __name__=='__main__': disc();exits();aid()
