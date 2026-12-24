import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
reset(5); random.seed(5); A=[]; X=(0,PI/2,0)
src=open('blender/dusman.py').read(); exec(src[src.index('def crystal'):src.index("if who=='ayaz'")])
def new(n): g=Grp(n); A.append(g); return g
# ---- çamlar: kart dallar ----
def cam_(name,H,L0,lay,per,seed,z0=.9):
    g=new(name); r=random.Random(seed); g.tube('kabuk',[(0,0,-.3),(.02,0,H*.3),(-.02,.02,H*.65),(0,0,H*.97)],.1,7,rs=[.17*H/8,.13*H/8,.08*H/8,.015],uvk=1); bm=bmesh.new(); uv=bm.loops.layers.uv.verify()
    for i in range(lay):
        t=i/(lay-1); z=z0+(H-z0-.1)*t; L=L0*(1-t)**.85+.28; n=max(4,round(per*(1-t*.45))); a0=r.random()*6
        for k in range(n):
            a=a0+k*2*PI/n+r.uniform(-.2,.2); l=L*r.uniform(.82,1.15); w=l*.37+.17; dr=.30-.55*t+r.uniform(-.08,.08); ca,sa=math.cos(a),math.sin(a); hv=.5 if r.random()<.55 else 0; P=[]
            for q in(0,.5,1):
                x=l*q; zz=z-dr*l*q-.16*l*q*q+(.05*l if q==.5 else 0); P.append([(ca*x-sa*s*w,sa*x+ca*s*w,zz-(.10*w if s>0 else 0)) for s in(-1,1)])
            V_=[[bm.verts.new(p) for p in row] for row in P]
            for j in range(2):
                for s in range(1):
                    f=bm.faces.new([V_[j][s],V_[j][s+1],V_[j+1][s+1],V_[j+1][s]])
                    for lp,(u,v) in zip(f.loops,[(0,j/2),(1,j/2),(1,j/2+.5),(0,j/2+.5)]): lp[uv].uv=(hv+u*.5,v)
    g.add(bm,'dal',keepuv=True,smooth=180)
cam_('cam1',8.6,2.5,13,9,1); cam_('cam2',6.2,1.9,11,8,2); cam_('cam3',11.5,2.9,15,9,3,1.6)
# ---- kayalar ----
for i,(sc,am) in enumerate((((1.5,1.2,1.0),.34),((1,1.3,.7),.4),((2.4,1.8,1.9),.36),((1.1,.9,2.0),.36))): rock(new(f'kaya{i+1}'),'kaya',(0,0,sc[2]*.35),sc,i*3+1,sub=4,amp=am,fr=1.1,smooth=32)
# ---- otağ ----
g=new('otag'); g.lathe('keceli',[(3.0,0),(3.06,.5),(3.06,1.5),(3.0,2.0)],48,ring=.5); 
g.lathe('kece',[(3.18,1.9),(3.12,2.02),(2.2,2.75),(1.1,3.35),(.55,3.55)],48,ring=.4); g.lathe('ahsap',[(.6,3.5),(.68,3.56),(.68,3.66),(.55,3.7),(.5,3.6)],24); [g.tube('ip',[(0,0,3.62),(1.6*math.cos(a),1.6*math.sin(a),3.12),(3.16*math.cos(a),3.16*math.sin(a),1.96),(3.10*math.cos(a+.1),3.10*math.sin(a+.1),.2)],.022,5) for a in np.linspace(0,2*PI,12,endpoint=False)]
[g.tube('ip',[(3.08*math.cos(a),3.08*math.sin(a),z) for a in np.linspace(0,2*PI,40,endpoint=False)],.02,5,closed=True) for z in(.35,1.72)]
g.box('ahsap',(1.25,.16,.14),(0,-3.08,1.92),bev=.02); [g.box('ahsap',(.14,.18,1.9),(s*.6,-3.08,.95),bev=.02) for s in(-1,1)]; g.box('ahsap',(1.08,.06,1.8),(0,-3.03,.92),bev=.01); [g.box('pirinc',(1.0,.02,.05),(0,-3.08,z),bev=.005) for z in(.45,1.4)]; g.torus('pirinc',.07,.012,(.28,-3.09,.95),(PI/2,0,0),seg=16,sd=6)
# ---- demirci ocağı ----
g=new('ocak'); 
for x in(-2.2,2.2):
    for y in(-1.6,1.6): g.tube('ahsap',[(x,y,0),(x,y,1.4),(x*.99,y*.99,2.75)],.12,10); g.tube('ahsap',[(x,y,2.1),(x*.72,y,2.68)],.06,8)
for y in(-1.6,1.6): g.box('ahsap',(4.9,.16,.18),(0,y,2.78),bev=.02)
for s in(-1,1):
    for i in range(9): g.box('ahsap',(5.3,.30,.045),(random.uniform(-.06,.06),s*(.14+i*.235),3.62-i*.112),(s*-.445,0,random.uniform(-.01,.01)),bev=.01,seg=1)
g.box('ahsap',(5.4,.16,.12),(0,0,3.70),bev=.02)
for k in range(46):
    a,b_=k%8,k//8; g.box('kaya',(.42*random.uniform(.85,1.05),.40,.21),(-1.9+(a+.5*(b_%2))*.42+.35 if b_<5 else 9,.95,.11+b_*.215),(0,random.uniform(-.03,.03),random.uniform(-.05,.05)),bev=.04,seg=2) if b_<5 and a<7 else None
g.box('kaya',(2.9,1.05,.9),(-.45,.95,.42),bev=.08,seg=2); g.box('kaya',(1.7,.9,.9),(-.45,1.05,1.75),bev=.08,taper=(.6,.8)); g.box('kaya',(.8,.65,1.8),(-.45,1.1,2.9),bev=.06); g.box('kor',(1.5,.66,.10),(-.45,.86,.90),bev=.03,seg=2); [rock(g,'kor',(-.45+random.uniform(-.62,.62),.80+random.uniform(-.22,.22),.96),(.09,.08,.06),k,sub=1) for k in range(16)]
g.lathe('deri',[(.10,-.6),(.42,-.48),(.36,-.35),(.45,-.22),(.38,-.08),(.45,.06),(.36,.2),(.30,.3)],20,(1.45,1.0,1.0),X,smooth=60); g.box('ahsap',(.08,.95,.95),(1.72,1.0,1.0),bev=.03); g.tube('demir',[(1.0,1.0,1.0),(.6,.98,.95)],.05,10)
g.cyl('ahsap',.36,.62,(.55,-.55,.31),seg=20,bev=.02); g.torus('demir',.365,.02,(.55,-.55,.5),seg=24,sd=6); g.box('demir',(.26,.20,.12),(.55,-.55,.68),bev=.02,taper=(.7,.8)); g.box('demir',(.17,.15,.10),(.55,-.55,.78),bev=.015); g.box('celik',(.52,.20,.13),(.57,-.55,.885),bev=.018,seg=3); g.lathe('celik',[(.0,.36),(.022,.33),(.075,.02),(.08,0)],16,(.33,-.55,.895),(0,-PI/2,0)); 
g.cyl('ahsap',.34,.72,(2.0,-.9,.36),seg=22,r2=.36); [g.torus('demir',.355,.014,(2.0,-.9,z),seg=24,sd=5) for z in(.14,.58)]; g.lathe('su',[(0,.66),(.33,.66)],22,(2.0,-.9,0))
g.box('ahsap',(1.7,.08,.1),(-1.9,-.2,1.5),(0,0,PI/2),bev=.01); [g.tube('demir',[(-1.86,y,1.5),(-1.80,y,1.2),(-1.80,y+random.uniform(-.04,.04),.75)],.016,6) for y in(-.8,-.5,-.2,.1,.35)]
# ---- ateş, tuğ, balbal, buz taşı ----
g=new('ates'); [rock(g,'kaya',(.72*math.cos(a),.72*math.sin(a),.06),(.17,.15,.14),k,sub=2) for k,a in enumerate(np.linspace(0,2*PI,12,endpoint=False))]; [g.tube('yanik',[(.55*math.cos(a),.55*math.sin(a),.05),(.02*math.cos(a),.02*math.sin(a),.52)],.07,8) for a in np.linspace(.2,2*PI+.2,7,endpoint=False)]; g.lathe('kor',[(0,.09),(.3,.07),(.5,.02)],16)
g=new('tug'); g.tube('ahsap',[(0,0,-.2),(0,0,2),(0,0,4.1)],.045,8); g.lathe('pirinc',[(.05,4.05),(.09,4.12),(.05,4.2),(.03,4.35),(0,4.62)],12); g.torus('pirinc',.15,.02,(0,0,4.0),seg=20,sd=6)
for z,rr in((3.95,.15),(3.35,.10)): tufts(g,'tug',[((rr*math.cos(a),rr*math.sin(a),z),(math.cos(a),math.sin(a),0)) for a in np.linspace(0,2*PI,16,endpoint=False)],.95 if z>3.5 else .6,.024,down=2.4,n=3,jit=.18,curl=.1)
for bi in(1,2):
    g=new(f'balbal{bi}'); bm=bmesh.new(); nx,nz=22,46; hh=2.0 if bi==1 else 1.65; F=[[None]*(nz+1) for _ in range(nx+1)]
    def prof(z): return .30*(1-.10*math.exp(-((z-.66)/.05)**2)*2.1)*(1 if z<.62 else .80 if z<.94 else .80*max(.05,1-((z-.94)/.06)**2)**.5)
    bmesh.ops.create_grid(bm,x_segments=nx,y_segments=nz,size=.5)
    for v in bm.verts:
        u,z=v.co.x*2,v.co.y+.5; w=prof(z); x=u*w; y=-.19*(1-abs(u)**3)**.5 if abs(u)<1 else 0; 
        if z>.66: q=(z-.66)/.3; y-=.045*math.exp(-(u/.16)**2)*S01(.25,.35,q)*S01(.75,.55,q) if False else .045*math.exp(-(u/.16)**2)*(1 if .3<q<.66 else 0); y+=.028*math.exp(-((abs(u)-.42)/.16)**2-((q-.62)/.05)**2); y-=.020*math.exp(-((abs(u)-.3)/.3)**2-((q-.72)/.035)**2); y+=.018*math.exp(-(u/.30)**2-((q-.20)/.03)**2); y-=.03*math.exp(-((abs(u)-.32)/.22)**2-((q-.27-abs(u)*.12)/.035)**2)
        else: y-=.045*math.exp(-((z-.40-.10*abs(u))/.035)**2)*(abs(u)<.95); y-=.05*math.exp(-(u/.17)**2-((z-.44)/.06)**2); y-=.02*math.exp(-((z-.27)/.02)**2)
        y+=.018*NZ.noise(Vector((x*6,z*9,bi*3)))+.010*NZ.noise(Vector((x*17,z*22,bi))); v.co=Vector((x,y,z*hh-.15))
    d=bmesh.ops.duplicate(bm,geom=bm.faces[:]+bm.verts[:]+bm.edges[:]); 
    for v in [q for q in d['geom'] if isinstance(q,bmesh.types.BMVert)]: v.co.y=-v.co.y*.75
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.012); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,'kaya',T((0,0,0),(random.uniform(-.06,.06),random.uniform(-.08,.08),0)),smooth=50)
g=new('buztasi'); crystal(g,'buz',(0,0,-.4),(.05,.02,1),5.4,.78); [crystal(g,'buz',(.55*math.cos(a),.55*math.sin(a),-.3),(math.cos(a)*random.uniform(.3,.8),math.sin(a)*random.uniform(.3,.8),1.2),random.uniform(1.8,3.8),random.uniform(.26,.46)) for a in np.linspace(0,2*PI,9,endpoint=False)]; [crystal(g,'buz',(1.25*math.cos(a),1.25*math.sin(a),-.2),(math.cos(a),math.sin(a),.8),random.uniform(.8,1.7),random.uniform(.14,.26)) for a in np.linspace(.2,2*PI+.2,13,endpoint=False)]
g=new('parca'); crystal(g,'buz',(0,0,-.12),(0,0,1),.3,.09)
# ---- yıkık kemer ----
g=new('kemer')
for s in(-1,1):
    for i in range(8 if s<0 else 6): g.box('kaya',(1.15*random.uniform(.92,1.05),1.2*random.uniform(.92,1.05),.62),(s*3.1+random.uniform(-.05,.05),random.uniform(-.05,.05),.28+i*.62),(0,0,random.uniform(-.06,.06)),bev=.07,seg=2,sub=.5)
for k in range(11):
    a=PI-PI*(k+.5)/11
    if k in(8,9): continue
    g.box('kaya',(.72,1.12,1.02),(3.1*math.cos(a),0,4.95+2.6*math.sin(a)),(0,-(a-PI/2),0),bev=.07,seg=2,taper=(1.18,1)) if k<8 else None
[rock(g,'kaya',(3.1+random.uniform(-1.2,1.6),random.uniform(-1.4,1.4),.1),(.5,.42,.36),k,sub=2) for k in range(5)]
# ---- dağ kapısı ----
g=new('kapi')
for s in(-1,1):
    g.box('demir',(3.9,.7,11.6),(s*2.0,0,5.6),bev=.08,seg=2,sub=1.4); [g.box('celik',(3.7,.24,.55),(s*2.0,-.42,z),bev=.05,seg=2,sub=1) for z in(1.3,4.1,7.2,10.3)]; [g.ball('celik',.13,(s*2.0+x,-.56,z),u=10,v=6) for z in(1.3,4.1,7.2,10.3) for x in np.linspace(-1.5,1.5,6)]; g.torus('demir',.62,.10,(s*.85,-.62,5.5),(PI/2,0,0),seg=28,sd=8); g.lathe('celik',[(0,.18),(.16,.15),(.2,0)],16,(s*.85,-.5,6.12),(PI/2,0,0))
for s in(-1,1): [g.box('kaya',(1.7*random.uniform(.94,1.05),1.9,1.55),(s*4.9,.1,.7+i*1.52),(0,0,random.uniform(-.03,.03)),bev=.12,seg=2,sub=.6) for i in range(8)]
g.box('kaya',(12.4,2.0,1.7),(0,.1,12.7),bev=.14,seg=2,sub=.7); [rock(g,'kaya',(x,0.2,13.6),(1.1,1.0,.8),k+4,sub=3) for k,x in enumerate((-5,-2.6,0,2.4,4.9))]
# ---- çit, sandık, fıçı, silahlık ----
g=new('cit'); [g.lathe('ahsap',[(.13*random.uniform(.9,1.1),-.2),(.13,1.0),(.115,1.9+random.uniform(-.12,.12)),(0,2.3+random.uniform(-.1,.1))],9,(i*.27-1.75,random.uniform(-.03,.03),0),(random.uniform(-.03,.03),random.uniform(-.03,.03),i)) for i in range(14)]; [g.tube('ahsap',[(-1.85,.13,z),(0,.14,z+.02),(1.85,.13,z)],.05,7) for z in(.6,1.5)]
g=new('esya'); g.box('ahsap',(.9,.6,.55),(0,0,.28),bev=.02); [g.box('demir',(.05,.63,.58),(x,0,.28),bev=.008) for x in(-.3,.3)]; g.cyl('ahsap',.30,.8,(.95,.1,.4),seg=18); [g.torus('demir',.305,.014,(.95,.1,z),seg=20,sd=5) for z in(.15,.65)]; g.box('ahsap',(.6,.5,.4),(.1,.05,.76),(0,0,.4),bev=.02); [g.tube('ahsap',[(-1.0,-.3+i*.12,.06+(i%3)*.11),(-.0-1.9,-.3+i*.12,.06+(i%3)*.11)],.06,7) for i in range(6)]
O=[g.join() for g in A]; print('üçgen',{o.name:tris([o]) for o in O}); x=0
for o in O: o.location.x=x; x+=16
finish(O,samples=40,dist=1.2)
cols=dict(kabuk=((.2,.13,.09),0,.9),dal=((.12,.25,.17),0,.8),kaya=((.33,.34,.37),0,.85),kece=((.72,.66,.55),0,.95),keceli=((.6,.2,.16),0,.95),ahsap=((.33,.22,.14),0,.8),ip=((.4,.3,.2),0,.9),pirinc=((.8,.55,.22),1,.3),kor=((1,.35,.05),0,.4,12),deri=((.2,.1,.06),0,.7),demir=((.13,.13,.14),.8,.45),celik=((.5,.52,.55),1,.35),su=((.1,.2,.3),0,.05),yanik=((.05,.04,.04),0,.9),tug=((.4,.03,.03),0,.8),buz=((.5,.8,1),0,.1))
ix={o.name:o.location.x for o in O}
for nm,vs in(('dn1',(('otag',9,2),('ocak',9,1.6),('kapi',22,6.5))),('dn2',(('balbal1',4,1),('kemer',14,3.4),('buztasi',11,2)))):
    for i,(n,d,z) in enumerate(vs): preview(f'/home/claude/oyun/test/{nm}{i}.jpg',(ix[n]+d*.42,-d,z+d*.18),(ix[n],0,z),cols=cols,samples=10,fov=44,res=(640,520))
for o in O: o.location.x=0
export('/tmp/dunya.glb',O)
