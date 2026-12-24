# boz ayı: kurdun ağı ayının kemiklerine ve kalınlığına göre yeniden biçimlenir
from kurt import *
TA=iki({'bel':[0,.86,-.40],'gogus':[0,.90,.20],'boyun':[0,.92,.50],'kafa':[0,.93,.76],'cene':[0,.822,.87],'kafa_uc':[0,-.095,.300],'cene_uc':[0,-.055,.165],'kuy0':[0,.90,-.60],'kuy1':[0,.86,-.655],'kuy2':[0,.82,-.685],'kuy3':[0,.78,-.705],
 'o0':[.235,.76,.38],'o1':[.262,.45,.300],'o2':[.250,.130,.345],'o3':[.248,.030,.495],'a0':[.205,.78,-.44],'a1':[.275,.46,-.30],'a2':[.240,.160,-.525],'a3':[.240,.035,-.330]})
KAL={'bel':(2.12,1.72),'gogus':(2.05,1.66),'boyun':(2.10,1.85),'kafa':(1.86,1.46),'cene':(2.05,1.40),'o0':(1.95,1.90),'o1':(3.05,2.55),'o2':(2.75,1.75),'a0':(2.0,1.9),'a1':(2.55,2.05),'a2':(3.0,1.70),'kuy0':(.9,.9),'kuy1':(.6,.6),'kuy2':(.5,.5)}
def yukle_ayi():
    P,F,W=yukle(); P=P.copy(); x,y,z=P.T
    ku=(y>1.036-.10*np.clip(np.abs(x)-.07,0,1)*4)&(np.abs(x)>.036)&(z>.495)&(z<.735); u_,inv_=kaynak(P,F); A_=komsu(inv_[F],len(u_)); p_=P[u_].copy(); k_=ku[u_]
    for _ in range(500): p_[k_]=(A_@p_)[k_]
    P=p_[inv_]; P[:,1]+=.014*np.exp(-((P[:,2]-.60)/.06)**2-(P[:,0]/.07)**2) # kurt kulağı başa gömülür, yenisi sonra eklenir
    m=S(.66,.80,z)*(W[:,IX['kafa']]+W[:,IX['cene']]); P[:,2]-=m*.006; k=S(.67,.74,z)*(W[:,IX['kafa']]+W[:,IX['cene']]); P[:,0]*=1+.04*k
    Q=durus(P,W,T0,TA,KAL); x,y,z=Q.T
    ust=S(.75,1.1,y); Q[:,1]+=ust*(.085*np.exp(-((z-.28)/.17)**2)+.085*np.exp(-((z+.40)/.24)**2)) # omuz hörgücü, sağrı
    kar=S(.62,.45,y)*S(-.55,-.2,z)*S(.35,.1,z)*S(.30,.1,np.abs(x)); Q[:,1]-=kar*.03
    gv=W[:,[IX['bel'],IX['gogus'],IX['boyun']]].sum(1); Q=yumusat(Q,F,np.clip(gv+.35*(1-W[:,IX['kafa']]-W[:,IX['cene']]),0,1),10); Q[:,1]=np.where(Q[:,1]<.03,.03*np.exp((Q[:,1]-.03)/.03),Q[:,1]); 
    # yuvarlak kulaklar
    from paket import kure2
    x,y,z=Q.T; ek=[]; tepe=lambda s:Q[(np.abs(x-s*.128)<.03)&(np.abs(z-.745)<.04)][:,1].max(); PP=[Q];FF=[F];WW=[W]; n=len(Q)
    for s in(-1,1):
        ty=tepe(s); q,f=kure2([0,0,0],[.056,.060,.026],16,11); a=s*.42; R=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]); R2=np.array([[np.cos(s*.35),0,np.sin(s*.35)],[0,1,0],[-np.sin(s*.35),0,np.cos(s*.35)]]); c=np.array([s*.140,ty+.020,.735]); q[:,2]-=.016*np.clip(1-((q[:,0]/.056)**2+(q[:,1]/.060)**2),0,1)*(q[:,2]>0)*2.0; q=q@R.T@R2.T+c; w_=np.zeros((len(q),len(AD))); w_[:,IX['kafa']]=1; PP.append(q);FF.append(f+n);WW.append(w_);n+=len(q)
    Q=np.concatenate(PP);F=np.concatenate(FF);W=np.concatenate(WW)
    return Q,F,W
