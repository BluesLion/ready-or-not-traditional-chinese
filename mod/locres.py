import struct
MAGIC=bytes.fromhex('0e147475674a03fc4a15909dc3377f1b')
def rs(b,p):
    n,=struct.unpack_from('<i',b,p);p+=4
    if n<0: return b[p:p-2*n-2].decode('utf-16le','surrogatepass'),p-2*n
    if n==0: return '',p
    return b[p:p+n-1].decode('latin1'),p+n
def ws(s):
    if s=='' : return struct.pack('<i',0)
    if s.isascii(): return struct.pack('<i',len(s)+1)+s.encode()+b'\0'
    e=s.encode('utf-16le','surrogatepass'); return struct.pack('<i',-(len(e)//2+1))+e+b'\0\0'
def parse(b):
    assert b[:16]==MAGIC; v=b[16]; off,=struct.unpack_from('<q',b,17); p=25
    cnt,=struct.unpack_from('<I',b,p);p+=4; nns,=struct.unpack_from('<I',b,p);p+=4
    ns=[]
    for _ in range(nns):
        h,=struct.unpack_from('<I',b,p);p+=4; name,p=rs(b,p); n,=struct.unpack_from('<I',b,p);p+=4; ks=[]
        for _ in range(n):
            kh,=struct.unpack_from('<I',b,p);p+=4; k,p=rs(b,p); sh,ix=struct.unpack_from('<Ii',b,p);p+=8; ks.append((kh,k,sh,ix))
        ns.append((h,name,ks))
    assert p==off,(p,off)
    n,=struct.unpack_from('<i',b,p);p+=4; st=[]
    for _ in range(n):
        s,p=rs(b,p); r,=struct.unpack_from('<i',b,p);p+=4; st.append((s,r))
    assert p==len(b),(p,len(b))
    return dict(v=v,cnt=cnt,ns=ns,st=st)
def build(o):
    x=struct.pack('<II',o['cnt'],len(o['ns']))
    out=[x]
    for h,n,ks in o['ns']:
        out.append(struct.pack('<I',h)+ws(n)+struct.pack('<I',len(ks)))
        for kh,k,sh,ix in ks: out.append(struct.pack('<I',kh)+ws(k)+struct.pack('<Ii',sh,ix))
    body=b''.join(out); s=b''.join([struct.pack('<i',len(o['st']))]+[ws(a)+struct.pack('<i',r) for a,r in o['st']])
    return MAGIC+bytes([o['v']])+struct.pack('<q',25+len(body))+body+s
def todict(o): return {(n,k):(o['st'][ix][0],sh) for h,n,ks in o['ns'] for kh,k,sh,ix in ks}
