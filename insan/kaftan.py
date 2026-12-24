# kaftan.py: gövdeden büyük kesilmiş kaftan, kemerle büzülür, kumaş benzetimiyle dökülür (bpy cloth) -> /tmp/ins/<ad>.npz
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from geo import *; import bpy, bmesh, math, time
from skimage import measure; from scipy.spatial import cKDTree
def S(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def yap(ad,V,isk,etek=.42,kol=.97,bol=1.0,vox=.0105,kare=55,yirtmac=1,kemer=1.04,siki=.012,kolbol=1.0,bukum=.6,acik=.028):
    t0=time.time(); b=mh.taban(); m=(V-[0,isk['yer'],0])*.1; bi=sorted({i for f,g in zip(b['F'],b['G']) if g=='body' for i,_ in f}); J=isk['J']; adw,W=mh.agirlik(); kolw=W[:,[adw.index(k) for k in adw if k.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]].sum(1)
    P=m[bi]; gv=P[(kolw[bi]<.35)]; ys=np.arange(.30,1.66,.02); A=[];C=[];Z=[]
    for y in ys:
        q=gv[abs(gv[:,1]-y)<.016]
        if y<.86: q=gv[abs(gv[:,1]-y)<.016]
        A.append(abs(q[:,0]).max()); mn,mx=q[:,2].min(),q[:,2].max(); C.append((mx-mn)/2); Z.append((mx+mn)/2)
    A,C,Z=map(np.array,(A,C,Z)); hip=np.argmin(abs(ys-.93)); 
    for i in range(hip): k=(ys[hip]-ys[i])/(ys[hip]-etek); A[i]=A[hip]+.085*bol*k; C[i]=C[hip]+.095*bol*k; Z[i]=Z[hip]
    fa,fc,fz=(lambda y:np.interp(y,ys,A)),(lambda y:np.interp(y,ys,C)),(lambda y:np.interp(y,ys,Z))
    X,Y,ZZ=[np.arange(a,b_,vox) for a,b_ in((-.72,.72),(etek-.05,1.66),(-.36,.42))]; gx,gy,gz=np.meshgrid(X,Y,ZZ,indexing='ij'); e=.030*bol+.012
    a=fa(gy)+e; c=fc(gy)+e; r=np.sqrt((gx/a)**2+((gz-fz(gy))/c)**2); d=(r-1)*np.minimum(a,c); d=np.where(gy>J['neck_01'][1]-.02,np.maximum(d,gy-(J['neck_01'][1]+.035)),d)
    def kaps(p,q,r0,r1): p,q=np.asarray(p),np.asarray(q); v=q-p; t=np.clip(((gx-p[0])*v[0]+(gy-p[1])*v[1]+(gz-p[2])*v[2])/(v@v),0,1); return np.sqrt((gx-p[0]-t*v[0])**2+(gy-p[1]-t*v[1])**2+(gz-p[2]-t*v[2])**2)-(r0+(r1-r0)*t)
    for s in 'lr':
        u,l,h=J['upperarm_'+s],J['lowerarm_'+s],J['hand_'+s]; h2=l+(h-l)*1.03; kb=.018*kolbol; d=smin(d,kaps(u,l,.082+kb,.070+kb*1.3),.05); d=smin(d,kaps(l,h2,.068+kb*1.3,.052+kb),.03)
    v,f,_,_=measure.marching_cubes(d,0,spacing=(vox,)*3); v=v+[X[0],Y[0],ZZ[0]]
    # açıklıklar: etek ucu, kol ağzı, yaka, ön yırtmaç
    sil=(v[:,1]<etek)|(v[:,1]>J['neck_01'][1]+.018)
    for s in 'lr': l,h=J['lowerarm_'+s],J['hand_'+s]; q=((v-l)@(h-l))/((h-l)@(h-l)); sil|=(q>kol)&(np.linalg.norm(v-h,axis=1)<.2)
    fs=[t for t in f if not sil[t].any()]; f=np.array(fs)
    if yirtmac:
        mx=v[f].mean(1); f=f[~((abs(mx[:,0]-.030)<vox*.75)&(mx[:,1]<.90)&(mx[:,2]>0))]
    u,inv=np.unique(f,return_inverse=True); v=v[u]; f=inv.reshape(-1,3)
    # büzülme: kemer hizası gövdeye çekilir
    P0=v.copy(); by=kemer; w=np.exp(-((v[:,1]-by)/.030)**2)*(np.abs(v[:,0])<fa(by)+.06); a=fa(v[:,1])+siki; c=fc(v[:,1])+siki; zc=fz(v[:,1]); r=np.sqrt((v[:,0]/a)**2+((v[:,2]-zc)/c)**2); P1=v.copy(); k=1+(1/np.maximum(r,1e-6)-1)*w; P1[:,0]=v[:,0]*k; P1[:,2]=zc+(v[:,2]-zc)*k
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bl=lambda p:[(x,-z,y) for x,y,z in p]
    # beden: çarpışma
    gm=bpy.data.meshes.new('beden'); ix={i:k for k,i in enumerate(bi)}; gm.from_pydata(bl(m[bi]),[],[[ix[i] for i,_ in f_] for f_,g in zip(b['F'],b['G']) if g=='body']); go=bpy.data.objects.new('beden',gm); sc.collection.objects.link(go); go.modifiers.new('c','COLLISION'); go.collision.thickness_outer=.007; go.collision.cloth_friction=8; go.collision.damping=.6
    cm=bpy.data.meshes.new('kaftan'); cm.from_pydata(bl(P0),[],[tuple(int(x) for x in t) for t in f]); co=bpy.data.objects.new('kaftan',cm); sc.collection.objects.link(co); bpy.context.view_layer.objects.active=co
    co.shape_key_add(name='Basis'); sk=co.shape_key_add(name='Dinlen'); ks=co.data.shape_keys.key_blocks
    for i,p in enumerate(bl(P1)): ks['Basis'].data[i].co=p
    for i,p in enumerate(bl(P0)): ks['Dinlen'].data[i].co=p
    ks['Dinlen'].value=0
    ny=J['neck_01'][1]; pin=co.vertex_groups.new(name='pin'); pw=np.where(np.abs(P1[:,1]-by)<.011,1.0,0)*(np.abs(v[:,0])<fa(by)+.05); pw=np.maximum(pw,np.where((P1[:,1]>ny-.002)&(np.abs(P1[:,0])<.11),1.0,0))
    for i in np.nonzero(pw>0)[0]: pin.add([int(i)],float(pw[i]),'REPLACE')
    md=co.modifiers.new('k','CLOTH'); s=md.settings; s.quality=7; s.mass=.32; s.air_damping=1.4; s.tension_stiffness=22; s.compression_stiffness=22; s.shear_stiffness=8; s.bending_stiffness=bukum; s.tension_damping=8; s.compression_damping=8; s.bending_damping=.6; s.vertex_group_mass='pin'; s.pin_stiffness=1; s.rest_shape_key=ks['Dinlen']
    cs=md.collision_settings; cs.collision_quality=3; cs.distance_min=.006; cs.use_self_collision=True; cs.self_distance_min=.004; cs.self_friction=4; md.point_cache.frame_start=1; md.point_cache.frame_end=kare+5
    for i in range(1,kare+1): sc.frame_set(i)
    dg=bpy.context.evaluated_depsgraph_get(); me=co.evaluated_get(dg).to_mesh(); R=np.array([[q.co.x,q.co.z,-q.co.y] for q in me.vertices]); print(ad,len(v),'köşe',len(f),'üçgen',round(time.time()-t0,1),'sn','en çok kayma',np.linalg.norm(R-P1,axis=1).max().round(3))
    np.savez('/tmp/ins/'+ad+'.npz',P=R,P0=P0,F=f); return R,f
if __name__=='__main__':
    V=mh.govde(kas=.72,kilo=.5,boy=.58,oran=.65); isk=bagla(V); yap('kaftan1',V,isk)
