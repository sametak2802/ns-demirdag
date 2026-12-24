# iskelet.py: MakeHuman eklemlerinden, m2m hareketleriyle aynı yönelimli bağlama iskeleti
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from kaynak import *; import mh
ANA=['pelvis','spine_01','spine_02','spine_03','neck_01','head']
UZ=['clavicle','upperarm','lowerarm','hand']; PAR=['thumb','index','middle','ring','pinky']; BA=['thigh','calf','foot','ball']
B=ANA+[f'{u}_{s}' for s in 'lr' for u in UZ]+[f'{u}_{s}' for s in 'lr' for u in BA]+[f'{p}_0{i}_{s}' for s in 'lr' for p in PAR for i in(1,2,3)]
_K=None
def kaynak():
    global _K
    if _K is None: _K=Kaynak('/tmp/k_rest.json')
    return _K
def ebeveyn(b):
    K=kaynak(); p=K.n[b]['p']; return p if p in B else None
def bagla(V):
    """V: dm, MakeHuman -> (J: eklem m cinsinden, taban y=0; R: bağlama dönüşü; T: yerel öteleme; kay: taban kayması dm)"""
    K=kaynak(); Rs,Ps,_=K.poz('rest-pose',0); E=mh.eklem(V); b=mh.taban(); yer=min(V[sorted({i for f,g in zip(b['F'],b['G']) if g=='body' for i,_ in f}),1]); J={k:(v[0]-[0,yer,0])*.1 for k,v in E.items()}; U={k:(v[1]-[0,yer,0])*.1 for k,v in E.items()}; R={}
    A={k:np.eye(3) for k in B}
    for s,ks in (('l',1),('r',-1)):
        d=lambda a,c,D: nz(D[f'{c}_{s}']-D[f'{a}_{s}'])
        ut,lt=d('upperarm','lowerarm',J),d('lowerarm','hand',J); us,ls=d('upperarm','lowerarm',Ps),d('lowerarm','hand',Ps); ht=nz(np.cross(ut,lt)); hs=np.array([0,-1.*ks,0])
        A[f'upperarm_{s}']=cerceve(ut,ht)@cerceve(us,hs).T; A[f'lowerarm_{s}']=cerceve(lt,ht)@cerceve(ls,hs).T
        def avuc(D): # el yönü, avuç normali
            e=nz(D[f'middle_01_{s}']-D[f'hand_{s}']); y=D[f'pinky_01_{s}']-D[f'index_01_{s}']; return e,nz(np.cross(y,e))*ks
        et,nt=avuc(J); es,ns=avuc(Ps); A[f'hand_{s}']=cerceve(et,nt)@cerceve(es,ns).T
        for p in PAR:
            for i in (1,2,3):
                k=f'{p}_0{i}_{s}'; dt=nz(U[k]-J[k]); q=f'{p}_0{i+1}_{s}' if i<3 else f'{p}_04_leaf_{s}'; ds=nz(Ps[q]-Ps[k])
                if p=='thumb': st=nz(J[f'index_01_{s}']-J[f'thumb_01_{s}']); ss=nz(Ps[f'index_01_{s}']-Ps[f'thumb_01_{s}'])
                else: st,ss=nt,ns
                A[k]=cerceve(dt,st)@cerceve(ds,ss).T
        tt,ct=d('thigh','calf',J),d('calf','foot',J); ts,cs=d('thigh','calf',Ps),d('calf','foot',Ps); x=np.array([1.,0,0])
        A[f'thigh_{s}']=cerceve(tt,x)@cerceve(ts,x).T; A[f'calf_{s}']=cerceve(ct,x)@cerceve(cs,x).T
    for k in B: R[k]=qm(m2q(A[k]),Rs[k])
    T={}
    for k in B: p=ebeveyn(k); T[k]=J[k] if p is None else qv(qi(R[p]),J[k]-J[p])
    return dict(J={k:J[k] for k in B},R=R,T=T,yer=yer,oran=J['thigh_l'][1]/Ps['thigh_l'][1],U=U)
if __name__=='__main__':
    s=bagla(mh.govde(boy=.55)); print(len(B),'kemik oran',round(s['oran'],3)); print({k:s['J'][k].round(3).tolist() for k in('pelvis','head','upperarm_l','hand_l','foot_l')})
