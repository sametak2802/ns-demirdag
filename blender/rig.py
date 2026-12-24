import json; from bl import *
RIG=json.load(open('blender/rig.json')); CM=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
class Rig:
    def __init__(s,ov):
        s.t={}; s.M={}; s.G={}
        for b in RIG:
            n=b['n']; t=list(b['t']); base,side=(n[:-2],n[-1]) if n[-2:] in('.l','.r') else (n,None)
            if base in ov:
                o=ov[base]; t=[(o[0] if side!='r' else -o[0]),o[1],o[2]]
            x,y,z,w=b['r']; m=Matrix.Translation(t)@__import__('mathutils').Quaternion((w,x,y,z)).to_matrix().to_4x4(); s.M[n]=(s.M[b['p']]@m) if b['p'] else m; s.t[n]=[round(v,5) for v in t]
    def g(s,bone,st=''):
        k=bone+('__'+st if st else '')
        if k not in s.G: s.G[k]=Grp(k)
        return s.G[k]
    def pos(s,bone): return CM.inverted()@s.M[bone].translation   # blender konumu
    def mirror(s,bones,st=''):
        for b in bones:
            r=b[:-2]+'.r'
            for o in list(s.g(b,st).parts): s.g(r,st).copy(o,Matrix.Diagonal((-1,1,1,1)))
    def finish(s,path,extra=(),samples=40,dist=.35,prev=None):
        obs=[g.join() for g in s.G.values() if g.parts]; ex=[g.join() for g in extra]; print('üçgen',tris(obs+ex)); finish(obs+ex,samples=samples,dist=dist)
        if prev: prev()
        for o in obs: b=o.name.split('__')[0]; o.data.transform(CM.inverted()@s.M[b].inverted()@CM); o['t']=s.t[b]
        root=bpy.data.objects.new('kemikler',None); bpy.context.collection.objects.link(root); root['t']=json.dumps(s.t)
        for o in obs: o.name='K_'+o.name.replace('.','_')
        for o in ex: o.name='E_'+o.name
        export(path,obs+ex+[root])
def tufts(g,m,ring,L,r,down=.6,jit=.25,n=1,curl=.3,tone=None,**k):
    """kürk: (nokta, dışa yön) listesinden tutamlar"""
    bm=bmesh.new()
    for p,d in ring:
        for _ in range(n):
            p0=Vector(p)+Vector([random.uniform(-1,1)*r*1.1 for _ in range(3)]); a=(Vector(d).normalized()+Vector((0,0,-down))+Vector([random.uniform(-jit,jit) for _ in range(3)])).normalized(); l=L*random.uniform(.7,1.25); s=a.orthogonal().normalized(); w=a.cross(s); q=[]
            for i,(t,rr) in enumerate(((0,1),(.45,.75),(1,0))):
                c=p0+a*l*t+Vector((0,0,-1))*curl*l*t*t
                q.append([bm.verts.new(c+(s*math.cos(2*PI*j/4)+w*math.sin(2*PI*j/4))*r*rr) for j in range(4)] if rr else [bm.verts.new(c)])
            for j in range(4): bm.faces.new([q[0][j],q[0][(j+1)%4],q[1][(j+1)%4],q[1][j]]); bm.faces.new([q[1][j],q[1][(j+1)%4],q[2][0]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); g.add(bm,m,smooth=180,uvk=4,tone=tone,**k)
def lamellar(g,m,ell,z0,z1,rows,n,size,a0=0,a1=2*PI,tilt=.12,trim=None):
    """ell(z)->(rx,ry,cy): gövde çevresine küçük plakalar"""
    for i in range(rows):
        z=z0+(z1-z0)*i/max(rows-1,1); rx,ry,cy=ell(z)
        for k in range(n):
            a=a0+(a1-a0)*((k+.5*(i%2))/n if a1-a0>6 else (k+.5)/n); x,y=rx*math.cos(a),cy+ry*math.sin(a); nx,ny=math.cos(a)/rx,math.sin(a)/ry; an=math.atan2(ny,nx)
            g.box(m,(.012,size[0],size[1]),(x,y,z),(0,-tilt,an),bev=.004,seg=1,tone=random.random())
            if trim and k%2==0: g.ball(trim,.006,(x*1.05,cy+(y-cy)*1.05,z+size[1]*.3),u=6,v=4)
