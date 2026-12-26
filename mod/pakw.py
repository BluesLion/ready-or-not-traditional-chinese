import struct,hashlib
def fs(s):
    return struct.pack('<i',len(s)+1)+s.encode()+b'\0' if s.isascii() else struct.pack('<i',-(len(s)+1))+s.encode('utf-16le')+b'\0\0'
def h(path,seed):
    v=(0xcbf29ce484222325+seed)&0xffffffffffffffff
    for b in path.lower().encode('utf-16le'): v=((v^b)*0x100000001b3)&0xffffffffffffffff
    return v
def write(out,mount,files,seed=0x5A48414E):
    f=open(out,'wb'); enc=b''; loc={}; 
    for n,d in sorted(files.items()):
        off=f.tell(); f.write(struct.pack('<qqqI',0,len(d),len(d),0)+hashlib.sha1(d).digest()+struct.pack('<BI',0,0)); f.write(d)
        loc[n]=len(enc); enc+=struct.pack('<III',(1<<31)|(1<<30)|(1<<29),off,len(d))
    ph=struct.pack('<i',len(files))+b''.join(struct.pack('<Qi',h(n,seed),loc[n]) for n in files)+struct.pack('<i',0)
    dirs={'/':{}}
    for n in files:
        p=n.split('/'); 
        for i in range(1,len(p)): dirs.setdefault('/'.join(p[:i])+'/',{})
        dirs['/'.join(p[:-1])+'/' if len(p)>1 else '/'][p[-1]]=loc[n]
    fd=struct.pack('<i',len(dirs))+b''.join(fs(k)+struct.pack('<i',len(v))+b''.join(fs(a)+struct.pack('<i',o) for a,o in v.items()) for k,v in sorted(dirs.items()))
    def idx(io):
        a=fs(mount)+struct.pack('<iQ',len(files),seed); L=len(a)+4+36+4+36+4+len(enc)+4
        po=io+L; fo=po+len(ph)
        return a+struct.pack('<iqq',1,po,len(ph))+hashlib.sha1(ph).digest()+struct.pack('<iqq',1,fo,len(fd))+hashlib.sha1(fd).digest()+struct.pack('<i',len(enc))+enc+struct.pack('<i',0)
    io=f.tell(); x=idx(io); f.write(x+ph+fd)
    f.write(b'\0'*16+b'\0'+struct.pack('<IIqq',0x5A6F12E1,11,io,len(x))+hashlib.sha1(x).digest()+b'\0'*160); f.close()
