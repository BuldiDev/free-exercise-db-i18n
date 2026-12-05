import bpy, sys, math
from mathutils import Vector
import os
SRC=os.environ.get("BASE_MODEL","Superhero_Male_FullBody.gltf")
GROUPS=["abdominals","abductors","adductors","biceps","calves","chest","forearms","glutes","hamstrings","lats","lower back","middle back","neck","quadriceps","shoulders","traps","triceps"]
def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name!='SuperHero_Male': bpy.data.objects.remove(o,do_unlink=True)
    return bpy.data.objects['SuperHero_Male']
ZP=[1.0,1.07,1.31,1.40,0.82,0.70,0.54,0.17,1.52,1.25,1.2,0.95]
XP=[0.075,0.12,0.13,0.14,0.185,0.2,0.215,0.33,0.463,0.70,0.30]
YP=[0.0,0.036,0.06,0.069]
def cut(ob):
    import bmesh
    from mathutils import Vector
    bm=bmesh.new(); bm.from_mesh(ob.data)
    planes=[((0,0,z),(0,0,1)) for z in ZP]+[((sx*x,0,0),(1,0,0)) for x in XP for sx in(1,-1)]+[((0,y,0),(0,1,0)) for y in YP]
    for p,n in planes:
        geom=bm.verts[:]+bm.edges[:]+bm.faces[:]
        bmesh.ops.bisect_plane(bm,geom=geom,dist=1e-5,plane_co=p,plane_no=n)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
def zone(c):
    x,y,z=abs(c[0]),c[1],c[2]
    if z>1.30 and x>0.215:               # arms
        if x>0.70: return None
        if x>0.463: return 'forearms'
        if x<0.28: return 'shoulders'
        return 'biceps' if y<0.069 else 'triceps'
    if z<1.0 and x<0.30:                 # legs and hips
        front = y<(0.036 if z>0.54 else 0.06)
        if z<0.17: return None
        if z<0.54: return 'calves' if y>0.075 else None
        if z>0.72 and x>0.17: return 'abductors'
        if not front: return 'glutes' if z>0.82 else 'hamstrings'
        return 'adductors' if x<0.075 else 'quadriceps'
    if z>1.52: return 'neck' if (x<0.1 and z<1.62) else None
    if z<1.0: return None
    front = y<0.0
    if z>=1.31:
        if front: return 'chest'
        if z>1.40 and x<0.2: return 'traps'
        return 'lats' if x>0.13 else 'middle back'
    if z>=1.07:
        if front: return 'abdominals'
        return 'lats' if (x>0.14 and z>1.2) else ('middle back' if z>1.25 else 'lower back')
    if front: return 'abdominals' if z>1.0 else None
    return 'lower back' if z>1.0 else 'glutes'
def build(active, out, views=("front","back")):
    ob=load(); me=ob.data
    for m in list(me.materials): pass
    me.materials.clear()
    m=bpy.data.materials.new("body"); m.diffuse_color=(1,1,1,1); me.materials.append(m)
    lab=[zone(v.co) for v in me.vertices]
    act=[1.0 if g in active else 0.0 for g in lab]
    adj=[[] for _ in me.vertices]
    for e in me.edges:
        p,q=e.vertices; adj[p].append(q); adj[q].append(p)
    for _ in range(3):
        act=[(act[i]+sum(act[j] for j in adj[i]))/(1+len(adj[i])) if adj[i] else act[i] for i in range(len(act))]
    ca=me.color_attributes.new("c","FLOAT_COLOR","POINT")
    W=(0.97,0.97,1.0); R=(1.0,0.22,0.04)
    for i,a in enumerate(act):
        t=min(1,max(0,(a-0.2)/0.5))
        ca.data[i].color=tuple(W[k]*(1-t)+R[k]*t for k in range(3))+(1,)
    me.color_attributes.active_color=ca
    sc=bpy.context.scene; sh=sc.display.shading
    me.materials.clear(); me.materials.append(bpy.data.materials.new("body"))
    # camera/render
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading; sh.light='FLAT' if __import__('os').environ.get('FLAT') else 'STUDIO'; sh.show_object_outline=False; sh.color_type='VERTEX'; me.color_attributes.active_color=me.color_attributes['c']; print('DBG',len(me.vertices),ob.dimensions[:],ob.hide_render,ob.visible_get()); sh.show_cavity=False; sh.studio_light='rim.sl' if False else sh.studio_light
    sc.render.resolution_x=600; sc.render.resolution_y=900
    sc.world=bpy.data.worlds.new("w"); sc.world.color=(1,1,1); sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=False
    cam=bpy.data.cameras.new("c"); cam.type='ORTHO'; cam.ortho_scale=2.2
    co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
    cz=(min(v.co.z for v in me.vertices)+max(v.co.z for v in me.vertices))/2
    for view in views:
        if view=="front": co.location=(0,-6,cz); co.rotation_euler=(math.pi/2,0,0)
        else: co.location=(0,6,cz); co.rotation_euler=(math.pi/2,0,math.pi)
        sc.render.filepath=out+"_"+view+".png"; bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    act=[] if sys.argv[-2]=='-' else sys.argv[-2].split(',')
    build(act,sys.argv[-1])
