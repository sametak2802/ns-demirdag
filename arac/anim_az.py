# animasyon: gereksiz anahtarları at, dönüşü 16 bit yap, küçült (/tmp/anim_e.glb -> dag/assets/anim.glb.json)
import json,struct,numpy as np,sys; sys.path.insert(0,'/home/claude/oyun/arac'); from sikis import sik
src=sys.argv[1] if len(sys.argv)>1 else '/tmp/anim_e.glb'
b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); bn=struct.unpack('<I',b[20+n:24+n])[0]; B=b[28+n:28+n+bn]
T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def al(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k=K[a['type']]; t=T[a['componentType']]; st=v.get('byteStride',k*np.dtype(t).itemsize); x=np.frombuffer(B,np.uint8)[o+np.arange(a['count'])[:,None]*st+np.arange(k*np.dtype(t).itemsize)[None]].copy().view(t).reshape(-1,k)
    if a.get('normalized'): x=np.maximum(x.astype(np.float32)/np.iinfo(t).max,-1)
    return x.astype(np.float32) if t!=np.uint16 else x
def az(t,x,tol,rot):
    N=len(t); keep=[0]; i=0
    while i<N-1:
        j=i+1
        while j+1<N:
            q=j+1; u=((t[i+1:q]-t[i])/(t[q]-t[i]))[:,None]; y=x[i]*(1-u)+x[q]*u
            if rot: y/=np.linalg.norm(y,axis=1,keepdims=True); e=2*np.arccos(np.clip(np.abs((y*x[i+1:q]).sum(1)),0,1)).max()
            else: e=np.abs(y-x[i+1:q]).max()
            if e>tol: break
            j=q
        keep.append(j); i=j
    return keep
out=bytearray(); V=[]; AC=[]; cache={}
def koy(x,typ,ct,norm=False,mm=False):
    key=(x.tobytes(),typ,ct)
    if key in cache: return cache[key]
    while len(out)%4: out.append(0)
    V.append(dict(buffer=0,byteOffset=len(out),byteLength=x.nbytes)); a=dict(bufferView=len(V)-1,componentType=ct,count=len(x),type=typ)
    if norm: a['normalized']=True
    if mm: a['min']=[float(x.min())]; a['max']=[float(x.max())]
    out.extend(x.tobytes()); AC.append(a); cache[key]=len(AC)-1; return len(AC)-1
k0=k1=0
for an in g['animations']:
    S=[]
    for c in an['channels']:
        s=an['samplers'][c['sampler']]; t=al(s['input'])[:,0]; x=al(s['output']).copy(); p=c['target']['path']; rot=p=='rotation'
        if rot:
            x/=np.linalg.norm(x,axis=1,keepdims=True)
            for r in range(1,len(x)):
                if (x[r]*x[r-1]).sum()<0: x[r]*=-1
        k=az(t,x,.0065 if rot else .0012,rot) if len(t)>2 else list(range(len(t))); k0+=len(t); k1+=len(k); t=t[k]; x=x[k]; ti=koy((np.round(t*3840)/3840).astype(np.float32),'SCALAR',5126,mm=True)
        o=koy(np.round(np.clip(x,-1,1)*32767).astype(np.int16),'VEC4',5122,True) if rot else koy(x.astype(np.float32),'VEC3',5126); S.append(dict(input=ti,output=o,interpolation='LINEAR')); c['sampler']=len(S)-1
    an['samplers']=S
assert not any('mesh' in x or 'skin' in x for x in g['nodes']), 'ağ var'
for k in('meshes','materials','skins'): g.pop(k,None)
while len(out)%4: out.append(0)
g['accessors']=AC; g['bufferViews']=V; g['buffers']=[dict(byteLength=len(out))]; j=json.dumps(g,separators=(',',':')).encode(); j+=b' '*((4-len(j)%4)%4)
open('/tmp/anim_k.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(out))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(out),0x004E4942)+out)
d,a,c=sik('/tmp/anim_k.glb'); s=json.dumps(d,separators=(',',':')); open('/home/claude/oyun/dag/assets/anim.glb.json','w').write(s); print('anahtar',k0,'->',k1,'; anim',a//1024,'->',len(s)//1024,'KB')
