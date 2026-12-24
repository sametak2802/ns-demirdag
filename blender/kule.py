# Demir Kule: dış kule, iç salon, sandık, ata örsü, mangal -> /tmp/kule.glb
import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
reset(21); random.seed(21); A=[]; U=random.uniform; X=(0,PI/2,0); LS=np.linspace
def new(n): g=Grp(n); A.append(g); return g
def pol(r,a,z=0): return Vector((r*math.sin(a),-r*math.cos(a),z)) # a=0: -y (kapı yönü)
def rz(a): return (0,0,a)
def kama(g,tf,x0,z0,r0,r1,n,yay,d,y,sx=1.0,bos=.012,m='kara',kilit=.12):
    for k in range(n):
        a0=-yay+2*yay*k/n+bos; a1=-yay+2*yay*(k+1)/n-bos; R1=r1+(kilit if k==n//2 else U(-.04,.05)); pl=[(sx*r0*math.sin(a0),r0*math.cos(a0)),(sx*r0*math.sin(a1),r0*math.cos(a1)),(sx*R1*math.sin(a1),R1*math.cos(a1)),(sx*R1*math.sin(a0),R1*math.cos(a0))]; g.plate(m,pl,d,tf=tf@T((x0,y,z0),(PI/2,0,0)),bev=.05,seg=1)
# ================= dış kule =================
g=new('kuledis'); N8=8; F=PI/8
P=[(0,0),(15.6,0),(15.6,.34),(14.9,.34),(14.9,.68),(14.2,.68),(14.2,1.0),(12.9,1.0),(12.7,2.2),(12.0,5.0),(11.2,9.0),(10.5,14.5),(9.9,20.5),(9.45,27),(9.15,33),(9.2,37.5),(9.9,41),(11.6,44.2),(13.6,46.4),(14.6,47.2),(14.6,48.0),(0,48.0)]
g.lathe('kara',P[:-2],N8*3,rot=rz(F),ring=1.6,smooth=16); g.lathe('kara',[(14.6,47.2),(14.6,48.0),(13.2,48.0)],N8*3,rot=rz(F),smooth=16)
prof=[(1.0,13.3),(5,12.35),(9,11.6),(14.5,10.85),(20.5,10.25),(27,9.8),(33,9.5),(37.5,9.6),(41,10.4),(44.2,12.2),(46.8,14.3),(48.6,15.3),(51.5,15.9),(54.5,15.4),(57.4,14.0),(59.4,12.4)]
for i in range(8): # köşe kaburgaları, tepede içe kıvrılan boynuz
    a=i*PI/4+F; pts=[pol(r*1.035,a,z) for z,r in prof]; rs=[.95,.85,.78,.70,.64,.60,.58,.60,.68,.80,.92,.95,.82,.60,.34,.03]; g.tube('demir',pts,.6,6,rs=rs,smooth=25,tone=.4)
    for z,r in prof[1:11:2]: g.torus('celikk',.86,.10,pol(r*1.035,a,z),rz(a),seg=6,sd=5)
for z,r in((9.2,11.35),(20.6,10.05),(33.4,9.35)): # demir kuşaklar
    g.lathe('demir',[(r+.05,z-.55),(r+.42,z-.45),(r+.42,z+.45),(r+.05,z+.55)],24,rot=rz(F),smooth=20,ring=1.2)
    for k in range(24): g.ball('celikk',.13,pol(r+.44,k*PI/12+PI/24,z),u=6,v=4)
def pencere(z,r,a,w,h):
    tf=Matrix.Translation(pol(r,a,z))@Euler(rz(a)).to_matrix().to_4x4(); pl=[(-w/2,0),(w/2,0),(w/2,h*.62),(w*.28,h*.88),(0,h),(-w*.28,h*.88),(-w/2,h*.62)]; g.plate('kor',pl,.12,tf=tf@T((0,.02,0),(PI/2,0,0)),bev=0); pk=[(x*1.45,y*1.10-.05*h) for x,y in pl]; 
    for (x0,y0),(x1,y1) in zip(pk,pk[1:]+pk[:1]): L=math.hypot(x1-x0,y1-y0); g.box('kara',(L+.12,.42,.24),((x0+x1)/2,-.05,(y0+y1)/2),(0,-math.atan2(y1-y0,x1-x0),0),bev=.03,seg=1,tf=tf)
    for k in(-w*.2,w*.2): g.box('demir',(.07,.10,h*.86),(k,-.10,h*.44),bev=0,tf=tf)
for zi,(z,r) in enumerate(((12.0,10.55),(16.0,10.15),(23.4,9.60),(28.0,9.28),(36.0,9.05))):
    for i in range(8):
        if (i+zi)%2==0: pencere(z,r*1.012,i*PI/4,1.25,3.1)
# kapı
tf=Matrix.Translation(pol(12.3,0,1.0)); g.box('yanik',(4.4,1.6,5.6),(0,.4,2.8),bev=.02,tf=tf)
for s in(-1,1):
    g.box('kara',(1.5,3.2,5.8),(s*3.05,-.6,2.9),bev=.10,sub=1.1,tf=tf); g.box('demir',(1.15,3.4,.5),(s*3.05,-.65,4.6),bev=.05,tf=tf); g.box('kara',(2.0,3.7,.7),(s*3.05,-.7,.35),bev=.08,sub=1,tf=tf); g.tube('demir',[Vector((s*3.05,-13.9,6.8)),Vector((s*3.3,-14.4,8.6)),Vector((s*2.5,-14.5,10.4)),Vector((s*1.6,-14.3,11.2))],.3,7,rs=[.55,.42,.24,.02],smooth=40)
kama(g,tf,0,5.35,2.30,3.75,11,PI/2,3.3,-.62)
g.box('demir',(1.9,.5,1.5),(0,-2.4,8.9),(0,PI/4,0),bev=.05,tf=tf); g.ball('kor',.42,(0,-2.72,8.9),sc=(1,.5,1),u=12,v=8,tf=None) if False else g.lathe('kor',[(0,0),(.42,.02),(.30,.16),(0,.2)],12,tf=tf@T((0,-2.62,8.9),(PI/2,0,0)))
[g.box('kara',(6.4-.0*i,.8,.30),(0,-15.5-.75*i,.72-.32*i),bev=.04,sub=1.2) for i in range(3)]
# zincirler
for i in(1,3,5,7):
    a=i*PI/4; p0=pol(12.6,a,44.0); p1=pol(27,a,.2); pts=[]
    for t in LS(0,1,22): q=p0.lerp(p1,t); q.z-=7.5*math.sin(t*PI)*(1-t*.35); pts.append(q)
    g.tube('demir',pts,.20,5,smooth=30); [g.torus('celikk',.42,.12,pts[k],(U(0,3),U(0,3),a),seg=7,sd=4) for k in range(1,21,1)]; g.lathe('kara',[(0,-.4),(1.3,-.4),(1.2,.7),(.8,1.0),(0,1.0)],7,p1,ring=.6,smooth=20)
for i in range(24): a=(i+.5)*PI/12; g.box('kara',(1.9,.75,1.35),pol(14.1,a,48.6),rz(a),bev=.08,seg=1)
# ================= iç salon =================
g=new('salon'); R=19.0
W_=[(R,-.2),(R,1.0),(R-.35,1.15),(R-.35,7.6),(R-.8,7.9),(R-.8,8.6),(R-.3,8.9),(R-.3,10.4),(R-2.2,12.6),(R-6.0,14.8),(R-10.5,16.2),(R-14.2,16.8),(4.6,17.3)]
g.lathe('kara',W_,48,ring=1.15,smooth=30)
for o in g.parts: o.data.flip_normals()
g.lathe('demir',[(4.9,16.9),(4.2,16.9),(4.0,17.4),(4.2,17.9)],32,smooth=30)
def sutun(r,a,h,k=1.0,gom=False):
    p=pol(r,a); tf=Matrix.Translation(p)@Euler(rz(a)).to_matrix().to_4x4(); g.box('kara',(2.1*k,2.1*k,.55),(0,0,.25),bev=.08,sub=.9,tf=tf); g.box('kara',(1.75*k,1.75*k,.35),(0,0,.70),bev=.07,tf=tf); g.lathe('kara',[(.80*k,.86),(.86*k,1.0),(.70*k,1.2),(.66*k,h*.5),(.62*k,h-1.3),(.78*k,h-1.05),(.70*k,h-.95)],10,tf=tf,ring=1.0,smooth=22); g.box('kara',(1.8*k,1.8*k,.5),(0,0,h-.7),bev=.07,tf=tf); g.box('kara',(2.3*k,2.3*k,.5),(0,0,h-.22),bev=.08,sub=.9,tf=tf)
    for z in(2.1,h*.5,h-1.9): g.lathe('demir',[(.72*k,z-.18),(.80*k,z-.14),(.80*k,z+.14),(.72*k,z+.18)],10,tf=tf,smooth=22)
for i in range(8): sutun(12.6,i*PI/4+PI/8,8.6)
g.lathe('kara',[(11.6,8.6),(13.6,8.6),(13.6,9.5),(13.2,9.7),(12.0,9.7),(11.6,9.5),(11.6,8.6)],48,ring=1.2,smooth=25)
for i in range(16): # duvar yarım sütunları ve kaburgalar
    a=i*PI/8; 
    if i in(0,8): continue
    p=pol(R-.75,a); tf=Matrix.Translation(p)@Euler(rz(a)).to_matrix().to_4x4(); g.box('kara',(1.3,1.0,7.6),(0,0,3.8),bev=.08,sub=1.2,tf=tf); g.box('kara',(1.7,1.35,.8),(0,0,.4),bev=.08,tf=tf); g.box('kara',(1.7,1.35,.6),(0,0,7.5),bev=.08,tf=tf); g.box('demir',(1.42,1.1,.26),(0,0,2.0),bev=.03,tf=tf)
    if i%2==0: g.tube('demir',[pol(R-1.25,a,3.5),pol(R-1.75,a,3.6),pol(R-1.85,a,3.95)],.05,6); g.lathe('demir',[(.05,3.85),(.16,3.95),(.30,4.30),(.33,4.32),(.27,4.28),(.10,4.0)],9,tuple(pol(R-1.85,a)))
    pts=[pol(r,a,z) for r,z in((R-.6,8.9),(R-.9,10.4),(R-2.9,12.4),(R-6.6,14.5),(R-10.8,15.9),(R-14.0,16.5))]; g.tube('demir',pts,.26,5,smooth=30)
for s,(a) in((0,0),(1,PI)): # giriş ve çıkış kemeri
    tf=Matrix.Translation(pol(R-.5,a))@Euler(rz(a)).to_matrix().to_4x4(); g.box('yanik',(3.9,.7,5.4),(0,.05,2.7),bev=.02,tf=tf)
    for q in(-1,1): g.box('kara',(1.2,1.7,5.2),(q*2.5,-.1,2.6),bev=.09,sub=1.1,tf=tf); g.box('demir',(1.3,1.8,.35),(q*2.5,-.1,4.4),bev=.04,tf=tf); g.box('kara',(1.6,2.1,.6),(q*2.5,-.1,.3),bev=.08,tf=tf)
    kama(g,tf,0,4.9,1.92,3.05,9,PI/2,1.8,-.1)
for i in range(4): # tavandan zincirli mangallar
    a=i*PI/2+PI/4; c=pol(7.6,a); g.lathe('demir',[(0,8.0),(.35,8.02),(.95,8.45),(1.10,8.85),(1.16,8.9),(1.0,8.86),(.80,8.5),(0,8.4)],12,tuple(c)); [g.tube('demir',[c+Vector((1.05*math.cos(b),1.05*math.sin(b),8.88)),c+Vector((0,0,10.6))],.035,4) for b in(.5,2.6,4.7)]; g.tube('demir',[c+Vector((0,0,10.6)),c+Vector((0,0,15.9))],.06,5); [g.torus('celikk',.13,.04,c+Vector((0,0,z)),(PI/2,0,k*1.57),seg=7,sd=4) for k,z in enumerate(LS(10.8,15.6,13))]
g=new('flama') # duvar flaması
bm=bmesh.new(); W=[]
for j in range(10):
    t=j/9; y=.10*math.sin(t*5)*t; row=[]
    for i in range(5): u=i/4-.5; row.append(bm.verts.new((u*1.7*(1-.10*t),-.03-y-.05*math.sin(u*9+t*4)*t,-t*4.4-(.55*(1-abs(u)*2) if j==9 else 0))))
    W.append(row)
[bm.faces.new([W[j][i],W[j+1][i],W[j+1][i+1],W[j][i+1]]) for j in range(9) for i in range(4)]; g.add(bm,'kumasr',smooth=80,tone=.5); g.tube('demir',[(-1.05,0,.06),(1.05,0,.06)],.06,7); [g.ball('pirinc',.10,(s*1.08,0,.06),u=8,v=6) for s in(-1,1)]
# ================= eşyalar =================
g=new('mangal'); g.lathe('kara',[(0,0),(1.0,0),(1.0,.25),(.8,.34),(.42,.5),(.36,.95),(.55,1.12),(0,1.12)],8,smooth=20,ring=.5); g.lathe('demir',[(0,1.05),(.4,1.08),(.92,1.42),(1.08,1.78),(1.14,1.82),(1.0,1.80),(.82,1.5),(0,1.38)],14); [g.lathe('demir',[(.06,0),(.03,.3),(0,.5)],6,(1.05*math.cos(a),1.05*math.sin(a),1.74),(.35*math.sin(a),-.35*math.cos(a),0)) for a in LS(0,2*PI,7)[:-1]]; [g.ball('yanik',U(.12,.24),(U(-.5,.5),U(-.5,.5),1.52),u=6,v=5) for _ in range(9)]
g=new('sandik'); g.box('ahsap',(1.7,1.0,.72),(0,0,.42),bev=.03,sub=.5); [g.box('demir',(.12,1.06,.78),(x,0,.42),bev=.02,sub=.6) for x in(-.72,-.24,.24,.72)]; [g.box('pirinc',(1.76,.06,.10),(0,s*.51,z),bev=.02) for s in(-1,1) for z in(.10,.74)]; [g.box('demir',(.18,.18,.14),(x,y,.05),bev=.03) for x in(-.75,.75) for y in(-.4,.4)]; g.box('altin',(1.4,.72,.10),(0,0,.74),bev=.02); [g.ball('altin',U(.05,.09),(U(-.62,.62),U(-.3,.3),.80),sc=(1,1,.5),u=8,v=5) for _ in range(34)]
g=new('sandikkapak'); g.lathe('ahsap',[(0,-.85),(.52,-.85),(.52,.85),(0,.85)],16,(0,0,0),(0,PI/2,0),a0=PI/2,a1=3*PI/2,smooth=30,ring=.5); [g.lathe('demir',[(.50,-.06),(.555,-.06),(.555,.06),(.50,.06)],16,(x,0,0),(0,PI/2,0),a0=PI/2,a1=3*PI/2,smooth=30) for x in(-.72,-.24,.24,.72)]; g.box('pirinc',(.30,.08,.34),(0,-.54,.02),bev=.03)
g=new('ataors'); g.lathe('kara',[(0,0),(1.7,0),(1.7,.30),(1.45,.30),(1.45,.55),(0,.55)],8,rot=rz(PI/8),smooth=15,ring=.7); g.lathe('kara',[(.75,.55),(.62,.8),(.58,1.2),(.70,1.35),(0,1.35)],8,rot=rz(PI/8),smooth=15)
g.plate('demir',[(-1.25,.30),(-.55,.18),(-.42,-.05),(-.50,-.28),(.50,-.28),(.42,-.05),(.55,.16),(.95,.20),(.95,.42),(-1.35,.42)],.52,(0,0,1.66),(PI/2,0,0),bev=.035); g.box('celikk',(1.55,.56,.05),(.15,0,2.10),bev=.012); [g.lathe('altin',[(0,0),(.10,.02),(.07,.05),(0,.06)],8,(x,-.27,1.82),(PI/2,0,0)) for x in(-.3,0,.3)]
O=[g.join() for g in A]; T_={o.name:tris([o]) for o in O}; print('üçgen',sum(T_.values()),T_)
x=0
for o in O: o.location.x=x; x+=80
finish(O,samples=40,dist=3.0)
cols=dict(kara=((.16,.15,.155),0,.85),demir=((.09,.09,.10),.8,.42),celikk=((.30,.31,.34),1,.35),yanik=((.02,.02,.02),0,.9),kor=((1,.35,.05),0,.4,6),kumasr=((.45,.05,.04),0,.9),pirinc=((.8,.55,.22),1,.3),altin=((.9,.65,.2),1,.25),ahsap=((.28,.17,.09),0,.8)); ix={o.name:o.location.x for o in O}
if '-on' in sys.argv:
    preview('/home/claude/oyun/test/ku_dis.jpg',(ix['kuledis']+22,-62,12),(ix['kuledis'],0,27),cols=cols,samples=12,fov=56,res=(620,760)); preview('/home/claude/oyun/test/ku_kapi.jpg',(ix['kuledis']+7,-30,5),(ix['kuledis'],-12,5),cols=cols,samples=12,fov=48,res=(760,520)); preview('/home/claude/oyun/test/ku_salon.jpg',(ix['salon']+3,-15,3.4),(ix['salon'],6,4.6),cols=cols,samples=20,fov=82,res=(860,540),world=1.2)
    for i,(n,d,z) in enumerate((('mangal',5,1),('sandik',4,.5),('ataors',6,1.2),('flama',9,-2))): preview(f'/home/claude/oyun/test/ku_{n}.jpg',(ix[n]+d*.5,-d*.85,z+d*.3),(ix[n],0,z),cols=cols,samples=10,fov=42,res=(400,320))
for o in O: o.location.x=0
export('/tmp/kulem.glb',O)
