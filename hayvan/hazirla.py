# dış hayvan modelini aç, birleştir, yönünü ve boyunu düzelt, sadeleştir -> /tmp/hy/<ad>.glb + .npz
import bpy,sys,numpy as np,math
from mathutils import Matrix
K='/home/claude/ext2/obj/glb/'
SEC={ # ad: (dosya, omuz yüksekliği ölçüsü, yüz sayısı, atılacak ağ adları)
 'kurt':('ku7',.98,11000,()), 'domuz':('domuz1',.98,8000,()), 'ayi':('ay7',1.36,12000,()), 'at':('a1',1.80,16000,()), }
def ac(ad):
    f,boy,yuz,at=SEC[ad]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=K+f+'.glb'); M=[o for o in bpy.data.objects if o.type=='MESH']
    for o in M: print(' ',o.name,len(o.data.polygons),[m.name for m in o.data.materials if m],o.data.uv_layers.keys())
    M=[o for o in M if not any(a in o.name for a in at)]
    for o in M:
        bpy.context.view_layer.objects.active=o
        for m in list(o.modifiers):
            if m.type=='ARMATURE': bpy.ops.object.modifier_apply({'object':o},modifier=m.name) if 0 else o.modifiers.remove(m)
        mw=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(mw); o.matrix_world=Matrix.Identity(4)
    bpy.ops.object.select_all(action='DESELECT')
    for o in M: o.select_set(True)
    bpy.context.view_layer.objects.active=M[0]
    if len(M)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; V=np.array([v.co[:] for v in o.data.vertices]); print('kutu',V.min(0).round(2),V.max(0).round(2)); return o,V
if __name__=='__main__':
    for ad in sys.argv[1:]: print('==',ad); ac(ad)
def don(V): return np.stack([V[:,0],V[:,2],-V[:,1]],1) # blender -> three
def duzelt(ad,V):
    P=don(V)
    if ad=='at': # çapraz duran modeli eksene çevir
        U=P[(P[:,1]>P[:,1].min()+.45*np.ptp(P[:,1]))&(P[:,1]<P[:,1].min()+.75*np.ptp(P[:,1]))][:, [0,2]]; c=U.mean(0); w,E=np.linalg.eigh(np.cov((U-c).T)); d=E[:,1]; hd=P[P[:,1]>P[:,1].max()-.12*np.ptp(P[:,1])][:,[0,2]].mean(0)-c
        if d@hd<0: d=-d
        a=math.atan2(d[0],d[1]); c_,s_=math.cos(a),math.sin(a); x=P[:,0]*c_-P[:,2]*s_; z=P[:,0]*s_+P[:,2]*c_; P=np.stack([x,P[:,1],z],1)
    return P
