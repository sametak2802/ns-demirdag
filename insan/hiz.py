import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from kaynak import *
K=Kaynak('/tmp/k_hepsi.json')
def fk(n):
    N=K.k[n]['N']; return [K.poz(n,i)[1] for i in range(N)]
if __name__=='__main__':
    for n in ('walk walk-relaxed walk-female walk-formal walk-large walk-injured walk-cautious walk-backwards walk-carry jog sprint run-female run-stealth polearm-run strafe-left strafe-right').split():
        L=fk(n); N=len(L); dt=K.k[n]['sure']/(N-1); v=[];kal=np.array([p['pelvis'] for p in L])
        for s in 'lr':
            f=np.array([p['ball_'+s] for p in L]); y=f[:,1]; d=np.diff(f,axis=0)/dt; m=(y[:-1]<y.min()+.02); v+=[ -x for x in d[m]]
        v=np.array(v); print(n.ljust(16),'sure',round(K.k[n]['sure'],2),'yer hizi',np.median(v,0).round(2),'kalca oyna y',np.ptp(kal[:,1]).round(3),'x',np.ptp(kal[:,0]).round(3),'z',np.ptp(kal[:,2]).round(3))
    print()
    for n in 'sword-regular-a sword-regular-b sword-regular-c sword-attack one-hand-slash-combo jump-attack two-handed-overhead-slam two-handed-horizontal-swing staff-spin dual-wield-combo dual-wield-cross-slash dagger-stab spear-thrust punch-cross punch-jab melee-hook kick-front spell-simple-shoot two-hand-blast attack-ground-pound power-burst bow-release throw-ball hammering sword-regular-combo staff-combo'.split():
        N=K.k[n]['N']; dt=K.k[n]['sure']/(N-1); U=[]
        for i in range(N): R,P,S=K.poz(n,i); U.append(P['hand_r']+qv(R['hand_r'],np.array([0,0.1,0]))+.0*P['hand_r'])
        U=np.array(U); h=np.linalg.norm(np.diff(U,axis=0),axis=1)/dt; pk=[i for i in range(1,len(h)-1) if h[i]>=h[i-1] and h[i]>h[i+1] and h[i]>h.max()*.55]; print(n.ljust(28),'sure',round(K.k[n]['sure'],2),'tepe',[(round((i+.5)*dt,2),round(h[i],1)) for i in pk][:6], 'el y',U[:,1].min().round(2),U[:,1].max().round(2),'kalca z',np.ptp([K.poz(n,i)[1]['pelvis'][2] for i in range(0,N,3)]).round(2))
