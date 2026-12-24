# ot2.py: taranmış otlardan çayır kartları -> dag/assets/ot.webp (4x2 göz, göz 512x384 = 0.96 m x 0.72 m)
import sys,json,struct,subprocess,os,numpy as np,cv2
sys.path.insert(0,'/home/claude/oyun/agac'); import oku; from paket import doldur
C={}
def al(m,d): # tek öbek: köşeler
    k=(m,d)
    if k not in C:
        D=f'/tmp/ag/o_{m}_{d}'; oku.oku(m,d,D); b=open(D+'/ag.bin','rb').read(); nv,nt,w,h,y=struct.unpack_from('<5i',b,4); o=24; f=lambda t,n: np.frombuffer(b,t,n,f.o)
        P=np.frombuffer(b,'<f4',nv*3,o).reshape(-1,3); N=np.frombuffer(b,'<f4',nv*3,o+nv*12).reshape(-1,3); U=np.frombuffer(b,'<f4',nv*2,o+nv*24).reshape(-1,2); I=np.frombuffer(b,'<u4',nt*3,o+nv*32); T=b[o+nv*32+nt*12:o+nv*32+nt*12+w*h*4]; C[k]=(P,N,U,I,w,h,T)
    return C[k]
W,H,EN,BOY=512,384,.96,.72
def goz(ad,liste,tohum,renk=(1,1,1)): # liste: (model,[düğümler],adet,ölçek(min,max),yatay yayılım,derinlik)
    r=np.random.RandomState(tohum); par={}
    for m,dg,n,(s0,s1),yay,der in liste:
        for q in range(n):
            P,N,U,I,w,h,T=al(m,dg[r.randint(len(dg))]); s=r.uniform(s0,s1); a=r.uniform(0,6.283); c,k=np.cos(a),np.sin(a); R=np.array([[c,0,k],[0,1,0],[-k,0,c]],np.float32); e=r.uniform(-.16,.16); E=np.array([[np.cos(e),-np.sin(e),0],[np.sin(e),np.cos(e),0],[0,0,1]],np.float32); x=np.clip(r.normal(0,.5),-1,1)*yay; p=(P*s)@R.T@E.T+np.array([x,0,r.uniform(-der,der)],np.float32); par.setdefault(m,[w,h,T,[]])[3].append((p,N@R.T,U,I))
    D='/tmp/ag/goz_'+ad; os.makedirs(D,exist_ok=True); f=open(D+'/ag.bin','wb'); f.write(struct.pack('<i',len(par)))
    for m,(w,h,T,L) in par.items():
        o=0; I=[]
        for p,n,u,i in L: I.append(i+o); o+=len(p)
        P=np.vstack([l[0] for l in L]).astype('<f4'); N=np.vstack([l[1] for l in L]).astype('<f4'); U=np.vstack([l[2] for l in L]).astype('<f4'); I=np.concatenate(I).astype('<u4'); f.write(struct.pack('<5i',len(P),len(I)//3,w,h,1)); f.write(P.tobytes()+N.tobytes()+U.tobytes()+I.tobytes()+T)
    f.close(); subprocess.run(['/home/claude/oyun/agac/dal',D,'-1',str(W),str(H),str(EN),str(BOY),'.012'],check=True,stderr=subprocess.DEVNULL); a=np.fromfile(D+'/yan.bin',np.float32).reshape(H,W,4); al_=a[...,3].copy(); al_[:,:3]=0; al_[:,-3:]=0; al_[:2]=0; c=doldur(a[...,:3]*np.array(renk,np.float32),al_,7); print(ad,'dolu %.2f'%(al_>.4).mean(),'ort renk',(c*al_[...,None]).sum((0,1))/al_.sum()); return np.dstack([c,al_])
g1='grass_medium_01'; g2='grass_medium_02'; tall=[3,4,5]; lar=[1,2,6,7,8,9,10]
import json as _j
nd=[n['name'] for n in _j.load(open('/home/claude/ext2/phm/grass_medium_01/m.gltf'))['nodes']]; T_=[i for i,n in enumerate(nd) if 'tall' in n]; L_=[i for i,n in enumerate(nd) if 'large' in n]; M_=[i for i,n in enumerate(nd) if 'mid' in n]; S_=[i for i,n in enumerate(nd) if 'small' in n]; print(nd)
G=[goz('kisa',[(g1,L_,7,(1.1,1.6),.30,.10),(g1,M_,14,(1.2,1.9),.34,.12),(g2,[0,1,2],8,(1.0,1.5),.34,.12)],1),
   goz('orta',[(g1,M_,16,(1.6,2.3),.31,.12),(g2,[2,3],9,(1.2,1.6),.34,.12),(g1,T_,8,(1.1,1.5),.34,.10),(g1,S_,8,(1.2,1.8),.34,.1)],2),
   goz('uzun',[(g1,T_,26,(1.5,2.1),.33,.12),(g2,[3,4],9,(1.2,1.55),.30,.12),(g1,M_,8,(1.6,2.2),.31,.12)],3),
   goz('kuru',[(g2,[3,4],12,(1.3,1.7),.32,.12),(g1,T_,18,(1.4,2.0),.34,.12)],4,(1.65,1.42,.92)),
   goz('cicekli',[('dandelion_01',[0,1,2],5,(1.4,1.9),.28,.12),('celandine_01',[0,1,2,3,4],9,(1.2,1.6),.29,.12),(g1,M_,10,(1.2,1.8),.33,.12)],5),
   goz('orman',[('weed_plant_02',[0,1,2,3],8,(1.3,2.0),.28,.12),('nettle_plant',[0,1,4,5],7,(1.5,2.2),.30,.12),(g2,[1,2],5,(1.0,1.5),.36,.12),('fern_02',[2,3],2,(.6,.8),.2,.06)],6),
   goz('isirgan',[('nettle_plant',[4,5,0],16,(1.8,2.6),.29,.12),('weed_plant_02',[0,1],5,(1.2,1.8),.28,.1)],7),
   goz('seyrek',[(g2,[2,3,4],4,(1.0,1.35),.14,.08),(g1,T_,9,(1.0,1.5),.18,.08)],8,(1.6,1.38,.98))]
A=np.vstack([np.hstack(G[:4]),np.hstack(G[4:])]); c=A[...,:3]; c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055); im=(np.dstack([np.clip(c,0,1)[...,::-1],np.clip(A[...,3]*1.1,0,1)])*255).astype(np.uint8); cv2.imwrite('/home/claude/oyun/dag/assets/ot.webp',im,[cv2.IMWRITE_WEBP_QUALITY,84]); k=im[...,3:]/255.; cv2.imwrite('/tmp/c.jpg',(im[...,:3]*k+200*(1-k)).astype(np.uint8)); print(im.shape,os.path.getsize('/home/claude/oyun/dag/assets/ot.webp')//1024,'KB')
