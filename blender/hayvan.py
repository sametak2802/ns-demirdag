import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
who=sys.argv[-1]; reset(hash(who)%97+5)
MS=lambda p,s:(p[0]*s,p[1],p[2])
class Q: # yumuşak gövde kurucu
    def __init__(s): s.bm=bmesh.new()
    def b(s,p,r,sc=(1,1,1),rot=(0,0,0)): bmesh.ops.create_icosphere(s.bm,subdivisions=3,radius=r,matrix=T(p,rot,sc))
    def b2(s,p,r,sc=(1,1,1),rot=(0,0,0)): [s.b(MS(p,k),r,sc,(rot[0],rot[1]*k,rot[2]*k)) for k in(-1,1)]
    def l(s,A,R,step=.022):
        for (a,b),(ra,rb) in zip(zip(A,A[1:]),zip(R,R[1:])):
            a,b=Vector(a),Vector(b); n=max(2,int((b-a).length/step))
            for i in range(n+1): t=i/n; bmesh.ops.create_icosphere(s.bm,subdivisions=2,radius=ra+(rb-ra)*t,matrix=Matrix.Translation(a+(b-a)*t))
    def l2(s,A,R): [s.l([MS(p,k) for p in A],R) for k in(-1,1)]
    def out(s,vox,sm,ratio,tone,disp=None,name='govde',m='kurk',uvk=2.2):
        me=bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=o; o.select_set(True)
        for t,k in(('REMESH',dict(mode='VOXEL',voxel_size=vox)),('SMOOTH',dict(factor=.6,iterations=sm))):
            q=o.modifiers.new(t,t); [setattr(q,a,b) for a,b in k.items()]; bpy.ops.object.modifier_apply(modifier=q.name)
        me=o.data; n=len(me.vertices); co=np.zeros(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.zeros(n*3); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
        if disp: co=co+no*np.array([disp(Vector(p),k) for p,k in zip(co,no)])[:,None]; me.vertices.foreach_set('co',co.ravel()); me.update()
        q=o.modifiers.new('d','DECIMATE'); q.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d'); me=o.data; n=len(me.vertices); co=np.zeros(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.zeros(n*3); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
        at=me.attributes.new('tone','FLOAT','POINT'); at.data.foreach_set('value',[max(0,min(1,tone(Vector(p),k))) for p,k in zip(co,no)]); me.materials.clear(); me.materials.append(mat(m)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); bx=bmesh.new(); bx.from_mesh(me); uvbox(bx,uvk,(0,0)); bx.to_mesh(me); bx.free(); g=Grp(name); g.parts=[o]; print(name,len(me.polygons)); return g
def cone(g,m_,p,d,L,r,n=7,curve=0,tone=.5,flat=1,smooth=50):
    d=Vector(d).normalized(); q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); b=bmesh.new(); rows=[]
    for t,k in((0,1),(.35,.8),(.7,.42),(1,0)): rows.append([b.verts.new((r*k*math.cos(2*PI*i/n),r*k*flat*math.sin(2*PI*i/n)+curve*L*t*t,L*t)) for i in range(n)] if k else [b.verts.new((0,curve*L,L))])
    for a,c in zip(rows,rows[1:]): [b.faces.new([a[i],a[(i+1)%n],c[(i+1)%n],c[i]] if len(c)>1 else [a[i],a[(i+1)%n],c[0]]) for i in range(n)]
    g.add(b,m_,Matrix.Translation(Vector(p))@q,smooth=smooth,tone=tone)
def tuft(g,pts,L,r,down=.5,n=2,curl=.3,tone=.3,jit=.25,back=.9): # kıl kartları: arkaya ve aşağı yatar
    bm=bmesh.new(); uv=bm.loops.layers.uv.verify(); W=r*3.1
    for p,d in pts:
        for _ in range(max(1,n-1)):
            nn=Vector(d).normalized(); p0=Vector(p)+Vector([random.uniform(-1,1)*r*1.2 for _ in range(3)])-nn*r*.35; a=(nn*.55+Vector((0,back,-down))+Vector([random.uniform(-jit,jit) for _ in range(3)])).normalized(); l=L*random.uniform(.8,1.35); w=a.cross(nn+Vector([random.uniform(-.35,.35) for _ in range(3)])); w=(w if w.length>.01 else a.orthogonal()).normalized()*W*random.uniform(.8,1.2); c=random.randrange(4)*.25; V_=[]
            for t,k_ in((0,.85),(.5,1.),(1,.9)): q=p0+a*l*t+Vector((0,0,-1))*curl*l*t*t; V_.append((bm.verts.new(q-w*.5*k_),bm.verts.new(q+w*.5*k_),t))
            for (a0,b0,t0),(a1,b1,t1) in zip(V_,V_[1:]):
                f=bm.faces.new([a0,b0,b1,a1]); 
                for lp,q in zip(f.loops,((c+.01,1-t0),(c+.24,1-t0),(c+.24,1-t1),(c+.01,1-t1))): lp[uv].uv=q
    g.add(bm,'kil',smooth=180,keepuv=True,tone=tone)
B={}; K={}; S=[]
def k(n):
    if n not in K: K[n]=Grp(n)
    return K[n]
def ayak(o,a): # ön ve arka bacak eklemleri: (x,y,z) x3 + uç
    for s,t in((1,'l'),(-1,'r')):
        for i,p in enumerate(o): B[f'o{i}{t}']=MS(p,s)
        for i,p in enumerate(a): B[f'a{i}{t}']=MS(p,s)
def bitir(path,samples=32,dist=.5,cols=None,cam=None):
    sg=[g.join() for g in S]; kg=[g.join() for g in K.values() if g.parts]; print('üçgen',tris(sg+kg)); finish(sg+kg,samples=samples,dist=dist)
    if cam: preview(f'/home/claude/oyun/test/h_{who}.jpg',cam[0],cam[1],cols=cols,samples=16,fov=cam[2],res=(760,560))
    t={n:[round(p[0],4),round(p[2],4),round(-p[1],4)] for n,p in B.items()}; root=bpy.data.objects.new('kemik',None); bpy.context.collection.objects.link(root); root['t']=json.dumps(t)
    for o in kg: o.name='K_'+o.name
    for o in sg: o.name='S_'+o.name
    export(path,sg+kg+[root])
fur=lambda a,f=9:(lambda p,n:a*(NZ.noise(Vector((p.x*f*1.6,p.y*f*.45,p.z*f)))+.5*NZ.noise(Vector((p.x*f*3.4,p.y*f,p.z*f*2.4)))))
COL=dict(kil=((.25,.22,.20),0,.9),kurk=((.30,.27,.24),0,.9),burun=((.03,.03,.03),0,.4),goz=((1,.75,.15),0,.3,3),dis=((.85,.80,.68),0,.4),pence=((.08,.07,.06),0,.5),agiz=((.35,.08,.09),0,.5),deri=((.25,.13,.07),0,.6),celik=((.6,.6,.62),1,.3),kece=((.45,.06,.05),0,.9),pirinc=((.8,.55,.22),1,.3))
if who=='kurt':
    B.update(bel=(0,.34,.80),gogus=(0,-.26,.82),boyun=(0,-.44,.92),kafa=(0,-.66,1.09),cene=(0,-.73,1.045),kuy0=(0,.55,.84),kuy1=(0,.74,.72),kuy2=(0,.90,.56),kuy3=(0,1.04,.40)); ayak([(.125,-.36,.74),(.135,-.27,.46),(.135,-.31,.11),(.135,-.39,.02)],[(.115,.44,.76),(.14,.33,.47),(.13,.55,.27),(.13,.49,.02)])
    q=Q(); q.b((0,-.24,.80),.215,(.86,1.15,1.10)); q.b((0,.02,.80),.185,(.88,1.4,1.0)); q.b((0,.36,.81),.175,(.88,1.15,1.0)); q.b((0,-.36,.92),.17,(.80,1.0,1.0)); q.l([(0,-.36,.92),(0,-.50,1.0),(0,-.62,1.10)],[.170,.145,.118]); q.b((0,-.69,1.125),.118,(1.02,1.12,.94)); q.l([(0,-.76,1.105),(0,-.90,1.075),(0,-.975,1.068)],[.078,.056,.046]); q.b2((.050,-.70,1.075),.060)
    q.l2([(.115,-.34,.78),(.13,-.30,.60),(.135,-.27,.46),(.135,-.29,.28),(.135,-.31,.12),(.135,-.33,.055)],[.115,.082,.052,.036,.034,.042]); q.b2((.135,-.375,.032),.044,(1,1.45,.75)); q.l2([(.10,.42,.78),(.135,.36,.58),(.14,.34,.47),(.135,.46,.36),(.13,.55,.27),(.13,.525,.13),(.13,.51,.055)],[.150,.115,.075,.050,.038,.032,.040]); q.b2((.13,.475,.032),.043,(1,1.45,.75))
    q.l([(0,.50,.85),(0,.62,.80),(0,.76,.70),(0,.90,.56),(0,1.02,.42)],[.062,.066,.074,.066,.028]); belly=lambda p,n:.5-.62*n[2]+(.35 if p.y<-.74 and p.z<1.09 else 0)+(.25 if p.z<.35 else 0)-(.30 if p.y>.85 else 0)+.25*NZ.noise(p*5)
    S.append(q.out(.0135,5,.09,belly,fur(.012)))
    h=k('kafa')
    for s in(-1,1):
        cone(h,'kurk',(s*.066,-.64,1.20),(s*.28,.12,1),.135,.044,n=6,tone=.1,flat=.55); h.ball('goz',.0145,(s*.066,-.792,1.145),sc=(1,1,.8),u=8,v=6); 
        for y,L in((-.955,.040),(-.925,.026),(-.895,.022)): cone(h,'dis',(s*.026,y,1.045),(0,0,-1),L,.007,n=5,tone=.5)
    h.ball('burun',.026,(0,-1.012,1.083),sc=(1.1,.8,.8),u=12,v=8); c=k('cene'); q2=Q(); q2.l([(0,-.76,1.045),(0,-.86,1.028),(0,-.945,1.026)],[.048,.038,.028]); S.append(q2.out(.012,2,.30,lambda p,n:.85,name='cene')); [cone(c,'dis',(s*.022,-.935,1.045),(0,0,1),.032,.0065,n=5) for s in(-1,1)]; c.box('agiz',(.05,.17,.012),(0,-.85,1.052),bev=.005)
    g=k('gogus'); tuft(g,[((.15*math.sin(a),-.16-.05*abs(math.cos(a)),.84+.19*math.cos(a)),(math.sin(a),-.1,math.cos(a))) for a in np.linspace(-2.4,2.4,22)],.17,.030,n=3,tone=.25)
    g=k('boyun'); tuft(g,[((.135*math.sin(a),-.42,.96+.15*math.cos(a)),(math.sin(a),-.2,math.cos(a))) for a in np.linspace(-3.1,3.1,22)],.17,.028,n=3,tone=.35); tuft(g,[((.115*math.sin(a),-.54,1.05+.12*math.cos(a)),(math.sin(a),-.2,math.cos(a))) for a in np.linspace(-3.1,3.1,16)],.14,.024,n=2,tone=.3)
    tuft(k('kafa'),[((s*.10,-.64,1.10+z),(s,.3,-.2)) for s in(-1,1) for z in(-.05,0,.05)],.10,.022,n=3,tone=.7); g=k('bel'); tuft(g,[((.03*math.sin(i*2),.02+i*.05,.985),(0,.2,1)) for i in range(10)],.09,.020,n=2,down=.1,tone=.05)
    for i,n in enumerate(('kuy0','kuy1','kuy2')):
        a=Vector(B[n]); b=Vector(B[f'kuy{i+1}']); tuft(k(n),[(a+(b-a)*t+Vector((.05*math.cos(w),0,.05*math.sin(w))),(math.cos(w),.6,math.sin(w))) for t in(.15,.5,.85) for w in np.linspace(0,5.2,6)],.15,.022,n=1,down=.5,tone=.2 if i<2 else .02)
    for p in('l','r'): s=1 if p=='l' else -1; [cone(k(b_),'pence',(s*(x+dx),y,.022),(0,-1,-.35),.030,.0075,n=5) for b_,x,y in((f'o2{p}',.135,-.425),(f'a2{p}',.13,-.0+.425)) for dx in(-.028,-.010,.010,.028)]
    bitir('/tmp/kurt.glb',cols=COL,cam=((1.9,-1.9,1.25),(0,-.05,.66),40))
if who=='domuz':
    B.update(bel=(0,.36,.72),gogus=(0,-.24,.78),boyun=(0,-.48,.78),kafa=(0,-.60,.72),cene=(0,-.70,.58),kuy0=(0,.70,.80),kuy1=(0,.78,.68),kuy2=(0,.82,.56),kuy3=(0,.84,.46)); ayak([(.17,-.34,.66),(.175,-.29,.38),(.17,-.32,.10),(.17,-.36,.015)],[(.155,.44,.66),(.18,.36,.42),(.165,.52,.24),(.165,.48,.015)])
    q=Q(); q.b((0,-.22,.80),.30,(.80,1.10,1.12)); q.b((0,.08,.74),.27,(.84,1.30,.98)); q.b((0,.42,.72),.235,(.86,1.15,1.0)); q.b((0,-.36,.95),.17,(.62,1.3,.9)); q.l([(0,-.44,.80),(0,-.62,.72),(0,-.80,.60),(0,-.98,.50)],[.235,.185,.125,.078]); q.b2((.085,-.62,.66),.095); q.b((0,-1.02,.485),.072,(1,.55,1))
    q.l2([(.16,-.32,.70),(.175,-.30,.52),(.175,-.29,.38),(.17,-.31,.22),(.17,-.33,.08)],[.15,.105,.068,.045,.042]); q.l2([(.13,.44,.70),(.175,.38,.50),(.18,.37,.42),(.17,.48,.31),(.165,.52,.24),(.165,.50,.08)],[.17,.13,.085,.056,.042,.042]); q.l([(0,.64,.82),(0,.74,.74),(0,.80,.60)],[.022,.018,.014])
    S.append(q.out(.015,5,.095,lambda p,n:.42-.40*n[2]+(.35 if p.y<-.72 else 0)-(.35 if p.z<.2 else 0)+.3*NZ.noise(p*6),fur(.014,8)))
    h=k('kafa')
    for s in(-1,1): cone(h,'kurk',(s*.10,-.50,.90),(s*.55,.05,1),.15,.05,n=6,tone=.1,flat=.5); h.ball('goz',.016,(s*.112,-.735,.745),u=8,v=6); h.tube('dis',[(s*.062,-.90,.50),(s*.105,-.955,.52),(s*.120,-.985,.60),(s*.100,-.975,.68)],.017,8,rs=[.017,.016,.012,.002]); h.ball('burun',.013,(s*.024,-1.058,.49),sc=(.8,.4,1.1),u=8,v=6)
    h.cyl('agiz',.058,.022,(0,-1.052,.487),(PI/2,0,0),seg=16,bev=.006); q2=Q(); q2.l([(0,-.68,.56),(0,-.82,.475),(0,-.95,.425)],[.075,.058,.040]); S.append(q2.out(.014,2,.3,lambda p,n:.6,name='cene'))
    for n_,y0,y1,z0,z1,N_ in(('boyun',-.62,-.44,.93,1.07,8),('gogus',-.44,-.02,1.09,1.13,16),('bel',0,.42,1.05,.97,12)): tuft(k(n_),[((random.uniform(-.03,.03),y0+(y1-y0)*i/(N_-1),z0+(z1-z0)*i/(N_-1)-.02),(0,-.1,1)) for i in range(N_)],.20 if n_!='bel' else .12,.024,n=4,down=-.25,curl=.1,tone=.0,back=.55)
    tuft(k('boyun'),[((s*.17,-.52,.78+z),(s,0,-.3)) for s in(-1,1) for z in(-.12,-.04,.04,.12)],.12,.024,n=3,tone=.45); tuft(k('kuy2'),[((0,.81,.56),(0,.3,-1))],.12,.012,n=6,tone=0,back=.2)
    for p in('l','r'): s=1 if p=='l' else -1; [k(b_).box('pence',(.036,.075,.045),(s*(x+dx),y,.022),bev=.01) for b_,x,y in((f'o2{p}',.17,-.35),(f'a2{p}',.165,.48)) for dx in(-.022,.022)]
    bitir('/tmp/domuz.glb',cols={**COL,'kurk':((.16,.11,.08),0,.9)},cam=((1.9,-1.9,1.2),(0,-.08,.58),40))
if who=='ayi':
    B.update(bel=(0,.56,1.06),gogus=(0,-.38,1.12),boyun=(0,-.72,1.16),kafa=(0,-.98,1.18),cene=(0,-1.08,1.08),kuy0=(0,.94,1.12),kuy1=(0,1.02,1.06),kuy2=(0,1.07,1.0),kuy3=(0,1.10,.95)); ayak([(.30,-.52,.98),(.31,-.42,.56),(.30,-.50,.15),(.30,-.64,.02)],[(.26,.66,.96),(.31,.50,.56),(.28,.76,.26),(.28,.58,.02)])
    q=Q(); q.b((0,-.34,1.12),.42,(.90,1.15,1.05)); q.b((0,.10,1.06),.40,(.92,1.35,1.0)); q.b((0,.60,1.04),.38,(.92,1.10,1.02)); q.b((0,-.46,1.44),.21,(1,1.4,.75)); q.l([(0,-.62,1.18),(0,-.82,1.20),(0,-.98,1.21)],[.31,.255,.215]); q.b((0,-1.06,1.22),.205,(1.05,1.0,.95)); q.l([(0,-1.16,1.16),(0,-1.30,1.12),(0,-1.38,1.11)],[.125,.096,.082]); q.b2((.09,-1.05,1.14),.12); q.b2((.150,-.93,1.40),.078,(1,.55,1.05))
    q.l2([(.27,-.50,1.06),(.31,-.46,.78),(.31,-.43,.56),(.30,-.46,.34),(.30,-.50,.15)],[.25,.19,.145,.115,.115]); q.b2((.30,-.58,.075),.115,(1,1.45,.62)); q.l2([(.22,.64,1.0),(.30,.54,.74),(.31,.52,.56),(.29,.66,.38),(.28,.76,.24)],[.28,.215,.165,.125,.105]); q.b2((.28,.66,.075),.11,(1,1.7,.62)); q.l([(0,.92,1.14),(0,1.04,1.04)],[.07,.045])
    S.append(q.out(.021,5,.09,lambda p,n:.38-.34*n[2]+(.45 if p.y<-1.18 else 0)-(.25 if p.z<.3 else 0)+(.25 if (p.z<1.05 and abs(p.x)<.22 and p.y<-.5 and n[1]<-.2) else 0)+.3*NZ.noise(p*4),fur(.024,5.5)))
    h=k('kafa')
    for s in(-1,1): h.ball('goz',.019,(s*.092,-1.228,1.275),u=8,v=6); [cone(h,'dis',(s*.045,y,1.06),(0,0,-1),L,.012,n=6) for y,L in((-1.355,.070),(-1.31,.04),(-1.265,.035))]
    h.ball('burun',.046,(0,-1.452,1.145),sc=(1.15,.7,.85),u=12,v=8); q2=Q(); q2.l([(0,-1.10,1.075),(0,-1.24,1.045),(0,-1.36,1.035)],[.095,.075,.055]); S.append(q2.out(.018,2,.3,lambda p,n:.8,name='cene')); c=k('cene'); [cone(c,'dis',(s*.04,-1.345,1.06),(0,0,1),.058,.011,n=6) for s in(-1,1)]; c.box('agiz',(.10,.26,.02),(0,-1.22,1.078),bev=.008)
    tuft(k('gogus'),[((.36*math.sin(a),-.34,1.16+.40*math.cos(a)),(math.sin(a),-.1,math.cos(a))) for a in np.linspace(-2.5,2.5,26)],.19,.045,n=2,tone=.2); tuft(k('gogus'),[((random.uniform(-.14,.14),-.62+i*.05,1.59-.02*abs(i-4)),(0,0,1)) for i in range(9)],.17,.042,n=3,down=.1,tone=.1)
    tuft(k('boyun'),[((.27*math.sin(a),-.76,1.21+.26*math.cos(a)),(math.sin(a),-.2,math.cos(a))) for a in np.linspace(-3.1,3.1,24)],.18,.040,n=2,tone=.3); tuft(k('kafa'),[((s*.19,-.98,1.18+z),(s,.3,-.2)) for s in(-1,1) for z in(-.08,0,.08)],.14,.034,n=3,tone=.4); tuft(k('bel'),[((.33*math.sin(a),.34,1.10+.36*math.cos(a)),(math.sin(a),0,math.cos(a))) for a in np.linspace(-2.3,2.3,20)],.16,.042,n=2,tone=.15)
    for p in('l','r'): s=1 if p=='l' else -1; [cone(k(b_),'pence',(s*(x+dx),y,.05),(0,-1,-.32),.095,.017,n=6,curve=-.15) for b_,x,y in((f'o2{p}',.30,-.70),(f'a2{p}',.28,.50)) for dx in(-.078,-.039,0,.039,.078)]
    bitir('/tmp/ayi.glb',cols={**COL,'kurk':((.20,.12,.07),0,.9)},dist=.8,cam=((2.9,-2.9,1.9),(0,-.1,.85),40))
if who=='at':
    B.update(bel=(0,.52,1.30),gogus=(0,-.40,1.32),boyun=(0,-.66,1.42),kafa=(0,-1.13,1.98),cene=(0,-1.20,1.86),kuy0=(0,.86,1.40),kuy1=(0,.98,1.22),kuy2=(0,1.04,.92),kuy3=(0,1.06,.58)); ayak([(.155,-.50,1.02),(.155,-.50,.56),(.15,-.49,.15),(.15,-.55,.02)],[(.155,.62,1.12),(.175,.50,.86),(.16,.74,.56),(.16,.69,.13)])
    q=Q(); q.b((0,-.36,1.22),.285,(.84,1.25,1.12)); q.b((0,.06,1.20),.275,(.90,1.55,1.05)); q.b((0,.52,1.25),.285,(.88,1.12,1.08)); q.b((0,-.30,1.42),.15,(.6,1.6,.8)); q.b2((.085,.62,1.32),.17,(.9,1.1,1)); q.l([(0,-.56,1.36),(0,-.76,1.56),(0,-.94,1.78),(0,-1.06,1.96)],[.215,.172,.135,.112]); q.l([(0,-1.06,2.00),(0,-1.18,1.92),(0,-1.36,1.74),(0,-1.50,1.60)],[.105,.110,.078,.062]); q.b2((.045,-1.16,1.86),.082,(.8,1.2,1.2)); q.b((0,-1.52,1.575),.064,(1.05,.95,.95))
    q.l2([(.14,-.44,1.16),(.155,-.48,.92),(.155,-.50,.70),(.155,-.505,.56),(.150,-.495,.50),(.150,-.49,.26),(.150,-.49,.15),(.150,-.53,.075)],[.165,.112,.068,.060,.044,.036,.046,.046]); q.l2([(.13,.58,1.20),(.17,.52,.96),(.175,.52,.84),(.165,.64,.70),(.160,.74,.56),(.160,.73,.40),(.160,.70,.22),(.160,.69,.14),(.160,.645,.075)],[.20,.165,.125,.080,.056,.040,.038,.047,.046]); q.l([(0,.80,1.42),(0,.90,1.38)],[.055,.045])
    S.append(q.out(.018,5,.20,lambda p,n:.55-.10*n[2]-(.55 if p.z<.50 else 0)-(.45 if p.y<-1.42 else 0)+.12*NZ.noise(p*3),lambda p,n:.006*NZ.noise(p*4)))
    h=k('kafa')
    for s in(-1,1): cone(h,'kurk',(s*.062,-1.07,2.075),(s*.25,-.15,1),.15,.034,n=6,tone=.4,flat=.6); h.ball('burun',.021,(s*.088,-1.205,1.915),u=10,v=7); h.ball('burun',.014,(s*.036,-1.575,1.60),sc=(.7,.6,1.2),u=8,v=6)
    # yele ve kuyruk
    for i in range(20): t=i/19; y=-.50-.60*t; z=1.60+.50*t+.02*math.sin(i); tuft(k('boyun'),[((random.uniform(-.02,.02),y,z),(random.choice((-1,1))*.6,.2,.7))],.30,.026,n=5,down=.8,curl=.9,tone=0,back=.25)
    tuft(k('kafa'),[((random.uniform(-.03,.03),-1.10-i*.02,2.07-i*.01),(random.uniform(-.4,.4),-.6,.4)) for i in range(5)],.20,.018,n=3,down=.5,curl=.8,tone=0,back=-.3)
    for i,n in enumerate(('kuy0','kuy1','kuy2')): a=Vector(B[n]); b=Vector(B[f'kuy{i+1}']); tuft(k(n),[(a+(b-a)*t+Vector((.035*math.cos(w),.02*math.sin(w),0)),(math.cos(w)*.3,.35,-.5)) for t in(.0,.35,.7) for w in np.linspace(0,5.2,5)],.42,.026,n=1,down=1.0,tone=0,back=.2,jit=.12)
    for p in('l','r'):
        s=1 if p=='l' else -1
        for b_,x,y in((f'o2{p}',.15,-.555),(f'a2{p}',.16,.625)): k(b_).lathe('pence',[(0,0),(.066,0),(.052,.075),(.0,.08)],14,(s*x,y,0))
    # eyer takımı
    g=k('gogus'); G2=k('bel'); W=lambda y:1.505+.035*((y+.02)/.25)**2
    bm=bmesh.new(); nx,ny=12,8; gr=[[bm.verts.new((math.sin((i/nx-.5)*3.5)*.295,-.26+.60*j/ny,1.20+math.cos((i/nx-.5)*3.5)*.315)) for i in range(nx+1)] for j in range(ny+1)]; [bm.faces.new([gr[j][i],gr[j][i+1],gr[j+1][i+1],gr[j+1][i]]) for j in range(ny) for i in range(nx)]; bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.018); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,'kece',smooth=60,tone=.5)
    q3=Q(); q3.b((0,.02,1.535),.155,(1.05,1.55,.42)); q3.b((0,-.20,1.60),.075,(1.3,.55,1.35)); q3.b((0,.25,1.595),.095,(1.6,.5,1.15)); q3.b2((.20,.0,1.40),.11,(.35,1.2,1.5)); S.append(q3.out(.016,4,.28,lambda p,n:.5,name='eyer',m='deri',uvk=3)); g.torus('deri',.302,.016,(0,.02,1.20),(PI/2,0,0),seg=30,sd=6); g.torus('deri',.245,.014,(0,-.56,1.36),(PI/2-.75,0,0),seg=26,sd=6); g.lathe('pirinc',[(0,.012),(.035,.008),(.042,0)],14,(0,-.80,1.27),(PI/2+.3,0,0))
    for s in(-1,1): g.tube('deri',[(s*.235,-.02,1.46),(s*.305,-.02,1.22),(s*.315,-.02,.98)],.011,6); g.torus('celik',.062,.009,(s*.318,-.02,.915),(0,PI/2,0),seg=18,sd=6); g.box('celik',(.05,.10,.012),(s*.318,-.02,.855),bev=.004); [G2.ball('pirinc',.014,(s*.262,y,1.34-.02*abs(y)),u=8,v=6) for y in(.30,.22)]
    G2.tube('deri',[(s*.0+x,y,z) for x,y,z in((-.24,.32,1.40),(-.20,.62,1.52),(0,.86,1.47),(.20,.62,1.52),(.24,.32,1.40))for s in(1,)],.010,6)
    for y,z,r_ in((-1.42,1.68,.083),(-1.145,1.94,.128)): h.torus('deri',r_,.009,(0,y,z),(PI/2+.85,0,0),seg=22,sd=5)
    for s in(-1,1): h.tube('deri',[(s*.088,-1.42,1.69),(s*.118,-1.24,1.86),(s*.108,-1.10,2.00)],.008,5); h.torus('pirinc',.018,.005,(s*.088,-1.42,1.68),(0,PI/2,0),seg=12,sd=5); k('boyun').tube('deri',[(s*.10,-1.36,1.66),(s*.17,-.98,1.54),(s*.12,-.52,1.60),(s*.03,-.28,1.66)],.007,5)
    bitir('/tmp/at.glb',cols={**COL,'kurk':((.30,.13,.06),0,.6)},dist=.8,cam=((3.3,-3.3,1.9),(0,-.15,1.05),40))
