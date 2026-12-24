# dag_yap.py: 1) sivri dağları doğal yamaca çevir  2) ufuktaki sıradağlar: Kaçkarların gerçek yükseklik verisi (SRTM, Mapzen Terrain Tiles)
import json,base64,zlib,subprocess,os,numpy as np,cv2
R='/home/claude/oyun/'; N=1024; M=N*N
j=json.load(open(R+'yedek/yer_11.json')); q=np.frombuffer(zlib.decompress(base64.b64decode(j['b'])),np.uint8); d=(q[:M].astype(np.int64)|(q[M:].astype(np.int64)<<8)).reshape(N,N); d[:,0]=np.cumsum(d[:,0]); H=(np.cumsum(d,1)&65535)/65535*j['r']+j['o']; H=H.astype(np.float32)
yol=cv2.imread(R+'dag/assets/yer2.jpg'); road=cv2.GaussianBlur((yol[...,2]>40).astype(np.float32),(0,0),5); H0=H.copy()
K=np.clip(1-road*6,0,1).astype(np.float32); K*=np.clip((H-6)/14,0,1); hb=cv2.GaussianBlur(H,(0,0),3.5); gy,gx=np.gradient(hb,1.5); eg=cv2.GaussianBlur(cv2.erode(np.hypot(gx,gy).astype(np.float32),np.ones((5,5),np.uint8)),(0,0),1.5); K*=np.clip((eg-.16)/.30,0,1); K[:8]=K[-8:]=0; K[:,:8]=K[:,-8:]=0; H.tofile('/tmp/H.bin'); K.tofile('/tmp/M.bin'); subprocess.run(['/tmp/yumusat',str(N),'1.5','1.35','110'],check=True); Hk=np.fromfile('/tmp/H2.bin',np.float32).reshape(N,N); sar=H-cv2.GaussianBlur(H,(0,0),5); fr=np.clip(np.abs(Hk-H)/6,0,1); Hk=Hk+np.clip(sar,-5,5)*.35*fr; Hk.astype(np.float32).tofile('/tmp/H2.bin'); subprocess.run(['/tmp/damla',str(N),'900000','7'],check=True); H3=np.fromfile('/tmp/H2.bin',np.float32); H3.tofile('/tmp/H.bin'); subprocess.run(['/tmp/yumusat',str(N),'1.5','1.7','6'],check=True); H=np.fromfile('/tmp/H2.bin',np.float32).reshape(N,N)
H=np.clip(H,cv2.erode(H0,np.ones((13,13),np.uint8))-6,cv2.dilate(H0,np.ones((13,13),np.uint8))+3)
for a in (H,H.T): a[:8]=a[8]; a[-8:]=a[-9]
f=lambda h: np.prod([1/(1+np.clip(cv2.GaussianBlur(h,(0,0),q)-h,0,None)/(q*1.5*w)) for q,w in ((2.5,1.6),(8,1.3),(22,1.2))],axis=0); y2=cv2.imread(R+'yedek/yer2_11.jpg').astype(np.float32); y2[...,1]*=np.clip(f(H)/f(H0),.4,1.8); cv2.imwrite(R+'dag/assets/yer2.jpg',np.clip(y2,0,255).astype(np.uint8),[1,90])
gy,gx=np.gradient(H,1.5); s=np.hypot(gx,gy); gy,gx=np.gradient(H0,1.5); s0=np.hypot(gx,gy); print('eğim %99.5',np.percentile(s0,99.5),np.percentile(s,99.5),'en çok fark',np.abs(H-H0).max(),'tepe',H0.max(),H.max(),'değişen %.2f'%(np.abs(H-H0)>.5).mean())
k=np.round((H-j['o'])/j['r']*65535).astype(np.int64); e=k.copy(); e[:,1:]=k[:,1:]-k[:,:-1]; e[1:,0]=k[1:,0]-k[:-1,0]; e&=65535; b=np.concatenate([(e&255).astype(np.uint8).ravel(),(e>>8).astype(np.uint8).ravel()]); j2=dict(j); j2['b']=base64.b64encode(zlib.compress(b.tobytes(),9)).decode(); json.dump(j2,open(R+'dag/assets/yer.json','w')); np.save('/tmp/H.npy',H)
# --- ufuk
D='/home/claude/ext2/dem/'; Z=11; lat,lon=40.835,41.16; n=2**Z; xt=(lon+180)/360*n; yt=(1-np.log(np.tan(np.radians(lat))+1/np.cos(np.radians(lat)))/np.pi)/2*n; S=5; x0,y0=int(xt)-S//2,int(yt)-S//2; A=np.zeros((S*256,S*256),np.float32)
for a in range(S):
    for c in range(S):
        p=f'{D}{Z}_{x0+c}_{y0+a}.png'
        if not os.path.exists(p): subprocess.run(['curl','-s','-f','--retry','3','-m','60','-o',p,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x0+c}/{y0+a}.png'],check=True)
        t=cv2.imread(p).astype(np.float32); A[a*256:a*256+256,c*256:c*256+256]=t[...,2]*256+t[...,1]+t[...,0]/256-32768
print('dem',A.min(),A.max()); cx,cy=(xt-x0)*256,(yt-y0)*256
NA,NR=384,56; ang=np.arange(NA)/NA*2*np.pi; rr=900*np.power(7600/900,np.arange(NR)/(NR-1)); px=16. # 1 dem pikseli = 16 m
def orn(im,X,Y): return cv2.remap(im,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def yuk(r,a): return orn(A,cx+np.cos(a)*r/px,cy+np.sin(a)*r/px)
G=cv2.GaussianBlur(A,(0,0),1.0); A=G; rg,ag=np.meshgrid(rr,ang); h=yuk(rg,ag); base=np.percentile(h,12); h=(h-base)*.30; f=np.clip((rg-900)/1500,0,1); f=f*f*(3-2*f); h=h*f-70*(1-f); print('ufuk boy',h.min(),h.max())
# ayrıntılı normal + açıklık (kutupsal, 1536x224)
WA,WR=1536,224; an2=(np.arange(WA)+.5)/WA*2*np.pi; r2=900*np.power(7600/900,(np.arange(WR)+.5)/WR); rg2,ag2=np.meshgrid(r2,an2); X=cx+np.cos(ag2)*rg2/px; Y=cy+np.sin(ag2)*rg2/px; gy,gx=np.gradient(A,px); nx,ny=-orn(gx,X,Y)*.30,-orn(gy,X,Y)*.30; l=np.sqrt(1+nx*nx+ny*ny); ao=orn(A-cv2.GaussianBlur(A,(0,0),7),X,Y)/170*.5+.62; im=np.dstack([np.clip(ao,0,1),ny/l*.5+.5,nx/l*.5+.5]); cv2.imwrite(R+'dag/assets/ufuk.webp',(np.clip(im,0,1)*255).astype(np.uint8).transpose(1,0,2),[cv2.IMWRITE_WEBP_QUALITY,84])
hi=np.round((h-h.min())/(h.max()-h.min())*65535).astype('<u2'); json.dump(dict(na=NA,nr=NR,r0=900,r1=7600,o=float(h.min()),b=float(h.max()-h.min()),h=base64.b64encode(hi.tobytes()).decode()),open(R+'dag/assets/ufuk.json','w')); print(os.path.getsize(R+'dag/assets/ufuk.webp')//1024,os.path.getsize(R+'dag/assets/ufuk.json')//1024,'KB')
