# Blender yardımcıları: şekiller, kutu UV, köşe rengi (r gölge, g kenar aşınması, b parça tonu), GLB çıkışı
import bpy, bmesh, math, random, numpy as np
from mathutils import Vector, Matrix, Euler
PI=math.pi
def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(seed); np.random.seed(seed); M.clear()
    try: bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
    except Exception as e: print(e)
M={}
def mat(n):
    if n not in M:
        m=bpy.data.materials.new(n); m.use_nodes=True; M[n]=m
    return M[n]
def T(loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
    if isinstance(sc,(int,float)): sc=(sc,)*3
    return Matrix.Translation(Vector(loc))@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*sc,1))
def uvbox(bm,k=1.0,off=None):
    uv=bm.loops.layers.uv.verify(); ox,oy=(random.random()*9,random.random()*9) if off is None else off
    for f in bm.faces:
        n=f.normal; a=max(range(3),key=lambda i:abs(n[i]))
        for l in f.loops:
            c=l.vert.co; p=(c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y); l[uv].uv=(p[0]*k+ox,p[1]*k+oy)
class Grp:
    """Aynı nesnede toplanan parçalar"""
    def __init__(s,name): s.name=name; s.parts=[]
    def add(s,bm,m,tf=None,uv=None,smooth=35,uvk=1.0,keepuv=False,tone=None):
        bm.normal_update()
        if not keepuv: uvbox(bm,uvk)
        if tf is not None: bm.transform(tf)
        if tf is not None and tf.determinant()<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
        me=bpy.data.meshes.new(s.name); bm.to_mesh(me); bm.free(); me.materials.append(mat(m))
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth))
        at=me.attributes.new('tone','FLOAT','POINT'); at.data.foreach_set('value',[random.random() if tone is None else tone]*len(me.vertices))
        o=bpy.data.objects.new(s.name,me); bpy.context.collection.objects.link(o); s.parts.append(o); return o
    # --- temel şekiller ---
    def box(s,m,size,loc=(0,0,0),rot=(0,0,0),bev=.02,seg=2,sub=0,taper=None,tf=None,**k):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.transform(Matrix.Diagonal((*size,1)))
        if taper:
            for v in bm.verts:
                t=v.co.z/size[2]+.5; v.co.x*=1+(taper[0]-1)*t; v.co.y*=1+(taper[1 if len(taper)>1 else 0]-1)*t
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.45),segments=seg,profile=.6,affect='EDGES')
        if sub: bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>sub],cuts=max(1,min(24,int(max(size)/sub))),use_grid_fill=True)
        X=T(loc,rot); return s.add(bm,m,(tf@X) if tf else X,**k)
    def lathe(s,m,prof,seg=32,loc=(0,0,0),rot=(0,0,0),a0=0,a1=2*PI,cap=False,tf=None,ring=0,smooth=35,**k):
        # prof: [(yarıçap, z)...] z ekseni etrafında
        P=[prof[0]]
        for p in prof[1:]:
            q=P[-1]; d=math.dist(p,q); n=max(1,int(d/ring)) if ring else 1
            for i in range(1,n+1): P.append((q[0]+(p[0]-q[0])*i/n,q[1]+(p[1]-q[1])*i/n))
        bm=bmesh.new(); uv=bm.loops.layers.uv.verify(); full=abs(a1-a0-2*PI)<1e-6; n=seg if full else seg+1
        R=max(p[0] for p in P); rows=[[bm.verts.new((r*math.cos(a0+(a1-a0)*i/seg),r*math.sin(a0+(a1-a0)*i/seg),z)) for i in range(n)] for r,z in P]
        L=0; acc=[0]
        for i in range(1,len(P)): L+=math.dist(P[i],P[i-1]); acc.append(L)
        for j in range(len(P)-1):
            for i in range(seg):
                i2=(i+1)%n; vs=[rows[j][i],rows[j][i2],rows[j+1][i2],rows[j+1][i]]; f=bm.faces.new(vs); us=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                for l,(a,b) in zip(f.loops,us): l[uv].uv=(a/seg*(a1-a0)*R,acc[b])
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-6)
        if cap: bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
        X=T(loc,rot); return s.add(bm,m,(tf@X) if tf else X,keepuv=True,smooth=smooth,**k)
    def cyl(s,m,r,h,loc=(0,0,0),rot=(0,0,0),r2=None,seg=20,bev=.02,ring=0,**k):
        r2=r if r2 is None else r2; b=min(bev,h*.4,r*.4 if r>0 else 1,(r2 or r)*.4 if (r2 or r)>0 else 1)
        pr=[(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r2,h/2-b),(max(r2-b,0),h/2),(0,h/2)] if b>0 else [(0,-h/2),(r,-h/2),(r2,h/2),(0,h/2)]
        return s.lathe(m,pr,seg,loc,rot,ring=ring,**k)
    def ball(s,m,r,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1),u=24,v=14,**k):
        return s.lathe(m,[(r*math.sin(PI*i/v),-r*math.cos(PI*i/v)) for i in range(v+1)],u,tf=T(loc,rot,sc),smooth=180,**k)
    def torus(s,m,R,r,loc=(0,0,0),rot=(0,0,0),seg=32,sd=10,**k):
        return s.lathe(m,[(R+r*math.cos(2*PI*i/sd),r*math.sin(2*PI*i/sd)) for i in range(sd+1)],seg,loc,rot,smooth=180,**k)
    def tube(s,m,pts,r,seg=8,closed=False,caps=True,rs=None,**k):
        P=[Vector(p) for p in pts]; bm=bmesh.new(); uv=bm.loops.layers.uv.verify(); n=len(P); rows=[]; up=None; L=0; acc=[]
        for i,p in enumerate(P):
            d=((P[(i+1)%n]-P[i-1]) if closed else (P[min(i+1,n-1)]-P[max(i-1,0)])).normalized()
            if up is None: up=d.orthogonal().normalized()
            up=(up-d*up.dot(d)); up=up.normalized() if up.length>1e-6 else d.orthogonal().normalized(); w=d.cross(up); rr=rs[i] if rs else r
            rows.append([bm.verts.new(p+(up*math.cos(2*PI*j/seg)+w*math.sin(2*PI*j/seg))*rr) for j in range(seg)]); L+=(p-P[i-1]).length if i else 0; acc.append(L)
        for i in range(n if closed else n-1):
            for j in range(seg):
                a,b=rows[i],rows[(i+1)%n]; f=bm.faces.new([a[j],a[(j+1)%seg],b[(j+1)%seg],b[j]])
                for l,(q,z) in zip(f.loops,[(j,acc[i]),(j+1,acc[i]),(j+1,acc[(i+1)%n] if not(closed and i==n-1) else L+.1),(j,acc[(i+1)%n] if not(closed and i==n-1) else L+.1)]): l[uv].uv=(q/seg*2*PI*r,z)
        if caps and not closed: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return s.add(bm,m,k.pop('tf',None),keepuv=True,smooth=k.pop('smooth',50),**k)
    def plate(s,m,poly,th,loc=(0,0,0),rot=(0,0,0),bev=.01,seg=2,tf=None,**k):
        # xy düzleminde çokgen, z kalınlık
        bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,-th/2)) for x,y in poly]); bm.normal_update()
        if f.normal.z>0: f.normal_flip()
        r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,th))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.4],offset=bev,segments=seg,profile=.6,affect='EDGES')
        X=T(loc,rot); return s.add(bm,m,(tf@X) if tf else X,**k)
    def copy(s,o,tf):
        n=o.copy(); n.data=o.data.copy(); n.data.transform(tf)
        if tf.determinant()<0: n.data.flip_normals()
        bpy.context.collection.objects.link(n); s.parts.append(n); return n
    def mirror(s,parts=None,axis=0):
        d=[1,1,1]; d[axis]=-1
        for o in list(parts or s.parts): s.copy(o,Matrix.Diagonal((*d,1)))
    def join(s,origin=None):
        bpy.ops.object.select_all(action='DESELECT')
        for o in s.parts: o.select_set(True)
        bpy.context.view_layer.objects.active=s.parts[0]
        if len(s.parts)>1: bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active; o.name=s.name; o.data.name=s.name; s.parts=[o]; s.o=o
        if origin: o.data.transform(Matrix.Translation(-Vector(origin))); o.location=origin
        return o
def finish(objs,samples=48,dist=3.0,ao=True):
    """gölge pişir, kenar aşınmasını hesapla, köşe rengine yaz"""
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.device='CPU'
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    try: sc.world.light_settings.distance=dist
    except Exception as e: print('ao',e)
    for o in objs:
        me=o.data
        if 'Col' not in me.color_attributes: me.color_attributes.new('Col','FLOAT_COLOR','POINT')
        me.color_attributes.active_color=me.color_attributes['Col']; me.color_attributes.render_color_index=me.color_attributes.active_color_index
    if ao:
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active=objs[0]
        bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    for o in objs:
        me=o.data; n=len(me.vertices); c=np.zeros(n*4,np.float32); at=me.color_attributes['Col']; at.data.foreach_get('color',c); c=c.reshape(-1,4)
        if not ao: c[:,0]=1
        co=np.zeros(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.zeros(n*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
        e=np.zeros(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); d=co[e[:,1]]-co[e[:,0]]; L=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; d=d/L
        w=np.zeros(n); cnt=np.zeros(n)+1e-6; np.add.at(w,e[:,0],-(d*no[e[:,0]]).sum(1)); np.add.at(w,e[:,1],(d*no[e[:,1]]).sum(1)); np.add.at(cnt,e[:,0],1); np.add.at(cnt,e[:,1],1)
        c[:,1]=np.clip(w/cnt*2.2,0,1); tn=np.zeros(n,np.float32)
        if 'tone' in me.attributes: me.attributes['tone'].data.foreach_get('value',tn)
        c[:,2]=tn; c[:,3]=1; at.data.foreach_set('color',c.ravel())
        if 'tone' in me.attributes: me.attributes.remove(me.attributes['tone'])
def tris(objs):
    t=0
    for o in objs:
        if o.type=='MESH': o.data.calc_loop_triangles(); t+=len(o.data.loop_triangles)
    return t
def export(path,objs,anim=False,skins=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_animations=anim,export_skins=skins,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True,export_extras=True,export_tangents=False)
    import os; print('çıktı',path,os.path.getsize(path)//1024,'KB',tris(objs),'üçgen')
def preview(path,cam,look,objs=None,res=(960,540),sun=(1,-1,1.4),samples=24,cols=None,fov=50,world=.25):
    """hızlı kontrol görüntüsü"""
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100
    for n,m in M.items():
        b=m.node_tree.nodes.get('Principled BSDF')
        if b and cols and n in cols:
            c,met,ro,*em=cols[n]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=ro
            if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em[0]
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(co); co.location=cam; co.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(fov); c.clip_end=5000; sc.camera=co
    l=bpy.data.lights.new('s','SUN'); l.energy=4; l.angle=.02; lo=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(lo); lo.rotation_euler=Vector(sun).to_track_quat('Z','Y').to_euler()
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.5,.8,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=world
    sc.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    sc.render.image_settings.file_format='JPEG'; sc.render.filepath=path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(co); bpy.data.objects.remove(lo)
