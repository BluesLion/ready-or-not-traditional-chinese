import struct,io,sys
class R:
    def __init__(s,b): s.b=b;s.p=0
    def u(s,f):
        v=struct.unpack_from('<'+f,s.b,s.p); s.p+=struct.calcsize('<'+f); return v[0] if len(v)==1 else v
    def s(s):
        n=s.u('i')
        if n<0: r=s.b[s.p:s.p-2*n].decode('utf-16le')[:-1]; s.p-=2*n
        else: r=s.b[s.p:s.p+n].decode('latin1')[:-1]; s.p+=n
        return r
def load(path):
    f=open(path,'rb'); f.seek(-221,2); d=f.read(221)
    enc=d[16]; m,v,off,sz=struct.unpack_from('<IIqq',d,17)
    comp=[d[61+i*32:93+i*32].rstrip(b'\0').decode() for i in range(5)]
    f.seek(off); r=R(f.read(sz)); mount=r.s(); n=r.u('i'); seed=r.u('Q')
    if r.u('i'): r.p+=36
    fd=r.u('i'); fo,fs=r.u('qq'); r.p+=20
    es=r.u('i'); eb=r.b[r.p:r.p+es]
    f.seek(fo); q=R(f.read(fs)); files={}
    for _ in range(q.u('i')):
        dn=q.s()
        for _ in range(q.u('i')):
            fn=q.s(); files[(mount+dn.lstrip('/') if dn!='/' else mount)+fn]=q.u('i')
    return dict(f=f,enc=enc,v=v,comp=comp,mount=mount,n=n,seed=seed,eb=eb,files=files,off=off)
def entry(pk,o):
    r=R(pk['eb']); r.p=o; x=r.u('I'); cm=(x>>23)&63; bc=(x>>6)&0xffff; bs=x&0x3f
    bs = r.u('I') if bs==0x3f else bs<<11
    of=r.u('I') if x>>31&1 else r.u('q'); us=r.u('I') if x>>30&1 else r.u('q')
    cs=us
    if cm: cs=r.u('I') if x>>29&1 else r.u('q')
    enc=x>>22&1; bl=[]
    hdr=53+(4+16*bc if cm else 0)
    if bc==1 and not enc: bl=[cs]
    elif bc: bl=[r.u('I') for _ in range(bc)]
    return dict(cm=cm,bc=bc,bs=bs,off=of,us=us,cs=cs,enc=enc,bl=bl,hdr=hdr)
import ooz
def read(k,name):
    e=entry(k,k['files'][name]); f=k['f']; f.seek(e['off']+e['hdr'])
    if not e['cm']: return f.read(e['us'])
    out=b''; bs=e['bs'] or e['us']
    for c in e['bl']:
        d=f.read(c); n=min(bs,e['us']-len(out))
        out+= d if c==n else ooz.decompress(d,n)
    return out
import os
P0=os.environ.get('RON_PAK0',r'C:\Program Files (x86)\Steam\steamapps\common\Ready Or Not\ReadyOrNot\Content\Paks\pakchunk0-Windows.pak')
