import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
reset(9); W=[]; LS=np.linspace
def N(n): g=Grp(n); W.append(g); return g
def agiz(g,m,L,w,th,cur=lambda t:0,wid=lambda t:1,z0=.075,n=22,tone=.5,ser=0): # bıçak: elmas kesit; y kesici yön
    bm=bmesh.new(); rows=[]
    for i in range(n+1):
        t=i/n; c=cur(t); ww=w*wid(t); s=ser*(1 if i%2 else 0); z=z0+L*t; rows.append([bm.verts.new(p) for p in((0,c-ww-s,z),(th,c-ww*.30,z),(th*.55,c,z),(th,c+ww*.42,z),(0,c+ww,z),(-th,c+ww*.42,z),(-th*.55,c,z),(-th,c-ww*.30,z))])
    for a,b in zip(rows,rows[1:]): [bm.faces.new([a[i],a[(i+1)%8],b[(i+1)%8],b[i]]) for i in range(8)]
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,m,smooth=18,tone=tone)
def kabza(g,L=.15,r=.0165,m='deri',cap='pirinc',ring=6): g.tube(m,[(0,0,z) for z in LS(-L*.62,.055,4)],r,10); [g.torus(m,r*1.05,.0035,(0,0,-L*.55+i*(L*.55+.05)/ring),seg=10,sd=4) for i in range(ring)]; g.lathe(cap,[(0,-L*.62-.045),(.017,-L*.62-.038),(.024,-L*.62-.018),(.016,-L*.62)],10)
def siper(g,m,w,cur=.0,th=.017): g.tube(m,[(0,y,.062-cur*(abs(y)/w)**2) for y in LS(-w,w,9)],th,7,rs=[th*.55,th*.9,th*.85,th*.95,th*1.2,th*.95,th*.85,th*.9,th*.55])
tp=lambda t,a=.82:1 if t<a else max(.02,1-((t-a)/(1-a))**1.6)
g=N('kilic1'); agiz(g,'bicak',.70,.026,.0065,wid=lambda t:(1-.18*t)*tp(t,.86)); kabza(g); siper(g,'demir',.085)
g=N('kilic2'); agiz(g,'bicak',.76,.027,.0068,cur=lambda t:-.075*t*t,wid=lambda t:(1-.10*t)*tp(t)); kabza(g,cap='kemik'); siper(g,'kemik',.080,.03,.019); [g.tube('kemik',[(s*.012,-.02,.07),(s*.013,-.030,.12),(s*.006,-.036,.165)],.008,5,rs=[.009,.006,.001]) for s in(-1,1)]
g=N('kilic3'); agiz(g,'bicak',.80,.030,.0072,cur=lambda t:.040*math.sin(t*PI*1.15)-.055*t*t,wid=lambda t:(.80+.45*math.sin(min(t*1.2,1)*PI*.9)**2)*tp(t,.80)); kabza(g,cap='pirinc'); siper(g,'pirinc',.060,-.02,.016); g.lathe('pirinc',[(.018,.05),(.022,.062),(.021,.10),(.012,.112)],10)
g=N('kilic4'); agiz(g,'bicak',.78,.046,.0085,cur=lambda t:-.02*t*t,wid=lambda t:(.62+.62*t**1.3)*(1 if t<.88 else max(.04,1-((t-.88)/.12)**1.4))); kabza(g,.17,.018,'deri','demir'); siper(g,'demir',.105,-.035,.020); [g.lathe('demir',[(0,.008),(.012,.006),(.014,-.006)],8,(0,.012,z),(0,PI/2,0)) for z in(.22,.36,.50)]
g=N('kilic5'); agiz(g,'bicak',.88,.030,.0072,cur=lambda t:.03*t-.23*t**2.2,wid=lambda t:(.85+.45*max(0,math.sin((t-.25)*PI*1.1)))*tp(t,.84),n=28); kabza(g,cap='altin'); siper(g,'altin',.095,.035,.018); g.ball('yakut',.015,(0,0,.062),sc=(1.35,1,1),u=8,v=6); g.tube('altin',[(0,.082,.03),(0,.085,-.03),(0,.045,-.10),(0,.008,-.125)],.0065,6)
g=N('kilic6')
bm=bmesh.new(); rng=random.Random(4); n=13; rows=[]
for i in range(n+1):
    t=i/n; w=(.036+.014*rng.random()*(i%2))*(1-.35*t)*tp(t,.84); z=.075+.86*t; th=.0125*(1-.5*t); rows.append([bm.verts.new(p) for p in((0,-w-.012*(i%2),z),(th,-.004,z),(0,w+.010*((i+1)%2),z),(-th,.004,z))])
for a,b in zip(rows,rows[1:]): [bm.faces.new([a[i],a[(i+1)%4],b[(i+1)%4],b[i]]) for i in range(4)]
bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,'buz',smooth=4,tone=.6); agiz(g,'buzisik',.70,.006,.0135,z0=.09,n=8,wid=lambda t:1-.7*t); kabza(g,.17,.017,'deri','gumus'); siper(g,'gumus',.10,-.05,.018); [g.lathe('buz',[(0,-.02),(.012,.0),(.009,.045),(0,.075)],6,(0,s*.10,.10),(s*-.35,0,0),smooth=5) for s in(-1,1)]
g=N('kilic7'); agiz(g,'bicak',.98,.031,.0078,cur=lambda t:-.055*t*t,wid=lambda t:(1.02-.22*t)*tp(t,.88),n=26,tone=.9); kabza(g,.20,.0165,'kumas2','gumus',8); siper(g,'gumus',.115,.045,.018); g.lathe('gumus',[(.020,.055),(.030,.07),(.026,.095),(.010,.13)],8); g.ball('buzisik',.012,(0,0,.075),sc=(2.2,1,1),u=8,v=6); [g.box('buzisik',(.017,.006,.020),(0,-.012-.055*t*t,.075+.98*t),(.5*(-1)**i,0,0),bev=.001,seg=1) for i,t in enumerate(LS(.12,.72,9))]
g=N('kilic8'); agiz(g,'kemik',1.02,.040,.013,cur=lambda t:-.09*t*t,wid=lambda t:(1.1-.35*t)*tp(t,.84),n=24,ser=.018); agiz(g,'kor',.86,.007,.0145,cur=lambda t:-.09*(t*.86)**2,z0=.10,n=12,wid=lambda t:1-.6*t); kabza(g,.21,.019,'deri','kemik',8); [g.tube('kemik',[(0,s*.02,.06),(0,s*.075,.075),(0,s*.115,.14),(0,s*.118,.20)],.02,7,rs=[.022,.020,.013,.002]) for s in(-1,1)]; g.ball('kor',.020,(0,0,.068),sc=(1.3,1,1),u=8,v=6); [g.tube('kemik',[(0,.03,z),(0,.075,z+.035)],.01,5,rs=[.011,.001]) for z in(.24,.38,.52,.66)]
def sapB(g,m='ahsap',L0=-.42,L1=.60,r=.018): g.tube(m,[(0,0,z) for z in LS(L0,L1,6)],r,10); [g.torus('deri',r*1.08,.0045,(0,0,L0+.12+i*.030),seg=10,sd=4) for i in range(10)]; g.lathe('demir',[(0,L0-.05),(.020,L0-.04),(.026,L0-.015),(.019,L0+.01)],10)
def kayaB(g,m,loc,sc,seed,sub=2,amp=.25):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts: o=v.co*1.3+Vector((seed*7.1,seed*3.3,0)); v.co*=1+amp*(NZ.noise(o)+.5*NZ.noise(o*2.3))
    g.add(bm,m,T(loc,(0,0,0),sc),smooth=30)
g=N('balyoz1'); sapB(g); kayaB(g,'tas',(0,0,.61),(.082,.155,.095),2); [g.torus('ip',.086,.009,(0,y,.61),(PI/2,0,0),seg=14,sd=5) for y in(-.045,.045)]; [g.tube('ip',[(.05,-.05,.70),(0,0,.715),(-.05,.05,.70)],.008,5),g.tube('ip',[(-.05,-.05,.70),(0,0,.717),(.05,.05,.70)],.008,5)]
g=N('balyoz2'); sapB(g); g.box('demir',(.125,.34,.145),(0,0,.63),bev=.020,seg=2); [g.box('celik',(.142,.050,.162),(0,y,.63),bev=.014,seg=2) for y in(-.150,.150)]; g.lathe('demir',[(.030,.50),(.036,.515),(.030,.56)],10); g.lathe('demir',[(.034,.70),(.028,.725),(0,.745)],10)
g=N('balyoz3'); sapB(g,L1=.62); g.box('demir',(.155,.40,.17),(0,0,.64),bev=.024,seg=2); [g.box('pirinc',(.166,.040,.182),(0,y,.64),bev=.008,seg=1) for y in(-.09,.09)]; [g.tube('boynuz',[(0,s*.18,.68),(0,s*.29,.70),(0,s*.36,.79),(0,s*.345,.90)],.04,8,rs=[.045,.038,.025,.003]) for s in(-1,1)]; g.lathe('pirinc',[(0,.030),(.036,.026),(.050,.0)],10,(.078,0,.64),(0,PI/2,0)); g.lathe('pirinc',[(0,.030),(.036,.026),(.050,.0)],10,(-.078,0,.64),(0,-PI/2,0))
def kris(g,m,p,d,L,r,n=6):
    d=Vector(d).normalized(); Q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); bm=bmesh.new(); rows=[[bm.verts.new((r*f*math.cos(2*PI*i/n),r*f*math.sin(2*PI*i/n),L*t)) for i in range(n)] for t,f in((-.05,.65),(.2,1),(.76,.72))]; t=bm.verts.new((r*.12,0,L)); [bm.faces.new([A[i],A[(i+1)%n],B[(i+1)%n],B[i]]) for A,B in zip(rows,rows[1:]) for i in range(n)]; [bm.faces.new([rows[-1][i],rows[-1][(i+1)%n],t]) for i in range(n)]; bm.faces.new(rows[0][::-1]); g.add(bm,m,Matrix.Translation(Vector(p))@Q,smooth=6,tone=random.random())
g=N('balyoz4'); sapB(g,'demir',L1=.62); g.box('ayazcelik',(.11,.24,.13),(0,0,.64),bev=.018,seg=2); [kris(g,'buz',(random.uniform(-.03,.03),s*.10,.64+random.uniform(-.04,.04)),(random.uniform(-.35,.35),s,random.uniform(-.4,.4)),random.uniform(.16,.27),random.uniform(.034,.052)) for s in(-1,1) for _ in range(5)]; kris(g,'buz',(0,0,.69),(0,0,1),.22,.034); [g.box('buzisik',(.116,.012,.10),(0,y,.64),bev=.002,seg=1) for y in(-.05,.05)]
g=N('balyoz5'); sapB(g,'demir',L1=.62); g.box('korcelik',(.17,.42,.19),(0,0,.65),bev=.030,seg=2); [g.box('korcelik',(.19,.07,.21),(0,y,.65),bev=.02,seg=2) for y in(-.18,.18)]; [kris(g,'boynuz',(0,s*.20,.65+dz),(0,s,dz*3),.13,.026) for s in(-1,1) for dz in(-.06,0,.06)]
for s_ in(-1,1):
    for pts in(((-.13,.58),(-.07,.625),(-.02,.60),(.03,.66),(.08,.635),(.13,.70)),((-.07,.625),(-.05,.69),(-.10,.72)),((.03,.66),(.01,.72),(.06,.735)),((.08,.635),(.10,.59))): g.tube('kor',[(s_*.0865,y,z) for y,z in pts],.0060,5)
g=N('balta'); sapB(g,L0=-.34,L1=.46,r=.016); bm=bmesh.new(); pr=[(-.03,.36),(-.03,.46),(-.13,.53),(-.19,.50),(-.215,.40),(-.19,.29),(-.12,.27)]; a=[bm.verts.new((.014 if i<2 else .003,y,z)) for i,(y,z) in enumerate(pr)]; b=[bm.verts.new((-.014 if i<2 else -.003,y,z)) for i,(y,z) in enumerate(pr)]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new([a[i],b[i],b[(i+1)%7],a[(i+1)%7]]) for i in range(7)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,'bicak',smooth=20); g.box('demir',(.045,.09,.10),(0,.0,.41),bev=.012,seg=1); g.box('demir',(.03,.06,.05),(0,.06,.41),bev=.012,seg=1)
g=N('balta2'); sapB(g,L0=-.50,L1=.62,r=.021)
for sg in(-1,1): bm=bmesh.new(); pr=[(-.03,.48),(-.03,.62),(-.16,.75),(-.25,.70),(-.285,.55),(-.25,.40),(-.16,.36)]; a=[bm.verts.new((.020 if i<2 else .003,sg*y,z)) for i,(y,z) in enumerate(pr)]; b=[bm.verts.new((-.020 if i<2 else -.003,sg*y,z)) for i,(y,z) in enumerate(pr)]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new([a[i],b[i],b[(i+1)%7],a[(i+1)%7]]) for i in range(7)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,'bicak',smooth=20)
g.box('demir',(.06,.10,.17),(0,0,.55),bev=.016,seg=1); g.lathe('demir',[(.022,.62),(.018,.68),(0,.80)],8)
g=N('topuz'); sapB(g,L0=-.30,L1=.40,r=.016); g.ball('demir',.075,(0,0,.46),u=12,v=8); [g.lathe('demir',[(.018,.0),(.012,.03),(0,.055)],5,tf=Matrix.Translation(Vector((0,0,.46)))@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Translation((0,0,.068))) for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(.7,.7,.4),(-.7,.7,.4),(.7,-.7,.4),(-.7,-.7,.4))]
g=N('asa'); g.tube('ahsap',[(0,0,-.95),(.012,.01,-.4),(-.01,0,.1),(.008,0,.55),(0,.02,.78)],.018,9,rs=[.014,.018,.019,.018,.016]); g.tube('ahsap',[(0,.02,.76),(.0,.09,.86),(0,.075,.98),(0,-.01,1.03),(0,-.08,.98)],.014,7,rs=[.016,.015,.012,.009,.003]); g.ball('buzisik',.030,(0,.0,.93),u=10,v=8); [g.tube('ip',[(0,s*.02,.74),(s*.02,s*.05,.62),(s*.015,s*.045,.52)],.004,4) for s in(-1,1)]; [g.ball('kemik',.012,(s*.015,s*.045,.50),sc=(1,1,1.8),u=6,v=5) for s in(-1,1)]
g=N('mizrak'); g.tube('ahsap',[(0,0,-.95),(0,0,1.0)],.015,8); agiz(g,'bicak',.27,.034,.009,z0=1.0,n=8,wid=lambda t:(.55+1.1*math.sin(min(t*1.9,1)*PI*.5))*(1 if t<.35 else max(.03,1-((t-.35)/.65)**1.2))); g.lathe('demir',[(.016,.93),(.022,.95),(.018,1.02)],8); tufts(g,'tug',[((.012*math.cos(a),.012*math.sin(a),.96),(math.cos(a),math.sin(a),-.6)) for a in [i*PI/4 for i in range(8)]],.10,.007,down=.8,n=2)
obs=[g.join() for g in W]; print('üçgen',{o.name:tris([o]) for o in obs}); 
for i,o in enumerate(obs): o.location=(i*.5,0,0)
bpy.context.view_layer.update(); finish(obs,samples=24,dist=.2)
cols=dict(bicak=((.62,.64,.68),1,.22),demir=((.16,.16,.18),.9,.45),celik=((.55,.57,.6),1,.35),deri=((.20,.10,.055),0,.6),pirinc=((.80,.55,.22),1,.3),altin=((.95,.70,.25),1,.2),yakut=((.7,.02,.03),0,.1,1),kemik=((.8,.74,.6),0,.5),buz=((.45,.80,.95),0,.15),buzisik=((.2,.8,1),0,.3,8),gumus=((.8,.85,.9),1,.25),kor=((1,.35,.05),0,.4,12),boynuz=((.22,.14,.09),0,.5),ahsap=((.25,.13,.06),0,.6),tas=((.4,.4,.42),0,.9),ip=((.6,.5,.35),0,.9),ayazcelik=((.30,.48,.62),1,.28),korcelik=((.10,.09,.10),1,.4),kumas2=((.1,.2,.5),0,.9),tug=((.55,.03,.02),0,.7))
for i,o in enumerate(obs): o.location=((i%9)*.42,0,-(i//9)*1.9); o.rotation_euler=(0,0,PI/2)
preview('/home/claude/oyun/test/silah.jpg',(1.7,-5.2,-.75),(1.7,0,-.75),cols=cols,samples=16,fov=44,res=(1100,1000),world=.6)
for o in obs: o.location=(0,0,0); o.rotation_euler=(0,0,0); o.name='E_'+o.name
export('/tmp/silah.glb',obs)
