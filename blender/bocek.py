# örümcek ve akrep -> /tmp/<ad>.glb ; kemikler: govde karin b{0-3}{a,b}{l,r} ; akrepte kuy0-5, kis0-2{l,r}, mak{l,r}
import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
who=sys.argv[-1]; reset(77 if who=='orumcek' else 78); random.seed(5); U=random.uniform; X=(0,PI/2,0); LS=np.linspace; S=[]; B={}; K={}
src=open('blender/hayvan.py').read(); exec(src[src.index('MS=lambda'):src.index('B={}; K={}; S=[]')])
def k(n):
    if n not in K: K[n]=Grp(n)
    return K[n]
def iki(f): # sol ve sağ
    for s,t in((1,'l'),(-1,'r')): f(s,t)
def tuftg(g,m,pts,L,r,**q): tufts(g,m,pts,L,r,**q)
if who=='orumcek':
    B.update(govde=(0,-.10,.52),karin=(0,.12,.56)); q=Q(); q.b((0,-.20,.52),.235,(.98,1.18,.72)); q.b((0,-.36,.53),.15,(1,1,.8)); q.b((0,-.05,.54),.16,(.8,1,.8)); q.b2((.10,-.10,.56),.13,(1,1.2,.8)); g=q.out(.016,5,.10,lambda p,n:.42+.3*NZ.noise(p*7)+(.35 if abs(p.x)<.045 and n[2]>.4 else 0),lambda p,n:.010*NZ.noise(p*14),name='gov',m='kurk'); g.name='govde'; K['govde']=g
    q=Q(); q.b((0,.20,.58),.13,(1,1.2,1)); q.b((0,.52,.68),.40,(.96,1.16,.90)); q.b((0,.30,.64),.27,(1,1,.9)); q.b((0,.86,.58),.16,(.8,1.2,.8))
    def des(p,n): # karındaki motif
        t=.34+.25*NZ.noise(p*6); a=abs(p.x); y=p.y
        if n[2]>.0: t+=.75*max(0,1-abs(a-(.10+.05*math.sin(y*16)))/.045)*(1 if .28<y<.80 else 0)+.6*(1 if a<.035 and .30<y<.74 else 0)
        return t
    g=q.out(.020,6,.10,des,lambda p,n:.016*NZ.noise(p*9)+.010*NZ.noise(p*23),name='kar',m='kurk'); g.name='karin'; K['karin']=g; tuftg(g,'kurk',[((.37*math.cos(a)*math.sin(b),.52+.44*math.sin(a)*math.sin(b),.68+.34*math.cos(b)),(math.cos(a)*math.sin(b),math.sin(a)*math.sin(b)+.5,math.cos(b))) for a,b in [(U(0,6.28),U(.15,1.5)) for _ in range(80)]],.15,.013,down=.1,n=1,jit=.3,curl=.25,tone=.35)
    h=k('govde'); [h.ball('goz',r,(x,y,z),u=9,v=6) for s in(-1,1) for x,y,z,r in((s*.045,-.505,.565,.026),(s*.105,-.475,.575,.019),(s*.070,-.475,.625,.018),(s*.125,-.425,.625,.014))]
    iki(lambda s,t:(h.tube('bacak',[(s*.055,-.46,.50),(s*.065,-.56,.47),(s*.06,-.60,.38)],.05,9,rs=[.055,.060,.045]),h.tube('dis',[(s*.06,-.605,.40),(s*.052,-.635,.30),(s*.030,-.600,.20)],.02,8,rs=[.028,.020,.002]),h.tube('bacak',[(s*.12,-.44,.50),(s*.20,-.62,.55),(s*.17,-.78,.42),(s*.13,-.82,.34)],.03,7,rs=[.032,.030,.028,.020])))
    A_=[33,70,108,146]; 
    for i,a in enumerate(A_):
        a=math.radians(a)
        def bck(s,t,i=i,a=a):
            d=(s*math.sin(a),-math.cos(a)); c=(0,-.17); H=(c[0]+d[0]*.15,c[1]+d[1]*.17,.50); kn=(c[0]+d[0]*(.62+.05*(i in(0,3))),c[1]+d[1]*(.62+.05*(i in(0,3))),.98-.05*(i in(1,2))); an=(c[0]+d[0]*1.06,c[1]+d[1]*1.08,.34); tp=(c[0]+d[0]*(1.24+.10*(i in(0,3))),c[1]+d[1]*(1.26+.12*(i in(0,3))),0); B[f'b{i}a{t}']=H; B[f'b{i}b{t}']=kn; B[f'b{i}c{t}']=tp
            m1=[(H[j]*(1-u)+kn[j]*u)+(.05*math.sin(u*PI) if j==2 else 0) for u in(.35,) for j in range(3)]; f=k(f'b{i}a{t}'); f.tube('bacak',[H,m1,kn],.05,9,rs=[.058,.066,.046]); f.ball('bacak',.052,kn,u=10,v=7); tuftg(f,'kurk',[(tuple(H[j]*(1-u)+kn[j]*u for j in range(3)),(d[0]*.2+U(-.6,.6),d[1]*.2+U(-.6,.6),U(-.3,1))) for u in LS(.25,.95,7)],.085,.010,down=0,n=1)
            w=k(f'b{i}b{t}'); w.tube('bacak',[kn,tuple(kn[j]*.55+an[j]*.45+(.03 if j==2 else 0) for j in range(3)),an,tuple(an[j]*.4+tp[j]*.6 for j in range(3)),tp],.04,8,rs=[.044,.040,.028,.020,.004]); w.torus('bacak',.031,.010,an,seg=10,sd=5); tuftg(w,'kurk',[(tuple(kn[j]*(1-u)+an[j]*u for j in range(3)),(d[0]*.5+U(-.5,.5),d[1]*.5+U(-.5,.5),U(-.2,.6))) for u in LS(.1,1,9)],.095,.009,down=0,n=1)
        iki(bck)
    cam=((1.9,-2.6,1.5),(0,0,.45),40)
else:
    B.update(govde=(0,-.10,.34),karin=(0,.10,.34)); h=k('govde'); kr=k('karin')
    def levha(g,y,w,l,z,hh,m='kabuk',tone=None): g.lathe(m,[(0,0),(.55,.012),(.86,.06),(1.0,.16),(.96,.24),(.72,.36),(0,.40)],20,tf=T((0,y,z-.18*hh/.4),(.10,0,0),(w,l,hh/.4)),smooth=60,tone=tone)
    levha(h,-.34,.23,.22,.36,.26); levha(h,-.12,.27,.24,.36,.27); [h.ball('goz',.018,(s*x,-.50,z),u=9,v=6) for s in(-1,1) for x,z in((.035,.455),(.085,.435))]; [h.lathe('kabuk',[(.03,0),(.018,.05),(0,.09)],7,(s*.10,-.26,.46),(-.4,s*.3,0)) for s in(-1,1)]; [h.tube('dis',[(s*.045,-.54,.36),(s*.05,-.62,.34),(s*.02,-.66,.30)],.02,7,rs=[.030,.022,.004]) for s in(-1,1)]
    for i in range(6): levha(kr,.06+i*.105,.27-.018*i-.010*i*i*.5,.125,.355-.004*i,.25-.018*i,tone=.35+.3*(i%2)); [kr.lathe('kabuk',[(.022,0),(.012,.03),(0,.055)],6,(s*.07,.08+i*.105,.45-.006*i),(-.5,0,0)) for s in(-1,1)]
    TP=[(0,.66,.36),(0,.88,.50),(0,1.03,.78),(0,1.02,1.08),(0,.83,1.32),(0,.56,1.40)]; SN=(0,.24,1.17)
    for i,p in enumerate(TP): B[f'kuy{i}']=p
    B['kuy6']=SN
    for i in range(5):
        a,b=Vector(TP[i]),Vector(TP[i+1]); g=k(f'kuy{i}'); r=.105-.010*i; d=b-a; L=d.length; M_=Matrix.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); g.lathe('kabuk',[(0,-.03),(r*.62,-.02),(r*.96,L*.16),(r*1.04,L*.45),(r*.98,L*.82),(r*.62,L*1.0),(0,L*1.03)],12,tf=M_,smooth=45,tone=.3+.3*(i%2)); [g.lathe('kabuk',[(.018,0),(.010,.028),(0,.05)],6,tf=M_@T((s*r*.62,-r*.72,L*.7),(1.1,0,0))) for s in(-1,1)]
    g=k('kuy5'); a=Vector(TP[5]); g.ball('kabuk',.105,a+Vector((0,-.05,.0)),sc=(1,1.25,1),u=16,v=11,tone=.7); g.tube('igne',[(0,.46,1.42),(0,.32,1.40),(0,.24,1.29),SN],.04,9,rs=[.058,.042,.024,.002])
    def kis(s,t):
        P=[(s*.20,-.44,.33),(s*.50,-.70,.46),(s*.50,-1.02,.40)]; B[f'kis0{t}'],B[f'kis1{t}'],B[f'kis2{t}']=P; k(f'kis0{t}').tube('kabuk',[P[0],(s*.36,-.56,.43),P[1]],.05,9,rs=[.058,.062,.050]); k(f'kis0{t}').ball('kabuk',.062,P[1],u=10,v=7); k(f'kis1{t}').tube('kabuk',[P[1],(s*.53,-.86,.45),P[2]],.05,9,rs=[.056,.072,.054]); g=k(f'kis2{t}'); g.ball('kabuk',.13,(s*.47,-1.20,.40),sc=(.92,1.35,.72),u=18,v=12,tone=.6); g.tube('kabuk',[(s*.54,-1.30,.40),(s*.55,-1.50,.40),(s*.44,-1.68,.39),(s*.35,-1.72,.38)],.05,9,rs=[.070,.055,.032,.004],tone=.6); [g.lathe('dis',[(.014,0),(0,.035)],6,(s*(.50-.012*j),-1.40-.07*j,.40),(0,-s*1.5,0)) for j in range(4)]; B[f'mak{t}']=(s*.40,-1.26,.40); f=k(f'mak{t}'); f.tube('kabuk',[(s*.40,-1.24,.40),(s*.30,-1.40,.40),(s*.28,-1.56,.39),(s*.33,-1.68,.38)],.04,9,rs=[.060,.046,.028,.004],tone=.7)
    iki(kis); A_=[58,84,112,142]
    for i,a in enumerate(A_):
        a=math.radians(a)
        def bck(s,t,i=i,a=a):
            d=(s*math.sin(a),-math.cos(a)); c=(0,-.12+.10*i-.12); H=(d[0]*.20,c[1]+d[1]*.08,.31); kn=(d[0]*.56,c[1]+d[1]*.46,.56); an=(d[0]*.82,c[1]+d[1]*.72,.20); tp=(d[0]*.98,c[1]+d[1]*.88,0); B[f'b{i}a{t}']=H; B[f'b{i}b{t}']=kn; B[f'b{i}c{t}']=tp; f=k(f'b{i}a{t}'); f.tube('kabuk',[H,tuple(H[j]*.5+kn[j]*.5+(.03 if j==2 else 0) for j in range(3)),kn],.04,8,rs=[.046,.046,.032]); w=k(f'b{i}b{t}'); w.tube('kabuk',[kn,tuple(kn[j]*.5+an[j]*.5+(.02 if j==2 else 0) for j in range(3)),an,tp],.03,8,rs=[.034,.032,.022,.003])
        iki(bck)
    cam=((2.2,-3.0,1.9),(0,-.1,.55),40)
sg=[g.join() for g in K.values() if g.parts]; print('üçgen',tris(sg)); finish(sg,samples=36,dist=.5)
cols=dict(kurk=((.10,.07,.05),0,.9),bacak=((.13,.085,.055),0,.55),goz=((1,.12,.02),0,.2,5),dis=((.05,.03,.03),0,.25),kabuk=((.36,.09,.03),0,.32),igne=((.05,.02,.02),0,.2))
preview(f'/home/claude/oyun/test/c_{who}.jpg',cam[0],cam[1],cols=cols,samples=16,fov=cam[2],res=(760,560))
t={n:[round(p[0],4),round(p[2],4),round(-p[1],4)] for n,p in B.items()}; root=bpy.data.objects.new('kemik',None); bpy.context.collection.objects.link(root); root['t']=json.dumps(t)
for o in sg: o.name='K_'+o.name.split('.')[0]
export(f'/tmp/{who}.glb',sg+[root])
