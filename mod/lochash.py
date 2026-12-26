import struct,zlib
# UE FTextKey 雜湊（CityHash64，僅 32 字元金鑰）與來源字串 CRC
M=(1<<64)-1;k2=0x9ae16a3b2f90404f
rot=lambda v,s:((v>>s)|(v<<(64-s)))&M
f=lambda b,i:struct.unpack_from('<Q',b,i)[0]
bs=lambda v:int.from_bytes(v.to_bytes(8,'little'),'big')
def key(k):
    s=k.encode('utf-16le');n=len(s);assert 33<=n<=64;mul=(k2+n*2)&M
    a=f(s,0)*k2&M;b=f(s,8);c=f(s,n-24);d=f(s,n-32);e=f(s,16)*k2&M;ff=f(s,24)*9&M;g=f(s,n-8);h=f(s,n-16)*mul&M
    u=(rot((a+g)&M,43)+(rot(b,30)+c)*9)&M;v=(((a+g)&M^d)+ff+1)&M
    w=(bs((u+v)*mul&M)+h)&M;x=(rot((e+ff)&M,42)+c)&M;y=((bs((v+w)*mul&M)+g)*mul)&M;z=(e+ff+c)&M
    a=(bs(((x+z)*mul+y)&M)+b)&M;q=((z+a)*mul+d+h)&M;b=(q^(q>>47))*mul&M
    r=(b+x)&M;return ((r&0xffffffff)+(r>>32)*23)&0xffffffff
def src(s): return zlib.crc32(s.encode('utf-32le'))
