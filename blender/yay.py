# yaylar, asalar, sadak, davul: silah.py ile aynı eksen (sap +Z, hedef yönü -Y) -> /tmp/yay.glb
import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
reset(21); W=[]; LS=np.linspace
def N(n): g=Grp(n); W.append(g); return g
def loft(g,m,pts,ws,ths,k=10,tone=.5,smooth=50,e=1.0): # YZ düzleminde kıvrılan yassı kol: ws eni (x), ths kalınlığı
    bm=bmesh.new(); P=[Vector((0,*p)) for p in pts]; n=len(P); rows=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); nn=Vector((0,-d.z,d.y)); rows.append([bm.verts.new(p+Vector((1,0,0))*ws[i]*math.copysign(abs(math.cos(a))**e,math.cos(a))+nn*ths[i]*math.copysign(abs(math.sin(a))**e,math.sin(a))) for a in [2*PI*(j+.5)/k for j in range(k)]])
    for a,b in zip(rows,rows[1:]): [bm.faces.new([a[j],a[(j+1)%k],b[(j+1)%k],b[j]]) for j in range(k)]
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return g.add(bm,m,smooth=smooth,tone=tone)
def cat(P,n): # Catmull-Rom
    P=[Vector((p[0],p[1],0)) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]
    for i in range(n+1):
        t=i/n*(len(P)-1); k=min(int(t),len(P)-2); u=t-k; a,b,c,d=Q[k:k+4]; v=.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3); out.append((v.x,v.y))
    return out
# kol eğrisi (y, z): kabza öne en yakın, kollar geriye, uçlar yine öne
EG=dict(duz=[(0,0),(-.006,.10),(.012,.24),(.055,.40),(.105,.55),(.118,.64)],ters=[(0,0),(-.022,.09),(-.012,.20),(.040,.34),(.108,.46),(.135,.535),(.110,.61),(.052,.665)],derin=[(0,0),(-.034,.08),(-.026,.19),(.030,.33),(.112,.45),(.146,.525),(.118,.61),(.044,.68)])
def yay(n,eg,kol,uc,kabz,bag,w=.021,th=.0135,sus=None):
    g=N(n); E=cat(EG[eg],26); L=len(E)-1; ka=int(L*.10); si=int(L*(.80 if eg!='duz' else .93))
    for s in(1,-1):
        P=[(y,s*z) for y,z in E]; w_=[w*(1.0-.32*(i/L)**2) for i in range(L+1)]; t_=[th*(1.15-.35*i/L) for i in range(L+1)]
        loft(g,kol,P[ka:si+1],w_[ka:si+1],t_[ka:si+1],e=.8); loft(g,uc,P[si-1:],[w*.62*(1-.35*k/max(1,L-si+1)) for k in range(L-si+2)],[th*1.25*(1-.25*k/max(1,L-si+1)) for k in range(L-si+2)],k=8,e=.7,tone=.8)
        for q in(ka+1,int(L*.34),int(L*.58),si): y,z=P[q]; y2,z2=P[min(q+1,L)]; a=math.atan2(z2-z,y2-y); g.lathe(bag,[(1.10,-.010),(1.16,-.006),(1.16,.006),(1.10,.010)],10,tf=Matrix.Translation((0,y,z))@Matrix.Rotation(a-PI/2,4,'X')@Matrix.Diagonal((w_[q],t_[q]*1.12,1,1)))
        # kiriş gediği
        y,z=P[-2]; g.lathe(bag,[(.0,-.007),(.0105,-.006),(.0105,.006),(.0,.007)],8,tf=Matrix.Translation((0,y,z))@Matrix.Rotation(PI/2,4,'Y'))
        if sus: sus(g,P,s,w_,t_,L,si)
    loft(g,kabz,[(E[i][0],E[i][1]*sg) for sg,rn in((-1,range(ka+2,0,-1)),(1,range(0,ka+3))) for i in rn],[.0175+.003*math.cos((k/(2*ka+4)-.5)*PI) for k in range(2*ka+5)],[.0175]*(2*ka+5),k=12); [g.torus(bag,.0198,.0030,(0,min(E,key=lambda q:abs(q[1]-abs(z)))[0],z),seg=12,sd=4) for z in LS(-.045,.045,6)]
    return g
def boynuzU(m,L=.07,r=.012,o=-1):
    def f(g,P,s,w,t,n,si):
        y,z=P[-1]; g.tube(m,[(0,y,z),(0,y+o*.35*L,z+s*L*.45),(0,y+o*1.0*L,z+s*L*.62)],r,8,rs=[r,r*.75,r*.12])
    return f
def tuy(m,tas='kemik'):
    def f(g,P,s,w,t,n,si):
        y,z=P[si-2]; [g.tube('ip',[(x*.8,y+.012,z),(x*1.2,y+.03,z-.035),(x*.9,y+.034,z-.07)],.0028,4) for x in(.012,-.012)]; [g.tube(m,[(x,y+.034,z-.065),(x*1.3,y+.05,z-.12),(x*1.1,y+.045,z-.18)],.009,5,rs=[.004,.0105,.001]) for x in(.012,-.012)]
    return f
def bas(m,goz): # uçta kurt başı
    def f(g,P,s,w,t,n,si):
        y,z=P[-1]; R=Matrix.Translation((0,y,z))@Matrix.Rotation(-s*.5,4,'X'); g.ball(m,.020,tf=None) if 0 else None
        g.lathe(m,[(0,-.024),(.015,-.018),(.0185,-.002),(.014,.016),(.0085,.034),(0,.042)],9,tf=R@Matrix.Rotation(PI/2+(0 if s>0 else 0),4,'X')); [g.lathe(m,[(.007,0),(.004,.014),(0,.024)],5,tf=R@Matrix.Translation((x*.009,.010,s*.010))@Matrix.Rotation(-s*.35 if s>0 else PI+.35,4,'X')) for x in(-1,1)]; [g.ball(goz,.0034,tuple(R@Vector((x*.0125,-.012,s*.008))),u=6,v=4) for x in(-1,1)]
    return f
def tasli(m,b):
    def f(g,P,s,w,t,n,si):
        for q in(int(n*.22),int(n*.46),int(n*.70)): y,z=P[q]; g.ball(b,.0078,(0,y-t[q]*1.1,z),sc=(1.2,.7,1.6),u=8,v=6)
        y,z=P[-1]; g.tube(m,[(0,y,z),(0,y-.03,z+s*.02),(0,y-.036,z+s*.05),(0,y-.012,z+s*.058)],.006,7,rs=[.009,.008,.006,.002])
    return f
def kris(g,m,p,d,L,r,n=6):
    d=Vector(d).normalized(); Q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); bm=bmesh.new(); rows=[[bm.verts.new((r*f*math.cos(2*PI*i/n),r*f*math.sin(2*PI*i/n),L*t)) for i in range(n)] for t,f in((-.05,.65),(.2,1),(.76,.72))]; t=bm.verts.new((r*.12,0,L)); [bm.faces.new([A[i],A[(i+1)%n],B[(i+1)%n],B[i]]) for A,B in zip(rows,rows[1:]) for i in range(n)]; [bm.faces.new([rows[-1][i],rows[-1][(i+1)%n],t]) for i in range(n)]; bm.faces.new(rows[0][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,m,Matrix.Translation(Vector(p))@Q,smooth=6)
def buzlu(g,P,s,w,t,n,si):
    for q in range(int(n*.24),n,3): y,z=P[q]; kris(g,'buz',(random.uniform(-.006,.006),y-.006,z),(random.uniform(-.3,.3),-1,s*random.uniform(.1,.9)),random.uniform(.04,.085),random.uniform(.008,.014))
    g.tube('buzisik',[(0,y+t[i]*1.05,z) for i,(y,z) in enumerate(P) if n*.14<i<si],.0040,5)
def gokd(g,P,s,w,t,n,si):
    [g.tube('buzisik',[(x*w[i]*.75,y-t[i]*.9,z) for i,(y,z) in enumerate(P) if n*.14<i<si],.0030,5) for x in(-1,1)]; y,z=P[-1]
    for k in range(3): g.tube('gumus',[(0,y+.004,z-s*.02*k),(0,y+.045,z+s*(.02-.02*k)),(0,y+.085,z+s*(.06-.02*k))],.006,6,rs=[.008,.006,.001])
def ejder(g,P,s,w,t,n,si):
    g.tube('kor',[(0,y+t[i]*1.0,z) for i,(y,z) in enumerate(P) if n*.12<i<si],.0048,5)
    for q in range(int(n*.2),n-1,2): y,z=P[q]; g.tube('kemik',[(0,y-t[q]*.6,z),(0,y-t[q]-.022,z+s*.014),(0,y-t[q]-.036,z+s*.034)],.007,6,rs=[.0085*(1-.4*q/n),.006,.001])
    y,z=P[-1]; g.tube('boynuz',[(0,y,z),(0,y-.05,z+s*.03),(0,y-.075,z+s*.09),(0,y-.045,z+s*.13)],.012,8,rs=[.014,.012,.008,.001])
yay('yay1','duz','ahsap','ahsap','deri','ip',w=.0185); yay('yay2','ters','ahsap','boynuz','deri','ip',sus=tuy('kemik')); yay('yay3','ters','deri2','kemik','deri','pirinc',sus=tuy('tug')); yay('yay4','derin','boynuz','kemik','kumas1','demir',w=.0225,sus=bas('demir','kor')); yay('yay5','derin','bordo','altin','deri','altin',w=.0225,sus=tasli('altin','yakut')); yay('yay6','derin','ayazcelik','gumus','deri','gumus',w=.022,sus=buzlu); yay('yay7','derin','gumus','gumus','kumas2','demir',w=.024,th=.0145,sus=gokd); yay('yay8','derin','korcelik','kemik','deri','kemik',w=.026,th=.0155,sus=ejder)
# --- asalar: sap -.46 .. ~1.0
def sap(g,m='ahsap',L0=-.46,L1=.74,r=.016,eg=.008,sarg='deri',cap='demir'):
    P=[(eg*math.sin(z*5.1),eg*math.cos(z*4.3+1),z) for z in LS(L0,L1,13)]; g.tube(m,P,r,10,rs=[r*(.86+.14*math.sin(i*1.7)+.08*(i/12)) for i in range(13)]); [g.torus(sarg,r*1.10,.0042,(eg*math.sin(z*5.1),eg*math.cos(z*4.3+1),z),seg=10,sd=4) for z in LS(-.12,.13,11)]; g.lathe(cap,[(0,L0-.05),(r*.9,L0-.03),(r*1.25,L0),(r*1.05,L0+.03)],10,loc=(P[0][0],P[0][1],0)); return P[-1]
def pus(g,x,y,z,m='tug',n=2,L=.16): # sarkan tüy ve boncuk
    for i in range(n): a=i*2.4+.5; dx,dy=.024*math.cos(a),.024*math.sin(a); g.tube('ip',[(x,y,z),(x+dx,y+dy,z-.04),(x+dx*1.1,y+dy*1.1,z-.085)],.0026,4); g.ball('kemik',.0085,(x+dx*1.1,y+dy*1.1,z-.09),u=7,v=5); g.tube(m,[(x+dx*1.1,y+dy*1.1,z-.095),(x+dx*1.4,y+dy*1.4,z-.095-L*.5),(x+dx*1.25,y+dy*1.25,z-.095-L)],.01,5,rs=[.004,.0125,.001])
def halka(g,m,c,R,r,a0=0,a1=2*PI,n=22,rx=0): g.tube(m,[(c[0],c[1]+R*math.sin(a),c[2]-R*math.cos(a)) for a in LS(a0,a1,n)],r,8,rs=[r*(.45+.55*math.sin(PI*min(1,max(0,i/(n-1))))**.5) if a1-a0<6.2 else r for i in range(n)])
def tuz(g,m,p,r,s=1.35): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r); [setattr(v,'co',Vector((v.co.x,v.co.y,v.co.z*s))) for v in bm.verts]; g.add(bm,m,Matrix.Translation(p),smooth=8)
def dal(g,m,p,D,r): # çatallı boynuz: D = [(yön, boy)]
    P=[Vector(p)]; [P.append(P[-1]+Vector(d)) for d in D]; n=len(P); g.tube(m,[tuple(q) for q in P],r,8,rs=[r*(1-.82*(i/(n-1))) for i in range(n)]); return P
g=N('asa1'); x,y,z=sap(g,r=.0155,eg=.012,sarg='ip',cap='ahsap'); g.tube('ahsap',[(x,y,z-.02),(x,y+.05,z+.07),(x,y+.045,z+.17),(x,y-.03,z+.205),(x,y-.085,z+.15)],.014,8,rs=[.016,.015,.012,.009,.003]); g.ball('kemik',.026,(x,y-.018,z+.115),sc=(.8,1,1.15),u=10,v=8); g.tube('ip',[(x,y+.04,z+.17),(x,y+.0,z+.15),(x,y-.018,z+.14)],.003,4); pus(g,x,y,z+.01,'kemik',2,.12)
g=N('asa2'); x,y,z=sap(g,r=.016,eg=.010,cap='kemik'); [[dal(g,'boynuz',(x,y,z-.01),[(0,s*.045,.045),(0,s*.055,.055),(0,s*.015,.075),(0,-s*.028,.065)],.0165),dal(g,'boynuz',(x,y+s*.10,z+.09),[(.0,s*.045,.018),(0,s*.018,.045)],.009),dal(g,'boynuz',(x,y+s*.115,z+.165),[(0,s*.035,.035),(0,s*.004,.035)],.0075)] for s in(-1,1)]; tuz(g,'buzisik',(x,y,z+.075),.022); g.torus('ip',.020,.006,(x,y,z-.01),seg=10,sd=5); pus(g,x,y,z-.02,'tug',3,.15)
g=N('asa3'); x,y,z=sap(g,r=.0165,eg=.006,sarg='kumas1',cap='pirinc'); halka(g,'pirinc',(x,y,z+.125),.105,.0095); halka(g,'pirinc',(x,y,z+.125),.060,.005); [g.tube('pirinc',[(x,y+.060*math.sin(a),z+.125+.060*math.cos(a)),(x,y+.105*math.sin(a),z+.125+.105*math.cos(a))],.0045,6) for a in LS(0,2*PI,9)[:-1]]; g.ball('yakut',.024,(x,y,z+.125),sc=(.7,1,1),u=12,v=8); [g.torus('pirinc',.016,.0032,(x,y+s*.118,z+.055),(0,PI/2,0),seg=12,sd=5) for s in(-1,1)]; pus(g,x,y,z+.02,'tug',3,.15)
g=N('asa4'); x,y,z=sap(g,m='boynuz',r=.0165,eg=.008,sarg='deri',cap='demir'); g.ball('kemik',.052,(x,y-.008,z+.085),sc=(.86,1.12,1.0),u=16,v=12); g.lathe('kemik',[(.026,0),(.030,.04),(.022,.09),(0,.10)],10,tf=Matrix.Translation((x,y-.045,z+.062))@Matrix.Rotation(PI/2+.25,4,'X')); [g.ball('koyu',.014,(x+s*.022,y-.050,z+.095),sc=(1,.7,1.1),u=8,v=6) for s in(-1,1)]; [g.ball('kor',.0055,(x+s*.022,y-.056,z+.095),u=6,v=5) for s in(-1,1)]; [g.tube('boynuz',[(x+s*.035,y+.01,z+.12),(x+s*.10,y+.03,z+.15),(x+s*.13,y+.01,z+.22),(x+s*.10,y-.02,z+.29)],.015,8,rs=[.018,.015,.010,.002]) for s in(-1,1)]; pus(g,x,y,z+.03,'kurk',4,.13)
g=N('asa5'); x,y,z=sap(g,r=.017,eg=.004,sarg='bordo',cap='altin'); g.lathe('altin',[(.018,-.03),(.030,-.01),(.022,.02),(.036,.045),(.020,.06)],14,(x,y,z)); [g.tube('altin',[(x+.020*math.cos(a),y+.020*math.sin(a),z+.05),(x+.062*math.cos(a),y+.062*math.sin(a),z+.10),(x+.058*math.cos(a),y+.058*math.sin(a),z+.175),(x+.014*math.cos(a),y+.014*math.sin(a),z+.235)],.0075,7,rs=[.007,.0095,.008,.002]) for a in LS(0,2*PI,7)[:-1]]; tuz(g,'yakut',(x,y,z+.125),.038,1.3); [halka(g,'altin',(x,y,z+.125),.085,.0055,.6,2*PI-.6)]; pus(g,x,y,z+.0,'altin',2,.05)
g=N('asa6'); x,y,z=sap(g,m='ayazcelik',r=.0155,eg=.003,sarg='deri',cap='gumus'); [kris(g,'buz',(x+.012*math.cos(a),y+.012*math.sin(a),z+.02),(.55*math.cos(a)*k,.55*math.sin(a)*k,1),L,.018*q) for a,k,L,q in((0,0,.30,1.5),(.4,1,.19,1),(1.9,1.2,.16,.9),(3.3,.9,.21,1),(4.7,1.3,.15,.85),(5.6,1.6,.11,.7))]; halka(g,'gumus',(x,y,z+.12),.118,.008,.5,2*PI-.5); g.lathe('gumus',[(.017,-.03),(.030,-.01),(.034,.02),(.022,.04)],8,(x,y,z)); g.tube('buzisik',[(x+.0165*math.cos(t*11),y+.0165*math.sin(t*11),z-.55+.5*t) for t in LS(0,1,40)],.0030,4)
g=N('asa7'); x,y,z=sap(g,m='gumus',r=.016,eg=.002,sarg='kumas2',cap='gumus'); [g.tube('gumus',[(x,y+s*.012,z-.01),(x,y+s*.075,z+.05),(x,y+s*.105,z+.13),(x,y+s*.080,z+.22),(x,y+s*.03,z+.27)],.009,8,rs=[.010,.012,.011,.008,.002]) for s in(-1,1)]; [g.tube('gumus',[(x,y+s*.10,z+.12),(x,y+s*.16,z+.16),(x,y+s*.185,z+.24)],.007,7,rs=[.009,.007,.001]) for s in(-1,1)]; tuz(g,'buzisik',(x,y,z+.14),.034,1.5); halka(g,'demir',(x,y,z+.14),.060,.0045); [g.torus('buzisik',.0172,.0026,(x,y,zz),seg=12,sd=4) for zz in LS(.20,.68,7)]
g=N('asa8'); x,y,z=sap(g,m='korcelik',r=.0185,eg=.006,sarg='deri',cap='kemik'); [g.tube('kemik',[(x+.02*math.cos(a),y+.02*math.sin(a),z-.03),(x+.075*math.cos(a),y+.075*math.sin(a),z+.05),(x+.080*math.cos(a),y+.080*math.sin(a),z+.15),(x+.022*math.cos(a),y+.022*math.sin(a),z+.245)],.014,8,rs=[.012,.0165,.012,.002]) for a in LS(.3,2*PI+.3,5)[:-1]]; g.ball('kor',.040,(x,y,z+.095),u=14,v=10); g.lathe('korcelik',[(.019,-.06),(.034,-.035),(.030,.0),(.020,.02)],9,(x,y,z)); g.tube('kor',[(x+.0195*math.cos(t*9),y+.0195*math.sin(t*9),z-.62+.55*t) for t in LS(0,1,40)],.0034,4); [g.tube('boynuz',[(x+s*.03,y,z+.0),(x+s*.10,y,z+.03),(x+s*.15,y,z+.10),(x+s*.13,y,z+.18)],.012,8,rs=[.015,.012,.008,.001]) for s in(-1,1)]
# --- sadak (kuburluk): ağzı +Z, içinde oklar
g=N('sadak'); g.lathe('deri',[(0,-.27),(.040,-.27),(.050,-.255),(.056,-.10),(.064,.10),(.068,.14)],14,tf=Matrix.Diagonal((1.15,.72,1,1)),smooth=50); g.lathe('deri2',[(.066,.09),(.072,.10),(.073,.145),(.064,.15)],14,tf=Matrix.Diagonal((1.15,.72,1,1))); [g.lathe('pirinc',[(.055+q,-.012),(.060+q,-.008),(.060+q,.008),(.055+q,.012)],14,(0,0,z_),tf=None) if 0 else g.lathe('pirinc',[(.055+q,z_-.012),(.061+q,z_-.008),(.061+q,z_+.008),(.055+q,z_+.012)],14,tf=Matrix.Diagonal((1.15,.72,1,1))) for z_,q in((-.20,-.004),(-.04,.003))]; tufts(g,'kurk',[((.080*math.cos(a),.050*math.sin(a),.145),(math.cos(a),math.sin(a),.2)) for a in LS(0,6.2,16)],.06,.014,down=.5,n=1)
for i in range(9):
    a=i*2.4; r=.042*math.sqrt((i+.5)/9); px,py=r*1.1*math.cos(a),r*.66*math.sin(a); tp=.30+.03*math.sin(i*1.9); g.tube('ahsap',[(px,py,.0),(px*1.25,py*1.25,tp)],.0036,5)
    for k in range(3): b=a+k*2.094; ux,uy=math.cos(b),math.sin(b); bm=bmesh.new(); q=[bm.verts.new(p) for p in((px*1.22,py*1.22,tp-.085),(px*1.22+ux*.014,py*1.22+uy*.014,tp-.070),(px*1.24+ux*.014,py*1.24+uy*.014,tp-.018),(px*1.25,py*1.25,tp-.008))]; bm.faces.new(q); bm.faces.new([bm.verts.new(v.co) for v in q][::-1]); g.add(bm,'tug' if i%3 else 'kemik',smooth=5)
# --- davul (tüngür): yüzü -Y, ortası (0,0,0), kasnak ahşap
g=N('davul'); RX=Matrix.Rotation(PI/2,4,'X'); g.lathe('ahsap',[(.196,-.045),(.208,-.045),(.210,0),(.208,.045),(.196,.045),(.194,0),(.196,-.045)],30,tf=RX,smooth=40); g.lathe('kemik',[(.0,.049),(.10,.0485),(.198,.043)],30,tf=RX,tone=.55); g.torus('deri2',.206,.0055,(0,-.036,0),(PI/2,0,0),seg=30,sd=5); [g.tube('deri2',[(.206*math.cos(a),-.036,.206*math.sin(a)),(.213*math.cos(a+.05),.0,.213*math.sin(a+.05)),(.206*math.cos(a+.10),.040,.206*math.sin(a+.10))],.0032,4) for a in LS(0,2*PI,19)[:-1]]
g.tube('ahsap',[(0,.03,-.196),(0,.036,0),(0,.03,.196)],.010,8); g.tube('ahsap',[(-.194,.03,0),(0,.034,0),(.194,.03,0)],.008,8)
yy=-.0515; [g.tube('bordo',[(x*.01,yy,z*.01) for x,z in L],.0040,4) for L in([(-12,0),(12,0)],[(0,-13),(0,13)],[(-7,5),(-3,8.5),(3,8.5),(7,5)],[(-7,-5),(-3,-8.5),(3,-8.5),(7,-5)])]; [g.ball('bordo',.009,(x*.01,yy,z*.01),sc=(1,.3,1),u=8,v=5) for x,z in((6,2.6),(-6,2.6),(6,-2.6),(-6,-2.6))]; halka(g,'bordo',(0,0,0),.0,.0) if 0 else g.torus('bordo',.158,.0036,(0,yy+.003,0),(PI/2,0,0),seg=30,sd=4)
[pus(g,.20*math.cos(a),.0,.20*math.sin(a),'tug' if i%2 else 'kemik',1,.12) for i,a in enumerate((-2.5,-1.9,-1.2,-.6))]
obs=[g.join() for g in W]; print('üçgen',{o.name:tris([o]) for o in obs})
for i,o in enumerate(obs): o.location=(i*.5,0,0)
bpy.context.view_layer.update(); finish(obs,samples=24,dist=.2)
src=open('blender/silah.py').read(); exec(src[src.index('cols=dict('):src.index('for i,o in enumerate(obs): o.location=((i%9)')]); cols.update(deri2=((.09,.05,.03),0,.66),bordo=((.36,.02,.015),0,.85),kumas1=((.15,.02,.015),0,.9),kurk=((.3,.18,.1),0,.95),koyu=((.003,.003,.004),0,.8))
for i,o in enumerate(obs): o.location=((i%9)*.42,0,-(i//9)*1.75+(.25 if o.name.startswith('asa') else 0)*-1); o.rotation_euler=(0,0,PI/2 if o.name[0] in 'ya' and not o.name=='davul' else 0)
preview('/home/claude/oyun/test/yay.jpg',(1.7,-5.2,-.9),(1.7,0,-.9),cols=cols,samples=16,fov=48,res=(1300,1100),world=.7)
for o in obs: o.location=(0,0,0); o.rotation_euler=(0,0,0); o.name='E_'+o.name
export('/tmp/yay.glb',obs)
