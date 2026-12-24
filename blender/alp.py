import sys; sys.path.insert(0,'blender')
from rig import *
reset(5); from mathutils import noise as NZ
OV=dict(hips=(0,.98,0),spine=(0,.14,0),chest=(0,.24,0),head=(0,.285,0),upperarm=(.215,.10,0),lowerarm=(0,.285,0),wrist=(0,.255,0),hand=(0,.075,0),handslot=(0,.075,-.045),upperleg=(.112,-.03,0),lowerleg=(0,.44,0),foot=(0,.40,0),toes=(0,.13,0))
R=Rig(OV); X=(0,PI/2,0); P=R.pos; H=1.645; A6=['upperarm.l','lowerarm.l','hand.l','upperleg.l','lowerleg.l','foot.l']; LS=np.linspace
S_=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
sx=P('upperarm.l'); e=P('lowerarm.l'); wr=P('wrist.l'); q=P('upperleg.l'); kn=P('lowerleg.l'); an=P('foot.l')
# ---- baş (ten): yumuşak kütlelerden yontulmuş kafa ----
_hs=open('blender/hayvan.py').read(); exec(_hs[_hs.index('MS=lambda'):_hs.index('B={}; K={}; S=[]')])
def face(u,v): # maskeler için yüz kabuğu
    a=(u-.5)*2.5; w=.0945*(1-.27*max(0,.38-v)/.38); x=w*math.sin(a); y=-.108*math.cos(a)*(1-.12*(1-v)**2)
    nose=math.exp(-(a/.17)**2)*S_(.30,.40,v)*S_(.84,.60,v)*(.026*(1-.62*(v-.38)/.4)); brow=math.exp(-((v-.76)/.055)**2)*.010; eye=math.exp(-((abs(a)-.40)/.18)**2-((v-.655)/.05)**2)*.013; ck=math.exp(-((abs(a)-.62)/.28)**2-((v-.47)/.14)**2)*.006; chin=math.exp(-(a/.32)**2-((v-.05)/.08)**2)*.012; lip=math.exp(-(a/.25)**2-((v-.235)/.024)**2)*.006-math.exp(-(a/.25)**2-((v-.205)/.008)**2)*.004
    return Vector((x,y-(nose+brow+ck+chin+lip-eye),H-.008+v*.175))
k_=lambda x,y,z:(x,y,H+z)
q_=Q(); q_.b(k_(0,.014,.136),.091,(.86,1.06,1.0)); q_.b(k_(0,-.028,.146),.069,(.96,.84,.84)); q_.b(k_(0,-.040,.084),.058,(.98,.90,1.10)); q_.b(k_(0,-.044,.030),.045,(1.02,.98,.76)); q_.b(k_(0,-.080,.010),.0215,(1.25,.85,.80)); q_.b2(k_(.045,-.012,.038),.025,(.72,1.25,1.0)); q_.b2(k_(.042,-.0585,.0785),.0205,(1.15,.88,.82)); q_.b2(k_(.052,-.028,.100),.0285,(.80,1.25,1.05))
q_.l([k_(0,-.101,.122),k_(0,-.113,.096),k_(0,-.1255,.074)],[.0085,.0100,.0125],.004); q_.b2(k_(.0112,-.111,.0690),.0082); q_.b2(k_(.028,-.0915,.1295),.0125,(2.0,.75,.55)); q_.b(k_(0,-.0935,.128),.012,(1.2,.8,.7)); q_.b(k_(0,-.0985,.0460),.0088,(2.35,.70,.46)); q_.b(k_(0,-.0965,.0372),.0084,(2.05,.70,.50)); q_.l([k_(0,.014,-.075),k_(0,.010,.030)],[.056,.052],.02); q_.b2(k_(.034,-.026,-.045),.022,(.8,1,1.8)); q_.b2(k_(.0815,.016,.092),.0185,(.34,.80,1.38))
def dy_(p,n):
    w=.0006*NZ.noise(p*60)
    for s_ in(-1,1): w-=.0088*math.exp(-(((p.x-s_*.0325)/.0165)**2+((p.z-H-.1065)/.0098)**2))*(1 if p.y<-.05 else 0)
    if p.y<-.07: w-=.0022*math.exp(-((p.z-H-.0415)/.0020)**2)*math.exp(-(p.x/.021)**2)+.0016*math.exp(-((p.z-H-.0225)/.005)**2)*math.exp(-(p.x/.022)**2)
    return w
b=q_.out(.0050,4,.15,lambda p,n:.5,dy_,name='yuz_',m='ten',uvk=1); R.G['head__ten']=b; b.name='head__ten'; b.parts[0].name='head__ten'
for s in(-1,1):
    b.ball('gozak',.0122,(s*.0325,-.0868,H+.1062),sc=(1.12,.92,.92),u=10,v=7); b.ball('gozk',.0060,(s*.0318,-.0943,H+.1058),sc=(1,.62,1.05),u=9,v=7); b.ball('ten',.0138,(s*.0327,-.0862,H+.1098),(.10,0,s*-.05),sc=(1.14,.95,.70),u=10,v=6); b.ball('ten',.0126,(s*.0327,-.0860,H+.0990),sc=(1.12,.92,.50),u=10,v=5)
    b.tube('sac',[(s*.0115,-.1055,H+.1235),(s*.022,-.1085,H+.1305),(s*.038,-.1040,H+.1345),(s*.057,-.0875,H+.1275)],.006,6,rs=[.0032,.0050,.0042,.0012])
# saç: topuz, örgü, bıyık
def sac(st,bz=1,orgu=1):
    h=R.g('head',st); qs=Q(); qs.b((0,.018,H+.146),.0945,(.90,1.07,.99)); qs.b((0,-.010,H+.176),.080,(.96,1.0,.76)); qs.b((0,.060,H+.090),.066,(1.05,.75,1.1)); qs.b2((.066,.022,H+.110),.034,(.62,1.2,1.25))
    def ds(p,n): # tel tel saç: başın arkasına doğru yivler, alında açıklık
        a=math.atan2(p.x,-(p.y-.01)); w=.0024*math.sin(a*26+9*NZ.noise(p*14))*(.4+.6*min(1,abs(a)))+.0016*NZ.noise(p*70); aln=max(0,min(1,(1.50-abs(a))/.22)); on=H+.158+.010*math.cos(a*1.0)+.004*math.sin(a*9)
        if p.y<.03 and p.z<on+.012 and aln>0: w-=.034*min(1,(on+.012-p.z)/.014)*aln
        return w
    gs=qs.out(.0062,2,.34,lambda p,n:.45+.35*NZ.noise(p*30),ds,name='sac_',m='sac',uvk=1); h.parts+=gs.parts
    def tel(P,r0,m='sac',yas=.42): # yassı saç tutamı
        n=len(P); bm=bmesh.new(); rows=[]
        for i,p in enumerate(P):
            p=Vector(p); d=(Vector(P[min(i+1,n-1)])-Vector(P[max(i-1,0)])).normalized(); o=Vector((p.x,p.y-.01,0)); o=o.normalized() if o.length>1e-4 else Vector((0,1,0)); o=(o-d*o.dot(d)).normalized(); w=d.cross(o); t=i/(n-1); r=r0*(1-.18*t)*(1 if t<.72 else max(.06,1-(t-.72)/.28)); rows.append([bm.verts.new(p+w*math.cos(a)*r+o*math.sin(a)*r*yas) for a in LS(0,2*PI,7)[:-1]])
        for A,B in zip(rows,rows[1:]): [bm.faces.new([A[k],A[(k+1)%6],B[(k+1)%6],B[k]]) for k in range(6)]
        bm.faces.new(rows[0][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); h.add(bm,m,smooth=80,uvk=4,tone=random.uniform(.2,.8))
    rr=random.Random(4)
    for a in LS(1.32,2*PI-1.32,19): # omuza dökülen saç (a: 0 yüz yönü)
        x,y=math.sin(a),-math.cos(a); L=(.205 if abs(a-PI)<1.5 else .150)+rr.uniform(-.025,.03); k=1.0+.10*rr.uniform(-1,1); tel([(x*.060,.014+y*.072,H+.158),(x*.080,.014+y*.090,H+.118),(x*.092,.018+y*.104,H+.045),(x*.091*k,.022+y*.108*k,H-.02),(x*.088*k,.026+y*.112*k,H+.112-L*.90),(x*.080*k,.028+y*.110*k,H+.112-L*1.08)],.0175)
    if orgu:
        h.ball('sac',.030,(0,.060,H+.236),sc=(1,1.05,.95),u=12,v=9); h.torus('pirinc',.0235,.0045,(0,.056,H+.215),(.45,0,0),seg=16,sd=6); [tel([(.012*math.cos(q),.062+.012*math.sin(q),H+.252),(.030*math.cos(q),.095+.02*math.sin(q),H+.240),(.034*math.cos(q),.128+.016*math.sin(q),H+.180),(.026*math.cos(q),.140+.012*math.sin(q),H+.090),(.012*math.cos(q),.142+.006*math.sin(q),H+.02)],.013) for q in(0,1.3,2.6,3.9,5.2)]
        for s in(-1,1): # yüzün iki yanında ince örgü
            P=[(s*(.082+.004*math.sin(t*3)),-.040-.022*t,H+.118-.235*t) for t in LS(0,1,15)]; h.tube('sac',P,.008,6,rs=[(.0085 if i%2 else .0062)*(1-.25*i/14) for i in range(15)],smooth=70); h.torus('pirinc',.0072,.0028,P[-3],seg=9,sd=4); h.torus('pirinc',.0074,.0028,P[-5],seg=9,sd=4)
    if bz: [h.tube('sac',[(s*.0025,-.1130,H+.0565),(s*.016,-.1125,H+.0540),(s*.031,-.1030,H+.0440),(s*.041,-.0920,H+.0270),(s*.043,-.0870,H+.0100)],.008,6,rs=[.0042,.0062,.0056,.0036,.0008]) for s in(-1,1)]
sac('sac1'); sac('sac2',0,0)
h=R.g('head','sakal'); tufts(h,'sac',[((.070*math.sin(a),-.090*math.cos(a)+.006,H+.026-.016*math.cos(a)),(math.sin(a)*.5,-math.cos(a)*.5,-.7)) for a in LS(-1.35,1.35,17)],.15,.015,down=1.4,n=3,curl=.05,jit=.16); [h.tube('sac',[(s*.0025,-.1140,H+.0560),(s*.018,-.1130,H+.0530),(s*.036,-.1010,H+.0390),(s*.046,-.0900,H+.0120)],.009,6,rs=[.0055,.0080,.0062,.0012]) for s in(-1,1)]
h=R.g('head','ortu'); h.lathe('kumas2',[(.112,H-.05),(.118,H+.04),(.115,H+.13),(.104,H+.20),(.066,H+.245),(0,H+.255)],20,tf=T((0,.014,0),sc=(.95,1.08,1)),a0=-PI/2+.82,a1=1.5*PI-.82,ring=.05); h.lathe('kumas2',[(.108,H+.165),(.098,H+.21),(.064,H+.248),(0,H+.257)],20,tf=T((0,.010,0),sc=(.95,1.12,1))); h.lathe('kumas2',[(.112,H-.04),(.150,H-.09),(.175,H-.13)],20,tf=T((0,.01,0),sc=(1,.9,1))); [h.ball('pirinc',.0075,(.112*math.sin(a),-.118*math.cos(a)+.01,H+.172),u=5,v=3) for a in LS(-.9,.9,9)]
h=R.g('head','sarik'); [h.torus('kumas2',.098-.008*i,.026,(0,.008,H+.165+i*.026),(.10*(-1)**i,.09*(-1)**(i//2),i),seg=20,sd=7) for i in range(4)]; h.ball('kumas2',.07,(0,.01,H+.225),sc=(1,1.05,.7),u=12,v=8)
h=R.g('head','pece'); h.lathe('kumas2',[(.105,H-.06),(.104,H+.0),(.101,H+.05),(.096,H+.078)],18,tf=T((0,-.012,0),sc=(1,1.18,1))); h.lathe('kumas1',[(.118,H-.05),(.120,H+.05),(.116,H+.14),(.103,H+.21),(.064,H+.255),(0,H+.265)],18,tf=T((0,.012,0),sc=(.96,1.12,1)),a0=-PI/2+.80,a1=1.5*PI-.80,ring=.06); h.lathe('kumas1',[(.112,H+.155),(.101,H+.205),(.062,H+.252),(0,H+.262)],18,tf=T((0,.004,0),sc=(.96,1.16,1))); h.lathe('kumas1',[(.115,H-.045),(.165,H-.085),(.205,H-.13)],18,tf=T((0,.01,0),sc=(1,.85,1)))
# el (çıplak)
f=R.g('hand.l','ten'); f.box('ten',(.092,.080,.042),(wr.x+.060,-.004,wr.z),bev=.016,seg=2); f.tube('ten',[(wr.x-.02,0,wr.z),(wr.x+.03,0,wr.z)],.034,10)
for k in range(4): y=-.033+k*.022; f.tube('ten',[(wr.x+.097,y,wr.z+.004),(wr.x+.130,y,wr.z-.012),(wr.x+.126,y,wr.z-.044),(wr.x+.093,y,wr.z-.056)],.0110,6)
f.tube('ten',[(wr.x+.045,-.040,wr.z-.006),(wr.x+.076,-.057,wr.z-.026),(wr.x+.102,-.044,wr.z-.048)],.0125,6); R.mirror(['hand.l'],'ten')
def govde(st,m,k=1.0,ring=.07): R.g('chest',st).lathe(m,[(.80,1.18),(.93,1.27),(1.0,1.38),(.98,1.46),(.70,1.54),(.42,1.60),(.33,1.65)],26,tf=T(sc=(.205*k,.142*k,1)),ring=ring); R.g('spine',st).lathe(m,[(.93,1.02),(.90,1.10),(.90,1.18),(.96,1.24)],26,tf=T(sc=(.182*k,.129*k,1)))
def kol(st,m,cuff=None,r=1.0): u=R.g('upperarm.l',st); u.tube(m,[(sx.x-.03,0,sx.z),(sx.x+.05,0,sx.z),(sx.x+.16,0,sx.z),(sx.x+.29,0,sx.z)],.07,12,rs=[.080*r,.080*r,.066*r,.057*r]); l=R.g('lowerarm.l',st); l.tube(m,[(e.x-.01,0,e.z),(e.x+.10,0,e.z),(e.x+.24,0,e.z)],.05,12,rs=[.056*r,.058*r,.050*r]); (cuff and l.lathe(cuff,[(.050*r,-.03),(.060*r,-.025),(.060*r,.025),(.050*r,.03)],14,(wr.x-.022,0,wr.z),X))
def bacak(st,m,boot='deri',fur=None):
    t=R.g('upperleg.l',st); t.tube(m,[(q.x-.01,0,q.z+.04),(q.x,0,q.z-.10),(q.x,0,q.z-.28),(q.x,0,kn.z)],.09,12,rs=[.096,.098,.082,.064]); s=R.g('lowerleg.l',st); s.tube(m,[(kn.x,0,kn.z+.03),(kn.x,.01,kn.z-.10)],.07,12,rs=[.066,.070]); s.tube(boot,[(kn.x,.008,kn.z-.09),(kn.x,.010,kn.z-.20),(an.x,0,an.z-.01)],.07,12,rs=[.077,.074,.058]); s.torus(boot,.077,.011,(kn.x,.008,kn.z-.095),seg=16,sd=6)
    if fur: tufts(s,fur,[((an.x+.074*math.cos(a),.074*math.sin(a),kn.z-.085),(math.cos(a),math.sin(a),.2)) for a in LS(0,2*PI,14,endpoint=False)],.075,.018,down=.8,n=2)
    ft=R.g('foot.l',st); ft.box(boot,(.100,.235,.080),(an.x,-.052,an.z-.047),bev=.034,seg=3); ft.box(boot,(.106,.255,.024),(an.x,-.058,.011),bev=.008,seg=1); R.mirror(['upperleg.l','lowerleg.l','foot.l'],st)
def panel(st,m,a0,a1,z0,z1,fl=.10,th=.010,r0=(.192,.142),n=8,nz=7,trim=None): # etek parçası
    bm=bmesh.new(); g=[[bm.verts.new(((r0[0]+fl*(j/nz)**.8)*math.cos(a0+(a1-a0)*i/n),(r0[1]+fl*(j/nz)**.8)*math.sin(a0+(a1-a0)*i/n)+.012*math.sin(i*2.1+j*.8)*j/nz,z0+(z1-z0)*j/nz)) for i in range(n+1)] for j in range(nz+1)]; [bm.faces.new([g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]]) for j in range(nz) for i in range(n)]; bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=th); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); R.g('hips',st).add(bm,m,smooth=60)
    if trim: pts=[((r0[0]+fl)*math.cos(a)*1.01,(r0[1]+fl)*math.sin(a)*1.01,z1+.012) for a in LS(a0,a1,n+1)]; R.g('hips',st).tube(trim,pts,.011,6)
def kemer(st,z=1.045,m='deri',tok='pirinc'): h=R.g('hips',st); h.lathe(m,[(1.0,z-.032),(1.07,z-.028),(1.07,z+.028),(1.0,z+.032)],28,tf=T(sc=(.194,.146,1))); h.lathe(tok,[(0,.012),(.030,.010),(.042,.003),(.044,-.006)],12,(0,-.160,z),(PI/2,0,0)); h.box(m,(.085,.048,.080),(-.185,-.080,z-.06),(0,0,.5),bev=.014,seg=2)
# ==== z1 keçe kaftan ====
govde('z1','kumas1'); kol('z1','kumas1','kumas2',.97); bacak('z1','kumas3','deri','kurk'); kemer('z1'); R.g('hips','z1').lathe('kumas3',[(.55,.86),(.85,.90),(1.0,.97),(.96,1.06)],22,tf=T(sc=(.186,.138,1)))
c=R.g('chest','z1'); c.tube('kumas2',[(.085,-.045,1.605),(.055,-.110,1.535),(-.005,-.158,1.42),(-.075,-.160,1.27),(-.105,-.142,1.17)],.019,7); c.tube('kumas2',[(-.085,-.045,1.605),(-.060,-.108,1.535),(-.028,-.146,1.46)],.019,7); c.lathe('kumas2',[(.082,1.575),(.094,1.60),(.086,1.645),(.076,1.65)],18)
panel('z1','kumas1',-PI/2+.10,-PI/2+1.55,1.05,.56,.105,trim='kumas2'); panel('z1','kumas1',-PI/2-1.55,-PI/2-.10,1.05,.56,.105,trim='kumas2'); panel('z1','kumas1',PI/2-1.52,PI/2+1.52,1.05,.54,.115,n=12,trim='kumas2'); R.mirror(['upperarm.l','lowerarm.l'],'z1')
# kaftan süsleri: deri yelek, kürk yaka, kuşak, bileklik
c.lathe('deri2',[(.945,1.185),(1.02,1.27),(1.075,1.38),(1.05,1.46),(.80,1.535),(.52,1.585)],26,tf=T(sc=(.205,.143,1)),a0=-PI/2+.42,a1=1.5*PI-.42,ring=.06)
for s in(-1,1):
    P_=[(s*.205*1.0*math.cos(PI/2-.42+.0)*0+s*(.205*r_*math.sin(.44)),-.143*r_*math.cos(.44),z_) for r_,z_ in((.955,1.185),(1.03,1.27),(1.085,1.38),(1.06,1.46),(.82,1.535))]; c.tube('kumas2',P_,.0085,6); [c.ball('pirinc',.0075,(P_[k][0]+s*.018,P_[k][1]+.004,P_[k][2]+.02),u=6,v=4) for k in(0,1,2)]
    c.tube('kumas2',[(.205*1.075*math.cos(a)*1.0,.143*1.075*math.sin(a),1.375) for a in (LS(-PI/2+.46,PI/2-.55,9) if s>0 else LS(PI/2+.55,1.5*PI-.46,9))],.0065,5)
tufts(c,'kurk',[((.125*math.cos(a),.012+.100*math.sin(a),1.585-.022*abs(math.cos(a))),(math.cos(a),math.sin(a),.45)) for a in LS(-PI/2+.38,1.5*PI-.38,24)],.072,.017,down=.55,n=3)
h=R.g('hips','z1'); h.lathe('kumas2',[(1.0,.998),(1.075,1.004),(1.085,1.052),(1.075,1.094),(1.0,1.100)],28,tf=T(sc=(.194,.146,1))); kemer('z1',1.035); h.plate('kumas2',[(-.036,0),(.036,0),(.044,-.30),(.004,-.335),(-.040,-.29)],.008,(-.075,-.176,1.05),(PI/2-.20,0,-.16),bev=.002,seg=1); h.tube('deri',[(.165,-.115,1.03),(.198,-.105,.96)],.006,5); h.lathe('deri2',[(0,-.062),(.036,-.058),(.046,-.02),(.034,.030),(.020,.044),(.026,.058)],12,(.205,-.100,.925))
l=R.g('lowerarm.l','z1'); l.lathe('deri2',[(.054,-.080),(.064,-.074),(.060,.02),(.053,.082),(.049,.086)],16,(e.x+.140,0,e.z),X); [l.torus('deri',r_,.0050,(e.x+.140+x,0,e.z),X,seg=16,sd=5) for x,r_ in((-.055,.0635),(-.015,.0615),(.030,.0585),(.066,.0555))]
R.mirror(['lowerarm.l'],'z1') if False else [R.g('lowerarm.r','z1').copy(o,Matrix.Diagonal((-1,1,1,1))) for o in l.parts[-5:]]
# ==== z2 deri zırh ====
govde('z2','kumas2',.97); kol('z2','kumas2'); bacak('z2','kumas3','deri'); kemer('z2'); R.g('hips','z2').lathe('kumas3',[(.55,.86),(.85,.90),(1.0,.97),(.96,1.06)],22,tf=T(sc=(.186,.138,1)))
c=R.g('chest','z2'); c.lathe('deri2',[(.93,1.19),(1.0,1.27),(1.06,1.38),(1.03,1.46),(.80,1.52)],26,tf=T(sc=(.215,.152,1)),ring=.06)
for z,r_ in((1.23,.226),(1.33,.234),(1.43,.232)): c.torus('deri',1,.0085,(0,0,0),seg=28,sd=5,tf=T((0,0,z),sc=(r_*.98,r_*.70,1))) if False else c.tube('deri',[(r_*math.cos(a),r_*.708*math.sin(a),z) for a in LS(0,2*PI,26,endpoint=False)],.0085,5,closed=True); [c.ball('pirinc',.0085,(r_*1.02*math.cos(a),r_*.722*math.sin(a),z),u=5,v=3) for a in LS(0,2*PI,12,endpoint=False)]
[c.tube('deri',[(s*.115,-.120,1.505),(s*.125,-.05,1.560),(s*.118,.06,1.545),(s*.10,.13,1.49)],.020,7) for s in(-1,1)]; sp=R.g('spine','z2'); sp.lathe('deri2',[(1.0,1.06),(1.03,1.12),(1.03,1.19)],24,tf=T(sc=(.186,.135,1)))
for k in range(13): a=2*PI*k/13+.12; L=.27+.03*(k%2); R.g('hips','z2').plate('deri2',[(-.042,0),(.042,0),(.046,-L*.8),(0,-L),(-.046,-L*.8)],.012,(.212*math.cos(a),.160*math.sin(a),1.02),(PI/2-.16,0,a+PI/2),bev=.003,seg=1); R.g('hips','z2').ball('pirinc',.008,(.238*math.cos(a),.186*math.sin(a),1.02-L*.62),u=5,v=3)
u=R.g('upperarm.l','z2')
for i,(x0,rr,w) in enumerate(((.005,.112,.10),(.062,.100,.095),(.118,.088,.085))): u.lathe('deri2',[(rr*.55,-w/2-.028),(rr*.92,-w/2-.010),(rr,-w*.2),(rr*1.03,w/2),(rr*.98,w/2+.002)],18,(sx.x+x0,0,sx.z-.010),X,a0=PI*.5-.05,a1=PI*1.5+.05); [u.ball('pirinc',.0075,(sx.x+x0+w*.30,rr*1.02*math.cos(a),sx.z-.01+rr*1.02*math.sin(a)),u=5,v=3) for a in LS(.3,PI-.3,5)]
l=R.g('lowerarm.l','z2'); l.lathe('deri2',[(.054,-.085),(.066,-.078),(.062,.02),(.054,.10),(.050,.104)],16,(e.x+.130,0,e.z),X); [l.torus('deri',r_,.006,(e.x+.130+x,0,e.z),X,seg=16,sd=5) for x,r_ in((-.06,.0655),(.0,.063),(.06,.058))]; f=R.g('hand.l','z2'); f.box('deri',(.070,.088,.050),(wr.x+.048,-.004,wr.z),bev=.016,seg=2)
s=R.g('lowerleg.l','z2'); s.lathe('deri2',[(.074,-.12),(.081,-.09),(.077,.02),(.066,.12),(.069,.13)],16,(kn.x,.008,kn.z-.21),(PI,0,0),a0=PI*.5-1.5,a1=PI*.5+1.5); [s.torus('deri',r_,.006,(kn.x,.008,z),seg=16,sd=5) for z,r_ in((kn.z-.14,.083),(kn.z-.26,.074))]; s.lathe('deri2',[(0,.030),(.036,.026),(.058,.010),(.064,-.008)],14,(kn.x,-.056,kn.z+.005),(PI/2,0,0)); R.mirror(['upperarm.l','lowerarm.l','hand.l'],'z2'); [R.g('lowerleg.r','z2').copy(o,Matrix.Diagonal((-1,1,1,1))) for o in s.parts[-4:]]
# ==== z4 ayaz zırhı, z5 kor zırhı: plaka ====
def diken(g,m,p,d,L,r,n=6,sm=8,k=.78): # kristal/boynuz
    d=Vector(d).normalized(); Q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); bm=bmesh.new(); rows=[[bm.verts.new((r*f*math.cos(2*PI*i/n),r*f*math.sin(2*PI*i/n),L*t)) for i in range(n)] for t,f in((0,.7),(.18,1),(k,.72))]; t=bm.verts.new((r*.1,0,L))
    for A,B in zip(rows,rows[1:]): [bm.faces.new([A[i],A[(i+1)%n],B[(i+1)%n],B[i]]) for i in range(n)]
    [bm.faces.new([rows[-1][i],rows[-1][(i+1)%n],t]) for i in range(n)]; bm.faces.new(rows[0][::-1]); g.add(bm,m,Matrix.Translation(Vector(p))@Q,smooth=sm,tone=random.random())
def plaka(st,m,trim,isik,kor):
    govde(st,'kumas2',.96); kol(st,'zincir'); bacak(st,'kumas3','deri'); kemer(st,tok=trim); R.g('hips',st).lathe('kumas3',[(.55,.86),(.85,.90),(1.0,.97),(.96,1.06)],22,tf=T(sc=(.186,.138,1))); c=R.g('chest',st)
    bm=bmesh.new(); nu,nv=28,10; G=[]
    for j in range(nv+1):
        z=1.17+.36*j/nv; w=.208+.040*S_(0,.55,j/nv)-.075*S_(.72,1,j/nv); d=.148+.036*S_(0,.6,j/nv)-.055*S_(.7,1,j/nv); row=[]
        for i in range(nu):
            a=2*PI*i/nu; pec=.016*math.exp(-((abs(math.cos(a))-.42)/.28)**2)*math.exp(-((j/nv-.58)/.24)**2)*(1 if math.sin(a)<0 else .3); keel=.014*max(0,-math.sin(a))**14; row.append(bm.verts.new(((w+pec)*math.cos(a),(d+pec+keel)*math.sin(a),z)))
        G.append(row)
    [bm.faces.new([G[j][i],G[j][(i+1)%nu],G[j+1][(i+1)%nu],G[j+1][i]]) for j in range(nv) for i in range(nu)]; c.add(bm,m,smooth=42)
    c.tube(trim,[(.209*math.cos(a),.150*math.sin(a),1.172) for a in LS(0,2*PI,28,endpoint=False)],.010,6,closed=True); c.tube(trim,[(.175*math.cos(a),.131*math.sin(a)-.002,1.528) for a in LS(0,2*PI,24,endpoint=False)],.009,6,closed=True); c.lathe(trim,[(0,.020),(.026,.017),(.042,.006),(.046,-.006)],8,(0,-.206,1.385),(PI/2,0,0)); c.ball(isik,.021,(0,-.222,1.385),u=10,v=7)
    for s in(-1,1): c.tube(isik,[(s*.040,-.204,1.385),(s*.085,-.196,1.415),(s*.135,-.172,1.400),(s*.165,-.135,1.44)],.0045,5); c.tube(isik,[(s*.012,-.200,1.345),(s*.030,-.186,1.27),(s*.020,-.172,1.19)],.0045,5)
    p=R.g('spine',st); p.lathe(m,[(1.0,1.045),(1.06,1.06),(1.04,1.115),(1.07,1.125),(1.05,1.18),(1.0,1.19)],24,tf=T(sc=(.188,.136,1)))
    for k in range(8):
        a=2*PI*k/8+PI/8; ln=.36 if abs(math.cos(a))>.5 else .27
        for i in range(3): w=.088-.004*i; R.g('hips',st).plate(m,[(-w,0),(w,0),(w*1.03,-ln/3*.95),(0,-ln/3*1.18),(-w*1.03,-ln/3*.95)],.013,((.214+.024*i)*math.cos(a),(.162+.024*i)*math.sin(a),1.03-ln/3*i),(PI/2-.18,0,a+PI/2),bev=.004,seg=1)
    u=R.g('upperarm.l',st); R0=.135 if kor else .122
    for i,(x0,rr,w) in enumerate(((.0,R0,.12),(.075,R0*.90,.10),(.135,R0*.78,.085))): u.lathe(m,[(rr*.35,-w/2-.055),(rr*.80,-w/2-.030),(rr,-w*.15),(rr*1.05,w/2),(rr*.98,w/2+.002)],20,(sx.x+x0,0,sx.z-.012),X,a0=PI*.5-.10,a1=PI*1.5+.10); u.tube(trim,[(sx.x+x0+w/2,rr*1.05*math.cos(a),sx.z-.012+rr*1.05*math.sin(a)) for a in LS(-.10,PI+.10,14)],.0065,5)
    if kor:
        for d,L,r in(((.35,-.35,1),.30,.036),((.35,.25,1),.25,.032),((.9,-.05,.75),.21,.030)): diken(u,'boynuz',(sx.x+.02+.05*d[0],.05*d[1]*2,sx.z+.085),d,L,r,7,30,.55)
    else: [diken(u,'buz',(sx.x+x_,y_,sx.z+.075),(dx,y_*4,1),L,r) for x_,y_,dx,L,r in((-.02,-.03,.15,.26,.030),(.04,.03,.35,.22,.027),(.00,.06,.1,.17,.022),(.06,-.05,.55,.18,.022),(-.03,.02,-.2,.15,.020))]
    u.tube(isik,[(sx.x+.05,.02+R0*math.cos(a)*1.0,sx.z-.012+R0*1.01*math.sin(a)) for a in LS(.6,PI-.6,8)],.0040,5)
    l=R.g('lowerarm.l',st); l.lathe(m,[(.056,-.095),(.072,-.088),(.068,.0),(.056,.105),(.060,.112),(.052,.114)],18,(e.x+.132,0,e.z),X); l.plate(trim,[(-.06,-.018),(.05,-.012),(.075,0),(.05,.012),(-.06,.018)],.010,(e.x+.128,0,e.z+.068),bev=.003,seg=1); diken(l,'boynuz' if kor else 'buz',(e.x+.03,.055,e.z+.01),(-.7,.9,.2),.13,.024,6,30 if kor else 8); l.tube(isik,[(e.x+.06,-.066,e.z+.01),(e.x+.13,-.069,e.z-.005),(e.x+.20,-.060,e.z+.01)],.004,5)
    f=R.g('hand.l',st); f.box('deri',(.095,.086,.048),(wr.x+.060,-.004,wr.z),bev=.016,seg=2); f.plate(m,[(-.036,-.038),(.034,-.042),(.038,.038),(-.036,.036)],.014,(wr.x+.055,0,wr.z+.030),bev=.004,seg=1); [f.box(m,(.030,.021,.014),(wr.x+.112,-.036+k*.0235,wr.z+.014),(0,.35,0),bev=.004,seg=1) for k in range(4)]
    t=R.g('upperleg.l',st); t.lathe(m,[(.104,-.16),(.110,-.14),(.098,.06),(.092,.10)],16,(q.x+.004,-.004,q.z-.20),(PI,0,0),a0=PI*.5-1.6,a1=PI*.5+1.6)
    s=R.g('lowerleg.l',st); s.lathe(m,[(.076,-.14),(.086,-.11),(.080,.02),(.068,.13),(.073,.14)],18,(kn.x,.006,kn.z-.20),(PI,0,0),a0=PI*.5-1.55,a1=PI*.5+1.55); s.lathe(m,[(0,.044),(.034,.038),(.062,.018),(.072,-.006)],7,(kn.x,-.058,kn.z+.008),(PI/2,0,0)); s.tube(trim,[(kn.x,-.082,kn.z-.09),(kn.x,-.086,kn.z-.2),(kn.x,-.076,kn.z-.31)],.0065,5); ft=R.g('foot.l',st); ft.lathe(m,[(0,.040),(.03,.036),(.056,.014),(.060,-.05)],14,(an.x,-.155,an.z-.045),(PI/2,0,0)); ft.box(m,(.108,.10,.05),(an.x,-.07,an.z-.012),(.35,0,0),bev=.012,seg=1)
    R.mirror(['upperarm.l','lowerarm.l','hand.l'],st); [R.g(b_+'.r',st).copy(o,Matrix.Diagonal((-1,1,1,1))) for b_,n_ in(('upperleg',1),('lowerleg',3),('foot',2)) for o in R.g(b_+'.l',st).parts[-n_:]]
    ring=[((.196*math.cos(a),.02+.142*math.sin(a),1.560-.030*abs(math.cos(a))),(math.cos(a),math.sin(a),.35)) for a in LS(0,2*PI,30,endpoint=False)]; tufts(c,'kurk',ring,.125,.024,down=.55,n=3)
plaka('z4','ayazcelik','gumus','buzisik',0); plaka('z5','korcelik','pirinc','kor',1)
# ==== miğferler ====
h=R.g('head','m1'); h.lathe('kurk',[(.116,H+.095),(.142,H+.105),(.144,H+.165),(.118,H+.180)],20,tf=T((0,.004,0),sc=(.95,1.06,1))); h.lathe('kumas2',[(.116,H+.165),(.108,H+.225),(.064,H+.285),(0,H+.315)],18,tf=T((0,.004,0),sc=(.95,1.06,1))); tufts(h,'kurk',[((.136*math.cos(a),.004+.146*math.sin(a),H+.150),(math.cos(a),math.sin(a),.5)) for a in LS(0,2*PI,26,endpoint=False)],.062,.017,down=.5,n=3); [h.box('kurk',(.026,.082,.13),(s*.110,.016,H+.050),(0,s*-.08,0),bev=.012,seg=2) for s in(-1,1)]; h.ball('kurk',.026,(0,.004,H+.325),u=8,v=6)
def tolga(st,m,trim,top=.44):
    h=R.g('head',st); h.lathe(m,[(.120,H+.130),(.122,H+.150),(.118,H+.19),(.102,H+.245),(.070,H+.305),(.032,H+.36),(.014,H+.40),(.010,H+top)],22,tf=T((0,.004,0),sc=(.95,1.08,1))); h.lathe(trim,[(.121,H+.122),(.130,H+.125),(.130,H+.158),(.121,H+.160)],22,tf=T((0,.004,0),sc=(.95,1.08,1))); return h
h=tolga('m2','celik','pirinc'); h.box('pirinc',(.022,.022,.105),(0,-.136,H+.098),(.05,0,0),bev=.006,seg=1); h.lathe('zincir',[(.116,H+.135),(.122,H+.06),(.134,H-.01),(.156,H-.07),(.176,H-.105)],26,tf=T((0,.012,0),sc=(1,1.02,1)),a0=-PI/2+.92,a1=1.5*PI-.92); tufts(h,'tug',[((.008*math.cos(a),.008*math.sin(a),H+.43),(math.cos(a)*.5,math.sin(a)*.5+.5,.9)) for a in [i*PI/4 for i in range(8)]],.14,.008,down=-.25,n=3,curl=1.0,jit=.3)
def maske(h,m,v0=.0,goz='buzisik'):
    bm=bmesh.new(); nu,nv=18,14; g=[[bm.verts.new(face(i/nu*.86+.07,v0+(1-v0)*j/nv)*1.0+Vector((0,-.012,0))) for i in range(nu+1)] for j in range(nv+1)]; [bm.faces.new([g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]]) for j in range(nv) for i in range(nu)]; bm.normal_update(); (sum(f.normal.y for f in bm.faces)>0) and bmesh.ops.reverse_faces(bm,faces=bm.faces); h.add(bm,m,smooth=180); [h.box(goz,(.030,.004,.0085),(s*.041,-.1125,H+.105),(0,s*.12,s*-.36),bev=.002,seg=1) for s in(-1,1)]
h=tolga('m4','ayazcelik','gumus',.41); maske(h,'ayazcelik',.42); [diken(h,'buz',(0,-.10+i*.052,H+.235+.10*math.sin(i*.72)),(0,-.55+i*.36,1),.15+.09*math.sin(i*.8),.024) for i in range(6)]; [diken(h,'buz',(s*.108,.01,H+.185),(s*.8,.15,1),.21,.023) for s in(-1,1)]; h.lathe('zincir',[(.116,H+.135),(.122,H+.06),(.134,H-.01),(.156,H-.07),(.176,H-.105)],24,tf=T((0,.012,0),sc=(1,1.02,1)),a0=-PI/2+.98,a1=1.5*PI-.98)
h=tolga('m5','korcelik','pirinc',.36); maske(h,'korcelik',0,'kor')
for s in(-1,1): h.tube('boynuz',[(s*.100,-.01,H+.175),(s*.165,-.02,H+.205),(s*.205,-.045,H+.285),(s*.190,-.075,H+.385),(s*.150,-.090,H+.455)],.03,8,rs=[.036,.033,.026,.016,.003]); h.tube('kor',[(s*.030,-.118,H+.195),(s*.050,-.098,H+.255),(s*.030,-.060,H+.315)],.0045,5)
h.lathe('korcelik',[(.120,H+.130),(.128,H+.05),(.142,H-.02),(.170,H-.085)],24,tf=T((0,.012,0),sc=(1,1.02,1)),a0=-PI/2+.98,a1=1.5*PI-.98); [diken(h,'boynuz',(0,-.10+i*.06,H+.22+.09*math.sin(i*.8)),(0,-.4+i*.35,1),.10,.018,6,30,.55) for i in range(5)]
# ==== köylü ekleri ====
c=R.g('chest','onluk'); c.plate('deri2',[(-.115,-.15),(.115,-.15),(.095,.16),(-.095,.16)],.014,(0,-.176,1.33),(PI/2-.02,0,0),bev=.004,seg=1); [c.tube('deri',[(s*.09,-.170,1.48),(s*.10,-.09,1.572),(s*.07,.05,1.575),(-s*.05,.15,1.40)],.010,5) for s in(-1,1)]; panel('onluk','deri2',-PI/2-.72,-PI/2+.72,1.06,.55,.135,th=.012); R.g('hips','onluk').box('ahsap',(.02,.03,.20),(.215,-.02,.93),(.1,.1,0),bev=.006); R.g('hips','onluk').box('demir',(.05,.10,.05),(.222,-.03,1.03),bev=.01)
govde('cuppe','kumas1',1.05); kol('cuppe','kumas1','kumas2',1.10); h=R.g('hips','cuppe'); h.lathe('kumas1',[(1.0,1.06),(1.08,.90),(1.22,.65),(1.40,.38),(1.52,.14),(1.50,.12)],28,tf=T(sc=(.192,.150,1)),ring=.12); h.lathe('kumas2',[(1.53,.20),(1.56,.19),(1.56,.12),(1.51,.11)],28,tf=T(sc=(.192,.150,1))); kemer('cuppe'); l=R.g('lowerarm.l','cuppe'); l.lathe('kumas1',[(.056,-.10),(.085,.0),(.125,.10),(.122,.105)],18,(e.x+.155,0,e.z-.012),X); l.torus('kumas2',.123,.009,(e.x+.257,0,e.z-.012),X,seg=18,sd=5); R.mirror(['upperarm.l','lowerarm.l'],'cuppe'); bacak('cuppe','kumas3','deri')
c=R.g('chest','cuppe'); c.lathe('kumas2',[(.082,1.575),(.096,1.60),(.088,1.65),(.076,1.655)],18); c.tube('kumas2',[(.0,-.128,1.585),(.0,-.158,1.45),(.0,-.162,1.30),(0,-.145,1.17)],.018,7)
c=R.g('chest','muska'); [c.ball('kemik',.013,(.135*math.sin(a),-.155*math.cos(a)-.006,1.50-.085*math.cos(a)),sc=(.8,.8,1.6),u=7,v=5) for a in LS(-1.2,1.2,13)]; c.lathe('pirinc',[(0,.012),(.030,.009),(.040,0)],12,(0,-.178,1.375),(PI/2,0,0)); c.ball('buzisik',.012,(0,-.190,1.375),u=8,v=6); [c.tube('kemik',[(s*.05,-.168,1.40),(s*.062,-.170,1.35),(s*.050,-.168,1.31)],.007,5,rs=[.008,.006,.001]) for s in(-1,1)]
c=R.g('chest','kurkomuz'); ring=[((.215*math.cos(a),.02+.155*math.sin(a),1.560-.040*abs(math.cos(a))),(math.cos(a),math.sin(a),.35)) for a in LS(0,2*PI,34,endpoint=False)]; tufts(c,'kurk',ring,.17,.028,down=.55,n=3); tufts(c,'kurk',[((p[0]*.75,p[1]*.8,p[2]+.03),d) for p,d in ring[::2]],.12,.025,down=.1,n=3)
cols=dict(ten=((.62,.40,.28),0,.6),sac=((.05,.035,.03),0,.7),gozak=((.85,.85,.82),0,.3),gozk=((.05,.03,.02),0,.2),kumas1=((.35,.14,.08),0,.9),kumas2=((.75,.55,.25),0,.9),kumas3=((.14,.13,.13),0,.9),deri=((.20,.10,.055),0,.6),deri2=((.32,.17,.09),0,.55),kurk=((.33,.24,.17),0,.9),pirinc=((.80,.55,.22),1,.3),celik=((.55,.57,.6),1,.35),zincir=((.32,.33,.35),1,.45),ayazcelik=((.30,.48,.62),1,.28),gumus=((.8,.85,.9),1,.25),buz=((.45,.80,.95),0,.15),buzisik=((.2,.8,1),0,.3,8),korcelik=((.10,.09,.10),1,.4),kor=((1,.35,.05),0,.4,12),boynuz=((.22,.14,.09),0,.5),tug=((.55,.03,.02),0,.7),ahsap=((.25,.13,.06),0,.6),demir=((.12,.12,.13),.8,.5),kemik=((.8,.74,.6),0,.5))
SETS=[('ten','sac1','z1'),('ten','sac1','z2','m1'),('ten','z2','m2'),('ten','z4','m4'),('ten','z5','m5'),('ten','sac2','sakal','cuppe','muska'),('ten','sac2','sakal','z1','onluk'),('ten','ortu','cuppe'),('ten','pece','z2'),('ten','sarik','sakal','z1')]
def pv():
    obs=[g.o for g in R.G.values() if g.parts]; ims=[]; import cv2
    for i,st in enumerate(SETS):
        for o in obs: o.hide_render=not(o.name.split('__')[-1] in st)
        preview(f'/tmp/alp{i}.jpg',(1.15,-3.0,1.35),(0,0,.98),cols=cols,samples=12,fov=40,res=(380,560)); ims.append(cv2.imread(f'/tmp/alp{i}.jpg'))
    cv2.imwrite('/home/claude/oyun/test/alp.jpg',cv2.vconcat([cv2.hconcat(ims[:5]),cv2.hconcat(ims[5:])]))
    if '-yuz' in sys.argv:
        cl=dict(cols); cl['ten']=((.62,.38,.25),0,.55); cl['sac']=((.035,.025,.02),0,.5); ims=[]
        for k,(st,cam) in enumerate(((('ten','sac1','z1'),(.0,-.95,1.76)),(('ten','sac1','z1'),(.55,-.75,1.78)),(('ten','sac1','z1'),(.35,.95,1.85)),(('ten','sac2','sakal','cuppe'),(.35,-.88,1.76)),(('ten','ortu','cuppe'),(-.35,-.88,1.76)))):
            for o in obs: o.hide_render=not(o.name.split('__')[-1] in st)
            preview(f'/tmp/yuz{k}.jpg',cam,(0,0,1.71),cols=cl,samples=20,fov=30,res=(420,460)); ims.append(cv2.imread(f'/tmp/yuz{k}.jpg'))
        cv2.imwrite('/home/claude/oyun/test/yuz.jpg',cv2.hconcat(ims))
    for o in obs: o.hide_render=False
    t={}
    for o in obs: o.data.calc_loop_triangles(); k=o.name.split('__')[-1]; t[k]=t.get(k,0)+len(o.data.loop_triangles)
    print('takım üçgen',t)
# gölge pişirirken takımlar birbirini karartmasın: her takımı ayrı yere taşı
KM=sorted({k.split('__')[-1] for k in R.G})
_f=finish
def finish(objs,**k):
    for o in objs: o.location.x=KM.index(o.name.split('__')[-1])*3.0
    bpy.context.view_layer.update(); _f(objs,**k)
    for o in objs: o.location.x=0
    bpy.context.view_layer.update()
import rig; rig.finish=finish
R.finish('/tmp/alp.glb',[],prev=pv,samples=28)
