# Gerçek kayıtlardan ses paketi: kes, yumuşat, eşitle, tek dosyada topla.  python3 arac/sesler.py
# Kaynaklar freesound.org, hepsi CC0 (liste README'de). Kayıtlar /home/claude/ext2/fs/h/<no>.mp3
import sys,json,os,subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,lfilter
K='/home/claude/ext2/fs/h/'; SR=44100; D='/home/claude/oyun/dag/assets/'
_c={}
def oku(n,ch=1):
    k=(n,ch)
    if k not in _c:
        b=subprocess.run(['ffmpeg','-v','error','-i',f'{K}{n}.mp3','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; a=np.frombuffer(b,np.float32).astype(np.float64); _c[k]=a if ch==1 else a.reshape(-1,ch).T
    return _c[k]
def hp(x,f,o=2): return sosfiltfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfiltfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def raf(x,f,db): # f üstünü db kadar kıs/aç
    h=hp(x,f,1); return x+h*(10**(db/20)-1)
def zarf(x,ms=2.0): w=int(SR*ms/1000); w+=1-w%2; return np.sqrt(np.convolve(x*x,np.hanning(w+2)[1:-1]/np.hanning(w+2).sum(),'same')+1e-12)
def yum(x,k=2.2,ms=45): # vuruşun sivri başını yumuşat
    e=zarf(x,2.5); g=zarf(x,ms); lim=g*k; a=np.minimum(1,lim/np.maximum(e,1e-9)); return x*zarf(np.sqrt(a),4)**2 if 0 else x*np.convolve(a,np.hanning(181)/np.hanning(181).sum(),'same')
def rms(x,ms=60): return zarf(x,ms).max()
def kes(n,a,b,on=.012,son=.05,gir=.006,cik=.3,db=-20,h=50,ust=None,rf=None,ym=None,hiz=1,rm=60,ch=1):
    x=oku(n,ch); X=[]
    for y in (x if ch>1 else [x]):
        i=max(0,int((a-on)*SR)); j=min(len(y),int((b+son)*SR)); z=y[max(0,i-4000):j+4000].copy(); o=i-max(0,i-4000)
        if h: z=hp(z,h)
        if ust: z=lp(z,ust,1)
        if rf: z=raf(z,*rf)
        z=z[o:o+j-i]
        if hiz!=1: q=np.arange(0,len(z)-1,hiz); z=np.interp(q,np.arange(len(z)),z)
        X.append(z)
    if ym: X=[yum(z,ym) for z in X]
    L=len(X[0]); g=np.ones(L); k=min(L//3,max(2,int(gir*SR))); g[:k]=.5-.5*np.cos(np.pi*np.arange(k)/k); k=int(L*cik); g[-k:]*=.5+.5*np.cos(np.pi*np.arange(k)/k); X=[z*g for z in X]
    m=max(rms(z,rm) for z in X); X=[z*10**(db/20)/m for z in X]; return X[0] if ch==1 else np.array(X)
class Paket: # tek dosyada çok ses: ad -> [[baş, süre], ...]
    def __init__(s,ad,kb): s.ad=ad; s.kb=kb; m=np.zeros(int(.12*SR)); q=np.arange(int(.012*SR)); m[int(.03*SR):int(.03*SR)+len(q)]=.6*np.sin(2*np.pi*1000*q/SR); s.p=[m]; s.t=len(m); s.J={}
    def koy(s,ad,x): 
        x=np.clip(x,-.98,.98); s.J.setdefault(ad,[]).append([round(s.t/SR,4),round(len(x)/SR,4)]); b=np.zeros(int(.05*SR)); s.p+=[x,b]; s.t+=len(x)+len(b)
    def yaz(s):
        a=np.concatenate(s.p+[np.zeros(int(.1*SR))]).astype(np.float32); f=D+s.ad+'.mp3'; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a',f'{s.kb}k',f],input=a.tobytes(),check=True)
        b=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); print(s.ad,round(len(a)/SR,1),'sn',os.path.getsize(f)//1024,'KB', {k:len(v) for k,v in s.J.items()}); s.b=b; return s.J
def dongu(ad,n,a,sn,ge=2.0,db=-26,h=60,ust=None,kb=64,ch=1,rf=None): # sorunsuz dönen ortam sesi: sn uzunluk + çapraz geçiş
    x=oku(n,ch); x=x if ch>1 else x[None]; O=[]
    for y in x:
        i=int(a*SR); L=int(sn*SR); G=int(ge*SR); z=y[i:i+L+G].copy(); assert len(z)==L+G,(ad,len(y)/SR)
        z=hp(z,h) if h else z
        if ust: z=lp(z,ust,1)
        if rf: z=raf(z,*rf)
        w=np.sin(np.linspace(0,np.pi/2,G))**2; z[:G]=z[:G]*np.sqrt(w)+z[L:]*np.sqrt(1-w); O.append(z[:L])
    O=np.array(O); O*=10**(db/20)/np.sqrt((O**2).mean()); P=np.concatenate([O,O[:,:int(.30*SR)]],1); P=np.tanh(P*1.0) if abs(P).max()>.98 else P
    f=D+ad+'.mp3'; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(ch),'-i','-','-c:a','libmp3lame','-b:a',f'{kb}k',f],input=P.T.astype(np.float32).tobytes(),check=True); print(ad,round(L/SR,1),'sn',os.path.getsize(f)//1024,'KB tepe',round(abs(P).max(),2)); return round(L/SR,4)
def adim(P,ad,L,**k):
    for n,a,b in L: P.koy(ad,kes(n,a,b,**k))
def dal(n,*L): return [(n,a,b) for a,b in L]
def govde(f=78,t=.055,sn=.22,db=-20): # toprağa inen ağırlık: çok kısa, yumuşak alçak vuruş
    x=np.arange(int(sn*SR))/SR; y=np.sin(2*np.pi*(f*x+18*t*(1-np.exp(-x/t))))*np.exp(-x/t)*(1-np.exp(-x/.004)); return y*10**(db/20)/rms(y)
def ust(*X): 
    L=max(len(x) for x in X); y=np.zeros(L); 
    for x in X: y[:len(x)]+=x
    return y
if __name__=='__main__':
    sec=set(sys.argv[1:]); J={}; jf=D+'sesler.json'
    if os.path.exists(jf): J=json.load(open(jf))
    J.setdefault('p',{}); J.setdefault('d',{})
    # ---------- adımlar: y yürüyüş, k koşu ----------
    if not sec or 'adim' in sec:
        P=Paket('adim',72); Y=dict(db=-21,ym=2.4,gir=.008,cik=.35); H=dict(db=-19,ym=2.6,gir=.006,cik=.35)
        adim(P,'ot',dal(556042,(0,.48),(1.08,1.57),(2.13,2.71),(3.24,3.74),(4.24,4.74),(5.27,5.79),(6.32,6.81),(7.53,7.99),(8.54,8.96)),rf=(3500,-5),**Y)
        adim(P,'ot_k',dal(556042,(11.49,11.77),(14.56,14.79),(16.82,17.14),(17.77,18.02),(28.33,28.59),(28.69,29.09),(10.48,10.91)),rf=(3500,-5),**H)
        adim(P,'yaprak',dal(496420,(0,.42),(1.0,1.38),(1.86,2.22),(2.63,2.95),(3.47,3.81),(4.56,4.99),(6.28,6.59),(7.14,7.6)),rf=(2600,-11),ust=7000,**Y)
        adim(P,'yaprak_k',dal(530384,(0,.23),(1.0,1.37),(2.06,2.45),(4.06,4.47),(7.01,7.28),(9.05,9.37)),rf=(3000,-7),**H)
        adim(P,'toprak',dal(353799,(.32,.76),(1.3,1.8),(2.27,2.7),(3.2,3.63),(4.17,4.58),(5.13,5.6)),rf=(3500,-5),**Y)
        adim(P,'toprak_k',dal(530589,(0,.32),(2.13,2.29),(3.31,3.53),(4.23,4.44),(6.34,6.49),(8.38,8.71)),rf=(3000,-7),**H)
        adim(P,'cakil',dal(556002,(.47,1.01),(1.58,2.0),(2.56,3.08),(3.69,4.1),(4.75,5.08),(5.88,6.38),(7.0,7.54),(8.13,8.67)),rf=(3500,-5),**Y)
        adim(P,'cakil_k',dal(556002,(19.44,19.86),(21.0,21.33),(22.48,23.01),(24.25,24.67),(25.86,26.26),(27.89,28.28)),rf=(3500,-5),**H)
        adim(P,'kum',dal(564893,(0,.45),(1.0,1.49),(2.18,2.72),(3.39,4.02),(4.6,5.12),(5.75,6.16),(6.73,7.17),(7.76,8.26)),rf=(3000,-6),**Y)
        adim(P,'kum_k',dal(564893,(29.18,29.43),(30.39,30.63),(30.79,31.03),(31.19,31.42),(33.98,34.23),(34.38,34.63)),rf=(3000,-6),**H)
        adim(P,'kar',dal(613849,(.01,.32),(1.02,1.29),(1.91,2.15),(2.77,3.04),(3.67,3.91),(4.5,4.81),(5.5,5.81),(6.4,6.73),(7.42,7.75),(8.42,8.8)),**{**Y,'db':-20})
        adim(P,'kar_k',dal(773740,(10.6,11.07),(12.76,13.12),(13.38,13.69),(16.14,16.43),(17.26,17.61),(24.14,24.43)),rf=(3500,-4),**H)
        adim(P,'tas',dal(813622,(.02,.16),(1.03,1.15),(2.2,2.33),(3.44,3.55),(4.78,4.95),(6.1,6.26))+dal(521590,(.08,.19),(1.24,1.3),(2.38,2.56)),son=.10,**{**Y,'db':-23,'ym':2.0,'rf':(2500,-5)})
        adim(P,'tas_k',dal(770084,(16.3,16.43),(17.01,17.17),(17.62,17.76),(21.64,21.77),(22.05,22.19),(27.79,27.93)),son=.10,**{**H,'db':-21,'ym':2.0,'rf':(2500,-4)})
        adim(P,'ahsap',dal(543685,(0,.23),(.99,1.32),(1.87,2.11),(3.26,3.42),(4.24,4.46),(5.26,5.54),(6.82,7.09)),son=.10,**{**Y,'db':-22,'h':55})
        adim(P,'ahsap_k',dal(735343,(18.48,18.65),(19.06,19.33),(23.95,24.18),(24.5,24.68),(29.84,30.02),(30.18,30.38)),son=.08,**{**H,'db':-21,'h':60,'rf':(2500,-4)})
        adim(P,'su',dal(531566,(1.78,2.27),(2.67,3.3),(5.43,5.96),(6.24,6.67),(8.02,8.33),(9.15,9.9)),rf=(4000,-5),**H)
        adim(P,'camur',dal(548384,(0,.22),(1.0,1.25),(2.1,2.37),(3.07,3.55),(5.83,6.05),(6.73,7.09),(7.71,7.95),(8.63,8.95)),rf=(2600,-8),**Y)
        for n in (384891,384892,384893,384894,384895,384896,384898,384900,384902): P.koy('zincir',kes(n,.02,.62,h=2200,ust=5200,rf=(5200,-9),db=-27,gir=.02,cik=.5,ym=2.4))
        adim(P,'kayis',dal(805469,(.25,.5),(.81,1.05),(2.05,2.31),(4.04,4.29),(5.34,5.6),(6.01,6.27),(9.11,9.33),(10.45,10.65),(11.13,11.37)),h=300,ust=5000,rf=(5000,-8),db=-28,gir=.02,cik=.5,ym=2.4)
        # at nalı: kuru topraktaki tok vuruş + ağırlık
        for i,(a,b) in enumerate([(8.6,8.64),(10.75,10.82),(11.8,11.86),(12.49,12.55),(13.13,13.18),(14.37,14.43),(14.99,15.05),(15.57,15.64)]): P.koy('nal',ust(kes(264469,a,b,son=.10,hiz=.80,db=-22,ym=2.6,rf=(3000,-6)),govde(66+i%3*5,.05,.24,-20)))
        for i,(a,b) in enumerate([(16.3,16.43),(17.01,17.17),(17.62,17.76),(25.95,26.16),(27.79,27.93),(33.26,33.4)]): P.koy('nal_tas',ust(kes(770084,a,b,son=.08,hiz=1.12,db=-21,ym=3,h=120),govde(80+i%3*6,.035,.18,-25)))
        J['p']['adim']=P.yaz()
    # ---------- dövüş, eşya, canlılar ----------
    if not sec or 'ses' in sec:
        P=Paket('sesler',80); k=lambda ad,n,L,**o: [P.koy(ad,kes(n,a,b,**o)) for a,b in L]
        S=dict(db=-19,h=90,gir=.02,cik=.45,ym=2.6,rf=(4500,-3))
        k('savur',60024,[(0,.55)],**S); k('savur',257015,[(6.42,6.7),(10.08,10.4),(12.06,12.36),(18.34,18.66),(27.36,27.62)],**S)
        S2=dict(db=-17,h=60,gir=.03,cik=.45,ym=2.6,hiz=.82,rf=(4000,-4)); k('agirsavur',257015,[(13.92,14.24),(20.38,20.74),(23.25,23.58),(16.42,16.72)],**S2); k('agirsavur',215160,[(1.80,2.09)],**S2)
        E=dict(db=-16,h=55,gir=.003,cik=.5,son=.16,ym=3.2,rf=(4500,-4)); k('et',259542,[(1.51,1.58),(2.73,2.79),(3.98,4.06),(5.17,5.23)],**E); k('et',411122,[(.02,.5)],**E); k('et',522091,[(.02,.5)],**E)
        M=dict(db=-19,h=220,gir=.002,cik=.7,son=.10,ym=2.6,rf=(5000,-6)); k('vurus',471095,[(.02,.55)],**M); k('vurus',334169,[(.0,.40)],**M); k('vurus',440069,[(.90,1.31)],**M); k('vurus',326868,[(.0,.55)],**M); k('vurus',750514,[(3.66,3.96),(10.58,10.92)],**M)
        k('zirhvur',733887,[(.0,.55)],**{**M,'h':120}); k('zirhvur',384886,[(.02,.45)],**{**M,'h':120})
        k('kilicc',320521,[(.05,1.0)],db=-24,h=300,gir=.03,cik=.4,rf=(5000,-6)); k('kilicc',581594,[(.05,1.0)],db=-24,h=300,gir=.03,cik=.4,rf=(5000,-6)); k('kilicg',471147,[(.05,1.2)],db=-27,h=300,gir=.05,cik=.4,rf=(5000,-8))
        k('yay',394179,[(.0,.28)],db=-17,h=60,gir=.002,cik=.5,rf=(5000,-4)); k('yay',536068,[(.0,.22)],db=-17,h=60,gir=.002,cik=.5); k('yay',384918,[(.0,.5)],db=-17,h=60,gir=.002,cik=.5) if os.path.exists(K+'384918.mp3') else 0
        k('okuc',394180,[(.05,.55)],db=-24,h=200,gir=.03,cik=.5); k('oksap',534956,[(.0,.30)],db=-18,h=60,gir=.002,cik=.6,son=.12); k('oksap',574044,[(.0,.40)],db=-18,h=60,gir=.002,cik=.6,son=.10); k('oksap',321129,[(.0,.5)],db=-19,h=60,gir=.004,cik=.6) 
        V=dict(db=-20,h=110,gir=.012,cik=.4,son=.05,ym=2.6,rf=(4500,-3)); k('caba',511023,[(.53,.73),(2.05,2.24),(5.36,5.55),(9.06,9.27),(11.49,11.69),(13.75,13.94),(18.28,18.46),(23.51,23.72)],**V); k('aci',803168,[(.14,.45),(1.63,1.91),(3.01,3.26),(7.33,7.62),(8.72,8.96)],**V); k('olumses',803168,[(13.35,14.05)],**V)
        k('kisneme',149024,[(.05,2.75),(3.6,6.65)],db=-17,h=150,gir=.05,cik=.3); k('horul',475483,[(0,.9)],db=-22,h=90,gir=.03,cik=.4); k('horul',437111,[(4.33,4.98),(6.18,7.02),(8.51,8.95)],db=-22,h=90,gir=.03,cik=.4)
        k('kurt',122183,[(4.42,4.92),(6.82,7.31),(10.34,10.88),(19.39,20.06),(23.99,24.5),(27.67,28.17)],db=-17,h=80,gir=.02,cik=.35,hiz=.86); k('homur',122183,[(1.76,2.15),(9.66,10.25),(12.81,13.52),(18.33,19.06)],db=-19,h=60,gir=.04,cik=.4,hiz=.70)
        k('ulumaU',398430,[(.75,7.4)],db=-20,h=150,gir=.3,cik=.35)
        k('domuz',257858,[(.72,1.01),(3.26,3.56),(3.97,4.24),(9.6,9.88),(14.7,15.06),(19.97,20.32),(21.12,21.65)],db=-18,h=70,gir=.02,cik=.35,hiz=.92)
        k('ayi',170454,[(1.01,2.09),(8.61,9.64),(10.46,11.35)],db=-16,h=50,gir=.03,cik=.4); k('ayi',519599,[(25.9,28.4)],db=-17,h=50,gir=.1,cik=.4); k('kukre',240311,[(1.25,4.5),(4.8,7.3),(7.55,10.2)],db=-14,h=45,gir=.08,cik=.4)
        k('ors',103071,[(0,.9),(3.18,4.1),(5.98,6.9),(9.29,10.2)],db=-20,h=180,gir=.001,cik=.7,rf=(6000,-5)); 
        for n,a,b in ((336567,.06,.85),(336571,.07,.32),(336570,.69,1.05),(336568,.09,.40),(336569,.1,.5)): k('akce',n,[(a,b)],db=-23,h=500,gir=.004,cik=.5,rf=(7000,-7))
        k('topla',555307,[(.16,.7),(1.92,2.31),(3.44,3.81),(13.2,13.61)],db=-22,h=90,gir=.02,cik=.4); k('kumas',320876,[(1.85,2.5),(10.59,11.2),(15.61,16.2),(21.15,21.8)],db=-25,h=150,gir=.06,cik=.5,rf=(4500,-5))
        k('giy',805470,[(3.15,3.41),(6.67,6.99),(11.43,11.78),(12.53,12.8),(14.75,15.26)],db=-22,h=200,gir=.01,cik=.4,rf=(4500,-9)); k('icis',445970,[(.02,.55)],db=-19,h=80,gir=.01,cik=.4); k('icis',210593,[(10.35,10.59),(11.86,12.23)],db=-19,h=80,gir=.01,cik=.4)
        k('dusme',504626,[(.0,1.2)],db=-15,h=45,gir=.01,cik=.5); k('tas',105278,[(.34,.61),(1.03,1.44)],db=-18,h=70,gir=.002,cik=.5,rf=(4500,-4)); k('tas',105282,[(.77,1.09)],db=-18,h=70,gir=.002,cik=.5,rf=(4500,-4)); k('tas',105284,[(.28,.47)],db=-18,h=70,gir=.002,cik=.5,rf=(4500,-4)); k('tas',105285,[(.39,.69)],db=-18,h=70,gir=.002,cik=.5,rf=(4500,-4))
        P.koy('yer',ust(kes(504626,0,1.2,db=-14,h=40,gir=.004,cik=.5),kes(105278,1.03,2.1,db=-17,h=60,gir=.004,cik=.6),govde(52,.11,.6,-13))); P.koy('yer',ust(kes(504626,0,1.2,db=-14,h=40,hiz=.85,gir=.004,cik=.5),kes(105282,.77,1.9,db=-17,h=60,gir=.004,cik=.6),govde(47,.12,.6,-13)))
        P.koy('darbe',ust(kes(276600,.02,.45,db=-15,h=45,gir=.004,cik=.5),kes(384886,.02,.45,db=-24,h=1500,gir=.004,cik=.5))); P.koy('darbe',ust(kes(504626,0,.5,db=-16,h=45,gir=.004,cik=.5),kes(384888,.02,.45,db=-24,h=1500,gir=.004,cik=.5)))
        k('dalk',164472,[(0,.5)],db=-20,h=120,gir=.002,cik=.5); k('suatla',507093,[(.3,1.5)],db=-18,h=60,gir=.01,cik=.4); k('suatla',443380,[(1.16,2.3)],db=-20,h=60,gir=.02,cik=.4)
        k('baykus',398734,[(.8,3.9)],db=-26,h=120,gir=.1,cik=.2); k('baykus',465697,[(.2,3.9)],db=-26,h=200,gir=.1,cik=.2); k('karga',404687,[(15.15,17.2),(26.87,28.9),(55.29,58.1)],db=-24,h=500,gir=.05,cik=.2); k('horoz',43382,[(.03,2.68)],db=-23,h=250,gir=.03,cik=.2); k('koyun',362283,[(2.12,3.38),(4.57,6.07),(11.78,12.7),(.99,1.73)],db=-23,h=150,gir=.03,cik=.3); k('kopek',440865,[(.79,1.4),(6.3,7.05),(8.66,9.35)],db=-24,h=150,gir=.02,cik=.3)
        k('gokgur',194364,[(13.6,20.4)],db=-13,h=35,gir=.02,cik=.6); k('gokgur',194364,[(24.0,30.2)],db=-16,h=35,gir=.6,cik=.5)
        J['p']['sesler']=P.yaz()
    # ---------- ortam ----------
    if not sec or 'ortam' in sec:
        d=J['d']; d['kus']=dongu('kus',692048,5,24,db=-30,h=250,kb=96,ch=2); d['kusorman']=dongu('kusorman',385280,44,24,db=-30,h=250,kb=96,ch=2); d['gece']=dongu('gece',175020,4,16,db=-30,h=400,kb=80,ch=2,rf=(5000,-6))
        d['ruzgar']=dongu('ruzgar',188288,20,24,db=-26,h=70,kb=88,ch=2,rf=(5000,-4)); d['ruzgarkar']=dongu('ruzgarkar',117136,8,22,db=-24,h=50,kb=72,ch=2); d['ruzgarcol']=dongu('ruzgarcol',104320,8,22,db=-25,h=50,kb=72,ch=2)
        d['ates']=dongu('ates',350757,6,14,db=-24,h=70,kb=72); d['sukiyi']=dongu('sukiyi',528067,1,18,db=-26,h=90,kb=72); d['yagmur']=dongu('yagmur',200273,20,18,db=-24,h=150,kb=88,ch=2,rf=(6000,-5)); d['damla']=dongu('damla',234554,2,26,db=-30,h=120,kb=56); d['kaynar']=dongu('kaynar',474850,1,16,db=-22,h=35,kb=64); d['kalabalik']=dongu('kalabalik',160494,1,24,db=-28,h=200,ust=2600,kb=56); d['nefes']=dongu('nefes',512741,11.75,3.24,ge=.3,db=-26,h=250,kb=56)
    json.dump(J,open(jf,'w'),separators=(',',':')); print(os.path.getsize(jf),'bayt json')
