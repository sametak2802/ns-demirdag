# kurt ve kurttan ayı: ağ ku7 (@buttacciotari, CC-BY 4.0)
from yap import *
T0=iki({'bel':[0,.74,-.24],'gogus':[0,.79,.22],'boyun':[0,.86,.40],'kafa':[0,.94,.58],'cene':[0,.862,.655],'kafa_uc':[0,-.07,.20],'cene_uc':[0,-.045,.10],'kuy0':[0,.76,-.355],'kuy1':[0,.60,-.47],'kuy2':[0,.465,-.61],'kuy3':[0,.49,-.82],
 'o0':[.13,.70,.36],'o1':[.140,.47,.285],'o2':[.128,.125,.325],'o3':[.125,.02,.42],'a0':[.105,.70,-.25],'a1':[.150,.46,-.17],'a2':[.118,.235,-.425],'a3':[.112,.02,-.345]})
def kural(P,W):
    x,y,z=P.T; al=y<(.862+(z-.655)*-.52) # ağız çizgisi: alt çene
    cn=(z>.655)&al&(y>.76)&(np.abs(x)<.06); W[cn]*=.0; W[cn,IX['cene']]=1
    bs=(z>.60)&~cn&(y>.82); W[bs]*=.02; W[bs,IX['kafa']]+=W[bs].max(1)*0+1e4
    kl=(y>1.0)&(z>.52); W[kl]*=.02; W[kl,IX['kafa']]+=1e4
    for k in('o0l','o0r','o1l','o1r'): W[(z>.55),IX[k]]*=.0
    for k in('a0l','a0r'): W[(z<-.40)&(np.abs(x)<.07),IX[k]]*=.1
    W[(z<-.42)&(np.abs(x)<.09)&(y>.30)]*=1; ky=(z<-.36)&(np.abs(x)<.085)&(y>.33)&(P[:,2]<-.30-(.78-y)*.35)
    for k in('a0l','a0r','a1l','a1r','a2l','a2r'): W[ky,IX[k]]*=.02
def yukle():
    d=np.load('/tmp/hy/kurt.npz'); P=d['P'].astype(float); F=d['F']; P[:,0]-=0; W=agirlik(P,F,T0,kural,tur=16,kat={'o0':1.12}); return P,F,W
