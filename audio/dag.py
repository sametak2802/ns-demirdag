import sys, math; sys.path.insert(0,"audio")
from synth import *
O='dag/assets/'; which=sys.argv[1:] or ['efekt','oba','bozkir','orman','col','kar','dagm']
def ney(m,d,br=.12,a=.09,sc=-.6):
    n=int(d*SR); t=np.arange(n)/SR; f=f_(m)*2**((sc*np.exp(-t*16))/12)*(1+.0065*np.sin(2*np.pi*5.1*t)*np.clip((t-.25)/.5,0,1)); p=2*np.pi*np.cumsum(f)/SR; x=np.sin(p)+.42*np.sin(2*p)+.16*np.sin(3*p)+.05*np.sin(4*p); b=bp(noise(d+.01)[:n],f_(m)*.9,min(f_(m)*3.2,9000),1)*br*3; return (x*.5+b)*env(n,a,9,.9,.14,d-.2)*(1+.12*np.sin(2*np.pi*5.1*t+1)*np.clip((t-.3)/.5,0,1))
def yay(m,d,a=.13,cut=1.0):
    n=int(d*SR); t=np.arange(n)/SR; vb=1+.007*np.sin(2*np.pi*5.4*t)*np.clip((t-.2)/.4,0,1); x=saw(f_(m)*vb,d)[:n]+saw(f_(m)*vb,d,7)[:n]*.6; y=bp(x,260,900,1)*1.0+bp(x,1100*cut,2300*cut,1)*.55+lp(x,240)*.5; return np.tanh(y*1.1)*env(n,a,9,.9,.18,d-.24)*.7
def bogaz(d,m=38): x=saw(f_(m),d)+saw(f_(m),d,6); t=t_(d); y=bp(x,260,520,1)*1.1+lp(x,240)*.9; h=np.interp(t,np.linspace(0,d,9),R.choice([7,8,9,10,12],9)); y+=sine(f_(m)*np.round(h),d)*.05; return y*env(len(y),.8,9,.9,.8,d-.9)
dum=lambda g=1: drum(70,170,.55,.25,8,.12)*g
tek=lambda g=1: tik(.12,1500,55)*g
def gam(D,H): return lambda i,o=0: D+12*o+H[i%7]+12*(i//7)
MIN=[0,2,3,5,7,8,10]; DOR=[0,2,3,5,7,9,10]; HIC=[0,1,4,5,7,8,10]; KUR=[0,1,3,5,7,8,10]
def yaz(T,n,rv,mx,br=5000,pk=.82,kb=104): T.rev(rv,mx,br); save(O+n+'.mp3',T.b,pk,kb)
if 'oba' in which: # sıcak, sakin: kopuz + ney, 84 vuruş
    B=60/84; bar=4*B; N=16; T=Trk(bar*N); g=gam(50,DOR); ak=[0,0,3,4,0,5,3,4]*2
    for i,c in enumerate(ak):
        a=i*bar; T.add(pad([g(c,0),g(c+2,0),g(c+4,0)],bar*.96,900,1.1,1.5),a,.30); T.add(bass(g(c,-1),B*1.7,300,.2,1.0),a,.26); T.add(bass(g(c+4,-1),B*.9,300,.2,1.0),a+2.5*B,.18)
        for k,(b,n) in enumerate(((0,0),(.5,4),(1,7),(1.5,4),(2,2),(2.5,4),(3,7),(3.5,9))): T.add(pluck(g(c+n,0)+12,1.6,.35,.9965),a+b*B,.17 if k else .22,(-.35,.15)[k%2])
        if i>=2: T.add(dum(.8),a,.40); T.add(dum(.5),a+1.5*B,.3); T.add(tek(.8),a+B,.16,.3); T.add(tek(1),a+3*B,.18,.3); T.add(tek(.5),a+3.5*B,.12,.3); T.add(hat(.05,90),a+2*B,.10,-.3)
    ez=[(0,7,1.5),(1.5,8,.5),(2,9,1),(3,8,.5),(3.5,7,.5),(4,6,1),(5,7,.5),(5.5,4,2.4),(8,5,1),(9,6,.5),(9.5,7,.5),(10,8,1.5),(11.5,7,.5),(12,6,.75),(12.75,5,.25),(13,4,2.8)]; ez2=[(0,11,1.5),(1.5,10,.5),(2,9,1.5),(3.5,8,.5),(4,9,.5),(4.5,10,.5),(5,8,2.6),(8,9,1),(9,8,.5),(9.5,7,.5),(10,6,1),(11,8,1),(12,7,3.6)]
    for r,(e,ins) in enumerate(((ez,0),(ez2,0),(ez,1))): [T.add((ney if ins==0 else yay)(g(n,1),l*B+.12),(16+r*16+b)*B,.24 if ins==0 else .17,.1) for b,n,l in e]
    yaz(T,'oba',2.4,.30)
if 'bozkir' in which: # at sırtında: 6/8 dörtnal, yaylı ezgi
    B=60/118; bar=3*B; N=32; T=Trk(bar*N); g=gam(45,MIN); ak=[0,0,5,6,0,0,3,4]*4
    for i in range(4): T.add(bogaz(bar*8+1,33),i*bar*8,.13)
    for i,c in enumerate(ak):
        a=i*bar; T.add(pad([g(c,1),g(c+2,1),g(c+4,1)],bar*.96,1300,.35,.8),a,.26)
        for b,k in((0,0),(1,2),(1.5,0),(2,2),(2.5,2)): T.add(pluck(g(c+(0,2,4)[k],0)+(12 if k else 0),.8,.6,.994),a+b*B,.24 if b==0 else .16,(-.25,.25)[k//2])
        if i>=4:
            for b,q in((0,1),(1,.45),(1.5,.8),(2.5,.5)): T.add(drum(64,150,.5,.4,8,.15),a+b*B,.46*q)
            for b in(.5,1,2,2.5): T.add(tek(.8),a+b*B,.13 if b%1 else .17,.35)
        if i>=16 and i%2==0: T.add(brass([g(c,1),g(c+4,1)],B*2.2,1300,.08,.3),a,.16)
    e1=[(0,7,2),(2,8,1),(3,9,3),(6,8,1.5),(7.5,7,1.5),(9,6,1),(10,7,2),(12,4,5.6),(18,5,1.5),(19.5,6,1.5),(21,7,2.5)]; e2=[(0,11,3),(3,10,1.5),(4.5,9,1.5),(6,10,1.5),(7.5,11,1.5),(9,9,3),(12,8,1.5),(13.5,7,1.5),(15,8,1.5),(16.5,6,1.5),(18,7,5.6)]
    for r,e in((1,e1),(2,e2),(3,e1)): [T.add(yay(g(n,1),l*B+.1,.10),(r*24+b)*B,.27,-.05) for b,n,l in e]; [T.add(ney(g(n,1)+12,l*B+.1,.16),(r*24+b)*B,.10,.25) for b,n,l in e if r>1]
    yaz(T,'bozkir',2.0,.26)
if 'orman' in which:
    B=60/66; bar=4*B; N=12; T=Trk(bar*N); g=gam(43,KUR); ak=[0,0,1,0,5,3,1,0,0,6,1,0]
    for i,c in enumerate(ak):
        a=i*bar; T.add(pad([g(c,0),g(c+2,1),g(c+4,0)],bar*.98,650,1.6,2.2,14),a,.40); T.add(sine(f_(g(c,-1)),bar)*env(int(bar*SR),.6,9,.9,.5,bar*.7),a,.20)
        T.add(drum(46,90,1.4,.05,3.2,.1),a,.42); 
        if i%2: T.add(drum(52,100,1.0,.05,4,.1),a+2.5*B,.26)
        for b in(1,2.75,3.5): T.add(tik(.2,300+R.integers(0,3)*90,26),a+b*B+R.uniform(-.02,.02),.12,R.uniform(-.7,.7))
        if i%3==1: T.add(bell(g(7+c,1)+12,3.4,3.5,1.2),a+1.5*B,.10,.5); T.add(bell(g(4+c,1)+12,3.4,3.5,1.2),a+3*B,.08,-.5)
    [T.add(ney(g(n,1),l*B+.2,.24,.18,-1),b*B,.20,.2) for b,n,l in((8,4,3),(11,5,1),(12,3,3.4),(20,7,2),(22,8,1),(23,7,1),(24,4,3.5),(32,5,2),(34,4,1),(35,3,1),(36,1,1.5),(37.5,0,3))]; [T.add(yay(g(n,0),l*B+.3,.5,.6),b*B,.14,-.3) for b,n,l in((4,4,4),(16,3,4),(28,5,4),(40,4,6))]
    x=bp(noise(bar*N),2500,6000)*.012*(.5+.5*np.sin(2*np.pi*t_(bar*N)/bar/4)); T.add(x,0,1); yaz(T,'orman',3.8,.42,3800)
if 'col' in which:
    B=60/94; bar=4*B; N=16; T=Trk(bar*N); g=gam(50,HIC); ak=[0,0,3,0,1,1,0,0]*2
    for i,c in enumerate(ak):
        a=i*bar; T.add(pad([g(c,0),g(c+4,0),g(c+2,1)],bar*.97,900,.9,1.4),a,.26); T.add(bass(g(c,-1),B*.9,340),a,.26); T.add(bass(g(c,-1),B*.5,340),a+1.5*B,.2); T.add(bass(g(c+4,-1),B*.7,340),a+2.5*B,.2)
        if i>=1:
            for b,k,q in((0,0,1),(.5,1,.7),(1,1,.5),(1.5,1,.8),(2,0,.9),(2.25,1,.35),(2.5,1,.5),(3,1,.9),(3.5,1,.5),(3.75,1,.35)): T.add(dum(q) if k==0 else tik(.13,1250 if b%1 else 1700,48)*q,a+b*B,.42 if k==0 else .20,0 if k==0 else .3)
            [T.add(hat(.04,110),a+k*B*.25,.05,-.4) for k in range(16)]
    e=[(0,4,.5),(.5,5,.5),(1,6,.5),(1.5,5,.5),(2,4,1),(3,3,.5),(3.5,2,.5),(4,3,1.5),(5.5,2,.5),(6,1,.5),(6.5,2,.5),(7,0,1),(8,7,1),(9,8,.25),(9.25,7,.25),(9.5,6,.5),(10,5,.5),(10.5,4,.5),(11,5,1),(12,4,.75),(12.75,3,.25),(13,2,.5),(13.5,1,.5),(14,0,2)]
    for r in(1,2,3):
        for b,n,l in e:
            at=(r*16+b)*B; 
            if r!=2: T.add(pluck(g(n,1),min(2,l*B+.8),.75,.995),at,.33,-.1); T.add(pluck(g(n,0),1.2,.4,.996),at+.01,.16,.2)
            if r>=2: T.add(ney(g(n,1),l*B+.08,.16,.05),at,.20,.15)
            if r!=2 and l>=1: [T.add(pluck(g(n,1),.5,.6,.99),at+k*B*.25,.15,.1) for k in(2,3)]
    yaz(T,'col',2.2,.28)
if 'kar' in which:
    B=60/60; bar=4*B; N=12; T=Trk(bar*N); g=gam(49,MIN); ak=[0,5,2,6,0,5,3,4,0,5,3,4]
    for i,c in enumerate(ak):
        a=i*bar; T.add(choir([g(c,1),g(c+4,1)],bar*.95,1.4,1.8),a,.17); T.add(pad([g(c,0),g(c+2,1),g(c+4,1)],bar*.98,1700,1.5,2.4,12,3,.5),a,.26); T.add(sine(f_(g(c,-1)),bar)*env(int(bar*SR),.5,9,.9,.4,bar*.75),a,.18)
        for k,(b,n) in enumerate(((0,7),(.5,9),(1,11),(1.5,14),(2,11),(2.75,9),(3.25,8))): T.add(bell(g(c+n,1),2.6,4,1.0),a+b*B,.075 if k else .10,(-.6,.6)[k%2]*.8)
        if i>=4: T.add(drum(44,85,1.6,.03,2.8,.08),a,.36)
    [T.add(yay(g(n,1),l*B+.3,.35,.8),b*B,.17) for b,n,l in((16,4,3),(19,6,1),(20,7,3.5),(24,8,2),(26,7,1),(27,6,1),(28,4,3.6),(32,9,3),(35,8,1),(36,7,3.5),(40,5,2),(42,6,2),(44,4,3.5))]
    x=bp(noise(bar*N),500,1400,1)*.035*(.5+.5*np.sin(2*np.pi*t_(bar*N)/bar/3)); T.add(x,0,1); yaz(T,'kar',4.4,.46,6500)
if 'dagm' in which:
    B=60/96; bar=4*B; N=16; T=Trk(bar*N); g=gam(40,KUR); ak=[0,0,1,0,0,3,1,0]*2
    for i in range(4): T.add(bogaz(bar*4+1,28),i*bar*4,.24)
    for i,c in enumerate(ak):
        a=i*bar; T.add(pad([g(c,0),g(c+4,0),g(c,1)],bar*.97,700,.6,1.2,16),a,.34); 
        for b,q in((0,1),(1.5,.6),(2,.9),(3,.5),(3.5,.75),(3.75,.5)): T.add(drum(42,130,.9,.5,5,.3),a+b*B,.60*q)
        for b in(1,2.5,3): T.add(clang(260,.5,dec=11)*.4,a+b*B,.13,.45)
        for k in range(8): T.add(bass(g(c,-1)+(1 if k==7 else 0),B*.4,420,.05,2),a+k*B*.5,.24)
        if i>=4 and i%2==0: T.add(brass([g(c,1),g(c+4,1)],B*3,1200,.12,.4),a,.26)
        if i>=8: T.add(choir([g(c,2),g(c+4,1)],bar*.9,.2,.6,((560,80),(950,90),(2500,120))),a,.20)
        if i%8==7: T.add(riser(bar),a,.25)
    [T.add(yay(g(n,1),l*B+.1,.08,.7),b*B,.22) for b,n,l in((32,4,1.5),(33.5,5,.5),(34,4,1),(35,3,1),(36,1,3.5),(40,4,1.5),(41.5,5,.5),(42,7,2),(44,5,1),(45,4,1),(46,3,1.8),(48,8,3),(51,7,1),(52,5,3.5),(56,4,1),(57,3,1),(58,1,2),(60,0,3.6))]
    yaz(T,'dagm',2.6,.28,4200)
if 'efekt' in which:
    mk=lambda d: np.zeros(int(d*SR))
    def put(x,y,at,g=1): i=int(at*SR); n=min(len(y),len(x)-i); x[i:i+n]+=y[:n]*g
    def ses(d,f,tw=.35,rough=(23,31),form=((220,620,1.3),(900,1500,.7)),nz=.9,g=1.7,dr=.35,at=.05): # boğazdan gelen ses
        t=t_(d); e=np.minimum(t/at,1)*np.clip((d-t)/(d*.5),0,1)**.8; fr=f*(1+tw*np.exp(-t*3/d))*(1+.05*np.sin(2*np.pi*rough[0]*t)+.04*lp(noise(d),30)*3)*(1-dr*t/d); x=saw(fr,d)+saw(fr*1.51,d)*.5+lp(noise(d),2600)*nz*(.6+.4*np.sin(2*np.pi*rough[1]*t)); return np.tanh((sum(bp(x,a,b,1)*q for a,b,q in form)+lp(x,170)*1.0)*e*g)
    x=mk(.5); put(x,lp(noise(.2),700)*np.exp(-t_(.2)*24),0,2.4); put(x,bp(noise(.09),1200,5200)*np.exp(-t_(.09)*50),.0,.9); put(x,drum(90,240,.25,.5,16,.4),0,.9); put(x,bp(noise(.16),500,1600)*np.exp(-t_(.16)*26),.03,.7); save(O+'et.mp3',x,.92,72)
    x=mk(.7); put(x,clang(540,.5,(1,1.7,2.9,4.3,6.1),14,1),0,.7); put(x,bp(noise(.2),1500,7000)*np.exp(-t_(.2)*24),0,.8); put(x,drum(110,300,.25,.6,16),0,.8); [put(x,tik(.06,R.uniform(900,2600),90),.08+R.random()*.3,R.uniform(.1,.35)) for _ in range(9)]; save(O+'tas.mp3',x,.92,72)
    x=mk(.7); [put(x,tik(.09,R.uniform(500,1500),60),abs(R.normal(0,.12)),R.uniform(.3,1)) for _ in range(16)]; put(x,drum(150,360,.16,.5,24),0,.8); save(O+'kemik.mp3',x,.85,72)
    x=st(boom(3.0,34,1.5,1.6)); y=mk(2.2); [put(y,tik(.08,R.uniform(400,2200),60),.1+abs(R.normal(0,.5)),R.uniform(.1,.6)) for _ in range(60)]; x[:len(y)]+=st(y)*.7; save(O+'patla.mp3',reverb(x,2.0,.25)[:int(3.4*SR)],.98,96)
    d=3.2; t=t_(d); x=hp(noise(d),1800)*np.exp(-t*26)*1.5+bp(noise(d),60,420)*np.exp(-t*1.6)*(1+.6*np.sin(2*np.pi*lp(noise(d),6)*9))*2.2+lp(noise(d),130)*np.exp(-t*1.1)*3; save(O+'gok.mp3',reverb(st(np.tanh(x*1.4)),2.6,.3)[:int(3.6*SR)],.95,96)
    def cal(L,d,rv=2.2,mx=.32,pk=.88,kb=96):
        y=np.zeros((int(d*SR),2))
        for at,z,g_ in L: q=z if z.ndim==2 else st(z); k=int(at*SR); n=min(len(q),len(y)-k); y[k:k+n]+=q[:n]*g_
        return reverb(y,rv,mx)[:int(d*SR)]
    save(O+'seviye.mp3',cal([(i*.075,bell(m,2.6,2,1.7),.55) for i,m in enumerate((62,66,69,74,78,81,86))]+[(0,pad([50,57,62,66,69],1.9,3200,.05,.8),.8),(.0,drum(60,160,.8,.3,5),.7),(.52,crash(2),.3),(.52,brass([62,66,69,74],.9,3000,.03,.4),.5)],3.6),.93,96)
    save(O+'zafer.mp3',cal([(0,brass([57,62,66],.22,2800,.02,.1),.8),(.24,brass([57,62,66],.14,2800,.02,.08),.7),(.40,brass([62,66,69,74],1.2,3200,.03,.5),.9),(0,drum(60,160,.6,.4,6),.7),(.4,drum(50,170,1,.4,4),.9),(.4,crash(2.2),.35)]+[(.4+i*.06,bell(m,2,2,1.4),.35) for i,m in enumerate((74,78,81,86))],2.9),.9,96)
    save(O+'gorevAl.mp3',cal([(0,pluck(62,1.4,.7),.7),(.13,pluck(66,1.4,.7),.7),(.26,pluck(69,1.6,.7),.8),(.26,pluck(57,1.6,.5),.5)],1.7,1.6,.25),.75,80)
    save(O+'gorev.mp3',cal([(0,bell(69,1.6,2,1.4),.5),(.12,bell(74,1.8,2,1.4),.5),(.24,bell(78,2,2,1.4),.6),(.0,pluck(50,1.6,.6),.7),(.24,pluck(62,1.6,.7),.7)],2.2,2,.3),.8,80)
    save(O+'bolge.mp3',cal([(0,drum(48,110,1.5,.1,3),.9),(0,ney(69,1.5,.2,.2,-1),.35),(.0,pad([45,52,57],1.8,900,.5,.8),.7)],3.2,3,.4),.7,80)
    x=mk(.5); [put(x,np.sin(2*np.pi*f*t_(.3)+1.2*np.sin(2*np.pi*f*2.4*t_(.3)))*np.exp(-t_(.3)*22),a,.5) for a,f in((0,3300),(.045,4100),(.10,3700),(.16,4500))]; save(O+'akce.mp3',x,.55,64)
    x=mk(.4); put(x,bp(noise(.14),700,3800)*np.exp(-((t_(.14)-.05)/.035)**2),0,.9); put(x,tik(.08,1100,60),.10,.5); save(O+'topla.mp3',x,.6,64)
    x=mk(.6); [put(x,bp(noise(.12),500,3000)*np.exp(-((t_(.12)-.05)/.03)**2),a,.8) for a in(0,.12)]; put(x,clang(700,.35,dec=16),.16,.35); save(O+'giy.mp3',x,.7,64)
    x=mk(.4); put(x,bp(noise(.22),300,2400)*np.exp(-((t_(.22)-.1)/.05)**2),0,1); save(O+'ac.mp3',x,.45,64); x=mk(.35); put(x,bp(noise(.10),500,1500)*np.exp(-t_(.10)*30),0,1); put(x,drum(180,260,.12,.1,30,.05),0,.5); save(O+'konus.mp3',x,.5,64)
    x=mk(.9); [put(x,np.sin(2*np.pi*np.cumsum(np.interp(t_(.09),[0,.09],[f,f*1.9]))/SR)*np.exp(-((t_(.09)-.04)/.022)**2),a,.8) for a,f in((0,380),(.13,430),(.26,360),(.40,470))]; put(x,bp(noise(.5),400,1800)*.12,0,1); save(O+'icis.mp3',x,.6,64)
    save(O+'tuttu.mp3',cal([(0,clang(880,1.5,(1,2.02,2.74,3.9,5.1),3.6,.9),.7)]+[(.05+i*.07,bell(m,1.8,2,1.6),.5) for i,m in enumerate((74,78,81,86))],2.2),.88,80); save(O+'tutmadi.mp3',cal([(0,clang(230,1.1,dec=6),.8),(.1,brass([50,51],.35,900,.02,.2),.6),(.0,hp(noise(.25),1800)*np.exp(-t_(.25)*18),.5)],1.5,1.4,.2),.8,80)
    y=mk(1.6); [put(y,np.sin(2*np.pi*R.uniform(1600,6400)*t_(.4)+1.6*np.sin(2*np.pi*R.uniform(300,2400)*t_(.4)))*np.exp(-t_(.4)*R.uniform(9,26)),abs(R.normal(0,.2)),R.uniform(.1,.5)) for _ in range(50)]; put(y,clang(180,1.4,dec=4),0,.9); put(y,drum(70,260,.5,.6,9),0,.9); save(O+'kirildi.mp3',reverb(st(y),1.8,.28)[:int(2.2*SR)],.95,88)
    x=mk(1.3); [put(x,ses(.32,f,.5,(28,37),((420,1100,1.2),(1500,2800,.6)),.8,1.6,.3,.02),a,g_) for a,f,g_ in((0,190,1),(.34,215,.8))]; put(x,ses(.7,120,.1,(26,31),((300,800,1.1),(1100,2200,.6)),1.1,1.3,.1,.1),.55,.7); save(O+'kurt.mp3',x,.85,72)
    x=mk(1.0); [put(x,ses(.26,f,.3,(34,47),((300,700,1.2),(1200,2600,.9)),1.2,1.8,.25,.02),a,g_) for a,f,g_ in((0,130,1),(.22,165,.9),(.46,120,.8))]; save(O+'domuz.mp3',x,.85,72); save(O+'ayi.mp3',reverb(st(ses(1.7,70,.45,(19,27),((220,560,1.3),(800,1500,.8)),1.0,1.8,.4,.12)),1.4,.18)[:int(2.1*SR)],.95,80)
    x=mk(.9); [put(x,bp(noise(.05),1800,7000)*np.exp(-t_(.05)*70),k*.045+R.uniform(0,.012),R.uniform(.3,.9)) for k in range(14)]; put(x,hp(noise(.7),3000)*np.exp(-((t_(.7)-.25)/.2)**2)*.35,.05,1); save(O+'orumcek.mp3',x,.7,72)
    d=1.9; t=t_(d); f=np.interp(t,[0,.12,.35,.8,1.4,1.9],[520,980,1240,1050,760,420])*(1+.05*np.sin(2*np.pi*13*t)); p=2*np.pi*np.cumsum(f)/SR; x=(np.sin(p)+.7*np.sin(2*p)+.45*np.sin(3*p)+.2*np.sin(4*p))*(1+.5*np.sin(2*np.pi*26*t)); x=bp(x,700,3600,1)+bp(noise(d),1200,4000)*.25; save(O+'kisneme.mp3',reverb(st(np.tanh(x*np.interp(t,[0,.06,1.2,1.9],[0,1,.8,0])*1.3)),1.2,.15)[:int(2.1*SR)],.75,80)
    x=mk(.42); [(put(x,drum(120,300,.09,.6,34,.5),a,g_),put(x,bp(noise(.07),500,2600)*np.exp(-t_(.07)*52),a,g_*.7)) for a,g_ in((0,.7),(.085,1),(.20,.8))]; save(O+'nal.mp3',x,.75,64)
    x=mk(.3); [put(x,bp(noise(.05),1500,6500)*np.exp(-t_(.05)*60),R.random()*.13,R.uniform(.2,.7)) for _ in range(12)]; put(x,lp(noise(.12),320)*np.exp(-t_(.12)*28),0,1.8); save(O+'adimot.mp3',x,.5,64); x=mk(.3); put(x,bp(noise(.2),500,2600)*np.exp(-((t_(.2)-.07)/.05)**2),0,.8); put(x,lp(noise(.12),260)*np.exp(-t_(.12)*26),0,1.6); save(O+'adimkum.mp3',x,.5,64)
    d=1.5; t=t_(d); x=sine(np.interp(t,[0,.9,1.5],[180,620,760]),d)*.3*np.clip(t/.5,0,1)*np.clip((1.5-t)/.5,0,1)+bp(noise(d),600,3800)*(t/d)**1.5*np.clip((1.5-t)/.3,0,1)*.9; y=st(x); [y.__setitem__(slice(int(a*SR),int(a*SR)+len(q)),y[int(a*SR):int(a*SR)+len(q)]+q) for a,m in((.2,74),(.4,81),(.6,86)) for q in[st(bell(m,.8,3,1.2))*.4]]; save(O+'buyu.mp3',reverb(y,1.8,.35)[:int(2.1*SR)],.75,80)
    save(O+'olum.mp3',cal([(0,ses(.9,150,.2,(17,23),((400,900,1.2),(1100,2200,.6)),.7,1.5,.5,.03),.7),(.5,lp(noise(.4),500)*np.exp(-t_(.4)*12)*2+drum(60,130,.4,.2,9),1),(.7,pad([38,45,50,53],1.8,700,.3,1),.9)],3.4,2.6,.35),.85,88)
    d=8; x=mk(d); 
    for v in range(5): f=R.uniform(3600,5200); r_=R.uniform(14,22); ph=R.random(); t=t_(d); per=R.uniform(.8,1.7); on=((t/per+ph)%1<R.uniform(.35,.6)).astype(float); on=lp(on,40); x+=np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*r_*t)>0)*on*R.uniform(.15,.4)
    save(O+'gece.mp3',loopify(lp(x,7000)+bp(noise(d),300,900)*.05,.6),.35,64)
    d=14; x=np.zeros((int(d*SR),2))
    for _ in range(26):
        a=R.uniform(0,d-1.2); p=R.uniform(-.9,.9); f=R.uniform(2400,4600); n=R.integers(2,7); g_=R.uniform(.1,.6)
        for k in range(n): l=R.uniform(.05,.12); tt=t_(l); q=np.sin(2*np.pi*np.cumsum(f*np.interp(tt,[0,l*.5,l],[R.uniform(.8,1),R.uniform(1,1.35),R.uniform(.75,1.1)]))/SR)*np.sin(np.pi*tt/l)**1.5*g_; i=int((a+k*R.uniform(.10,.16))*SR); x[i:i+len(q)]+=st(q,p)[:len(x)-i]
    x=reverb(x,1.6,.4)[:len(x)]; save(O+'kus.mp3',loopify(x,.6),.4,72)
if 'ejder' in which:
    def ses2(d,f,tw=.35,rough=(23,31),form=((220,620,1.3),(900,1500,.7)),nz=.9,g=1.7,dr=.35,at=.05,rl=.5):
        t=t_(d); e=np.minimum(t/at,1)*np.clip((d-t)/(d*rl),0,1)**.8; fr=f*(1+tw*np.exp(-t*3/d))*(1+.05*np.sin(2*np.pi*rough[0]*t)+.05*lp(noise(d),26)*3)*(1-dr*t/d); x=saw(fr,d)+saw(fr*1.51,d)*.5+saw(fr*2.02,d)*.3+lp(noise(d),3200)*nz*(.6+.4*np.sin(2*np.pi*rough[1]*t)); return np.tanh((sum(bp(x,a,b,1)*q for a,b,q in form)+lp(x,150)*1.2)*e*g)
    d=3.0; y=ses2(d,58,.55,(11,19),((150,460,1.5),(620,1250,1.0),(1900,3400,.45)),1.3,2.0,.45,.16,.55); q=ses2(d-.3,236,.35,(17,29),((700,1500,1.1),(2200,4200,.8)),1.4,1.5,.5,.22,.7)*.42; y[:len(q)]+=q; save(O+'ejder.mp3',reverb(st(np.tanh(y*1.1)),2.8,.34)[:int(4.0*SR)],.97,96)
    d=2.7; t=t_(d); fl=.62+.38*lp(noise(d),11)*6; e=np.clip(t/.16,0,1)*np.clip((d-t)/.55,0,1); x=(lp(noise(d),1500,1)*2.0*fl+bp(noise(d),1800,6000)*.35*fl+lp(noise(d),150)*3.2)*e; 
    for _ in range(70): a=R.uniform(.1,d-.2); l=R.uniform(.004,.02); i=int(a*SR); n=int(l*SR); x[i:i+n]+=R.normal(0,1,n)*np.exp(-np.arange(n)/n*4)*R.uniform(.2,.8)
    save(O+'alev.mp3',st(np.tanh(x*1.1)),.9,96)
    d=.95; t=t_(d); x=bp(noise(d),70,520)*np.exp(-((t-.26)/.13)**2)*2.6+bp(noise(d),500,1700)*np.exp(-((t-.22)/.09)**2)*.5; q=drum(38,80,.8,.1,5,.05)*.7; x[:min(len(q),len(x))]+=q[:len(x)]
    save(O+'kanat.mp3',reverb(st(x),1.0,.16)[:int(1.2*SR)],.9,80)
    d=1.35; t=t_(d); x=np.zeros(len(t)); 
    for lo,hi,c,w,g_ in((180,500,.45,.30,1.6),(500,1300,.75,.28,1.1),(1300,3200,1.02,.20,.6)): x+=bp(noise(d),lo,hi)*np.exp(-((t-c)/w)**2)*g_
    x+=ses2(d,44,.0,(9,15),((120,320,1.2),),.4,1.0,-.2,.5,.2)*.35; save(O+'solu.mp3',reverb(st(x*np.clip((d-t)/.1,0,1)),1.2,.2)[:int(1.6*SR)],.8,72)
if 'kule' in which: # Demir Kule: ağır, karanlık; koro, çan, zincir
    B=60/76; bar=4*B; N=14; T=Trk(bar*N); g=gam(38,HIC); ak=[0,0,1,0,4,3,1,0,0,5,3,1,4,0]
    for i in range(3): T.add(bogaz(bar*4.7,26),i*bar*4.66,.20)
    for i,c in enumerate(ak):
        a=i*bar; T.add(pad([g(c,0),g(c+4,0),g(c+2,1)],bar*.98,560,1.2,2.0,14),a,.38); T.add(sine(f_(g(c,-1)+12),bar)*env(int(bar*SR),.4,9,.9,.5,bar*.7),a,.22)
        for b,q in((0,1),(.75,.45),(2,.8),(3.5,.55)): T.add(drum(38,110,1.3,.3,3.6,.2),a+b*B,.60*q)
        if i%2: T.add(clang(150,1.6,(1,1.51,2.3,3.1,4.7),2.6,.5),a+3*B,.12,.5)
        for b in(1.5,2.5): T.add(tik(.10,700+R.integers(0,4)*220,40),a+b*B+R.uniform(-.01,.01),.12,R.uniform(-.7,.7))
        if i>=2: T.add(choir([g(c,1),g(c+4,1)],bar*.95,.9,1.4,((420,70),(820,90),(2400,120))),a,.20)
        if i>=6 and i%2==0: T.add(brass([g(c,1),g(c+4,1)],B*3,950,.2,.5),a,.20)
        for k,(b,n) in enumerate(((0,7),(1,8),(2,11),(3,9))): T.add(bell(g(c+n,1)+12,3.2,3.2,.9),a+b*B,.055,(-.6,.6)[k%2])
        for k in range(8): 
            if i>=6: T.add(bass(g(c,0),B*.4,300,.05,2),a+k*B*.5,.16)
    [T.add(yay(g(n,1),l*B+.2,.18,.6),b*B,.20,-.1) for b,n,l in((8,4,3),(11,5,1),(12,4,1.5),(13.5,3,.5),(14,1,2),(16,7,2),(18,8,1),(19,7,1),(20,5,3.6),(24,4,2),(26,3,1),(27,1,1),(28,0,3.6),(32,8,3),(35,9,1),(36,11,3.5),(40,10,1.5),(41.5,8,.5),(42,7,2),(44,8,1),(45,7,1),(46,5,2),(48,4,1.5),(49.5,3,.5),(50,1,2),(52,0,3.8))]
    [T.add(ney(g(n,1)+12,l*B+.2,.24,.15,-1),b*B,.12,.35) for b,n,l in((33,4,2),(38,7,2),(43,5,1.5),(47,4,1))]
    yaz(T,'kule',4.2,.44,4600)
