# köy, kale, köprü, harabe, kamp parçaları -> /tmp/koy.glb
import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
reset(11); random.seed(11); A=[]; X=(0,PI/2,0); U=random.uniform
src=open('blender/dusman.py').read(); exec(src[src.index('def crystal'):src.index("if who=='ayaz'")])
_box=Grp.box
def _b2(s,m,size,loc=(0,0,0),rot=(0,0,0),bev=.02,seg=1,**k): return _box(s,m,size,loc,rot,bev=0 if min(size)<.055 else bev,seg=seg,**k)
Grp.box=_b2
def new(n): g=Grp(n); A.append(g); return g
def log(g,p,q,r,m='ahsap',seg=8,tip=0,ring=1.1,tone=None):
    p,q=Vector(p),Vector(q); L=(q-p).length; pr=[(r*.98,0),(r*U(.95,1.05),L*.5),(r*U(.9,1),L-(tip or 0))]+([(0,L)] if tip else [(0,L)]); pr=[(0,0)]+pr
    g.lathe(m,pr,seg,tf=Matrix.Translation(p)@(q-p).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(U(0,6),4,'Z'),ring=ring,smooth=50,tone=tone)
def shingles(g,w,l,rows,cols,tf,m='kiremit',th=.05,jit=.03):
    # x boyunca w, eğim yönünde (+y yukarı) l
    dh=l/rows; dw=w/cols
    for j in range(rows):
        off=(j%2)*.5*dw
        for i in range(cols+(j%2)):
            x0=max(-w/2,-w/2+i*dw-off); x1=min(w/2,-w/2+(i+1)*dw-off)
            if x1-x0<.06: continue
            g.box(m,((x1-x0)*.97,dh*1.35,th),((x0+x1)/2,j*dh+dh*.5+U(-jit,jit),.03+U(-.008,.012)),(.10,0,U(-.02,.02)),bev=0,tf=tf)
def gable(g,w,d,h,z,rows=7,cols=9,over=.55,m='kiremit'):
    # sırt x boyunca, w: uzunluk, d: derinlik, h: çatı yüksekliği
    a=math.atan2(h,d/2); l=math.hypot(h,d/2)+over
    for s in(-1,1):
        tf=T((0,s*(d/2+over*math.cos(a)),z-over*math.sin(a)))@Euler((a*-s if s>0 else a,0,0)).to_matrix().to_4x4()@(Matrix.Rotation(PI,4,'Z') if s>0 else Matrix.Identity(4)); shingles(g,w+over*2,l,rows,cols,tf,m)
    log(g,(-w/2-over*1.1,0,z+h+.06),(w/2+over*1.1,0,z+h+.06),.10)
    for e in(-1,1):
        x=e*(w/2+over*.92)
        for s in(-1,1): g.box('ahsap',(.10,l+.7,.20),(x,s*(d/4+over*.35-.12),z+h/2+.10),(-s*a,0,0),bev=.02,sub=.9)
        # kurt başı boynuzu
        for s in(-1,1): g.box('ahsap',(.10,.75,.17),(x,-s*.30,z+h+.42),(-s*a,0,0),bev=.03)
def pencere(g,x,y,z,ry,w=.8,h=.9):
    tf=T((x,y,z),(0,0,ry)); g.box('isikli',(w,.05,h),(0,0,0),bev=0,tf=tf); [g.box('ahsap',(.09,.14,h+.2),(s*(w/2+.03),-.03,0),bev=.015,tf=tf) for s in(-1,1)]; [g.box('ahsap',(w+.3,.16,.10),(0,-.04,s*(h/2+.05)),bev=.015,tf=tf) for s in(-1,1)]; [g.box('ahsap',(.035,.06,h),(k,-.03,0),bev=0,tf=tf) for k in(-w/6,w/6)]; g.box('ahsap',(w,.06,.035),(0,-.03,0),bev=0,tf=tf)
    for s in(-1,1): g.box('ahsap',(w*.52,.05,h),(s*(w*.84),-.10,0),(0,0,s*.35),bev=.012,tf=tf)
def duvar(g,w,d,z0,h,m='siva'): # dolgu duvar + hatıllar
    g.box(m,(w,d,h),(0,0,z0+h/2),bev=.03,sub=1.2)
    for x in(-w/2,w/2):
        for y in(-d/2,d/2): g.box('ahsap',(.26,.26,h+.1),(x,y,z0+h/2),bev=.03,sub=1.2)
    for z in(z0+.08,z0+h-.08):
        for y in(-d/2-.02,d/2+.02): g.box('ahsap',(w+.5,.20,.22),(0,y,z),bev=.03,sub=1.4)
        for x in(-w/2-.02,w/2+.02): g.box('ahsap',(.20,d+.5,.22),(x,0,z+.03),bev=.03,sub=1.4)
    for x in(-w/4,w/4):
        for y in(-d/2-.03,d/2+.03): g.box('ahsap',(.16,.10,h),(x,y,z0+h/2),bev=.02)
    for s in(-1,1):
        for y in(-d/2-.03,d/2+.03): g.box('ahsap',(.14,.09,math.hypot(w/4,h)*.92),(s*w*.375,y,z0+h/2),(0,s*math.atan2(w/4,h),0),bev=.02)
def temel(g,w,d,h):
    for y in(-d/2,d/2):
        n=int(w/.62)
        for i in range(n): g.box('kaya',(w/n*.96,.42,h+U(-.05,.05)),(-w/2+(i+.5)*w/n,y,h/2-.12),(U(-.02,.02),0,U(-.03,.03)),bev=.05,seg=1)
    for x in(-w/2,w/2):
        n=int(d/.62)
        for i in range(n): g.box('kaya',(.42,d/n*.96,h+U(-.05,.05)),(x,-d/2+(i+.5)*d/n,h/2-.12),(0,U(-.02,.02),U(-.03,.03)),bev=.05,seg=1)
def kapi(g,x,y,z,w=1.1,h=2.0):
    g.box('ahsap',(w,.08,h),(x,y,z+h/2),bev=.01); [g.box('ahsap',(.15,.18,h+.15),(x+s*(w/2+.06),y-.03,z+h/2),bev=.02) for s in(-1,1)]; g.box('ahsap',(w+.5,.2,.18),(x,y-.04,z+h+.10),bev=.02); [g.box('demir',(w*.86,.03,.07),(x,y-.055,z+k),bev=.01,seg=1) for k in(.45,h-.45)]; g.torus('demir',.08,.014,(x+w*.32,y-.07,z+h*.5),(PI/2,0,0),seg=14,sd=5)
# ------------ evler ------------
g=new('ev1'); temel(g,6.8,5.0,.62); duvar(g,6.4,4.6,.5,2.5); gable(g,6.6,4.8,2.3,3.0)
for x in(-3.2,3.2): g.plate('ahsap',[(-2.3,0),(2.3,0),(0,2.2)],.10,(x,0,3.0),(PI/2,0,PI/2),bev=.01)
kapi(g,-.6,-2.36,.5); pencere(g,1.7,-2.36,1.85,0); pencere(g,-2.4,-2.36,1.85,0,.6,.8); pencere(g,3.26,0,1.85,PI/2); [g.box('ahsap',(1.7,.42,.16),(-.6,-2.75-i*.40,.42-i*.2),bev=.02) for i in range(2)]; g.box('kaya',(.9,.9,3.2),(1.9,1.1,4.4),bev=.05,sub=.8); g.box('kaya',(1.1,1.1,.2),(1.9,1.1,6.0),bev=.05)
log(g,(-2.0,-3.6,0),(-2.0,-3.6,2.7),.10); log(g,(.8,-3.6,0),(.8,-3.6,2.7),.10); shingles(g,3.6,1.7,3,6,T((-.6,-3.9,2.62),(.32,0,0)))
g=new('ev2'); temel(g,5.4,5.4,.6); duvar(g,5.0,5.0,.5,2.6,'kaya'); duvar(g,6.0,6.0,3.2,2.3); gable(g,6.2,6.2,2.6,5.5,8,9)
for x in(-3.0,3.0): g.plate('siva',[(-3.0,0),(3.0,0),(0,2.5)],.14,(x,0,5.5),(PI/2,0,PI/2),bev=.01)
[g.box('ahsap',(.2,.9,.16),(x,s*2.75,2.95),(s*-.5 if False else 0,0,0),bev=.02) for x in(-2.2,-.7,.7,2.2) for s in(-1,1)]; [log(g,(x,s*2.5,2.0),(x,s*3.05,3.1),.07) for x in(-2.2,2.2) for s in(-1,1)]
kapi(g,0,-2.56,.5,1.3,2.1); [pencere(g,x,-3.06,4.4,0,.8,1.0) for x in(-1.8,0,1.8)]; [pencere(g,3.06,y,4.4,PI/2,.8,1.0) for y in(-1.4,1.4)]; [pencere(g,-3.06,y,4.4,-PI/2,.8,1.0) for y in(-1.4,1.4)]; [g.box('kaya',(1.9,.42,.18),(0,-2.95-i*.40,.42-i*.2),bev=.03) for i in range(2)]; g.box('kaya',(.8,.8,3.4),(-1.6,1.4,7.2),bev=.05,sub=.8)
# tabela
log(g,(1.3,-3.0,2.75),(1.3,-4.1,2.75),.05); g.box('ahsap',(.08,.8,.6),(1.3,-3.7,2.25),bev=.02); [g.tube('demir',[(1.3,y,2.72),(1.3,y,2.55)],.012,5) for y in(-3.42,-3.98)]
# ------------ tezgâh ------------
for ti,(m1,m2) in enumerate((('kumasr','kece'),('kumasm','kece'))):
    g=new(f'tezgah{ti+1}'); 
    for x in(-1.7,1.7): log(g,(x,-1.0,0),(x,-1.0,2.35),.065); log(g,(x,1.0,0),(x,1.0,2.95),.065)
    log(g,(-1.9,-1.0,2.32),(1.9,-1.0,2.32),.05); log(g,(-1.9,1.0,2.92),(1.9,1.0,2.92),.05)
    for k in range(8): # çizgili bez
        bm=bmesh.new(); W=[]; x0=-1.95+k*3.9/8; x1=x0+3.9/8
        for j in range(8):
            t=j/7; y=1.12-t*2.62; z=3.0-.66*t-.16*math.sin(t*PI)-(.0 if t<.86 else (t-.86)*2.2); 
            if j==7: y+=.22
            W.append([bm.verts.new((x,y,z-.05*math.sin((x+1.95)/3.9*PI)+U(-.008,.008))) for x in(x0,(x0+x1)/2,x1)])
        for j in range(7):
            for i in range(2): bm.faces.new([W[j][i],W[j+1][i],W[j+1][i+1],W[j][i+1]])
        g.add(bm,m1 if k%2 else m2,smooth=80,tone=.5)
    g.box('ahsap',(3.3,.9,.08),(0,-.55,.92),bev=.015,sub=.8); [g.box('ahsap',(3.2,.05,.24),(0,-.98,.76-i*.27),bev=.01,sub=1.2) for i in range(3)]; [g.box('ahsap',(.1,.8,.9),(x,-.55,.45),bev=.015) for x in(-1.55,1.55)]; g.box('ahsap',(3.2,.45,.05),(0,.75,1.5),bev=.01); g.box('ahsap',(3.2,.45,.05),(0,.75,.75),bev=.01)
    for i in range(5):
        x=-1.25+i*.62
        if ti==0: g.lathe('ip',[(.0,0),(.20,0),(.26,.14),(.24,.16),(.21,.05),(0,.05)],14,(x,-.6,.96)); [g.ball(random.choice(('tug','pirinc','yaprakm')),.055,(x+U(-.13,.13),-.6+U(-.13,.13),1.06+U(0,.06)),u=8,v=6) for _ in range(9)]
        else: r=U(.09,.15); h=U(.24,.42); g.lathe('kiremit' if i%2 else 'deri',[(0,0),(r*.6,0),(r,h*.35),(r*.9,h*.65),(r*.4,h*.85),(r*.55,h),(r*.42,h),(r*.3,h*.86)],14,(x,-.6,.96))
    for i in range(6): x=-1.3+i*.52; r=U(.09,.14); h=U(.2,.34); g.lathe(random.choice(('kiremit','deri','pirinc')),[(0,0),(r*.7,0),(r,h*.4),(r*.5,h*.8),(r*.6,h),(r*.45,h)],12,(x,.75,1.53))
    for i in range(4): g.tube(random.choice(('kumasr','kumasm','kece')),[(-1.2+i*.75,.75,.88),(-.75+i*.75,.75,.88)],.09,10)
    [g.lathe('cuval',[(0,0),(.26,.02),(.32,.2),(.28,.42),(.13,.54),(.17,.62),(.10,.60)],14,(x,y,0),(0,0,U(0,6))) for x,y in((2.1,-.5),(2.25,.15),(-2.15,-.2))]
# ------------ gözcü kulesi ------------
g=new('kule'); H=6.0
for x in(-1,1):
    for y in(-1,1): log(g,(x*1.75,y*1.75,-.3),(x*1.25,y*1.25,H+2.4),.15,seg=9,ring=1.3)
for z0,z1 in((.3,3.0),(3.0,5.8)):
    f=lambda z:1.75-.5*(z+.3)/(H+2.7)
    for s in(-1,1): a,b=f(z0),f(z1); log(g,(-a,s*a,z0),(b,s*b,z1),.065); log(g,(a,s*a,z0),(-b,s*b,z1),.065); log(g,(s*a,-a,z0),(s*b,b,z1),.065); log(g,(s*a,a,z0),(s*b,-b,z1),.065)
    b=f(z1); [log(g,(-b-.2,s*b,z1),(b+.2,s*b,z1),.08) for s in(-1,1)]; [log(g,(s*b,-b-.2,z1),(s*b,b+.2,z1),.08) for s in(-1,1)]
[g.box('ahsap',(3.7,.38,.07),(U(-.05,.05),-1.7+i*.425,H),(0,0,U(-.01,.01)),bev=.015,sub=1.2) for i in range(9)]
for s in(-1,1):
    for z in(H+.5,H+1.0): log(g,(-1.8,s*1.75,z),(1.8,s*1.75,z),.055); log(g,(s*1.75,-1.8,z),(s*1.75,1.8,z),.055)
    for i in range(6): g.box('ahsap',(.26,.05,1.0),(-1.5+i*.6,s*1.82,H+.55),bev=.01); g.box('ahsap',(.05,.26,1.0),(s*1.82,-1.5+i*.6,H+.55),bev=.01)
for k in range(4):
    a=k*PI/2; 
    for j in range(5):
        w=5.0*(1-j/5.2); g.box('kiremit',(w,.62,.05),(0,-2.35+j*.47,H+2.35+j*.33),(.62,0,0),bev=0,sub=1.0,tf=Matrix.Rotation(a,4,'Z'))
g.lathe('ahsap',[(.12,H+3.8),(.14,H+4.0),(.05,H+4.3),(0,H+4.9)],8); [log(g,(x,-2.1,0),(x*.9,-1.75,H+.3),.05) for x in(-.3,.3)]; [log(g,(-.32,-2.07+i*.021,.4+i*.42),(.32,-2.07+i*.021,.4+i*.42),.03,seg=6) for i in range(14)]
g.box('tug',(.9,.02,1.8),(0,-1.95,H-.6),bev=0,sub=.4)
# ------------ oba kapısı ------------
g=new('obakapi')
for s in(-1,1):
    x0=s*4.4
    for i in range(6):
        for y in(-1.3,1.3): log(g,(x0-1.25+i*.5,y,-.3),(x0-1.25+i*.5,y,6.2+U(-.1,.1)),.26,seg=8,ring=1.6)
        for x in(-1.35,1.35): log(g,(x0+x,-1.1+i*.44,-.3),(x0+x,-1.1+i*.44,6.2+U(-.1,.1)),.24,seg=8,ring=1.6)
    for z in(1.2,3.4,5.6): [g.box('demir',(3.1,.08,.18),(x0,y,z),bev=.02,seg=1,sub=1) for y in(-1.58,1.58)]
    g.box('ahsap',(3.6,3.6,.16),(x0,0,6.25),bev=.03,sub=1.2); 
    for k in range(4):
        for i in range(4): g.box('ahsap',(.62,.14,.85),(-1.35+i*.9,-1.75,6.75),bev=.03,tf=T((x0,0,0))@Matrix.Rotation(k*PI/2,4,'Z'))
        for x in(-1.6,): log(g,(x,-1.6,6.3),(x,-1.6,8.9),.10)if False else log(g,Matrix.Rotation(k*PI/2,4,'Z')@Vector((x,-1.6,6.3))+Vector((x0,0,0)),Matrix.Rotation(k*PI/2,4,'Z')@Vector((x,-1.6,8.6))+Vector((x0,0,0)),.10)
        for j in range(5): w=4.7*(1-j/5.2); g.box('kiremit',(w,.62,.06),(0,-2.25+j*.45,8.55+j*.38),(.70,0,0),bev=0,sub=1.0,tf=T((x0,0,0))@Matrix.Rotation(k*PI/2,4,'Z'))
    g.lathe('pirinc',[(.10,10.35),(.16,10.5),(.06,10.7),(.03,11.1),(0,11.6)],10,(x0,0,0)); g.box('tug',(1.4,.03,3.2),(x0,-1.72,3.6),bev=0,sub=.4); g.box('pirinc',(1.6,.06,.08),(x0,-1.74,5.22),bev=.01)
g.box('ahsap',(6.4,.7,.6),(0,0,5.5),bev=.06,sub=.8); g.box('ahsap',(6.6,.5,.4),(0,0,6.15),bev=.05,sub=.8); [log(g,(x,0,5.8),(x,0,7.2),.16,tip=.5) for x in np.linspace(-2.6,2.6,9)]
for s in(-1,1): # açık kanatlar
    tf=T((s*3.0,-.2,0),(0,0,s*1.25)); [g.box('ahsap',(.44,.12,4.7),(-s*(.26+i*.46),0,2.5),(0,0,0),bev=.02,sub=1.3,tf=tf) for i in range(6)]; [g.box('demir',(2.7,.17,.16),(-s*1.4,0,z),bev=.02,seg=1,tf=tf) for z in(.7,2.5,4.3)]
# ------------ kazık duvar ------------
g=new('kazik')
for i in range(12): r=.19*U(.9,1.08); log(g,(-2.1+i*.38,U(-.05,.05),-.5),(-2.1+i*.38+U(-.04,.04),U(-.05,.05),3.5+U(-.22,.22)),r,seg=7,tip=.55,ring=1.5)
[log(g,(-2.3,.22,z),(2.3,.22,z+U(-.05,.05)),.09,seg=7,ring=1.2) for z in(1.0,2.5)]
# ------------ kuyu ------------
g=new('kuyu')
for j in range(4):
    for i in range(11): a=(i+.5*(j%2))*2*PI/11; g.box('kaya',(.58,.32,.24),(1.0*math.cos(a),1.0*math.sin(a),.10+j*.23),(0,0,a+PI/2+U(-.04,.04)),bev=.05,seg=1)
g.lathe('su',[(0,.35),(.86,.35)],20); [log(g,(s*1.15,0,0),(s*1.15,0,2.4),.09) for s in(-1,1)]; log(g,(-1.35,0,1.95),(1.35,0,1.95),.09); g.tube('ip',[(.1,0,1.9),(.1,0,1.15)],.018,5); g.lathe('ahsap',[(0,.80),(.15,.80),(.19,1.12),(.17,1.12),(.13,.84)],12,(.1,0,0)); gable(g,2.2,1.6,.75,2.35,3,4,.25)
# ------------ köprü: x boyunca 32 m, uçlar batı 2.75 doğu 3.95 ------------
g=new('kopru'); hy=lambda x:2.75+1.2*(x/32+.5)+1.1*math.sin((x/32+.5)*PI)
for i in range(84): x=-15.9+i*31.8/83; g.box('ahsap',(.36,4.5+U(-.12,.12),.09),(x,U(-.05,.05),hy(x)-.05),(0,-math.atan(1.2/32+1.1*PI/32*math.cos((x/32+.5)*PI)),U(-.012,.012)),bev=.015,seg=1,sub=1.6)
for y in(-1.9,0,1.9): g.tube('ahsap',[(x,y,hy(x)-.26) for x in np.linspace(-16,16,14)],.17,8)
for s in(-1,1):
    for i in range(9): x=-15+i*3.75; log(g,(x,s*2.15,hy(x)-.5),(x,s*2.15,hy(x)+1.15),.095); g.lathe('ahsap',[(.10,0),(.14,.05),(.10,.14),(0,.22)],8,(x,s*2.15,hy(x)+1.12))
    for dz in(.55,1.0): g.tube('ahsap',[(x,s*2.15,hy(x)+dz) for x in np.linspace(-15.2,15.2,14)],.06,7)
for x in(-8.5,0,8.5):
    for y in(-1.8,1.8): log(g,(x+U(-.1,.1),y*1.18,-4.2),(x,y,hy(x)-.2),.24,seg=9,ring=1.4)
    log(g,(x,-2.4,hy(x)-.42),(x,2.4,hy(x)-.42),.17); log(g,(x,-2.05,-.5),(x,1.8,hy(x)-1.1),.09); log(g,(x,2.05,-.5),(x,-1.8,hy(x)-1.1),.09)
for e,(x,z) in enumerate(((-15.8,1.2),(15.8,2.3))): [g.box('kaya',(1.1,1.0,1.0),(x+U(-.1,.1),-2.2+i*1.1,z+U(-.15,.15)),(0,0,U(-.1,.1)),bev=.12,sub=.6) for i in range(5)]
# ------------ iskele ------------
g=new('iskele'); [g.box('ahsap',(2.6+U(-.12,.12),.36,.08),(U(-.05,.05),-i*.38,1.25),(0,0,U(-.02,.02)),bev=.015,seg=1) for i in range(44)]
for i in range(5):
    for s in(-1,1): log(g,(s*1.15,-.6-i*3.9,-3),(s*1.15,-.6-i*3.9,1.25+(1.0 if i in(4,2) else 0)),.13)
    log(g,(-1.3,-.6-i*3.9,1.08),(1.3,-.6-i*3.9,1.08),.09)
# ------------ yük, araba, meşale, saman, cadır ------------
g=new('yuk'); [ (g.box('ahsap',(w,d,h),(x,y,z+h/2),(0,0,a),bev=.02,sub=.6),g.box('ahsap',(w+.04,.08,h+.03),(x,y,z+h/2),(0,0,a),bev=.01)) for w,d,h,x,y,z,a in((1.0,.8,.7,0,0,0,.1),(.8,.7,.6,.95,.15,0,-.2),(.7,.6,.5,.3,.05,.7,.35))]; [(g.lathe('ahsap',[(0,0),(.27,0),(.35,.45),(.27,.9),(0,.9)],14,(x,y,0),ring=.3),[g.torus('demir',r,.016,(x,y,z),seg=16,sd=5) for r,z in((.31,.16),(.31,.74))]) for x,y in((-.95,.2),(-1.1,-.6))]; [g.lathe('cuval',[(0,0),(.28,.02),(.34,.2),(.29,.44),(.13,.56),(.18,.66),(.10,.62)],12,(x,y,z),(U(-.1,.1),U(-.1,.1),U(0,6))) for x,y,z in((.6,-.75,0),(1.2,-.6,0),(.9,-.7,.42))]
g=new('araba'); g.box('ahsap',(1.5,2.6,.10),(0,0,.95),bev=.02,sub=.7); [g.box('ahsap',(.06,2.6,.45),(s*.75,0,1.2),bev=.015,sub=.8) for s in(-1,1)]; g.box('ahsap',(1.5,.06,.45),(0,1.28,1.2),bev=.015)
for s in(-1,1): g.torus('ahsap',.72,.07,(s*.92,.1,.72),X,seg=22,sd=7); g.cyl('ahsap',.13,.22,(s*.92,.1,.72),X,seg=10); [log(g,(s*.92,.1,.72),(s*.92,.1+.68*math.cos(a),.72+.68*math.sin(a)),.035,seg=6) for a in np.linspace(0,2*PI,8,endpoint=False)]; log(g,(s*.55,-1.2,.92),(s*.42,-3.3,.35),.06)
log(g,(-.95,.1,.72),(.95,.1,.72),.06); [g.lathe('saman',[(0,-.55),(.52,-.5),(.55,0),(.52,.5),(0,.55)],12,(x,y,1.45),(PI/2 if False else 0,PI/2,0),smooth=60) for x,y in((-.0,-.5),(.05,.6))]
g=new('saman'); [g.lathe('saman',[(0,0),(1.3,.05),(1.45,.5),(1.15,1.1),(.55,1.65),(0,1.9)],16,smooth=80,ring=.4)]; tufts(g,'saman',[((1.25*math.cos(a)*(1-z*.35),1.25*math.sin(a)*(1-z*.35),z),(math.cos(a),math.sin(a),.4)) for a in np.linspace(0,6.2,16) for z in(.3,.9,1.4)],.4,.03,down=.5,n=1)
g=new('mesale'); log(g,(0,0,-.3),(0,0,1.75),.07); g.lathe('demir',[(.05,1.70),(.10,1.78),(.20,2.02),(.22,2.04),(.18,2.0),(.08,1.80)],10); [g.tube('demir',[(.09*math.cos(a),.09*math.sin(a),1.76),(.22*math.cos(a),.22*math.sin(a),1.96),(.20*math.cos(a),.20*math.sin(a),2.14)],.012,5) for a in np.linspace(0,2*PI,6,endpoint=False)]; [rock(g,'kor',(U(-.09,.09),U(-.09,.09),2.0),(.07,.06,.06),k,sub=1) for k in range(6)]; [rock(g,'kaya',(.2*math.cos(a),.2*math.sin(a),.03),(.14,.12,.12),int(a*9),sub=1) for a in np.linspace(0,6.2,6,endpoint=False)]
g=new('cadir'); 
for s in(-1,1):
    bm=bmesh.new(); W=[[bm.verts.new((s*(1.9*(1-t)+.03)+s*-.18*math.sin(t*PI),-2.1+u*4.2,.02+2.45*t+(-.10*math.sin(u*PI) if t>.9 else 0)+NZ.noise(Vector((u*4,t*4,s)))*.06)) for u in np.linspace(0,1,8)] for t in np.linspace(0,1,7)]
    [bm.faces.new([W[j][i],W[j][i+1],W[j+1][i+1],W[j+1][i]] if s>0 else [W[j][i+1],W[j][i],W[j+1][i],W[j+1][i+1]]) for j in range(6) for i in range(7)]; g.add(bm,'deri',smooth=80)
[log(g,(s*2.0,y,-.1),(-s*.35,y,2.85),.055) for s in(-1,1) for y in(-2.1,2.1)]; log(g,(0,-2.4,2.42),(0,2.4,2.42),.06); g.plate('deri',[(-1.75,0),(1.75,0),(0,2.35)],.03,(0,2.05,.02),(PI/2,0,0),bev=0); tufts(g,'kurk',[((U(-1.2,1.2),U(-1.4,1.4),.05),(0,0,1)) for _ in range(20)],.25,.05,down=0)
g=new('barikat'); [log(g,(-1.6+i*.55,.5,0),(-1.6+i*.55+U(-.08,.08),-1.15,1.75+U(-.15,.15)),.09,seg=7,tip=.4) for i in range(7)]; log(g,(-1.9,-.25,.75),(1.9,-.25,.75),.10); [log(g,(s*1.4,-.9,0),(s*1.4,.2,1.3),.08) for s in(-1,1)]
g=new('kazan'); [log(g,(1.0*math.cos(a),1.0*math.sin(a),0),(-.08*math.cos(a),-.08*math.sin(a),2.1),.045,seg=6) for a in(.3,2.4,4.5)]; g.tube('demir',[(0,0,2.0),(0,0,1.15)],.014,5); g.lathe('demir',[(0,.42),(.26,.46),(.40,.66),(.40,.88),(.44,.94),(.38,.92),(.36,.70)],18); [g.tube('demir',[(-.4,0,.92),(-.2,0,1.12),(0,0,1.16),(.2,0,1.12),(.4,0,.92)],.013,5)]
g=new('parcaod'); log(g,(-.85,0,.24),(.85,0,.24),.24,seg=10); [log(g,(k,-.3,.02),(k,.3,.02),.09,seg=6) for k in(-.5,.5)]
g=new('cit2'); [log(g,(x,0,-.3),(x,0,1.35),.085,seg=7,tip=.12) for x in(-1.9,0)]; [log(g,(-2.0,.07,z),(2.0,.07+U(-.03,.03),z+U(-.05,.05)),.06,seg=7) for z in(.5,.95)]
g=new('kaide') # heykel kaidesi
for i,(w,h,z) in enumerate(((4.4,.35,.1),(3.7,.35,.45),(3.0,1.5,1.35),(3.4,.3,2.25))):
    if i==2: g.box('kaya',(w,w*.72,h),(0,0,z),bev=.06,seg=2,sub=.7); [g.box('kaya',(.34,w*.72+.16,h),(sx*(w/2-.10),0,z),bev=.05) for sx in(-1,1)]; [g.tube('pirinc',[(-.9+k*.36,-w*.36-.03,z-.32),(-.9+k*.36+U(-.06,.06),-w*.36-.03,z+.0),(-.9+k*.36+U(-.14,.14),-w*.36-.03,z+.34)],.028,5) for k in range(6)]; [g.tube('pirinc',[(-.9+k*.36,-w*.36-.03,z+U(-.1,.2)),(-.72+k*.36,-w*.36-.03,z+U(0,.3))],.024,5) for k in range(5)]
    else: g.box('kaya',(w,w*.76,h),(0,0,z),bev=.06,seg=2,sub=.8)
# ------------ harabe ------------
def oluk(g,r,h,x=0,y=0,z=0,n=12,tf=None): # yivli sütun
    bm=bmesh.new(); m=n*2; rows=max(3,int(h/.7)); R=[[bm.verts.new(((r*(1-.06*j/rows)-(0 if i%2 else r*.075))*math.cos(i*PI/n),(r*(1-.06*j/rows)-(0 if i%2 else r*.075))*math.sin(i*PI/n),h*j/rows)) for i in range(m)] for j in range(rows+1)]
    [bm.faces.new([R[j][i],R[j][(i+1)%m],R[j+1][(i+1)%m],R[j+1][i]]) for j in range(rows) for i in range(m)]; bm.faces.new(R[-1]); bm.faces.new(R[0][::-1]); g.add(bm,'kaya',(tf or Matrix.Identity(4))@T((x,y,z)),smooth=25)
g=new('sutun1'); g.box('kaya',(2.0,2.0,.5),(0,0,.1),bev=.08,sub=.8); g.lathe('kaya',[(0,.35),(.95,.35),(.98,.5),(.85,.62),(.8,.7)],20); oluk(g,.72,6.0,0,0,.65); g.lathe('kaya',[(.66,6.6),(.74,6.7),(.70,6.8),(.98,7.1),(1.0,7.25),(0,7.25)],20); g.box('kaya',(2.1,2.1,.4),(0,0,7.45),bev=.06,sub=.8)
g=new('sutun2'); g.box('kaya',(2.0,2.0,.5),(0,0,.1),bev=.08,sub=.8); g.lathe('kaya',[(0,.35),(.95,.35),(.98,.5),(.85,.62),(.8,.7)],20); oluk(g,.72,2.6,0,0,.65); rock(g,'kaya',(.1,0,3.25),(.62,.6,.42),4,sub=3); oluk(g,.70,2.9,tf=T((1.9,-1.2,.62),(PI/2-.06,0,.5))); [rock(g,'kaya',(U(-2,3),U(-2.5,1.6),.1),(U(.2,.5),U(.2,.45),U(.15,.35)),k,sub=2) for k in range(7)]
g=new('kemerli') # at nalı kemerli duvar 10 m
for s in(-1,1):
    for i in range(7): [g.box('kaya',(.98,1.0,.74),(s*(2.9+j*1.02)+U(-.03,.03),U(-.04,.04),.3+i*.76),(0,0,U(-.02,.02)),bev=.06,seg=1,sub=.7) for j in range(2 if i<6-(s>0)*2 else 1)]
for k in range(13):
    a=PI*1.10-PI*1.20*(k+.5)/13; g.box('kaya',(.70,1.12,.95),(2.55*math.cos(a),0,5.25+2.55*math.sin(a)),(0,-(a-PI/2),0),bev=.05,seg=1,taper=(1.22,1))
for i in range(5): g.box('kaya',(1.3,1.0,.62),(-3.2+i*1.32,0,8.5+(U(-.1,.1))),(0,U(-.02,.02),0),bev=.06,seg=1,sub=.7) if i<4 else None
g.box('kaya',(5.4,.5,.34),(-1.4,-.42,8.1),bev=.04,sub=.8); [rock(g,'kaya',(U(-5,5),U(-2,2),.1),(U(.3,.7),U(.3,.6),U(.2,.5)),k+20,sub=2) for k in range(9)]
g=new('duvar') # yıkık duvar 8 m
for i in range(6):
    n=8-int(i*1.1)-(i>3); [g.box('kaya',(1.0,1.1,.68),(-3.5+j*1.02+(i%2)*.5,U(-.05,.05),.2+i*.70),(0,0,U(-.03,.03)),bev=.07,seg=1,sub=.7) for j in range(n)]
[rock(g,'kaya',(U(-3,4.5),U(-1.8,1.8),.1),(U(.3,.6),U(.25,.5),U(.2,.4)),k+40,sub=2) for k in range(7)]
g=new('basheykel') # kuma gömülü dev taş baş
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
for v in bm.verts:
    x,y,z=v.co; f=max(0,-y); G=lambda px,pz,sx,sz:math.exp(-((x-px)/sx)**2-((z-pz)/sz)**2)*(f>.05)
    d=1+.0; o=-.16*(G(-.33,.12,.17,.09)+G(.33,.12,.17,.09))+.20*(G(-.33,.12,.09,.045)+G(.33,.12,.09,.045))*.6+.10*(G(-.34,.30,.24,.06)+G(.34,.30,.24,.06))+.17*math.exp(-(x/.15)**2)*(1 if -.22<z<.22 else math.exp(-((abs(z)-.22)/.06)**2))*max(0,1-(z+.22)*1.3)*(f>.05)+.09*G(0,-.42,.24,.055)+.09*G(0,-.54,.20,.06)-.10*G(0,-.48,.24,.02)+.10*G(0,-.80,.2,.12)-.07*(G(-.5,-.3,.2,.25)+G(.5,-.3,.2,.25))
    if abs(x)>.80 and abs(z)<.35 and abs(y)<.3: o+=.16
    n=NZ.noise(v.co*3.1)*.035+NZ.noise(v.co*9)*.016; c=v.co.normalized(); v.co=Vector((c.x*2.0,c.y*2.35,c.z*3.0))*(1+n)+Vector((0,-o*2.6,0))
g.add(bm,'kaya',T((0,0,1.6),(.22,.16,0)),smooth=45); g.lathe('kaya',[(1.88,0),(2.12,.12),(2.08,.55),(1.80,.68)],24,tf=T((0,.2,1.6),(.22,.16,0))@T((0,0,1.15)),ring=.4); [rock(g,'kaya',(U(-4,4),U(-3,3.5),0),(U(.4,1),U(.4,.9),U(.3,.7)),k+60,sub=2) for k in range(8)]
g=new('kaburga') # dev iskelet: omurga + kaburga
for i in range(11):
    y=-i*1.75; z=1.1+2.2*math.sin(min(1,(i+1)/7)*PI*.62)-.05*i; R=2.7*math.sin(PI*(i+1.2)/12.5)+.5; g.lathe('kemik',[(0,-.5),(.34,-.46),(.24,-.2),(.24,.2),(.36,.46),(0,.5)],10,(0,y,z),(PI/2+U(-.08,.08),0,0),smooth=60); g.tube('kemik',[(0,y,z+.1),(0,y+.12,z+.7),(0,y+.35,z+1.25+U(-.2,.2))],.15,7,rs=[.20,.13,.02])
    if i>8: continue
    for s in(-1,1):
        if (i==3 and s>0): L=.55
        else: L=1
        P=[(0,y,z)]+[(s*R*math.sin(a),y-.35*t+U(-.05,.05),z+.35-R*(1-math.cos(a))*1.05+(.3 if t<.3 else 0)) for t in np.linspace(.15,L,7) for a in(t*2.45,)]; g.tube('kemik',P,.16,8,rs=[.17,.20,.19,.17,.15,.13,.10,.04])
g=new('buzdiken'); crystal(g,'buz',(0,0,-.4),(.1,.05,1),4.2,.60); [crystal(g,'buz',(.6*math.cos(a),.6*math.sin(a),-.3),(math.cos(a)*U(.3,.9),math.sin(a)*U(.3,.9),1.1),U(1.3,3.0),U(.22,.42)) for a in np.linspace(0,2*PI,7,endpoint=False)]; [crystal(g,'buz',(1.3*math.cos(a),1.3*math.sin(a),-.2),(math.cos(a),math.sin(a),.7),U(.7,1.5),U(.12,.24)) for a in np.linspace(.2,2*PI+.2,9,endpoint=False)]
g=new('bazalt'); [g.lathe('kaya',[(0,-1),(r,-1),(r*.97,h*.5),(r*.95,h-.12),(r*.80,h),(0,h)],6,(x,y,0),(U(-.05,.05),U(-.05,.05),U(0,1)),smooth=20,ring=1.6) for x,y,r,h in [(U(-1.6,1.6),U(-1.4,1.4),U(.45,.75),U(1.2,5.4)) for _ in range(11)]]
# ------------ Yada Taşı ------------
g=new('yada'); bm=bmesh.new(); n=7; Z=[(-.6,.95),(.0,1.0),(.9,.92),(1.9,.72),(2.8,.46),(3.25,.20)]; R=[]
for z,k in Z: R.append([bm.verts.new((k*.86*math.cos(i*2*PI/n+z*.12)*U(.86,1.14),k*.70*math.sin(i*2*PI/n+z*.12)*U(.86,1.14),z+(U(-.12,.12) if z>0 else 0))) for i in range(n)])
[bm.faces.new([R[j][i],R[j][(i+1)%n],R[j+1][(i+1)%n],R[j+1][i]]) for j in range(len(R)-1) for i in range(n)]; t=bm.verts.new((.06,.02,3.55)); [bm.faces.new([R[-1][i],R[-1][(i+1)%n],t]) for i in range(n)]; bm.normal_update(); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.045,segments=1,affect='EDGES'); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.35],cuts=2,use_grid_fill=True)
for v in bm.verts: v.co+=v.normal*(NZ.noise(v.co*2.7)*.05)
g.add(bm,'yada',smooth=18,tone=.5)
for k in range(9): a=k*2*PI/9+U(-.2,.2); d=U(1.0,1.45); rock(g,'yada',(d*math.cos(a),d*math.sin(a),.02),(U(.18,.42),U(.16,.36),U(.18,.45)),k+3,sub=1,smooth=12,tone=.2)
g=new('yadaparca'); rock(g,'yada',(0,0,0),(.13,.10,.16),3,sub=1,smooth=10,tone=.5)
O=[g.join() for g in A]; T_={o.name:tris([o]) for o in O}; print('üçgen',sum(T_.values()),T_); x=0
for o in O: o.location.x=x; x+=40
finish(O,samples=32,dist=1.6)
cols=dict(kaya=((.42,.40,.36),0,.85),kece=((.72,.66,.55),0,.95),siva=((.62,.52,.38),0,.95),ahsap=((.30,.19,.11),0,.8),kiremit=((.30,.13,.07),0,.85),ip=((.5,.38,.22),0,.9),pirinc=((.8,.55,.22),1,.3),kor=((1,.35,.05),0,.4,8),deri=((.25,.14,.08),0,.7),demir=((.13,.13,.14),.8,.45),su=((.1,.2,.3),0,.05),tug=((.45,.03,.03),0,.8),buz=((.5,.8,1),0,.1),isikli=((1,.7,.3),0,.5,1.5),kumasr=((.5,.05,.04),0,.9),kumasm=((.06,.15,.35),0,.9),cuval=((.45,.35,.2),0,.95),saman=((.65,.50,.20),0,.95),kemik=((.75,.68,.52),0,.6),yada=((.12,.13,.16),0,.4),kurk=((.4,.3,.2),0,.9),yaprakm=((.3,.4,.08),0,.7))
ix={o.name:o.location.x for o in O}
if '-on' in sys.argv:
    V_=(('ev1',13,2.6),('ev2',15,3.6),('tezgah1',7,1.3),('tezgah2',7,1.3),('kule',17,4.6),('obakapi',22,4.5),('kazik',9,1.6),('kuyu',7,1.2),('kopru',34,2.5),('yuk',5,.6),('araba',7,1),('cadir',8,1.2),('barikat',6,.8),('kazan',5,1),('sutun1',13,3.6),('sutun2',11,1.4),('kemerli',18,4.2),('duvar',13,2),('basheykel',14,2.4),('kaburga',26,2.4),('buzdiken',10,1.6),('bazalt',12,2.4),('yada',8,1.6),('mesale',5,1.1))
    for i,(n,d,z) in enumerate(V_): preview(f'/home/claude/oyun/test/koy_{n}.jpg',(ix[n]+d*.55,-d*.9+(-8 if n=='kaburga' else 0),z+d*.22),(ix[n],(-8 if n=='kaburga' else 0),z),cols=cols,samples=8,fov=42,res=(400,320))
for o in O: o.location.x=0
export('/tmp/koy.glb',O)
