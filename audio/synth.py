# NS ses atölyesi: çalgılar ve efektler (numpy)
import numpy as np, subprocess, os
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
SR=44100; R=np.random.default_rng(1)
def t_(d): return np.arange(int(d*SR))/SR
def f_(m): return 440*2**((m-69)/12)
def lp(x,f,o=2): return sosfilt(butter(o,min(f,SR*.49)/(SR/2),'low',output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),min(b,SR*.49)/(SR/2)],'band',output='sos'),x,axis=0)
def noise(d): return R.standard_normal(int(d*SR))
def env(n,a,d,s,r,hold):
    t=np.arange(n)/SR; e=np.minimum(t/max(a,1e-4),1); e=np.where(t>a,s+(1-s)*np.exp(-(t-a)/max(d,1e-4)),e); return e*np.where(t>hold,np.exp(-(t-hold)/max(r,1e-4)),1)
def saw(f,d,det=0,ph=None):
    n=int(d*SR); f=np.broadcast_to(np.asarray(f,float)*2**(det/1200),(n,)); p=(np.cumsum(f)/SR+(R.random() if ph is None else ph))%1; dt=f/SR; y=2*p-1
    m=p<dt; q=p[m]/dt[m]; y[m]-=q+q-q*q-1; m=p>1-dt; q=(p[m]-1)/dt[m]; y[m]-=q*q+q+q+1; return y
def sine(f,d,ph=0): n=int(d*SR); return np.sin(2*np.pi*np.cumsum(np.broadcast_to(np.asarray(f,float),(n,)))/SR+ph)
def st(x,p=0): a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)*1.0
_ir={}
def reverb(x,T=2.5,mix=.3,pre=.02,bright=5000):
    k=(T,bright)
    if k not in _ir:
        n=int(T*1.4*SR); e=np.exp(-6.9*np.arange(n)/SR/T)[:,None]; q=R.standard_normal((n,2))*e; q=lp(q,bright,1); q=hp(q,120); q/=np.sqrt((q**2).sum(0)).mean(); _ir[k]=np.concatenate([np.zeros((int(pre*SR),2)),q])
    w=np.stack([fftconvolve(x[:,i],_ir[k][:,i]) for i in(0,1)],1); w[:len(x)]+=0; o=np.zeros_like(w); o[:len(x)]=x*(1-mix*.5); return o+w*mix*1.4
class Trk:
    """döngüsel parça: kuyruklar başa sarar"""
    def __init__(s,sec): s.n=int(sec*SR); s.b=np.zeros((s.n,2))
    def add(s,x,at,g=1,p=0):
        if x.ndim==1: x=st(x,p)
        i=int(at*SR)%s.n; k=0; x=x*g
        while k<len(x): m=min(len(x)-k,s.n-i); s.b[i:i+m]+=x[k:k+m]; k+=m; i=0
    def rev(s,T=2.5,mix=.3,bright=5000):
        y=reverb(s.b,T,mix,bright=bright); o=y[:s.n].copy(); r=y[s.n:]
        while len(r): m=min(len(r),s.n); o[:m]+=r[:m]; r=r[m:]
        s.b=o; return s

def pad(ms,d,cut=1400,a=1.2,r=1.6,det=9,v=3,br=.25):
    o=np.zeros((int((d+r*3)*SR),2)); D=d+r*3
    for m in ms:
        for k in range(v): x=saw(f_(m)*(1+.0009*np.sin(2*np.pi*(.13+.05*k)*t_(D)+k*2)),D,(k-(v-1)/2)*det); o+=st(x/(v*len(ms))**.8,(k-(v-1)/2)*.8/max(1,(v-1)/2) if v>1 else 0)
    o=lp(o,cut,2)+lp(o,cut*3,1)*br*.3; return o*env(len(o),a,9,.85,r,d)[:,None]
def organ(m,d,a=.02,r=.25,h=(1,.6,.35,.2,.12,.07)):
    D=d+r*3; x=sum(g*sine(f_(m)*(i+1),D,i) for i,g in enumerate(h)); return x*env(len(x),a,3,.7,r,d)*.4
def bell(m,d=3,b=3.5,g=2.2):
    t=t_(d); f=f_(m); return np.sin(2*np.pi*f*t+g*np.exp(-t*2.5)*np.sin(2*np.pi*f*b*t))*np.exp(-t*1.7)*np.minimum(t/.003,1)*.5
def pluck(m,d=2,br=.5,dec=.996,pick=.2):
    # telli çalgı (bağlama gibi)
    f=f_(m); N=int(SR/f); e=lp(R.standard_normal(N),2500+9000*br,1); e-=np.roll(e,int(N*pick)); n=int(d*SR); x=np.zeros(n); x[:N]=e; fr=SR/f-N; a=np.zeros(N+2); a[0]=1; a[N]=-dec*(1-.5+.5*0)*.5*2*.5; a[N+1]=-dec*.5
    y=lfilter([1],a,x); return y/np.abs(y).max()*.6*np.minimum(1,(n-np.arange(n))/(.05*SR))
def brass(ms,d,cut=2600,a=.05,r=.2,det=8):
    D=d+r*4; o=np.zeros(int(D*SR)); n=len(o); e=env(n,a,.5,.75,r,d)
    for m in ms:
        for k in(-1,0,1): o+=saw(f_(m)*(1+.003*np.sin(2*np.pi*5.2*t_(D))*np.minimum(t_(D)/.6,1)),D,k*det)
    y=np.zeros(n); 
    lo=lp(o,cut*.35); hi=lp(o,cut); y=lo*(1-e)+hi*e; return np.tanh(y*e/len(ms)**.7*.7)*.7
def bass(m,d,cut=420,r=.08,drive=1.5):
    D=d+r*4; x=saw(f_(m),D)+saw(f_(m),D,7)+sine(f_(m-12),D)*1.1; x=lp(x,cut,2); return np.tanh(x*drive*env(len(x),.006,.25,.6,r,d))*.6
def choir(ms,d,a=.8,r=1.0,vow=((650,80),(1080,90),(2650,120))):
    D=d+r*3; o=np.zeros((int(D*SR),2))
    for m in ms:
        for k in range(4): vb=1+.004*np.sin(2*np.pi*(4.6+k*.35)*t_(D)+k); x=saw(f_(m)*vb,D,(k-1.5)*11); o+=st(x,(k-1.5)*.5)
    y=sum(bp(o,f-b,f+b,1)*g for (f,b),g in zip(vow,(1,.7,.35))); return y*env(len(y),a,9,.9,r,d)[:,None]/len(ms)**.7*.8
def drum(f0=62,f1=150,d=.9,click=.4,dec=5,nz=.25):
    t=t_(d); f=f0+(f1-f0)*np.exp(-t*28); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec); x+=np.sin(2*np.pi*np.cumsum(f*1.59)/SR)*np.exp(-t*dec*2.2)*.35; n=lp(noise(d),1800)*np.exp(-t*30)*nz*3; c=hp(noise(d),2500)*np.exp(-t*220)*click; return np.tanh((x+n+c)*1.5)*.8
def tik(d=.12,f=900,q=60): t=t_(d); return (bp(noise(d),f,f*2.6)*np.exp(-t*q)*1.6+np.sin(2*np.pi*f*.6*t)*np.exp(-t*q*1.2)*.4)
def hat(d=.08,q=70): t=t_(d); return hp(noise(d),7000)*np.exp(-t*q)*.5
def snare(d=.35): t=t_(d); return (bp(noise(d),900,7000)*np.exp(-t*16)+np.sin(2*np.pi*190*t)*np.exp(-t*22)*.8)*.7
def crash(d=2.6): t=t_(d); return hp(noise(d),3500,1)*np.exp(-t*2.1)*.5
def riser(d=3): t=t_(d); return bp(noise(d),500,6000)*(t/d)**2.5*.6+sine(120+500*(t/d)**2,d)*(t/d)**3*.2
def boom(d=3,f=38,nz=1,dec=1.7):
    t=t_(d); x=np.sin(2*np.pi*np.cumsum(f+70*np.exp(-t*9))/SR)*np.exp(-t*dec); n=lp(noise(d),900)*np.exp(-t*3.2)*nz*1.8+lp(noise(d),220)*np.exp(-t*1.4)*nz*3+hp(noise(d),1500)*np.exp(-t*15)*.4*nz; return np.tanh((x*1.3+n)*1.3)*.9
def clang(f=420,d=1.8,ratios=(1,1.51,2.32,2.87,4.1,5.43,6.8,8.9),dec=3.2,hit=.6):
    t=t_(d); x=sum(np.sin(2*np.pi*f*r*(1+R.uniform(-.01,.01))*t+R.random()*6)*np.exp(-t*dec*(1+i*.45))/(1+i*.35) for i,r in enumerate(ratios)); return (x*.32+bp(noise(d),1500,9000)*np.exp(-t*90)*hit)*np.minimum(t/.0008,1)
def whoosh(d=.5,a=300,b=2600,pk=.45): t=t_(d); e=np.exp(-((t/d-pk)/.2)**2); n=noise(d); lo=bp(n,a,a*3); hi=bp(n,b*.5,b*2); return (lo*(1-e*.7)+hi*e)*e*.9
def loopify(x,f=.25):
    k=int(f*SR); w=np.linspace(0,1,k); w=w[:,None] if x.ndim==2 else w; y=x[:-k].copy(); y[:k]=x[:k]*np.sqrt(w)+x[-k:]*np.sqrt(1-w); return y
def save(path,x,peak=.89,kb=112,mono=False):
    if x.ndim==1: x=st(x)*1.0; mono=True
    x=x/np.abs(x).max()*peak; y=(x*32767).astype('<i2'); 
    if mono: y=y[:,:1]
    ext=path.split('.')[-1]; c=['-codec:a','libmp3lame','-b:a',f'{kb}k'] if ext=='mp3' else ['-c:a','pcm_s16le']
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1' if mono else '2','-i','-',*c,path],input=y.tobytes(),check=True); print(path,os.path.getsize(path)//1024,'KB',round(len(x)/SR,2),'sn')
