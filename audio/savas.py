# savaş borusu ve davul zurnalı savaş ezgisi (kendi bestem)
import sys; sys.path.insert(0,"audio")
from synth import *
O='dag/assets/'; which=sys.argv[1:] or ['boru','savasm']
dum=lambda g=1: drum(62,165,.62,.3,7,.14)*g
tek=lambda g=1: (tik(.10,1700,62)+snare(.16)[:int(.10*SR)]*.55)*g
def zurna(m,d,on=0):
    n=int((d+.05)*SR); t=np.arange(n)/SR; c=-1.4*np.exp(-t*30)+(on*np.exp(-t*42) if on else 0); vb=1+.0085*np.sin(2*np.pi*6.1*t)*np.clip((t-.14)/.25,0,1); f=f_(m)*2**(c/12)*vb
    x=saw(f,n/SR)[:n]+saw(f,n/SR,5)[:n]*.5; y=bp(x,650,1300,1)*.9+bp(x,1700,2900,1)*1.15+bp(x,3200,4300,1)*.45; e=np.minimum(t/.014,1)*np.minimum((n/SR-t)/.045,1)*(.82+.18*np.exp(-t*7)); return np.tanh(y*1.5)*e*.6
def boru(ms,d):
    n=int(d*SR); t=np.arange(n)/SR; f=np.zeros(n); a=0
    for m,s in ms: k=int(s*SR); f[a:a+k]=f_(m); a+=k
    f[a:]=f_(ms[-1][0]); f=lp(np.concatenate([np.full(2000,f[0]),f]),9,1)[2000:]; f*=1+.006*np.sin(2*np.pi*4.6*t)*np.clip((t-.7)/.8,0,1)
    x=saw(f,d)[:n]+saw(f,d,8)[:n]*.8+saw(f*.5,d)[:n]*.6; e=np.minimum(t/.10,1)*np.clip((d-t)/.55,0,1)**1.3; br=lp(x,380)*.8+bp(x,380,900,1)*e*1.1+bp(x,900,2200,1)*e**2*.42; w=bp(noise(d),500,2400)[:n]*.05*np.exp(-t*3); return np.tanh((br+w)*1.4)*e
if 'boru' in which:
    x=boru([(45,.42),(52,2.2)],3.0); y=reverb(st(x),2.6,.34,bright=3200); save(O+'boru.mp3',y[:int(4.2*SR)],.92,96)
if 'savasm' in which:
    B=60/128; bar=4*B; N=24; T=Trk(bar*N); D=62; H=[0,1,4,5,7,8,10]; g=lambda i,o=0: D+12*o+H[i%7]+12*(i//7) # hicaz
    ak=[0,0,1,0, 0,0,1,0, 3,3,1,0, 0,0,1,0, 3,4,1,0, 0,1,1,0]
    for i,c in enumerate(ak):
        a=i*bar
        for b,q in((0,1),(1.5,.7),(2,.95),(3.5,.45)): T.add(dum(q),a+b*B,.62)
        for b,q in((.5,.5),(1,.9),(2.5,.55),(3,.95),(3.25,.4),(3.75,.5)): T.add(tek(q),a+b*B,.30,.28)
        for k in range(8): T.add(tik(.05,2600,95),a+k*B/2+R.uniform(-.004,.004),.08 if k%2 else .05,-.4)
        if i%4==0: T.add(crash(1.8),a,.10,-.2)
        if i%4==3: [T.add(dum(.35+.1*k),a+(3+k*.25)*B,.5) for k in range(4)]
        T.add(bass(g(c,-2),B*1.3,330,.1,1.3),a,.34); T.add(bass(g(c,-2),B*.6,330,.1,1.3),a+2*B,.28); T.add(bass(g(c+4,-2),B*.6,330,.1,1.3),a+3*B,.22)
        T.add(pad([g(0,-1),g(4,-1),g(c+4 if c!=3 else 7,-1)],bar*.98,700,.3,.6,12),a,.22)
        if i>=8 and i%2==0: T.add(brass([g(c,-1),g(c+4,-1)],B*1.1,1500,.03,.2),a,.26); 
        if i>=8 and i%4==3: T.add(brass([g(1,-1),g(5,-1)],B*.8,1700,.03,.15),a+2*B,.24); T.add(brass([g(0,-1),g(4,-1)],B*1.2,1700,.03,.2),a+3*B,.26)
    A=[(0,4,.5),(.5,3,.25),(.75,4,.25),(1,5,1),(2,4,.5),(2.5,3,.5),(3,2,1),(4,3,.5),(4.5,2,.25),(4.75,3,.25),(5,4,1),(6,3,.5),(6.5,2,.5),(7,1,1),(8,2,.5),(8.5,1,.25),(8.75,2,.25),(9,3,.5),(9.5,2,.5),(10,1,.5),(10.5,0,.5),(11,1,1),(12,0,2.6)]
    C=[(0,7,1.5),(1.5,8,.5),(2,7,.5),(2.5,6,.5),(3,5,1),(4,6,.75),(4.75,5,.25),(5,4,1),(6,5,.5),(6.5,4,.5),(7,3,1),(8,4,.5),(8.5,3,.25),(8.75,4,.25),(9,5,.5),(9.5,4,.5),(10,3,.5),(10.5,2,.5),(11,1,1),(12,2,.5),(12.5,1,.5),(13,0,2)]
    F=[(0,7,.5),(.5,7,.25),(.75,8,.25),(1,9,1.5),(2.5,8,.5),(3,7,1),(4,8,.5),(4.5,7,.25),(4.75,8,.25),(5,7,1),(6,6,.5),(6.5,5,.5),(7,4,1),(8,5,.5),(8.5,4,.5),(9,3,.5),(9.5,4,.5),(10,3,.5),(10.5,2,.5),(11,1,1),(12,0,2.6)]
    for r,e in((1,A),(2,C),(3,A),(4,F),(5,C)):
        for b,n,l in e: T.add(zurna(g(n,1),l*B*.96,1.1 if l>=1 else 0),(r*16+b)*B,.27,-.12); T.add(zurna(g(n,1),l*B*.96),(r*16+b)*B+.018,.13,.35)
    T.rev(1.5,.20,5200); save(O+'savasm.mp3',T.b,.84,112)
