# GLB ikili bölümünü kayıpsız küçült: bileşen farkı + bayt düzlemi + deflate. Çıktı {"z": base64, "h": glb başı, "m": tarif, "n": bayt}
import numpy as np, zlib, struct, json, base64, sys
BY={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def sik(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); bn=struct.unpack('<I',b[20+n:24+n])[0]; B=np.frombuffer(b[28+n:28+n+bn],np.uint8); cov=np.zeros(bn,bool); out=[]; m=[]
    for a in g['accessors']:
        if 'bufferView' not in a: continue
        v=g['bufferViews'][a['bufferView']]; s=BY[a['componentType']]; k=NC[a['type']]; st=v.get('byteStride',s*k); o=v.get('byteOffset',0)+a.get('byteOffset',0); c=a['count']
        if cov[o]: continue
        idx=o+np.arange(c)[:,None]*st+np.arange(s*k)[None]; cov[idx.ravel()]=True; D=B[idx].reshape(c,k,s); t={1:np.uint8,2:np.uint16,4:np.uint32}[s]; X=D.copy().view(t)[:,:,0] # c x k
        d=np.empty_like(X); d[0]=X[0]; d[1:]=X[1:]-X[:-1]; bits=s*8; sg=d>>(bits-1); z=((d<<1)&t(~t(0)))^(t(0)-sg) # zigzag
        z=z.T.copy() # k x c
        for q in range(s): out.append(((z>>(8*q))&0xff).astype(np.uint8).tobytes())
        m+= [o,st,c,k,s]
    r=B[~cov]; assert not r.any(), 'dolgu dışı veri'
    J=json.dumps(g,separators=(',',':')).encode(); Z=zlib.compress(J+b''.join(out),9); return dict(z=base64.b64encode(Z).decode(),J=len(J),m=m,n=bn), len(b), len(Z)
if __name__=='__main__':
    for f in sys.argv[1:]:
        d,a,c=sik(f); s=json.dumps(d,separators=(',',':')); print(f,a//1024,'->',c//1024,'KB; json',len(s)//1024,'(eski',a*4//3//1024,')')
