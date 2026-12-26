import struct
# 解析 UE5 cooked .uasset 摘要，修正 uexp 長度變動
class P:
    def __init__(s,b): s.b=bytearray(b);s.p=0
    def i(s): v=struct.unpack_from('<i',s.b,s.p)[0]; s.p+=4; return v
    def q(s): v=struct.unpack_from('<q',s.b,s.p)[0]; s.p+=8; return v
    def s(s):
        n=s.i(); a=s.p; s.p+= n if n>=0 else -2*n; return bytes(s.b[a:s.p])
def info(b,show=True):
    r=P(b); d={}
    d['tag']=r.i(); d['leg']=r.i(); d['ue3']=r.i(); d['ue4']=r.i(); d['ue5']=r.i(); d['lic']=r.i()
    n=r.i(); r.p+=20*n; d['hdr_pos']=r.p; d['hdr']=r.i(); d['pkg']=r.s(); d['flags']=r.i()&0xffffffff
    d['names']=(r.i(),r.i()); d['softobj']=(r.i(),r.i()); 
    d['gather']=(r.i(),r.i()); d['exp']=(r.i(),r.i()); d['imp']=(r.i(),r.i()); d['rest']=r.p
    return d,r
if __name__=='__main__':
    for n in ['W_Options_Gameplay_UE5.uasset','Content_Blueprints_Widgets_Menus_Options_W_InitialOptions_Language.uasset']:
        b=open('x/'+n,'rb').read(); u=len(open('x/'+n[:-6]+'uexp','rb').read()); d,r=info(b); print(n,len(b),u,d); 
        tot=len(b)+u
        print('bulkstart cand',[hex(i) for i in range(0,d['names'][1]+0) if struct.unpack_from('<q',b,i)[0] in(tot-4,tot)])
        nx,ex=d['exp']; esz=None
        end=[x for x in (struct.unpack_from('<i',b,i)[0] for i in range(d['rest'],d['names'][1]-3)) if ex<x<=len(b)]
        for sz in (96,100,104,112,108,92):
            ok=0;pos=len(b)
            for off in range(20,sz-15):
                try: v=[struct.unpack_from('<qq',b,ex+j*sz+off) for j in range(nx)]
                except: break
                if v and v[0][1]==len(b) and all(v[j][0]+v[j][1]==v[j+1][1] for j in range(nx-1)): print('entry size',sz,'serialsize at',off,'last end',v[-1][0]+v[-1][1],'tot',tot,v[:3],v[-1])
