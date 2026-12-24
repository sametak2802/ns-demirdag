# Evren (ejderha) -> /tmp/evren.glb ; S_govde yumuşak deri, K_<kemik> sert parçalar; kanat zarı oyunda hesaplanır
import sys; sys.path.insert(0,'blender')
from rig import *
from mathutils import noise as NZ
reset(91); random.seed(9); U=random.uniform; X=(0,PI/2,0); LS=np.linspace; S=[]; B={}; K={}
src=open('blender/hayvan.py').read(); exec(src[src.index('MS=lambda'):src.index('B={}; K={}; S=[]')])
def k(n):
    if n not in K: K[n]=Grp(n)
    return K[n]
# omurga: burundan kuyruğa
OM=[('kafa',(0,-5.00,5.72),.36),('boy4',(0,-4.35,5.52),.37),('boy3',(0,-3.72,5.10),.42),('boy2',(0,-3.18,4.46),.49),('boy1',(0,-2.68,3.78),.58),('boy0',(0,-2.05,3.18),.70),('gogus',(0,-1.10,2.82),.98),('ara',(0,.20,2.62),.90),('bel',(0,1.55,2.62),.80),('kuy0',(0,2.50,2.54),.62),('kuy1',(0,3.50,2.22),.50),('kuy2',(0,4.60,1.78),.40),('kuy3',(0,5.70,1.36),.32),('kuy4',(0,6.80,1.02),.25),('kuy5',(0,7.90,.78),.19),('kuy6',(0,9.00,.64),.14),('kuy7',(0,10.10,.58),.10),('kuy8',(0,11.30,.60),.05)]
for n,p,r in OM:
    if n!='ara': B[n]=p
OP=[Vector(p) for _,p,_ in OM]; OR=[r for *_,r in OM]; OL=[0]
for a,b in zip(OP,OP[1:]): OL.append(OL[-1]+(b-a).length)
def izd(p): # omurga üstündeki en yakın nokta: (yay, yarıçap, merkez, eksen)
    b=1e9; R=None
    for i in range(len(OP)-1):
        a=OP[i]; d=OP[i+1]-a; t=max(0,min(1,(p-a).dot(d)/d.length_squared)); c=a+d*t; e=(p-c).length
        if e<b: b=e; R=(OL[i]+d.length*t,OR[i]*(1-t)+OR[i+1]*t,c,d.normalized(),e)
    return R
# bacaklar
A_=dict(a0=(.74,1.50,2.42),a1=(1.02,.72,1.56),a2=(1.06,1.80,.86),a3=(1.08,1.16,.14),o0=(.80,-1.30,2.40),o1=(1.08,-.70,1.48),o2=(1.10,-1.34,.60),o3=(1.12,-1.62,.14))
for n,p in A_.items(): B[n+'l']=p; B[n+'r']=(-p[0],p[1],p[2])
KN=dict(kan0=(.62,-.95,3.42),kan1=(2.30,-.30,4.30),kan2=(4.55,-1.75,4.95),p1=(9.7,-.70,4.75),p2=(9.1,2.55,4.35),p3=(7.3,4.55,3.95),p4=(4.9,5.05,3.55),kb0=(.55,-.55,3.35),kb1=(.72,1.95,2.95))
for n,p in KN.items(): B[n+'l']=p; B[n+'r']=(-p[0],p[1],p[2])
B['cene']=(0,-5.32,5.60); B['agiz']=(0,-6.55,5.52); B['gozl']=(.27,-5.70,5.92); B['gozr']=(-.27,-5.70,5.92)
# ---- gövde
q=Q(); q.l([p for p in OP[1:7]],OR[1:7],.12); q.l([p for p in OP[8:]],OR[8:],.10)
q.b((0,-1.15,2.74),1.0,(.90,1.22,1.04)); q.b((0,-.10,2.58),.94,(.88,1.30,.96)); q.b((0,.85,2.58),.86,(.88,1.25,.94)); q.b((0,1.60,2.60),.82,(.94,1.05,.95))
q.b2((.40,-1.55,2.40),.52,(.9,1.1,1)); q.b2((.52,-.95,3.18),.46,(1,1.3,.8)); q.b2((.30,-1.95,2.95),.45); q.b((0,-1.9,2.7),.55)
q.b2((.74,1.40,2.28),.58,(.72,1.12,1.18)); q.l2([(.82,1.38,2.25),(.98,.90,1.72),(1.02,.72,1.56)],[.46,.34,.27]); q.l2([(1.02,.72,1.56),(1.05,1.22,1.24),(1.06,1.80,.86)],[.26,.23,.14]); q.b2((1.06,1.86,.92),.15); q.l2([(1.06,1.80,.86),(1.08,1.52,.44),(1.08,1.26,.24)],[.145,.14,.17])
q.b2((.76,-1.34,2.36),.52,(.70,1.05,1.2)); q.l2([(.82,-1.30,2.28),(1.0,-.92,1.76),(1.08,-.70,1.48)],[.40,.28,.21]); q.b2((1.08,-.66,1.46),.20); q.l2([(1.08,-.70,1.48),(1.12,-.98,1.08),(1.10,-1.34,.60)],[.23,.22,.13]); q.l2([(1.10,-1.34,.60),(1.12,-1.44,.28)],[.135,.16])
AYK=[]
for s in(-1,1):
    for (cx,cy,l0,r0) in((1.08,1.24,.50,.105),(1.12,-1.44,.42,.095)):
        for a in(-.52,0,.52):
            d=Vector((math.sin(a)*s,-math.cos(a),0)); c=Vector((s*cx,cy,.17)); m=c+d*l0*.62+Vector((0,0,.10)); e=c+d*l0*1.12+Vector((0,0,-.045)); q.l([c,m,e],[r0*1.25,r0*1.1,r0*.9],.05); AYK.append((s,cy>0,e+d*.03,d,r0))
        d=Vector((s*.25,.95,0)); c=Vector((s*cx,cy+.10,.16)); e=c+d*l0*.55+Vector((0,0,-.03)); q.l([c,e],[r0*1.1,r0*.8],.05); AYK.append((s,cy>0,e+d*.02,d,r0*.85))
def karin(p,n): # karın yüzü mü: 0..1
    s,r,c,ax,e=izd(p); dn=(Vector((0,0,-1))-ax*Vector((0,0,-1)).dot(ax)).normalized(); v=(p-c); v=(v-ax*v.dot(ax)); v=v.normalized() if v.length>1e-5 else dn; return s,r,e,v.dot(dn)
def disp(p,n):
    n=Vector(n); s,r,e,kd=karin(p,n); w=.018*NZ.noise(p*2.2)+.010*NZ.noise(p*6.5)
    if e<r*1.45+.12 and kd>.52 and s>.4:
        f=(s*(2.2 if s<6 else 1.9 if s<11 else 2.6))%1; w+=min(1,(kd-.52)/.2)*(.040*(1-f)**.7-.012)*min(1,r*1.8)
    if e<r*1.4+.1 and kd<-.80: w+=.035*r
    return w
def tone(p,n):
    s,r,e,kd=karin(p,n); t=.26+.20*NZ.noise(p*1.3)+.10*NZ.noise(p*4)
    if e<r*1.5+.15 and s>.2: t+=smooth(.15,.62,kd)*.72-smooth(-.55,-.95,kd)*.22
    else: t+=.10*(1-min(1,p.z/2.2))
    return t
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
g=q.out(.052,5,.23,tone,disp,name='govde',m='pul',uvk=1); g.name='S_govde'; g.parts[0].name='S_govde'; GOV=g
for s,arka,p,d,r in AYK: # tırnak
    n=('a2' if arka else 'o2')+('l' if s>0 else 'r'); k(n).tube('pence',[p-d*.06+Vector((0,0,.03)),p+d*r*1.1+Vector((0,0,.05)),p+d*r*2.3+Vector((0,0,-.01)),p+d*r*3.0+Vector((0,0,-.10))],.05,8,rs=[r*.72,r*.62,r*.36,.004])
# ---- sırt dikenleri
def diken(n,p,h,w,l,ax,ey): # yassı, geriye yatık
    g=k(n); bm=bmesh.new(); up=(Vector((0,0,1))-ax*ax.z).normalized(); P=[(-l*.55,-.10*h),(-l*.10,h*.55),(l*.62,h*1.0),(l*.40,h*.42),(l*.50,-.10*h)]; f=[bm.verts.new(p+ax*a+up*b) for a,b in P]; sx=Vector((1,0,0)); c0=p+ax*0.05*l+up*h*.20
    a=bm.verts.new(c0+sx*w); b=bm.verts.new(c0-sx*w)
    for i in range(5):
        j=(i+1)%5; bm.faces.new([f[i],f[j],a]); bm.faces.new([f[j],f[i],b])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True); g.add(bm,'boynuz',smooth=60,tone=.4)
s=.35; NM=[n for n,*_ in OM]
while s<OL[-1]-.35:
    for i in range(len(OP)-1):
        if OL[i]<=s<=OL[i+1]: t=(s-OL[i])/(OL[i+1]-OL[i]); c=OP[i].lerp(OP[i+1],t); ax=(OP[i+1]-OP[i]).normalized(); r=OR[i]*(1-t)+OR[i+1]*t; n=NM[i] if NM[i] in B and i>=8 else NM[i+1]; n='gogus' if n=='ara' else n
    if s<1: n='boy4'
    up=(Vector((0,0,1))-ax*ax.z).normalized(); w=math.exp(-((s-6.2)/4.2)**2); h=.20+.52*w; h*=min(1,(OL[-1]-s)/2.2)**.5; diken(n,c+up*(r*(1.02 if s<6 or s>9 else 1.0)),h,.05+.05*w,h*.95,ax,1); s+=.34+.30*w
# kuyruk ucu: alev biçimli bıçak
g=k('kuy7'); 
for a,l,w in((0,.95,.20),(.62,.62,.13),(-.62,.62,.13)):
    p=Vector((0,11.05,.60)); d=Vector((math.sin(a),math.cos(a),0)); sd=Vector((d.y,-d.x,0)); bm=bmesh.new(); L=[(0,.05),(.28,w),(.62,w*.72),(1,0)]; T_=[]; 
    for t,ww in L: q0=p+d*l*t+Vector((0,0,.10*t*t)); T_.append([bm.verts.new(q0+sd*ww),bm.verts.new(q0+Vector((0,0,.045*(1-t)))),bm.verts.new(q0-sd*ww),bm.verts.new(q0-Vector((0,0,.045*(1-t))))] if ww else [bm.verts.new(q0)])
    for r0,r1 in zip(T_,T_[1:]):
        for i in range(4): bm.faces.new([r0[i],r0[(i+1)%4],r1[(i+1)%4],r1[i]] if len(r1)>1 else [r0[i],r0[(i+1)%4],r1[0]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,'boynuz',smooth=40,tone=.6)
# ---- kafa
H=Vector((0,-5.05,5.74)); h=lambda x,y,z:(x,H.y+y,H.z+z)
q=Q(); q.b(h(0,-.16,.04),.40,(.92,1.15,.92)); q.b(h(0,.10,-.03),.37); q.b2(h(.23,-.30,-.05),.25,(.8,1.35,1)); q.b2(h(.235,-.62,.225),.115,(.9,1.9,.62)); q.l([h(0,-.42,.16),h(0,-.90,.13),h(0,-1.42,.05)],[.27,.225,.165],.05); q.l2([h(.17,-.55,.02),h(.155,-1.05,-.01),h(.10,-1.46,-.02)],[.16,.125,.105]); q.b(h(0,-1.52,.02),.165,(1.12,1,.85)); q.b2(h(.095,-1.54,.10),.072,(1,1.35,.9)); q.b(h(0,-1.64,.11),.085); q.b(h(0,-1.70,.21),.052); q.b(h(0,-1.70,.28),.030); q.b2(h(.16,-.30,.27),.13,(.8,1.5,.6)); q.l([h(0,-.30,.33),h(0,-1.30,.21)],[.07,.040],.04)
q.l2([h(.135,-.30,.335),h(.255,-.56,.315),h(.262,-.74,.262),h(.175,-1.00,.185)],[.075,.080,.062,.035]); q.l2([h(.075,-.62,.265),h(.082,-1.10,.215),h(.085,-1.46,.155)],[.050,.042,.040]); q.l2([h(.262,-.80,.045),h(.290,-.52,.015),h(.285,-.22,-.06),h(.255,-.02,-.16)],[.045,.062,.070,.060]); q.l2([h(.195,-.60,-.075),h(.172,-1.05,-.085),h(.118,-1.46,-.085),h(.04,-1.60,-.075)],[.052,.050,.050,.050])
GZ=[Vector(h(s*.285,-.665,.165)) for s in(-1,1)]
def kd_(p,n):
    w=.009*NZ.noise(p*9)+.007*NZ.noise(p*21)+.012*max(0,NZ.noise(p*5))
    for c in GZ: w-=.085*math.exp(-((p-c).length/.075)**2)
    for s_ in(-1,1): w-=.075*math.exp(-((p-Vector(h(s_*.125,-1.625,.105))).length/.036)**2)
    w-=.020*math.exp(-((p.z-(H.z-.105))/.022)**2)*(1 if p.y<H.y-.45 else 0); return w
gk=q.out(.022,4,.26,lambda p,n:.22+.24*NZ.noise(p*3)+(.55*smooth(-.04,-.20,p.z-H.z))+(.10 if p.y<H.y-1.35 else 0),kd_,name='kafag',m='pul',uvk=1); K['kafa']=gk; gk.name='kafa'; gk.parts[0].name='kafa'
c=k('kafa')
for s_ in(-1,1):
    c.ball('goz',.074,h(s_*.226,-.665,.160),sc=(.8,1.15,.95),u=14,v=10); c.ball('koyu',.074,h(s_*.234,-.668,.160),sc=(.80,.20,.86),u=10,v=8)
    for y,z,x,l,r in((-.86,.235,.215,.13,.034),(-.68,.325,.270,.20,.046),(-.48,.372,.262,.27,.052)): c.tube('boynuz',[h(s_*x,y,z-.03),h(s_*(x+.03),y+l*.45,z+l*.32),h(s_*(x+.05),y+l*1.15,z+l*.62)],.05,7,rs=[r,r*.78,.003],tone=.4) # kaş
    P=[(.20,-.08,.30),(.30,.26,.56),(.40,.72,.72),(.46,1.20,.74),(.44,1.62,.92),(.38,1.86,1.16)]; R=[.130,.118,.098,.074,.046,.006]; P=[h(s_*x,y,z) for x,y,z in P]; Q_=[];R_=[]
    for i in range(len(P)-1): # kıvrımlı, halkalı boynuz
        p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,len(P)-1)]
        for j in range(5): t=j/5; Q_.append(tuple(.5*(2*b+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3) for a,b,c_,d in zip(p0,p1,p2,p3))); R_.append((R[i]*(1-t)+R[i+1]*t)*(1.10 if (i*5+j)%2 else .94))
    Q_.append(P[-1]);R_.append(.004); c.tube('boynuz',Q_,.1,12,rs=R_,smooth=70,tone=.5); c.torus('altin',.128,.024,h(s_*.235,.05,.40),rot=(-.95,s_*.3,0),seg=18,sd=6); c.torus('altin',.112,.020,h(s_*.325,.38,.61),rot=(-1.15,s_*.25,0),seg=18,sd=6)
    for (y,z,l,r) in((.06,.06,.62,.062),(-.06,-.10,.46,.050),(-.22,-.22,.34,.040)): c.tube('boynuz',[h(s_*.30,y,z),h(s_*(.36+l*.22),y+l*.45,z+.02),h(s_*(.38+l*.30),y+l,z+.10*l)],.05,8,rs=[r,r*.72,.004],tone=.5)
    # sivri kulak (yelpaze)
    bm=bmesh.new(); V_=[h(s_*.31,-.10,.20),h(s_*.50,.12,.40),h(s_*.64,.50,.62),h(s_*.52,.42,.34),h(s_*.36,.16,.12)]; f=[bm.verts.new(v) for v in V_]; bm.faces.new(f[:3]); bm.faces.new([f[0],f[2],f[3]]); bm.faces.new([f[0],f[3],f[4]]); r=bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.02); c.add(bm,'pul',smooth=50,tone=.15)
    for i in range(9): # üst dişler
        y=-.62-.108*i; x=.205-.0085*i-.0020*i*i*.6; l=(.12,.09,.13,.10,.09,.13,.10,.24,.16)[i]; c.lathe('dis',[(.034 if l>.15 else .026,0),(.022,l*.45),(0,l)],7,h(s_*x,y,-.085),(PI+.05,s_*.10,0),smooth=70,tone=.8)
for y,l,z in((-1.38,.09,.185),(-1.18,.11,.215),(-.98,.13,.245),(-.76,.16,.285),(-.52,.20,.345),(-.26,.26,.375)): c.tube('boynuz',[h(0,y,z-.03),h(0,y+l*.35,z+l*.45),h(0,y+l*1.05,z+l*.80)],.03,7,rs=[.038+.05*l,.030+.02*l,.003],tone=.4)
c.tube('agiz',[h(0,-.40,-.07),h(0,-1.40,-.055)],.1,10,rs=[.17,.085])
g=k('cene'); q=Q(); q.l2([h(.20,-.24,-.20),h(.175,-.75,-.255),h(.10,-1.36,-.225)],[.135,.100,.075]); q.l([h(0,-.30,-.28),h(0,-.85,-.29),h(0,-1.40,-.235)],[.15,.115,.09],.05); q.b(h(0,-1.43,-.235),.10,(1.15,1,.8))
gc=q.out(.020,4,.24,lambda p,n:.62+.2*NZ.noise(p*4)-(.35 if n[2]>.4 else 0),lambda p,n:.006*NZ.noise(p*12),name='ceneg',m='pul',uvk=1); K['cene']=gc; gc.name='cene'; gc.parts[0].name='cene'; g=gc
g.tube('agiz',[h(0,-.36,-.19),h(0,-1.30,-.175)],.1,10,rs=[.13,.07]); g.tube('dil',[h(0,-.45,-.13),h(0,-.95,-.10),h(0,-1.30,-.115),h(0,-1.42,-.09)],.05,8,rs=[.075,.065,.040,.008])
for s_ in(-1,1):
    for i in range(8): y=-.66-.108*i; x=.178-.011*i; l=(.08,.07,.10,.07,.08,.10,.17,.10)[i]; g.lathe('dis',[(.024,0),(.018,l*.45),(0,l)],7,h(s_*x,y,-.175),(-.05,s_*.10,0),smooth=70,tone=.8)
    for y,l in((-.45,.24),(-.80,.18),(-1.12,.13)): g.tube('boynuz',[h(s_*.10,y,-.27),h(s_*.125,y+l*.4,-.33-l*.45),h(s_*.12,y+l*.95,-.33-l*.8)],.03,7,rs=[.034,.022,.003],tone=.5)
# ---- kanat kemikleri
for s_,t in((1,'l'),(-1,'r')):
    J={n:Vector((p[0]*s_,p[1],p[2])) for n,p in KN.items()}; f=k('kan0'+t); d=J['kan1']-J['kan0']; f.tube('pul',[J['kan0']-d*.10,J['kan0']+d*.25,J['kan0']+d*.6,J['kan1']],.2,12,rs=[.26,.27,.20,.15],tone=.22); f.ball('pul',.17,J['kan1'],u=12,v=9,tone=.22)
    f=k('kan1'+t); d=J['kan2']-J['kan1']; f.tube('pul',[J['kan1'],J['kan1']+d*.22,J['kan1']+d*.6,J['kan2']],.2,12,rs=[.15,.18,.125,.11],tone=.22); f.ball('pul',.14,J['kan2'],u=12,v=9,tone=.22); c0=J['kan2']; f.tube('pence',[c0,c0+Vector((s_*.12,-.34,.10)),c0+Vector((s_*.26,-.58,-.02)),c0+Vector((s_*.34,-.66,-.22))],.05,8,rs=[.085,.070,.040,.004])
    for i in(1,2,3,4):
        a=J['kan2']; e=J[f'p{i}']; up=Vector((0,0,.42 if i<4 else .30)); m=a.lerp(e,.46)+up; B[f'q{i}{t}']=tuple(m); r=(.090,.078,.070,.064)[i-1]; k(f'p{i}a{t}').tube('pul',[a,a.lerp(m,.5)+up*.18,m],.05,8,rs=[r,r*.86,r*.80],tone=.18); k(f'p{i}a{t}').ball('pul',r*1.05,m,u=9,v=7,tone=.18); k(f'p{i}b{t}').tube('pul',[m,m.lerp(e,.5)+up*.12,e],.05,7,rs=[r*.76,r*.5,.012],tone=.18); k(f'p{i}b{t}').tube('pence',[e+(m-e)*.03,e+(e-m).normalized()*.20-up*.15],.02,6,rs=[.026,.002])
sg=[GOV]+[g for n,g in K.items() if g.parts]; ob=[g.join() for g in sg]; print('üçgen',tris(ob),{o.name:tris([o]) for o in ob if tris([o])>900}); finish(ob,samples=28,dist=1.2)
def onz(cam,look,fov,ad,res=(960,620)):
    cols=dict(pul=((.05,.20,.20),0,.42),boynuz=((.10,.075,.05),0,.4),dis=((.75,.68,.52),0,.3),goz=((1,.55,.05),0,.2,6),pence=((.05,.04,.035),0,.3),agiz=((.20,.03,.03),0,.4),dil=((.45,.06,.05),0,.35),altin=((.85,.60,.20),1,.25),koyu=((.01,.01,.01),0,.3)); preview(f'/home/claude/oyun/test/{ad}.jpg',cam,look,cols=cols,samples=14,fov=fov,res=res)
onz((13,-15,9),(0,1.2,2.6),50,'c_evren1'); onz((3.2,-8.6,6.6),(0,-5.6,5.8),32,'c_evren2',(760,620))
t={n:[round(p[0],4),round(p[2],4),round(-p[1],4)] for n,p in B.items()}; root=bpy.data.objects.new('kemik',None); bpy.context.collection.objects.link(root); root['t']=json.dumps(t)
for o in ob:
    n=o.name.split('.')[0]; o.name=n if n.startswith('S_') else 'K_'+n
export('/tmp/evren.glb',ob+[root])
