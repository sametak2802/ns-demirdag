# eşya resimleri: 8 sütunlu tek dosya -> dag/assets/ikon.webp
import sys,json; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ, Quaternion
import cv2, numpy as np
reset(3); random.seed(3); U=random.uniform; X=(0,PI/2,0)
src=open('blender/dusman.py').read(); exec(src[src.index('def crystal'):src.index("if who=='ayaz'")])
SIRA='k1 b1 k2 b2 k3 k4 b3 k5 k6 b4 k7 b5 k8 z1 z2 z3 z4 z5 m1 m2 m3 m4 m5 c1 c2 c3 g1 g2 g3 h1 h2 h3 kizil gok kizil2 gok2 ata_muhru efsun donus domuz_disi kurt_disi ayi_postu haydut_nisani orumcek_ipi kadim_kemik akrep_ignesi ak_kurk buz_kristali kor_parcasi yada_kirigi tepegoz_gozu karakon_boynuzu demir_yurek evren_pulu y1 y2 y3 y4 y5 y6 y7 y8 a1 a2 a3 a4 a5 a6 a7 a8 solucan sazan alabalik yayin altin_balik inci eski_cizme kitap rt_boga rt_kurt rt_yilan rt_kartal rt_ayi rt_kaya rt_at rt_kam'.split()
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))); Ci=C.inverted(); IK={}
def yukle(p): b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); return [o for o in bpy.data.objects if o not in b]
def kopya(o,M):
    n=bpy.data.objects.new(o.name+'k',o.data); bpy.context.collection.objects.link(n); n.matrix_world=M; return n
# silahlar
S={o.name:o for o in yukle('/tmp/silah.glb')}; SM=dict(k1='kilic1',k2='kilic2',k3='kilic3',k4='kilic4',k5='kilic5',k6='kilic6',k7='kilic7',k8='kilic8',b1='balyoz1',b2='balyoz2',b3='balyoz3',b4='balyoz4',b5='balyoz5')
def cocuk(o): return [o]+[x for c in o.children for x in cocuk(c)]
for k,n in SM.items():
    o=S['E_'+n]; L=[x for x in cocuk(o) if x.type=='MESH']; IK[k]=[kopya(x,Matrix.Rotation(.78,4,'Y')@Matrix.Rotation(-1.25 if k[0]=='k' else -.5,4,'Z')@x.matrix_world) for x in L]
S2={o.name:o for o in yukle('/tmp/yay.glb')}
for i in range(1,9):
    for k,n in((f'y{i}',f'yay{i}'),(f'a{i}',f'asa{i}')):
        o=S2['E_'+n]
        for x in cocuk(o):
            if x.type=='MESH':
                me=x.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); no=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',no); me.vertices.foreach_set('co',co+no*(.0085 if k[0]=='y' else .004)); me.update()
        IK[k]=[kopya(x,Matrix.Rotation(.70 if k[0]=='y' else .78,4,'Y')@Matrix.Rotation(PI/2-.18 if k[0]=='y' else PI/2+.35,4,'Z')@x.matrix_world) for x in cocuk(o) if x.type=='MESH']
S.update(S2)
# zırh ve miğfer: kemik yerleri
def kemikler(T):
    W={}; 
    for b in json.load(open('blender/rig.json')):
        t=T.get(b['n'],b['t']); r=b['r']; M=Matrix.Translation(Vector(t))@Quaternion((r[3],r[0],r[1],r[2])).to_matrix().to_4x4(); W[b['n']]=(W[b['p']]@M) if b['p'] else M
    return W
def takim(L):
    T=None
    for o in L:
        if isinstance(o.get('t'),str): T=json.loads(o['t'])
    return kemikler(T or {})
al=yukle('/tmp/alp.glb'); WA=takim(al); kh=yukle('/tmp/kahraman.glb'); WK=takim(kh)
def parca(L,W,sf,R_,filt):
    out=[]
    for o in L:
        if not o.name.startswith('K_'): continue
        bn,_,st=o.name[2:].partition('__'); st=st.split('.')[0] if st else ''
        if bn[-2:] in('_l','_r'): bn=bn[:-2]+'.'+bn[-1]
        if st!=sf or not filt(bn): continue
        for x in cocuk(o):
            if x.type=='MESH': 
                rel=o.matrix_world.inverted()@x.matrix_world; out.append(kopya(x,R_@C@W[bn]@Ci@o.matrix_world@rel))
    return out
G_=lambda b: b in('chest','spine','hips') or b.startswith('upperarm'); D_=Matrix.Rotation(.45,4,'Z')
for i in(1,2,4,5): IK[f'z{i}']=parca(al,WA,f'z{i}',D_,G_); IK[f'm{i}']=parca(al,WA,f'm{i}',D_,lambda b:b=='head')
IK['z3']=parca(kh,WK,'',D_,G_); IK['m3']=parca(kh,WK,'',D_,lambda b:b=='head')
for o in al+kh+list(S.values()): o.hide_render=True
# küçük eşyalar
A=[]
def new(n): g=Grp(n); A.append(g); return g
def cizme(n,m,m2,top=None,h=.34):
    g=new(n)
    for s,dx,r in((1,.16,-.35),(-1,-.12,.15)):
        tf=T((dx,0 if s>0 else .12,0),(0,0,r)); g.tube(m,[(0,0,h),(0,.01,h*.6),(0,.015,.10),(0,-.01,.05)],.08,14,rs=[.088,.080,.070,.062],tf=tf); g.ball(m,.07,(0,-.09,.05),sc=(.86,1.75,.80),u=16,v=10).data.transform(tf); g.box(m2,(.125,.31,.03),(0,-.065,.0),bev=.012,tf=tf); g.torus(m2,.086,.014,(0,0,h),seg=18,sd=6,tf=tf); g.torus(m2,.074,.010,(0,.01,.16),seg=18,sd=6,tf=tf)
        if top: tufts(g,top,[((dx+.088*math.cos(a),(0 if s>0 else .12)+.088*math.sin(a),h),(math.cos(a),math.sin(a),.3)) for a in np.linspace(0,6.2,16)],.10,.022,down=.6,n=2)
cizme('c1','kumas2','deri','kurk'); cizme('c2','deri','deri2',None,.40); cizme('c3','ayazcelik','gumus','akkurk',.40)
def kolye(n,m,tas,sek):
    g=new(n); P=[(.24*math.sin(a),0,.24*math.cos(a)*1.1+.05) for a in np.linspace(.35,2*PI-.35,24)]; P=[(-x if False else x,y,-z if False else z) for x,y,z in P]; Q=[(x,y,.32-(z-.05)) if False else (x,y,-z+.1) for x,y,z in P]
    [g.ball(m,.026,p,u=10,v=6) for p in [(x,y,-z+.18) for x,y,z in P][0:0]]; pts=[(.22*math.sin(a),0,.10+.24*math.cos(a)) for a in np.linspace(-PI*.86,PI*.86,26)]; [g.ball(m if i%3 else 'pirinc',.021,p,u=10,v=6) for i,p in enumerate(pts)]
    if sek==0: g.tube(tas,[(0,-.01,-.13),(.02,-.02,-.20),(.0,-.03,-.30),(-.05,-.03,-.37)],.04,10,rs=[.03,.045,.034,.004])
    else: g.lathe('gumus' if sek==1 else 'pirinc',[(0,-.02),(.075,-.02),(.085,0),(.075,.02),(0,.02)],22,(0,-.01,-.21),(PI/2,0,0)); g.ball(tas,.048,(0,-.035,-.21),sc=(1,.6,1),u=16,v=10)
kolye('g1','kemik','kemik',0); kolye('g2','gumus','yakut',1); kolye('g3','gumus','safir',2)
def bilezik(n,m,m2,tas=None):
    g=new(n); g.lathe(m,[(.16,-.13),(.175,-.12),(.165,0),(.185,.12),(.17,.13),(.155,.0)],28,(0,0,0),(.5,.15,0),smooth=50); [g.torus(m2,r,.013,rot=(.5,.15,0),loc=tuple(Euler((.5,.15,0)).to_matrix()@Vector((0,0,z))),seg=30,sd=7) for r,z in((.176,-.115),(.186,.115))]
    for a in np.linspace(-2.6,-.5,5): q=Euler((.5,.15,0)).to_matrix()@Vector((.172*math.cos(a),.172*math.sin(a),0)); g.ball(tas or m2,.024 if tas else .016,q,u=10,v=7)
bilezik('h1','deri','pirinc'); bilezik('h2','pirinc','deri2','yesil'); bilezik('h3','korcelik','pirinc','kor')
def sise(n,s,k=1.0,koca=0):
    g=new(n)
    if koca: g.lathe('cam_'+s,[(0,-.26),(.17,-.25),(.215,-.10),(.19,.06),(.08,.15),(.066,.22),(.08,.24)],26,smooth=80); g.torus('altin',.075,.014,(0,0,.19),seg=20,sd=7); g.lathe('altin',[(0,-.28),(.18,-.28),(.19,-.23),(.175,-.21)],26); g.cyl('mantar',.055,.09,(0,0,.27),bev=.01); [g.tube('altin',[(.07*x,0,.17),(.20*x,0,.18),(.245*x,0,.05),(.205*x,0,-.06)],.014,8) for x in(-1,1)]
    else: g.lathe('cam_'+s,[(0,-.22),(.10,-.215),(.165,-.12),(.15,-.01),(.055,.08),(.048,.16),(.065,.175)],24,smooth=80); g.torus('ip',.055,.014,(0,0,.10),seg=18,sd=7); g.cyl('mantar',.045,.09,(0,0,.20),bev=.01)
sise('kizil','kz'); sise('gok','gk'); sise('kizil2','kz',1,1); sise('gok2','gk',1,1)
g=new('ata_muhru'); g.lathe('altin',[(0,-.03),(.21,-.03),(.23,0),(.21,.03),(.17,.03),(.165,.018),(0,.018)],34,(0,0,0),(1.15,0,.2)); q=Euler((1.15,0,.2)).to_matrix(); [g.ball('bordo',r,q@Vector((x,y,.02)),sc=(1,1,1),u=12,v=7) for x,y,r in((0,-.045,.052),(-.075,.035,.03),(-.027,.075,.032),(.027,.075,.032),(.075,.035,.03))]; [g.ball('altin',.016,q@Vector((.19*math.cos(a),.19*math.sin(a),.03)),u=8,v=5) for a in np.linspace(0,2*PI,16,endpoint=False)]
g=new('efsun'); rock(g,'mor',(0,0,0),(.19,.15,.23),7,sub=3,amp=.2,smooth=20); [g.tube('morisik',[(-.07,-.155,.06),(.0,-.17,.14),(.07,-.155,.06)],.012,6),g.tube('morisik',[(0,-.17,.14),(0,-.168,-.12)],.012,6),g.tube('morisik',[(-.06,-.16,-.04),(.0,-.17,.02),(.06,-.16,-.04)],.011,6)]
g=new('donus'); g.lathe('kece',[(0,-.22),(.052,-.22),(.052,.22),(0,.22)],18,(0,0,0),(0,1.1,.3)); q=Euler((0,1.1,.3)).to_matrix(); [g.lathe('altin',[(0,-.02),(.066,-.02),(.066,.02),(0,.02)],18,tuple(q@Vector((0,0,z))),(0,1.1,.3)) for z in(-.21,.21)]; g.torus('bordo',.056,.013,(0,0,0),(0,1.1,.3),seg=18,sd=7); g.tube('bordo',[(0,-.05,-.03),(.02,-.07,-.14),(-.01,-.06,-.24)],.012,6)
def dis(g,m,L,r,loc,rot,b=.5): g.tube(m,[tuple(T(loc,rot)@Vector((b*L*(t*t)*.6,0,L*(t-.5)))) for t in np.linspace(0,1,9)],r,12,rs=[r*(1-t**1.6)*(.9+.2*math.sin(t*3))+.004 for t in np.linspace(0,1,9)])
g=new('domuz_disi'); dis(g,'kemik',.46,.048,(-.10,0,0),(0,-.5,0),1.0); dis(g,'kemik',.42,.044,(.08,.05,-.03),(0,-.3,.4),1.0); [g.torus('ip',.05,.012,(x,y,-.17),(.2,.6,0),seg=14,sd=6) for x,y in((-.02,0),)]
g=new('kurt_disi'); dis(g,'kemik',.44,.062,(-.02,0,0),(0,2.7,0),.5); g.torus('ip',.062,.014,(.06,0,.19),(.3,-.4,0),seg=16,sd=6); g.tube('ip',[(.07,0,.2),(-.04,.02,.28),(-.16,.02,.26)],.010,6)
def post(n,m):
    g=new(n); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=14,y_segments=14,size=.24)
    for v in bm.verts: a=math.atan2(v.co.y,v.co.x); r=v.co.length; k=1+.22*math.cos(4*a+.8)*(r/.24); v.co.x*=k; v.co.y*=k; v.co.z=.05*math.sin(v.co.x*14)*math.cos(v.co.y*11)
    M_=T((0,0,0),(1.0,0,.4)); g.add(bm,m,M_,smooth=80); tufts(g,m,[(tuple(M_@Vector((x,y,.03))),(M_.to_3x3()@Vector((U(-.6,.6),-.7,.5)))) for x,y in [(U(-.22,.22),U(-.22,.22)) for _ in range(150)]],.10,.020,down=.5,n=1)
post('ayi_postu','kurk'); post('ak_kurk','akkurk')
g=new('haydut_nisani'); g.lathe('demir',[(0,-.015),(.19,-.015),(.20,0),(.19,.015),(0,.015)],8,(0,0,0),(1.2,0,.25)); q=Euler((1.2,0,.25)).to_matrix(); g.tube('pirinc',[tuple(q@Vector((-.10,-.10,.02))),tuple(q@Vector((.10,.10,.02)))],.016,6); g.tube('pirinc',[tuple(q@Vector((.10,-.10,.02))),tuple(q@Vector((-.10,.10,.02)))],.016,6); g.ball('bordo',.038,q@Vector((0,0,.025)),u=12,v=7)
g=new('orumcek_ipi'); g.lathe('ahsap',[(0,-.18),(.13,-.18),(.13,-.14),(.05,-.13),(.05,.13),(.13,.14),(.13,.18),(0,.18)],20,(0,0,0),(.5,.5,0)); [g.torus('ipek',.115-abs(z)*.25,.022,tuple(Euler((.5,.5,0)).to_matrix()@Vector((0,0,z))),(.5+U(-.12,.12),.5+U(-.12,.12),0),seg=22,sd=7) for z in np.linspace(-.11,.11,9)]
g=new('kadim_kemik'); g.tube('kemik',[(-.20,0,-.18),(-.08,.0,-.07),(.08,0,.07),(.20,0,.18)],.03,10,rs=[.045,.032,.032,.045]); [g.ball('kemik',.052,p,u=12,v=8) for p in((-.235,0,-.165),(-.185,0,-.225),(.235,0,.165),(.185,0,.225))]
g=new('akrep_ignesi'); g.ball('kabuk',.10,(-.08,0,-.08),sc=(1,1,1.25),u=18,v=12); g.tube('kabuk',[(-.04,0,.02),(.06,0,.12),(.17,0,.12),(.21,0,-.02)],.05,10,rs=[.062,.045,.026,.004]); g.torus('kor2',.07,.012,(-.06,0,-.02),(.3,.6,0),seg=16,sd=6)
g=new('buz_kristali'); crystal(g,'buz',(0,0,-.2),(.1,-.1,1),.5,.085); crystal(g,'buz',(.04,0,-.2),(.7,-.1,1),.34,.06); crystal(g,'buz',(-.04,0,-.2),(-.7,-.1,1),.36,.06); crystal(g,'buz',(0,-.05,-.2),(-.1,-.7,.9),.24,.05)
g=new('kor_parcasi'); rock(g,'komur',(0,0,0),(.20,.17,.19),3,sub=3,amp=.35,smooth=20); [rock(g,'kor',(.10*math.cos(a)*U(.6,1.4),-.13+U(-.02,.03),.10*math.sin(a)*U(.6,1.4)),(.035,.03,.035),k,sub=1) for k,a in enumerate(np.linspace(0,6,9))]
g=new('yada_kirigi'); crystal(g,'yada',(-.02,0,-.22),(.12,-.1,1),.50,.12,5); g.tube('yadaisik',[(-.02,-.115,-.06),(.02,-.115,.02),(-.01,-.105,.10)],.011,6); g.tube('yadaisik',[(-.05,-.11,.03),(.05,-.105,.0)],.010,6); crystal(g,'yada',(.12,0,-.2),(.6,-.1,.9),.24,.06,5)
g=new('tepegoz_gozu'); g.ball('goz_ak',.20,(0,0,0),u=32,v=20); q=T((0,0,0),(1.35,0,.25)); g.lathe('iris',[(.105,.170),(.09,.183),(.045,.196)],28,tf=q); g.lathe('gozbeb',[(.048,.195),(.02,.2015),(0,.2025)],22,tf=q); [g.tube('damar',[tuple(q@Vector((r*math.cos(a+w),r*math.sin(a+w),math.sqrt(max(.2015**2-r*r,0))))) for r,w in((.12,0),(.15,.1),(.18,.0),(.197,.15))],.004,5) for a in np.linspace(0,6,13)]; g.tube('bordo',[(0,.18,.02),(.05,.25,.0),(.12,.27,-.08)],.03,8,rs=[.05,.035,.02])
g=new('karakon_boynuzu'); P=[(-.12+.30*math.sin(t*2.6)*(.55+t*.5),0,-.20+.46*t) for t in np.linspace(0,1,16)]; g.tube('boynuz',P,.07,14,rs=[.085*(1-t)**.75+.004+(.006 if i%2 else 0) for i,t in enumerate(np.linspace(0,1,16))]); g.torus('altin',.083,.018,(-.10,0,-.17),(0,.6,0),seg=20,sd=7)
g=new('demir_yurek'); rock(g,'demir',(-.055,0,.05),(.12,.11,.13),2,sub=3,amp=.12); rock(g,'demir',(.065,0,.06),(.11,.10,.12),5,sub=3,amp=.12); g.lathe('demir',[(0,-.24),(.05,-.16),(.12,-.02),(.10,.06),(0,.08)],16); [g.tube('kor',p,.013,6) for p in([(-.11,-.10,.10),(-.04,-.125,.03),(-.02,-.11,-.08),(.01,-.05,-.17)],[(.12,-.08,.09),(.05,-.115,.02),(.03,-.10,-.06)])]; g.tube('bakir',[(-.02,.02,.14),(-.03,.03,.24),(.03,.03,.28)],.03,10); g.tube('bakir',[(.06,.02,.15),(.10,.02,.24)],.024,10)
g=new('evren_pulu'); bm=bmesh.new(); n=16; W=[[bm.verts.new((s*w,-.05*math.cos(s*1.4)-.02*math.sin(t*3)+(-.012 if abs(s)<.12 else 0),.25-.5*t)) for s in np.linspace(-1,1,11)] for t,w in [(t,.19*math.sin(PI*min(1,.16+t*.55))**.8*(1 if t<.72 else max(.02,(1-((t-.72)/.28)**2)**.5))) for t in np.linspace(0,1,n)]]; [bm.faces.new([W[j][i],W[j+1][i],W[j+1][i+1],W[j][i+1]]) for j in range(n-1) for i in range(10)]; bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.02); g.add(bm,'pul',T(rot=(0,.35,.2)),smooth=60); g.torus('kor',.03,.008,(.03,-.05,.16),(PI/2,0,0),seg=14,sd=6)
def balik(n,m,m2,L=.46,h=.11,biyik=0,sirt=1.0):
    g=new(n); M_=T((0,0,0),(0,.35,0)); bm=bmesh.new(); N_=20; rows=[]
    for i in range(N_+1):
        t=i/N_; r=h*max(.03,(math.sin(PI*min(1,t*1.06+.03))**.72)*(1-.62*max(0,t-.45)**1.0*1.35)); rows.append([bm.verts.new((L*(.5-t)*1.0,r*.52*math.cos(a),r*math.sin(a)*(sirt if math.sin(a)>0 else .92))) for a in np.linspace(0,2*PI,16,endpoint=False)])
    for a,b in zip(rows,rows[1:]): [bm.faces.new([a[k],a[(k+1)%16],b[(k+1)%16],b[k]]) for k in range(16)]
    bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,m,M_,smooth=180)
    def yuzgec(P,mm=m2):
        bm=bmesh.new(); a=[bm.verts.new((x,.006,z)) for x,z in P]; b=[bm.verts.new((x,-.006,z)) for x,z in P]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new([a[i],b[i],b[(i+1)%len(P)],a[(i+1)%len(P)]]) for i in range(len(P))]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,mm,M_,smooth=10)
    k=L/.46; yuzgec([(-.20*k,.0),(-.33*k,.115),(-.28*k,.0),(-.33*k,-.115)]); yuzgec([(.05*k,h*.92),(-.02*k,h*1.65),(-.13*k,h*.95),(-.12*k,h*.62)]); yuzgec([(.02*k,-h*.85),(-.05*k,-h*1.5),(-.09*k,-h*.7)]); yuzgec([(.10*k,-h*.35),(.02*k,-h*1.05),(-.01*k,-h*.55)])
    for s_ in(-1,1): g.ball('goz_ak',.017,tuple(M_@Vector((L*.36,s_*h*.36,h*.20))),u=12,v=8); g.ball('koyu',.010,tuple(M_@Vector((L*.366,s_*(h*.36+.011),h*.205))),u=10,v=7)
    if biyik: [g.tube(m2,[tuple(M_@Vector(p)) for p in((L*.46,s_*.02,-.02),(L*.52,s_*.05,-.06),(L*.50,s_*.07,-.13))],.006,5,rs=[.007,.005,.002]) for s_ in(-1,1)]
    return g
balik('sazan','bsaz','bsazy',.46,.125); balik('alabalik','bala','balay',.50,.10); balik('yayin','byay','byayy',.56,.095,1,.8); balik('altin_balik','altin','kor2',.42,.13)
g=new('inci'); g.lathe('kemik',[(0,-.10),(.12,-.085),(.20,-.02),(.215,.02),(.19,.0),(.10,-.05),(0,-.06)],26,smooth=60); g.ball('incim',.095,(0,-.01,.045),u=26,v=16)
g=new('eski_cizme'); tf=T((0,0,-.05),(0,0,-.6)); g.tube('deri2',[(0,0,.26),(.015,.01,.14),(-.005,.015,.0),(0,-.01,-.06)],.085,14,rs=[.098,.086,.082,.070],tf=tf); g.ball('deri2',.078,(0,-.10,-.06),sc=(.86,1.75,.80),u=16,v=10).data.transform(tf); g.box('koyu',(.13,.32,.028),(0,-.07,-.115),bev=.01,tf=tf); g.torus('ip',.10,.012,(0,0,.24),seg=16,sd=5,tf=tf); g.tube('yosun',[tuple(tf@Vector(p)) for p in((.06,-.05,.20),(.10,-.07,.10),(.09,-.12,.02),(.12,-.14,-.08))],.016,6,rs=[.012,.02,.016,.006]); g.tube('yosun',[tuple(tf@Vector(p)) for p in((-.05,-.07,.22),(-.07,-.10,.12),(-.05,-.12,.05))],.014,6,rs=[.010,.018,.005])
g=new('solucan'); [g.tube('solu',[(x0+.03*math.sin(t*7+k),-.02*k,z0+.34*t-.17) if k%2 else (x0+.20*t-.10,-.02*k-.03,z0+.05*math.sin(t*8)) for t in np.linspace(0,1,16)],.022,9,rs=[.012+.012*math.sin(PI*t)**.4*(1.25 if .3<t<.42 else 1) for t in np.linspace(0,1,16)]) for k,(x0,z0) in enumerate(((0,.05),(-.09,0),(.06,-.10),(.10,.03)))]
g=new('kitap'); tf=T((0,0,0),(.25,-.18,.42)); g.box('bordo',(.34,.10,.44),(0,0,0),bev=.012,tf=tf); g.box('kece',(.325,.082,.415),(.012,0,0),bev=.004,tf=tf); g.box('bordo',(.035,.112,.445),(-.165,0,0),bev=.012,tf=tf); [g.box('altin',(.05,.108,.05),(x,0,z),bev=.008,tf=tf) for x in(-.14,.145) for z in(-.195,.195)]; g.torus('altin',.075,.010,(0,-.053,.02),(PI/2,0,0),seg=24,sd=6,tf=None).data.transform(tf); g.ball('yakut',.030,(0,-.052,.02),sc=(1,.6,1),u=14,v=8).data.transform(tf); [g.tube('altin',[tuple(tf@Vector(p)) for p in((.10*math.cos(a)*.75,-.054,.02+.10*math.sin(a)*.75),(.135*math.cos(a),-.054,.02+.135*math.sin(a)))],.007,5) for a in np.linspace(0,2*PI,9)[:-1]]
# ruh taşları: altın çemberli koyu çakıl, üstünde parlayan damga
RT=dict(rt_boga=[[(-.105,.095),(-.085,.02),(-.03,-.03),(0,-.04),(.03,-.03),(.085,.02),(.105,.095)],[(0,-.04),(0,-.115)]],rt_kurt=[[(-.095,.10),(-.07,-.01),(0,-.115),(.07,-.01),(.095,.10),(.03,.045),(-.03,.045),(-.095,.10)]],rt_yilan=[[(.08,.10),(.0,.112),(-.065,.08),(-.05,.03),(.03,.0),(.065,-.045),(.03,-.10),(-.08,-.10)]],rt_kartal=[[(-.115,.045),(-.06,.06),(0,-.02),(.06,.06),(.115,.045)],[(0,.10),(0,-.11)],[(-.045,-.075),(0,-.11),(.045,-.075)]],rt_ayi=[[(-.075,.10),(-.06,.0),(-.085,-.10)],[(0,.11),(.015,.0),(-.01,-.11)],[(.075,.10),(.09,.0),(.065,-.10)]],rt_kaya=[[(-.11,-.085),(-.03,.09),(.02,.0),(.05,.045),(.115,-.085),(-.11,-.085)]],rt_at=[[(-.055,-.105),(-.10,-.02),(-.085,.06),(0,.11),(.085,.06),(.10,-.02),(.055,-.105)],[(-.085,-.105),(-.035,-.105)],[(.035,-.105),(.085,-.105)]],rt_kam=[[(.05*math.cos(q),.05*math.sin(q)) for q in np.linspace(0,2*PI,13)]]+[[(.07*math.cos(q),.07*math.sin(q)),(.115*math.cos(q),.115*math.sin(q))] for q in np.linspace(0,2*PI,9)[:-1]])
for n,L in RT.items():
    g=new(n); g.ball('rtas',.205,(0,0,0),sc=(1,.42,1.06),u=30,v=20); g.torus('altin',.205,.020,(0,0,0),(PI/2,0,0),seg=40,sd=8)
    for q in range(4): g.ball('altin',.030,(.207*math.cos(q*PI/2+PI/4),-.004,.207*math.sin(q*PI/2+PI/4)),sc=(1,.8,1),u=12,v=8)
    for P in L: g.tube(n+'i',[(x*.98,-.088+.17*(x*x+z*z)*1.6,z*.98) for x,z in P],.0125,7)
for g in A: IK[g.name]=[g.join()]
h=lambda c:tuple((((c>>s)&255)/255)**2.2 for s in(16,8,0))
REN=dict(rtas=(0x23222a,0,.28),rt_bogai=(0xff3a18,0,.3,5),rt_kurti=(0x3aa0ff,0,.3,5),rt_yilani=(0x48e03a,0,.3,4.5),rt_kartali=(0xffc83a,0,.3,4.5),rt_ayii=(0xff7a28,0,.3,5),rt_kayai=(0xd0d6e0,0,.3,3.5),rt_ati=(0x40e0cc,0,.3,4.5),rt_kami=(0xa050ff,0,.3,5.5),ten=(0xb97c58,0,.56),sac=(0x1b1410,0,.6),kumas1=(0x9d2a20,0,.9),kumas2=(0x274a78,0,.9),kumas3=(0xb09a72,0,.9),kumas=(0x3a3a44,0,.95),deri=(0x7d4c30,0,.6),deri2=(0x4a2e1c,0,.66),kurk=(0x9a7658,0,.95),akkurk=(0xe4e8ee,0,.95),pirinc=(0xd89a3e,1,.3),celik=(0xb4bbc5,1,.3),maske=(0xc4c9d1,1,.24),zincir=(0x7d838c,1,.45),ayazcelik=(0x8db4d2,1,.25),gumus=(0xd8dee4,1,.2),buz=(0x8fd4f4,0,.08,.35),buzisik=(0x3aa6ff,0,.3,6),korcelik=(0x4a3c3e,1,.4),kor=(0xff5a10,0,.4,6),boynuz=(0x4a382a,0,.4),kemik=(0xdccfae,0,.5),tug=(0xb8201a,0,.8),ahsap=(0x955f38,0,.6),demir=(0x5c626c,1,.42),bordo=(0xa3211a,0,.6),koyu=(0x08080a,0,.8),bicak=(0xd4dae2,1,.16),altin=(0xf0b440,1,.2),yakut=(0xd0102c,0,.08,.3),safir=(0x1a60e0,0,.08,.4),yesil=(0x18a050,0,.1,.2),tas=(0x857e76,0,.9),ip=(0xa88656,0,.9),cam_kz=(0xd01c10,0,.06,.5),cam_gk=(0x1c6ce0,0,.06,.5),mantar=(0x9a6c40,0,.9),mor=(0x5a2a90,0,.3,.15),morisik=(0xd080ff,0,.3,7),kece=(0xe0d2b0,0,.9),ipek=(0xf0f2f6,0,.4),kabuk=(0x7a2a14,0,.25),kor2=(0xff8a2a,0,.3,2),komur=(0x1a1614,0,.8),yada=(0x26303c,.2,.25),yadaisik=(0x5ac8ff,0,.3,8),goz_ak=(0xe8dcc8,0,.12),iris=(0xd89a10,0,.12,.4),gozbeb=(0x040303,0,.05),damar=(0xb02018,0,.4),bakir=(0xc0703c,1,.3),bsaz=(0x9a7a3a,.15,.32),bsazy=(0xa8501c,0,.5),bala=(0x9db4c0,.35,.25),balay=(0xd07a5a,0,.5),byay=(0x4a4a40,.05,.35),byayy=(0x33302a,0,.5),incim=(0xf6f0ec,.1,.12,.12),yosun=(0x3f7a2a,0,.7),solu=(0xc0706a,0,.35),pul=(0x2a5a48,.7,.22))
for n,m in list(M.items())+[(m.name.split('.')[0],m) for m in bpy.data.materials]:
    if not m.use_nodes: continue
    b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None); v=REN.get(n)
    if not b or not v: 
        if not v: print('renk yok',n)
        continue
    c=h(v[0]); 
    for l in list(m.node_tree.links):
        if l.to_node==b: m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=v[1]; b.inputs['Roughness'].default_value=v[2]; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=v[3] if len(v)>3 else 0
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=144; sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; nt=sc.world.node_tree; bg=nt.nodes['Background']; bg.inputs[1].default_value=1.0
gr=nt.nodes.new('ShaderNodeTexGradient'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,PI/2,0); rm=nt.nodes.new('ShaderNodeValToRGB'); rm.color_ramp.elements[0].color=(.10,.09,.10,1); rm.color_ramp.elements[1].color=(1.1,1.15,1.3,1); nt.links.new(tc.outputs['Generated'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],gr.inputs['Vector']); nt.links.new(gr.outputs['Color'],rm.inputs['Fac']); nt.links.new(rm.outputs['Color'],bg.inputs['Color'])
for e,c,d in((4.2,(1,.93,.82),(-1,-1.4,1.7)),(3.0,(.6,.75,1),(1.5,.9,.6)),(1.2,(1,.7,.4),(1.2,-1,-.4))): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=.1; o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
cm=bpy.data.cameras.new('c'); cm.type='ORTHO'; co=bpy.data.objects.new('c',cm); bpy.context.collection.objects.link(co); sc.camera=co; sc.view_settings.view_transform='Standard'
alls=[o for L in IK.values() for o in L]; bpy.context.view_layer.update()
for o in alls: o.hide_render=True
KOL,PX=8,96; SAT=math.ceil(len(SIRA)/KOL); at=np.zeros((SAT*PX,KOL*PX,4),np.uint8)
for i,k in enumerate(SIRA):
    L=IK.get(k)
    if not L: print('yok',k); continue
    for o in L: o.hide_render=False
    P=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in L]); P=P if k[0]!='a' or len(k)>2 else P[(P@np.array((.70,0,.71)))>.36]; c=(P.min(0)+P.max(0))/2; d=Vector((.0,-1,.28)).normalized(); co.location=Vector(c)+d*6; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); u=co.rotation_euler.to_matrix(); a=(P-c)@np.array(u); ex=a.max(0)-a.min(0); of=(a.max(0)+a.min(0))/2; co.location+=u@Vector((of[0],of[1],0)); cm.ortho_scale=max(ex[0],ex[1])*1.10
    sc.render.filepath='/tmp/ik.png'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; bpy.ops.render.render(write_still=True); im=cv2.imread('/tmp/ik.png',-1); at[i//KOL*PX:i//KOL*PX+PX,i%KOL*PX:i%KOL*PX+PX]=cv2.resize(im,(PX,PX),interpolation=cv2.INTER_AREA)
    for o in L: o.hide_render=True
cv2.imwrite('dag/assets/ikon.webp',at,[cv2.IMWRITE_WEBP_QUALITY,88]); bgk=np.full(at.shape[:2]+(3,),28,np.uint8); al_=at[...,3:]/255; cv2.imwrite('test/ikon.jpg',(bgk*(1-al_)+at[...,:3]*al_).astype(np.uint8)); import os; print('ikon',at.shape,os.path.getsize('dag/assets/ikon.webp')//1024,'KB')
