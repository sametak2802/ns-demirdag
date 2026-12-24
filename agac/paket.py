# paket.py: taranmış ağaçları oyuna paketler -> dag/assets/ag_*.webp, agac.json, agac_g.webp (gövde katmanları)
import subprocess,json,os,sys,base64,numpy as np,cv2
A='/home/claude/oyun/agac/'; T='/tmp/ag/'; CIK='/home/claude/oyun/dag/assets/'; K='/home/claude/ext2/phm/'
sys.path.insert(0,A); import oku
# ad: (model, düğüm, küme, atlas, ysc, ince, kart, ölçek, gövde hedefleri{parça:üçgen}, atlanacak parçalar, yaprak renk çarpanı, yaprak soğurma)
L={
 'cam0':('pine_tree_01',0,64,1536,1.4,.02,2,.80,{0:500,1:700},[3],(.66,.86,.66),.55,64),
 'cam1':('fir_tree_01',1,52,1536,1.4,.02,2,.95,{0:500,1:600},[3],(.62,.74,.72),.55,52),
 'kar0':('fir_tree_01',0,64,1536,1.4,.02,2,.72,{0:500,1:700},[3],(.58,.72,.74),.55,64),
 'mese0':('island_tree_02',0,70,1536,1.1,.012,2,2.6,{0:900,2:1500},[],(.80,1,.88),.6,42),
 'mese1':('island_tree_01',0,74,1536,1.1,.012,2,1.9,{0:900,2:1800},[],(.80,1,.88),.6,44),
 'hus0':('tree_small_02',0,64,1536,1.2,.010,2,2.05,{0:900,2:700},[],(1,1,1),.6,44),
 'col0':('searsia_burchellii',0,42,1024,1.2,.010,2,1.75,{1:1300},[],(1,1,1),.6,28),
 'col1':('searsia_burchellii',1,20,1024,1.2,.010,2,1.5,{1:900},[],(1,1,1),.6,18),
 'col2':('quiver_tree_01',0,0,16,1,.0,0,1.5,{0:900,1:1500},[],(1,1,1),.6,0),
 'kuru0':('island_tree_02',0,22,1024,1.1,.012,2,1.35,{0:1100},[1],(.8,.78,.78),.4,0,'branches'),
 'gen0':('fir_sapling',0,44,1536,1.4,.012,2,5.4,{0:360},[],(.50,.56,.56),.55,60),
 'gen1':('fir_sapling',1,38,1024,1.4,.012,2,5.6,{0:340},[],(.48,.56,.58),.55,50),
 'cal0':('searsia_lucida',1,14,1024,1.1,.006,2,.95,{1:400,0:400},[],(1,1,1),.6,0),
 'cal1':('shrub_02',0,8,512,1.1,.5,2,.95,{},[],(1,1,1),.6,0),
 'cal2':('shrub_02',2,8,512,1.1,.5,2,.95,{},[],(1,1,1),.6,0),
 'cal3':('wild_rooibos_bush',0,9,512,1.1,.5,2,1.7,{},[],(1,1,1),.6,0),
 'egr0':('fern_02',0,10,512,.7,.5,1,1.35,{},[],(1,1,1),.6,0),
 'fid0':('fir_sapling',0,9,512,1.1,.5,2,1.5,{},[],(1,1,1),.55,0),
}
BUY={'cam0':1.7,'cam1':1.7,'kar0':1.6,'hus0':1.45,'gen0':1.35,'gen1':1.35,'fid0':1.2,'col0':1.3,'col1':1.2}
def kart_oku(p):
    s=open(p).read().split('\n'); h=s[0].split(); n=int(h[0]); R=[list(map(float,x.split())) for x in s[1:n+1]]; g=s[n+1].split()[1:]; gx,gy,gz=map(int,g[:3]); G=np.fromfile('/tmp/ag/aog.bin',np.float32).reshape(gz,gy,gx); return float(h[1]),list(map(float,h[2:5])),R,(G,float(g[3]),np.array(list(map(float,g[4:7]))))
def doldur(a,al,n=9): # saydam yerlere komşu rengi yay
    P=[(a*al[...,None],al)]
    for _ in range(n): c,w=P[-1]; P.append((cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(w,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
    r=P[-1][0]/np.maximum(P[-1][1][...,None],1e-6)
    for c,w in reversed(P[:-1]): u=cv2.resize(r,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_LINEAR); k=np.clip(w*8,0,1)[...,None]; r=c/np.maximum(w[...,None],1e-6)*k+u*(1-k)
    return r
def okt(n): # oktahedral
    s=np.abs(n).sum(-1,keepdims=True); n=n/np.maximum(s,1e-6); x,y,z=n[...,0],n[...,1],n[...,2]; ax=np.where(y<0,(1-np.abs(z))*np.sign(x+1e-9),x); az=np.where(y<0,(1-np.abs(x))*np.sign(z+1e-9),z); return np.dstack([ax,az])*.5+.5
q16=lambda a,s:np.clip(np.round(np.asarray(a)/s*32767),-32767,32767).astype('<i2'); b64=lambda a:base64.b64encode(a.tobytes()).decode()
def kirp(al,x,y,w,h): # saydam köşeleri kes -> 8 köşeli kart (kart yerel -1..1)
    m=al[y:y+h,x:x+w]>.12; ys,xs=np.nonzero(m)
    if len(xs)==0: return None
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; px=(xs+.5-x0)/(x1-x0); py=(ys+.5-y0)/(y1-y0); k=[min((a+b).min(),.98)*.97 for a,b in ((px,py),(1-px,py),(1-px,1-py),(px,1-py))]
    P=[(0,k[0]),(k[0],0),(1-k[1],0),(1,k[1]),(1,1-k[2]),(1-k[2],1),(k[3],1),(0,1-k[3])] # köşe kesimleri aynı kenarda çakışmasın
    r=[]
    for a,b in P: a=x0+a*(x1-x0); b=y0+b*(y1-y0); r.append((a+x,b+y,(a/w*2-1),(1-b/h*2)))
    return r
KATMAN=[]
def katman(ad,uri):
    k=(ad,uri)
    if k not in KATMAN: KATMAN.append(k)
    return KATMAN.index(k)
def yalniz(ad,D,bil,mo,ol,hed): # kart yok: bütün ağ gövde malzemesiyle
    subprocess.run([A+'dal',D,'0','16','1','0','0','2'],check=True); subprocess.run(['node',A+'sade.mjs',D,json.dumps(hed)],check=True); G=json.load(open(D+'/geo.json')); V=[];N=[];UV=[];C=[];I=[]
    for g in G: l=katman(mo,bil[g['a']]['doku']); b0=len(V); P=np.array(g['P']).reshape(-1,3)*ol; V+=list(P); N+=list(np.array(g['N']).reshape(-1,3)); UV+=[tuple(t) for t in np.array(g['U']).reshape(-1,2)]; C+=[(0,0,.95,l)]*len(P); I+=[b0+i for i in g['I']]
    V=np.array(V); s=float(np.abs(V).max()); us=float(max(np.abs(UV).max(),1)); print(ad,'ucgen',len(I)//3,'boy',V[:,1].max()); return paketle(V,s,us,0,0,0,[0,V[:,1].max()/2,0],1,N,UV,[],[],C,I)
def paketle(V,s,us,fo,fv,S,mc,ol,N,UV,TU,TV,C,I): return dict(s=s,us=us,fo=fo,fv=fv,S=S,nv=len(V),mc=[round(float(x)*ol,3) for x in mc],p=b64(q16(V,s)),n=b64((np.clip(np.array(N),-1,1)*127).astype(np.int8)),u=b64(q16(UV,us)),tu=b64((np.array(TU[:fv])*127).astype(np.int8)),tv=b64((np.array(TV[:fv])*127).astype(np.int8)),c=b64(np.array([(a*255,b*255,c*255,d) for a,b,c,d in C]).astype(np.uint8)),i=b64(np.array(I).astype('<u2')))
def yap(ad,cizgi=True):
    mo,dug,kum,S,ysc,ince,ck,ol,hed,atla,renk,yk,tek=L[ad][:13]; D=T+ad; print('==',ad,flush=True); oku.oku(mo,dug,D,*L[ad][13:14]); bil=json.load(open(D+'/bil.json'))
    if atla: # parçaları sil
        import struct; b=open(D+'/ag.bin','rb').read(); n=struct.unpack_from('<i',b)[0]; o=4; par=[]
        for i in range(n): nv,nt,w,h,y=struct.unpack_from('<5i',b,o); L_=20+nv*32+nt*12+w*h*4; par.append(b[o:o+L_]); o+=L_
        par=[p for i,p in enumerate(par) if i not in atla]; bil=[p for i,p in enumerate(bil) if i not in atla]; open(D+'/ag.bin','wb').write(struct.pack('<i',len(par))+b''.join(par))
    if ad=='col2': return yalniz(ad,D,bil,mo,ol,hed)
    subprocess.run([A+'dal',D,str(kum),str(S),str(ysc),str(ince/ol),str(ck),'2',str(yk),str(tek),str(BUY.get(ad,1))],check=True); subprocess.run(['node',A+'sade.mjs',D,json.dumps(hed)],check=True)
    yog,mc,R,(AG,av,a0)=kart_oku(D+'/kart.txt'); a=np.fromfile(D+'/renk.bin',np.float32).reshape(S,S,4); n=np.fromfile(D+'/nor.bin',np.float32).reshape(S,S,4); al=a[...,3]
    c=doldur(a[...,:3]*np.array(renk,np.float32),al); c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055); rgba=np.dstack([np.clip(c,0,1),np.clip(al*1.15,0,1)])*255
    cv2.imwrite(CIK+f'ag_{ad}.webp',cv2.cvtColor(rgba.astype(np.uint8),cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,82])
    nn=doldur(n,al); l=np.maximum(np.linalg.norm(nn[...,:3],axis=-1,keepdims=True),1e-5); im=np.dstack([nn[...,:2]/l*.5+.5,np.clip(nn[...,3:],0,1)]); im=cv2.resize(im,(S//2,S//2),interpolation=cv2.INTER_AREA); cv2.imwrite(CIK+f'ag_{ad}_n.webp',(np.clip(im,0,1)*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86])
    V=[];UV=[];C=[];I=[];N=[];TU=[];TV=[]; kars=0; mc3=np.array(mc); tr=np.random.RandomState(4)
    def ao(p): q=np.clip(((p-a0)/av).astype(int),0,np.array(AG.shape[::-1])-1); return float(AG[q[2],q[1],q[0]])
    for r in R:
        k=int(r[0]); ce=np.array(r[1:4]); u=np.array(r[4:7]); v=np.array(r[7:10]); nm=np.array(r[10:13]); x,y,w,h=map(int,r[13:17]); q=kirp(al,x,y,w,h)
        if not q: continue
        hw=r[17]/2; hh=r[18]/2; b0=len(V); u=u*(-1 if tek and tr.rand()<.5 else 1)
        if np.dot(np.cross(u,v),nm)<0: ayn=-1
        else: ayn=1
        dis=np.array([mc[0]*.3,ce[1],mc[2]*.3]); kars+=1
        P=[ce+u*a*hw+v*b*hh for _,_,a,b in q]; uz=[np.linalg.norm((p-dis)*[1,.3,1]) for p in P]; mx=max(uz) or 1
        for (tx,ty,_,_),p,l in zip(q,P,uz):
            sn=(p-mc3)*[1,.8,1]+[0,.35,0]; sn=sn/np.linalg.norm(sn); V.append(p*ol); UV.append((tx/S,ty/S)); C.append((min(l/mx,1),(k*.618)%1,min(ao(p)*1.15,1),255)); N.append(sn); TU.append(u); TV.append(v*1.0 if ayn>0 else v*1.0)
        for i in range(1,7): I+= [b0,b0+i,b0+i+1]
    fo=len(I); G=json.load(open(D+'/geo.json')); fv=len(V)
    for g in G:
        l=katman(mo,bil[g['a']]['doku']); b0=len(V); P=np.array(g['P']).reshape(-1,3)*ol; V+=list(P); N+=list(np.array(g['N']).reshape(-1,3)); UV+=[tuple(t) for t in np.array(g['U']).reshape(-1,2)]; C+=[(min(np.hypot(p[0],p[2])/(4*ol),1)*.4,0,min(ao(p/ol)*1.1+.08,1),l) for p in P]; TU+=[(0,0,0)]*len(P); TV+=[(0,0,0)]*len(P); I+=[b0+i for i in g['I']]
    V=np.array(V); s=float(np.abs(V).max()); uv=np.array(UV); us=float(max(np.abs(uv).max(),1)); print(ad,'kart',kars,'kose',len(V),'ucgen',len(I)//3,'boy %.1f en %.1f'%(V[:,1].max(),np.abs(V[:,[0,2]]).max()*2),[os.path.getsize(CIK+f'ag_{ad}{e}.webp')//1024 for e in ('','_n')],'KB',flush=True)
    return paketle(V,s,us,fo,fv,S,mc,ol,N,uv,TU,TV,C,I)
if __name__=='__main__':
    J=json.load(open(A+'agac.json')) if os.path.exists(A+'agac.json') else {}
    KATMAN=[tuple(x) for x in J.get('_k',[])]
    for ad in (sys.argv[1:] or L): J[ad]=yap(ad)
    J['_k']=KATMAN; json.dump(J,open(A+'agac.json','w')); print(len(KATMAN),'katman',KATMAN,os.path.getsize(A+'agac.json')//1024,'KB')
