import sys; sys.path.insert(0,'blender')
from rig import *
reset(11)
OV=dict(hips=(0,.98,0),spine=(0,.14,0),chest=(0,.24,0),head=(0,.285,0),upperarm=(.215,.10,0),lowerarm=(0,.285,0),wrist=(0,.255,0),hand=(0,.075,0),handslot=(0,.075,-.045),upperleg=(.112,-.03,0),lowerleg=(0,.44,0),foot=(0,.40,0),toes=(0,.13,0))
R=Rig(OV); X=(0,PI/2,0); P=R.pos; F=PI/2  # ön = -y
# ---- gövde ----
c=R.g('chest'); ell=lambda z:(.178+.055*min(max((z-1.12)/.30,0),1)-.05*max((z-1.44)/.1,0),.125+.035*min(max((z-1.12)/.30,0),1)-.03*max((z-1.44)/.1,0),0)
c.lathe('deri',[(.8,1.18),(.93,1.27),(1.0,1.38),(.98,1.46),(.70,1.54),(.42,1.60),(.34,1.66)],40,tf=T(sc=(.215,.150,1)),ring=.05)
lamellar(c,'celik',lambda z:(ell(z)[0]+.012,ell(z)[1]+.012,0),1.235,1.455,5,22,(.052,.066),trim='pirinc')
for s in(-1,1): c.tube('deri',[(s*.10,-.168,1.20),(s*.115,-.182,1.34),(s*.12,-.150,1.50),(s*.11,-.02,1.565),(s*.11,.13,1.48),(s*.10,.168,1.30)],.016,8)
c.lathe('pirinc',[(0,.018),(.030,.016),(.052,.010),(.060,.0),(.052,-.006)],28,(0,-.192,1.36),(PI/2,0,0)); [c.ball('pirinc',.007,(.04*math.cos(a),-.200,1.36+.04*math.sin(a)),u=8,v=5) for a in [i*PI/4 for i in range(8)]]; c.ball('kor',.016,(0,-.205,1.36),u=12,v=8)
ring=[]
for i in range(46):
    a=2*PI*i/46; ring.append(((.205*math.cos(a),.02+.150*math.sin(a),1.555-.035*abs(math.cos(a))),(math.cos(a),math.sin(a),.35)))
tufts(c,'kurk',ring,.135,.022,down=.55,n=5); tufts(c,'kurk',[((p[0]*.75,p[1]*.8,p[2]+.03),d) for p,d in ring],.10,.02,down=.1,n=3)
h=R.g('spine'); h.lathe('deri',[(.93,1.02),(.90,1.10),(.90,1.18),(.96,1.24)],36,tf=T(sc=(.190,.135,1)),ring=.04); lamellar(h,'celik',lambda z:(.192,.137,0),1.10,1.19,2,20,(.052,.066),trim='pirinc')
p=R.g('hips'); p.lathe('kumas',[(.55,.86),(.85,.90),(1.0,.97),(.96,1.06)],36,tf=T(sc=(.190,.140,1)),ring=.04)
p.lathe('deri',[(1.0,1.015),(1.06,1.02),(1.06,1.075),(1.0,1.08)],40,tf=T(sc=(.192,.142,1))); p.lathe('pirinc',[(0,.014),(.034,.012),(.048,.004),(.050,-.006)],6,(0,-.158,1.047),(PI/2,0,0)); p.torus('pirinc',.036,.005,(0,-.168,1.047),(PI/2,0,0),seg=24,sd=6)
for a in(.5,.95,2.2,2.65,3.7,4.4,5.2): p.box('pirinc',(.012,.030,.036),(.205*math.cos(a),.152*math.sin(a),1.047),(0,0,a),bev=.003)
p.box('deri',(.09,.05,.085),(-.185,-.075,.985),(0,0,.5),bev=.016,seg=3); p.box('deri',(.075,.045,.07),(.19,.07,.99),(0,0,.4),bev=.014,seg=3)
# kıskaç (arkada)
for s in(-1,1): p.tube('celik',[(.05+s*.012,.158,1.09),(.05+s*.006,.168,.95),(.05-s*.018,.165,.82),(.05-s*.010,.162,.74)],.008,6)
# ön ve arka kumaş
for y,sg in((-.150,-1),(.150,1)):
    bm=bmesh.new(); nx,nz=6,9; g=[[bm.verts.new(((i/nx-.5)*(.17+.05*j/nz),y+sg*(.012+.018*math.sin(j*.7)+.012*abs(i-nx/2)/3),1.03-.50*j/nz)) for i in range(nx+1)] for j in range(nz+1)]
    [bm.faces.new([g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]]) for j in range(nz) for i in range(nx)]; bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.008); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); p.add(bm,'bordo',smooth=60); p.box('pirinc',(.215,.014,.022),(0,y+sg*.024,.545),bev=.004)
# ---- baş: miğfer, maske, tolga ----
b=R.g('head'); H=1.645
b.lathe('koyu',[(.075,H-.03),(.080,H+.05),(.085,H+.10)],20,tf=T((0,.01,0))); b.ball('koyu',.098,(0,.0,H+.115),sc=(.92,1.05,1.12),u=20,v=12)
b.lathe('celik',[(.122,H+.135),(.124,H+.150),(.120,H+.19),(.104,H+.245),(.074,H+.305),(.036,H+.365),(.016,H+.405),(.013,H+.44)],36,tf=T((0,.004,0),sc=(.95,1.08,1)),ring=.02)
b.lathe('pirinc',[(.123,H+.128),(.131,H+.130),(.131,H+.158),(.122,H+.160)],36,tf=T((0,.004,0),sc=(.95,1.08,1)))
for k in range(8):
    a=k*PI/4+PI/8; b.tube('pirinc',[((.126-.0*t)*r_*.955*math.cos(a),.004+.126*r_*1.09*math.sin(a),H+z) for r_,z,t in((1.0,.158,0),(.97,.195,0),(.85,.248,0),(.61,.307,0),(.31,.366,0))],.0055,6)
b.lathe('pirinc',[(.018,H+.40),(.024,H+.41),(.018,H+.43),(.010,H+.47),(0,H+.50)],12)
tufts(b,'tug',[((.010*math.cos(a),.010*math.sin(a),H+.455),(math.cos(a)*.5,math.sin(a)*.5+.6,.9)) for a in [i*PI/6 for i in range(12)]],.21,.009,down=-.25,n=5,curl=1.0,jit=.3)
# çelik yüz maskesi
bm=bmesh.new(); nu,nv=22,20; g=[]
def face(u,v):
    a=(u-.5)*2.15; z=v; w=.100*(1-.30*max(0,.35-v)/.35); x=w*math.sin(a); y=-.112*math.cos(a)*(1-.10*(1-v)**2)
    nose=math.exp(-(a/.15)**2)*S_(.30,.42,v)*S_(.80,.62,v)*(.030*(1-.55*(v-.38)/.4)); brow=math.exp(-((v-.74)/.05)**2)*.012*(1-.4*abs(a)); eye=math.exp(-((abs(a)-.42)/.17)**2-((v-.635)/.045)**2)*.016; ck=math.exp(-((abs(a)-.62)/.25)**2-((v-.44)/.12)**2)*.008; chin=math.exp(-(a/.3)**2-((v-.06)/.08)**2)*.012; lip=math.exp(-(a/.24)**2-((v-.235)/.022)**2)*.007
    y-=nose+brow+ck+chin+lip-eye; return Vector((x*(1+ck*2),y,H-.012+v*.165))
def S_(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
g=[[bm.verts.new(face(i/nu,j/nv)) for i in range(nu+1)] for j in range(nv+1)]; [bm.faces.new([g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]]) for j in range(nv) for i in range(nu)]
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); 
if sum(f.normal.y for f in bm.faces)>0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
b.add(bm,'maske',smooth=180,uvk=3)
for s in(-1,1):
    b.box('kor',(.030,.004,.0075),(s*.041,-.0975,H+.093),(0,s*.10,s*-.36),bev=.002,seg=1); b.tube('pirinc',[(s*.004,-.140,H+.044),(s*.028,-.138,H+.040),(s*.052,-.118,H+.044),(s*.072,-.098,H+.062),(s*.078,-.092,H+.076)],.008,8,rs=[.0065,.0085,.0070,.0045,.0015])
b.lathe('zincir',[(.118,H+.135),(.124,H+.06),(.136,H-.01),(.158,H-.07),(.178,H-.105)],40,tf=T((0,.012,0),sc=(1,1.02,1)),a0=-PI/2+.98,a1=3*PI/2-.98,ring=.02)
# ---- sol taraf (sonra aynalanır) ----
sx=P('upperarm.l'); u=R.g('upperarm.l'); u.tube('zincir',[(sx.x-.03,0,sx.z),(sx.x+.05,0,sx.z),(sx.x+.16,0,sx.z),(sx.x+.29,0,sx.z)],.07,18,rs=[.078,.078,.066,.056],uvk=1)
for i,(x0,rr,w) in enumerate(((.012,.118,.095),(.070,.106,.085),(.122,.093,.080))):
    u.lathe('celik',[(rr*.55,-w/2-.03),(rr*.90,-w/2-.012),(rr,-w*.2),(rr*1.02,w/2),(rr*.985,w/2+.002)],26,(sx.x+x0,0,sx.z-.012),X,a0=PI*.5-.05+0,a1=PI*1.5+.05,ring=.03); u.tube('pirinc',[(sx.x+x0+w/2,rr*1.02*math.cos(a),sx.z-.012+rr*1.02*math.sin(a)) for a in np.linspace(-.05,PI+.05,16)],.0055,6)
tufts(u,'kurk',[((sx.x+.205,.075*math.cos(a),sx.z-.01+.075*math.sin(a)),(.6,math.cos(a),math.sin(a))) for a in np.linspace(-.3,PI+.3,16)],.075,.017,down=.4,n=3)
e=P('lowerarm.l'); l=R.g('lowerarm.l'); l.ball('deri',.058,(e.x,0,e.z),u=16,v=10); l.tube('deri',[(e.x,0,e.z),(e.x+.10,0,e.z),(e.x+.24,0,e.z)],.05,16,rs=[.055,.058,.042])
l.lathe('celik',[(.056,-.085),(.066,-.080),(.064,.0),(.052,.105),(.056,.112),(.050,.114)],24,(e.x+.135,0,e.z),X,ring=.03); [l.torus('pirinc',r_,.006,(e.x+.135+x,0,e.z),X,seg=24,sd=6) for x,r_ in((-.078,.066),(.108,.055),(.0,.0645))]; l.plate('pirinc',[(-.05,-.016),(.05,-.010),(.066,0),(.05,.010),(-.05,.016)],.008,(e.x+.13,0,e.z+.064),bev=.002); l.ball('celik',.034,(e.x-.005,.045,e.z),sc=(1,1,.9),u=14,v=8)
wr=P('wrist.l'); hd=P('hand.l'); f=R.g('hand.l'); f.box('deri',(.10,.088,.050),(wr.x+.062,-.004,wr.z),bev=.020,seg=4); f.tube('deri',[(wr.x-.02,0,wr.z),(wr.x+.03,0,wr.z)],.040,14)
for k in range(4): y=-.036+k*.0235; f.tube('deri',[(wr.x+.10,y,wr.z+.006),(wr.x+.134,y,wr.z-.012),(wr.x+.130,y,wr.z-.046),(wr.x+.095,y,wr.z-.058),(wr.x+.076,y,wr.z-.046)],.0128,8); f.box('celik',(.030,.021,.012),(wr.x+.112,y,wr.z+.014),(0,.35,0),bev=.004)
f.tube('deri',[(wr.x+.045,-.045,wr.z-.006),(wr.x+.078,-.062,wr.z-.026),(wr.x+.105,-.046,wr.z-.05)],.0145,8); f.plate('celik',[(-.035,-.036),(.032,-.040),(.036,.036),(-.035,.034)],.012,(wr.x+.055,0,wr.z+.028),bev=.004)
# bacak
q=P('upperleg.l'); k_=P('lowerleg.l'); an=P('foot.l'); t=R.g('upperleg.l'); t.tube('kumas',[(q.x-.01,.0,q.z+.04),(q.x,0,q.z-.10),(q.x,0,q.z-.28),(q.x,0,k_.z)],.09,18,rs=[.098,.099,.082,.062])
for i in range(4): z=q.z+.035-i*.082; [t.box('celik',(.012,.058,.094),(q.x+.030+(.112+.008*i)*math.cos(a),(.120+.008*i)*math.sin(a),z),(0,-.10,a),bev=.004,seg=1) for a in np.linspace(-1.35,1.35,7)]
t.tube('deri',[(q.x+.03+.146*math.cos(a),.152*math.sin(a),q.z-.262) for a in np.linspace(-1.5,1.5,12)],.009,6)
s=R.g('lowerleg.l'); s.tube('deri',[(k_.x,0,k_.z+.03),(k_.x,.01,k_.z-.10),(k_.x,.008,k_.z-.26),(an.x,0,an.z)],.07,18,rs=[.066,.071,.058,.052]); s.lathe('celik',[(0,.036),(.03,.033),(.056,.018),(.066,-.004)],20,(k_.x,-.055,k_.z+.005),(PI/2,0,0)); s.torus('pirinc',.064,.005,(k_.x,-.054,k_.z+.005),(PI/2,0,0),seg=20,sd=6)
s.lathe('celik',[(.070,-.13),(.078,-.10),(.074,.02),(.064,.125),(.068,.135)],22,(k_.x,.006,k_.z-.195),(PI,0,0),a0=PI*.5-1.35,a1=PI*.5+1.35,ring=.04); s.tube('pirinc',[(k_.x,-.074,k_.z-.09),(k_.x,-.077,k_.z-.2),(k_.x,-.067,k_.z-.31)],.006,6)
tufts(s,'kurk',[((an.x+.062*math.cos(a),.062*math.sin(a),an.z+.085),(math.cos(a),math.sin(a),.2)) for a in np.linspace(0,2*PI,16,endpoint=False)],.085,.018,down=.8,n=3)
ft=R.g('foot.l'); ft.box('deri',(.105,.245,.085),(an.x,-.055,an.z-.045),bev=.036,seg=4); ft.box('deri',(.112,.27,.028),(an.x,-.062,.012),bev=.010,seg=2); ft.lathe('celik',[(0,.030),(.03,.028),(.052,.012),(.056,-.03)],18,(an.x,-.155,an.z-.045),(PI/2,0,0)); ft.tube('deri',[(an.x+.056*math.cos(a),-.02+.075*math.sin(a),an.z-.012) for a in np.linspace(0,2*PI,14,endpoint=False)],.010,6,closed=True)
R.mirror(['upperarm.l','lowerarm.l','hand.l','upperleg.l','lowerleg.l','foot.l'])
# ---- çekiç: sap +z (Blender) -> +y (gltf) ----
W=Grp('cekic'); W.tube('ahsap',[(0,0,z) for z in np.linspace(-.40,.60,12)],.018,12); [W.torus('deri',.0195,.0045,(0,0,-.30+i*.017),seg=14,sd=5) for i in range(22)]; W.lathe('pirinc',[(0,-.455),(.020,-.445),(.027,-.42),(.022,-.40),(.019,-.39)],14)
W.box('demir',(.15,.40,.165),(0,0,.63),bev=.022,seg=3); [W.box('celik',(.172,.060,.187),(0,y,.63),bev=.016,seg=3) for y in(-.175,.175)]; [W.box('pirinc',(.158,.022,.173),(0,y,.63),bev=.006) for y in(-.115,.115)]; W.lathe('pirinc',[(.030,.50),(.036,.515),(.032,.55)],14); W.lathe('pirinc',[(.036,.712),(.030,.735),(.012,.765),(0,.775)],14)
for s_ in(-1,1):
    for pts in(((-.09,.57),(-.05,.60),(-.02,.585),(.015,.63),(.05,.61),(.09,.66)),((-.05,.60),(-.04,.655),(-.075,.69)),((.015,.63),(.0,.685),(.04,.695)),((.05,.61),(.075,.575))): W.tube('kor',[(s_*.0755,y,z) for y,z in pts],.0052,5)
cols=dict(celik=((.55,.57,.6),1,.35),pirinc=((.80,.55,.22),1,.3),deri=((.20,.10,.055),0,.6),kurk=((.33,.24,.17),0,.9),kumas=((.10,.09,.09),0,.9),bordo=((.35,.04,.03),0,.8),koyu=((.03,.03,.03),0,.7),kor=((1,.35,.05),0,.4,14),tug=((.55,.03,.02),0,.7),maske=((.62,.62,.64),1,.28),zincir=((.32,.33,.35),1,.45),ahsap=((.25,.13,.06),0,.6),demir=((.12,.12,.13),.8,.5))
def pv(): preview('/home/claude/oyun/test/kh1.jpg',(1.6,-3.0,1.5),(.0,0,1.05),cols=cols,samples=20,fov=38,res=(900,900)); preview('/home/claude/oyun/test/kh2.jpg',(.22,-.9,1.85),(0,0,1.72),cols=cols,samples=20,fov=36,res=(700,700))
for o in W.parts: o.data.transform(T((1.15,0,.5)))
def fin():
    pv(); W.o.data.transform(T((-1.15,0,-.5)))
R.finish('/tmp/kahraman.glb',[W],prev=fin)
