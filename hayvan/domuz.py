# yaban domuzu: ağ @polynudj (CC-BY 4.0); duruşu düzelir, ağzı kapanır
from yap import *
T0=iki({'bel':[0,.66,-.36],'gogus':[0,.70,.18],'boyun':[0,.72,.40],'kafa':[0,.72,.56],'cene':[0,.545,.60],'kafa_uc':[0,-.20,.40],'cene_uc':[0,-.16,.20],'kuy0':[0,.68,-.62],'kuy1':[0,.58,-.685],'kuy2':[0,.45,-.68],'kuy3':[0,.32,-.665],
 'o0':[.19,.58,.25],'o1':[.235,.335,.19],'o2':[.235,.135,.285],'o3':[.225,.015,.43],'a0':[.17,.58,-.40],'a1':[.235,.42,-.33],'a2':[.235,.295,-.545],'a3':[.225,.015,-.235]})
T1=iki({'bel':[0,.70,-.36],'gogus':[0,.74,.18],'boyun':[0,.76,.40],'kafa':[0,.755,.56],'cene':[0,.585,.60],'kafa_uc':[0,-.215,.40],'cene_uc':[0,-.055,.25],'kuy0':[0,.73,-.62],'kuy1':[0,.63,-.685],'kuy2':[0,.50,-.69],'kuy3':[0,.38,-.68],
 'o0':[.19,.62,.27],'o1':[.215,.375,.215],'o2':[.205,.145,.270],'o3':[.200,.018,.335],'a0':[.17,.62,-.40],'a1':[.215,.45,-.30],'a2':[.205,.285,-.475],'a3':[.200,.018,-.395]})
KAL={'o1':.92,'o2':.9,'a1':.92,'a2':.85}
def kural(P,W):
    x,y,z=P.T; cn=(z>.70)&(y<.52-(z-.70)*1.0)&(np.abs(x)<.16); cn|=(z>.60)&(z<=.72)&(y<.50)&(np.abs(x)<.13); W[cn]=0; W[cn,IX['cene']]=1
    bs=(z>.50)&~cn&(y>.45); W[bs]*=.02; W[bs,IX['kafa']]+=1e4; k=(z>.38)&(y>.82)&(np.abs(x)>.09); W[k]*=.02; W[k,IX['kafa']]+=1e4
    ky=(z<-.60)&(np.abs(x)<.06); 
    for k in('a0l','a0r','a1l','a1r','a2l','a2r','bel'): W[ky,IX[k]]*=.02
    for k in('o0l','o0r','o1l','o1r'): W[z>.48,IX[k]]*=0
def yukle_domuz():
    d=np.load('/tmp/hy/domuz.npz'); P=d['P'].astype(float); F=d['F']
    import trimesh; m=trimesh.Trimesh(P,F,process=False); m.merge_vertices(merge_tex=True,merge_norm=True); m.update_faces(m.nondegenerate_faces()); v,f=trimesh.remesh.subdivide_loop(m.vertices,m.faces,1); P,F=np.array(v),np.array(f); print('domuz ince ağ',len(P),len(F))
    W=agirlik(P,F,T0,kural,tur=5); Q=durus(P,W,T0,T1,KAL); y=Q[:,1]; Q[:,1]=np.where(y<.02,.02*np.exp((y-.02)/.02),y)
    x,y,z=Q.T; tr=W[:,[IX['bel'],IX['gogus'],IX['boyun']]].sum(1); Q[:,1]-=tr*S(.62,.44,y)*S(.42,.25,z)*S(-.55,-.35,z)*.050; Q[:,1]+=tr*S(.75,.92,y)*np.exp(-((z-.22)/.24)**2)*.035; Q[:,0]*=1+.07*tr*S(.45,.2,np.abs(z)); gv=1-W[:,IX['kafa']]-W[:,IX['cene']]; Q=yumusat(Q,F,.5*np.clip(gv,0,1),4); return Q,F,W,None
