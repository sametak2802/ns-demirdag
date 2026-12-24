# oku.py: gltf -> ham üçgenler (dal.c için). python3 -I oku.py <model> <düğüm> <çıkış klasörü>
import json,sys,os,struct,glob,numpy as np,cv2
K='/home/claude/ext2/phm/'
def oku(ad,dugum,out,zor=''):
    os.makedirs(out,exist_ok=True); k=K+ad+'/'; j=json.load(open(k+'m.gltf')); buf=[np.memmap(k+b['uri'],dtype=np.uint8,mode='r') for b in j['buffers']]
    CT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); n=NC[a['type']]; t=CT[a['componentType']]; s=v.get('byteStride',0)
        if s and s!=n*t().nbytes: return np.stack([np.frombuffer(buf[v['buffer']],t,count=1,offset=o+q*s) for q in range(a['count'])])
        return np.frombuffer(buf[v['buffer']],t,count=a['count']*n,offset=o).reshape(-1,n)
    nd=j['nodes'][dugum]; ms=j['meshes'][nd['mesh']]; bil=[]; f=open(out+'/ag.bin','wb'); P=ms['primitives']; f.write(struct.pack('<i',len(P)))
    alfa={os.path.basename(p)[5:-4]:p for p in glob.glob(k+'alfa_*.png')}
    for pr in P:
        m=j['materials'][pr['material']]; bt=m['pbrMetallicRoughness']['baseColorTexture']; tr=bt.get('extensions',{}).get('KHR_texture_transform',{}); tc=tr.get('texCoord',bt.get('texCoord',0)); uri=j['images'][j['textures'][bt['index']]['source']]['uri']
        ps=acc(pr['attributes']['POSITION']); no=acc(pr['attributes']['NORMAL']); uv=acc(pr['attributes'][f'TEXCOORD_{tc}']).astype(np.float32); ix=acc(pr['indices']).reshape(-1).astype(np.uint32)
        of=np.array(tr.get('offset',[0,0]),np.float32); sc=np.array(tr.get('scale',[1,1]),np.float32); uv=(uv*sc+of).astype(np.float32)
        im=cv2.imread(k+uri)[:,:,::-1]; h,w=im.shape[:2]; al=np.full((h,w),255,np.uint8); an=os.path.basename(uri)
        for q,p in alfa.items():
            if q=='hepsi' or q in an: al=cv2.resize(cv2.imread(p,0),(w,h)); 
        yaprak=1 if al.min()<128 and (len(P)==1 or any(q in m['name'] for q in ('lea','twig'))) or (zor and zor in m['name']) else 0; f.write(struct.pack('<5i',len(ps),len(ix)//3,w,h,yaprak)); f.write(ps.tobytes()); f.write(no.tobytes()); f.write(uv.tobytes()); f.write(ix.tobytes()); f.write(np.dstack([im,al]).tobytes()); bil.append(dict(ad=m['name'],doku=uri,yaprak=yaprak,n=len(ix)//3)); print(' ',m['name'],len(ix)//3,'yaprak' if yaprak else '',w,h,float(al.mean())/255)
    f.close(); json.dump(bil,open(out+'/bil.json','w'))
if __name__=='__main__': oku(sys.argv[1],int(sys.argv[2]),sys.argv[3])
